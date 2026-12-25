"""Build the L03.12 reader data and reproducible review exports. No third-party packages."""
import argparse
import csv
import gzip
import json
import lzma
import hashlib
from pathlib import Path
from collections import Counter,defaultdict
from rules import HERE, VOCAB, NOTES, REASONS, classify
from collect import QUEUE
from references import CANDIDATES,reference,comparison

WORK='openiti_360f74a2cb9aafbf822916ff'
SOURCE='34fa56710a5b701532a34cb70f8fe440b261e80ae3c40d9667d18b65be7ed86d'
SITE='https://habib-ibrahim.github.io/ArabicLiterature/'
CONTEXT='768561ab1656ea2d7bc1a1b54db8165b920970cc459277b74cd50bf8aee750f3'
SUPPORT='4bbd04e9a0c7c77640d5f5ca6f00ec7ae245314f8a3d4d240e25fe0b147a841c'
LABELS=['rank','surface','prior_status','positions','provisional','held','variants','example','review']
META=['ordinal','rank','passage','passage_line','page','article','article_line','left','right',
      'previous_if_initial','next_if_final','preceding_source_line_end','parallel','variant','rule','excerpt','parent_reason','prior_passage_end','following_passage_start','reference_basis','excluded_reference','reference_note','headings_before','headings_after','ledger_lemma','ledger_root','ledger_pos','comparison']
def check(ok,why):
    if not ok:
        raise ValueError(why)
def digest(b):
    return hashlib.sha256(b).hexdigest()
def encode(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode()
def packed(p,body):
    p.write_bytes(gzip.compress(encode(body),compresslevel=7,mtime=0))
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def write(path,headers,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow(headers)
        out.writerows(rows)

# L02.24 comparison only. Keep the original data and never change either corpus.
ALIM_FIELDS='qac first_ordinal last_ordinal first_token_id last_token_id surface ledger_lemma proposed_lemma root pos status'.split()

def alim_review(ledger):
    from references import LEDGER
    check(digest(ledger.read_bytes())==LEDGER,'L02.24 export differs')
    result=[]
    control=[]
    for r in read(ledger):
        old=r['Lemma']
        if r['QAC']=='22:59:6':
            control.append((r['Surface'],old))
        if old not in ('عَلْيم','ال@عَلْيم'):
            continue
        proposed=old.replace('عَلْيم','عَلِيم')
        result.append([r[k] for k in ('QAC','First ordinal','Last ordinal','First token ID','Last token ID','Surface','Lemma')]
                      +[proposed,r['Root'],r['POS'],'Review only'])
    check(control==[('لعليم','لَ@عَلِيم')],'Control at Q 22:59')
    return result

def check_alim(items):
    check(len(items)==len({r['qac'] for r in items})==len({r['first_token_id'] for r in items})==160,'Muṣḥaf review count')
    check(Counter(r['surface'] for r in items)=={'عليم':106,'العليم':32,'عليما':22},'Muṣḥaf review forms')
    for r in items:
        art=r['surface']=='العليم'
        prefix='ال@' if art else ''
        check(r['ledger_lemma']==prefix+'عَلْيم' and r['proposed_lemma']==prefix+'عَلِيم' and
              r['root']==prefix+'علم' and r['pos']==('ART@' if art else '')+'adjsplmsinplu' and
              r['status']=='Review only' and r['qac']!='22:59:6','Unexpected proposal '+r['qac'])


def assess(rows):
    results=[]
    assignments=classify(rows)
    for r in rows:
        key,rule=assignments[int(r['ordinal'])]
        if key:
            word,lemma,root,pos=VOCAB[key]
            check(word==r['surface'] and rule in NOTES and lemma and root and pos,'Bad selection '+r['ordinal'])
        else:
            check(rule in REASONS,'Bad hold '+r['ordinal'])
            lemma=root=pos=''
        loc,basis,excluded,description=reference(int(r['ordinal']),r['parallel'])
        r=dict(r,parallel=loc,reference_basis=basis,excluded_reference=excluded,reference_note=description)
        results.append(dict(**r,variant=key,rule=rule,decision='Provisional' if key else 'Hold',
                      lemma=lemma,root_or_key=root,pos=pos,note=(NOTES if key else REASONS)[rule],
                      audit=SITE+'lisan-312.html?token='+r['ordinal']))
        item=results[-1]
        item['ledger_lemma'],item['ledger_root'],item['ledger_pos'],item['comparison']=comparison(item)
    return results

def export(rows,dest):
    dest.mkdir(exist_ok=False,parents=True)
    order='rank ordinal token surface prior_status decision lemma root_or_key pos variant rule note parent_reason excerpt prior_passage_end following_passage_start headings_before headings_after left right preceding_source_line_end previous_if_initial next_if_final passage passage_line page article article_line parallel reference_basis excluded_reference reference_note ledger_lemma ledger_root ledger_pos comparison reader audit'.split()
    for name,subset in [('all-1556',rows),('provisional-1330',[r for r in rows if r['variant']]),
                        ('held-226',[r for r in rows if not r['variant']]),
                        ('revisited-202',[r for r in rows if int(r['rank'])<=1000]),
                        ('new-1354',[r for r in rows if int(r['rank'])>1000])]:
        write(dest/(name+'.csv'),order,([r[c]for c in order] for r in subset))

def assemble(rows,support_path=HERE/'support.csv'):
    by=defaultdict(list)
    variants=defaultdict(list)
    for r in rows:
        by[int(r['rank'])].append(r)
        variants[r['variant'],r['rule']].append(r)
    check(len(by)==229 and set(range(1001,1101))<=set(by),'Ranks')
    summary=[]
    for i,rs in sorted(by.items()):
        accepted=[r for r in rs if r['variant']]
        counts=Counter(r['variant'] for r in accepted)
        summary.append([i,rs[0]['surface'],rs[0]['prior_status'],len(rs),len(accepted),len(rs)-len(accepted),
                        ' | '.join(k+' × '+str(n) for k,n in counts.most_common()),(accepted or rs)[0]['ordinal'],
                        SITE+'lisan-312.html?rank='+str(i)])
    report=[]
    for (key,rule),rs in sorted(variants.items()):
        if not key:
            continue
        r=rs[0]
        report.append([r['rank'],key,*VOCAB[key],rule,len(rs),r['ordinal'],r['left'],r['right'],NOTES[rule],r['audit']])
    report.sort(key=lambda t:(int(t[0]),t[1],t[6]))
    meta=dict(release='L03.12',work=WORK,source=SOURCE,summary=[x[:6]for x in summary],
              readings=VOCAB,notes={**NOTES,**REASONS})
    ids=[[int(r['ordinal']),int(r['rank']),r['variant'],r['rule']] for r in rows]
    reader=dict(**meta,ids=ids)
    check(digest(support_path.read_bytes())==SUPPORT,'Different internal evidence')
    support=defaultdict(list)
    targets={r['ordinal'] for r in rows}
    for ref in read(support_path):
        target=ref.pop('target')
        check(target in targets and ref['reader']==SITE+f"?work={WORK}&passage={ref['passage']}&token={WORK}.w{int(ref['first_ordinal']):08d}",'Support target')
        support[target].append(ref)
    check(len(support)==926 and sum(map(len,support.values()))==1202,'Internal evidence')
    full=dict(**meta,support=support,fields=META,rows=[[int(r[c]) if c in ('ordinal','rank','passage','passage_line','article_line') and r[c]
                                         else r[c] for c in META]for r in rows])
    return summary,report,reader,full

def build(source_dir,prior,parent,second,third,fourth,fifth,sixth,seventh,eighth,ninth,tenth,dest,ledger=None):
    check(digest((source_dir/'contexts.csv').read_bytes())==CONTEXT,'Wrong contexts')
    check(digest((prior/'next-100.csv').read_bytes())==QUEUE,'Wrong starting queue')
    check(digest((prior/'checksums.json').read_bytes())=='2ffd6e56862d59c566233a145dd58de5d5e4687d55f5142b34b006584a0bd16f','Different L03.1')
    check(digest((fourth/'checksums.json').read_bytes())=='df2ff94f5ea913c7f7c48e0b86fc7ab2c3727237cbf93e1a826ac24d28b6444c','Different L03.4')
    check(digest((fifth/'checksums.json').read_bytes())=='5d74419d8800485ac280afa66ae55a6dc59381189e67a115974ae6a790051ffb','Different L03.5')
    check(digest((sixth/'checksums.json').read_bytes())=='e1f3160dff1718de72f4d6b77158fe3586744fccdfbad52fb4386c4349cfa51b','Different L03.6')
    check(digest((seventh/'checksums.json').read_bytes())=='4420956fc2be0f1897a9e447bfe5935251b496e7b03eed1c651e91e16f93b89a','Different L03.7')
    check(digest((eighth/'checksums.json').read_bytes())=='65a3c62d31dec0d72a589573b0750a9b28dc2838f6bc94e7a557be1afac1da42','Different L03.8')
    check(digest((ninth/'checksums.json').read_bytes())=='ec97324a86524fb9d17b9b37b9bbf280db7beed193efb346b749eed83cea0ab1','Different L03.9')
    check(digest((tenth/'checksums.json').read_bytes())=='7251e761f7d8caa19d34d40bfddd602acc280e2d554b6c73c81770f37dfce909','Different L03.10')
    check(digest((parent/'checksums.json').read_bytes())=='1b554aaa03e76f0ab4e5883bab38b050d1dfc961b4b4bc65dbe033b43f77f156','Different L03.11')
    check(digest((second/'checksums.json').read_bytes())=='e182ea246906706adcd514a3b822d0d7fc6a890acec51d8b548c31f4a0b07873','Different L03.2')
    check(digest((third/'checksums.json').read_bytes())=='f2b2262715ea18f9fef7d83d4f50f588914e3dd1c6d224a740e0f4970fc9da31','Different L03.3')
    for folder,files in [(tenth,['coverage.csv']),(ninth,['coverage.csv']),(eighth,['coverage.csv']),(seventh,['coverage.csv']),(sixth,['coverage.csv']),(fifth,['coverage.csv']),(fourth,['coverage.csv']),(third,['coverage.csv']),(second,['coverage.csv']),(prior,['blank-forms.csv.xz']),(parent,['coverage.csv','next-100.csv'])]:
        checks=json.loads((folder/'checksums.json').read_bytes())
        for file in files:
            check(checks[file]==digest((folder/file).read_bytes()),file)
    ctx=read(source_dir/'contexts.csv')
    rows=assess(ctx)
    summary,report,reader,full=assemble(rows,source_dir/'support.csv')
    dest.mkdir(exist_ok=True,parents=True)
    review=dest/'alim-review.csv'
    if ledger:
        write(review,ALIM_FIELDS,alim_review(ledger))
    else:
        stored=HERE/'alim-review.csv'
        if stored.resolve()!=review.resolve():
            review.write_bytes(stored.read_bytes())
    check_alim(read(review))
    total=sum(x[4] for x in summary)
    check(len(rows)==1556 and total==1330,'Unexpected totals')
    (dest/'support.csv').write_bytes((source_dir/'support.csv').read_bytes())
    packed(dest/'reader.json.gz',reader)
    packed(dest/'lookup.json.gz',full)
    write(dest/'coverage.csv',LABELS,summary)
    write(dest/'readings.csv','rank variant surface lemma root_or_key pos rule count example left right note audit'.split(),report)
    for name,selection in [('parallels',[r for r in rows if r['parallel']]),
                           ('reference-review',[r for r in rows if int(r['ordinal'])in CANDIDATES]),
                           ('held',[r for r in rows if not r['variant']])]:
        cols='rank ordinal surface decision variant rule note parent_reason lemma root_or_key pos excerpt prior_passage_end following_passage_start headings_before headings_after preceding_source_line_end parallel reference_basis excluded_reference reference_note ledger_lemma ledger_root ledger_pos comparison passage_line audit'.split()
        write(dest/(name+'.csv'),cols,[[r[k]for k in cols]for r in selection])
    changes=Counter({r['surface']:int(r['provisional'])for r in read(second/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(third/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(fourth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(fifth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(sixth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(seventh/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(eighth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(ninth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(tenth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(parent/'coverage.csv')})
    changes.update({r['surface']:0 for r in rows})
    changes.update(r['surface'] for r in rows if r['variant'])
    holds=defaultdict(list)
    for r in rows:
        if not r['variant']:
            holds[r['surface']].append(r)
    # Recompute the full queue relative to the original blank census.
    with lzma.open(prior/'blank-forms.csv.xz','rt',encoding='utf-8-sig',newline='')as f:
        blanks=list(csv.DictReader(f))
    updated=[]
    for r in blanks:
        w=r['surface']
        if w in changes:
            n=int(r['frequency'])-changes[w]-(9466 if w=='حديث' else 0)
            check(n==len(holds[w]),w)
            if not n:
                continue
            h=holds[w][0]
            r.update(frequency=str(n),first_ordinal=h['ordinal'],passage=h['passage'],passage_source_line=h['passage_line'],
                     article=h['article'],article_line=h['article_line'],reader=h['reader'],
                     example=' '.join((h['left'],'‹'+w+'›',h['right'])).strip())
        updated.append(r)
    updated.sort(key=lambda r:(-int(r['frequency']),int(r['first_ordinal'])))
    new=[r for r in updated if r['surface'] not in changes][:100]
    for name,items in [('remaining-top-100',updated[:100]),('next-100',new)]:
        write(dest/(name+'.csv'),list(items[0]),[list(x.values())for x in items])
    remaining=sum(int(x['frequency'])for x in updated)
    check(remaining==121505 and len(changes)==1100,'Blank census')
    stats=dict(release='L03.12',source_sha256=SOURCE,reader_tokens=2908903,source_queue=len(rows),provisional=total,
               held=len(rows)-total,previous_blanks=122835,remaining_blanks=remaining,remaining_spellings=len(updated),
               cumulative_added=total+64522,complete_spellings=sum(x[5]==0 for x in summary),
               all_top_100=sum(int(x['frequency'])for x in updated[:100]),next_100_new=sum(int(x['frequency'])for x in new),
               selected_by_prior=dict(Counter(r['prior_status']for r in rows if r['variant'])),
               reference_review=dict(Counter(r['reference_basis']for r in rows if r['reference_basis'])),
               positions_with_headings=sum(bool(r['headings_before'] or r['headings_after']) for r in rows),
               ledger_comparison=dict(Counter(r['comparison']for r in rows if r['parallel'])),
               bracketed=sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows),
               internal_links=1202,supported_positions=len(full["support"]),variants=len(report),parallel_positions=sum(bool(r['parallel']) for r in rows),
               queues={label:dict(spellings=len(ss),positions=sum(x[3]for x in ss),provisional=sum(x[4]for x in ss),
                                  held=sum(x[5]for x in ss)) for label,ss in [('revisited',summary[:129]),('new',summary[129:])]},
               lookup_sha256=digest(encode(full)),reader_sha256=digest(encode(reader)),contexts_sha256=CONTEXT)
    (dest/'summary.json').write_bytes((json.dumps(stats,indent=2,ensure_ascii=False)+'\n').encode())
    print(stats)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source_dir',type=Path)
    ap.add_argument('dest',type=Path)
    ap.add_argument('--prior',type=Path,default=HERE.parent/'L03.1')
    ap.add_argument('--parent',type=Path,default=HERE.parent/'L03.11')
    ap.add_argument('--second',type=Path,default=HERE.parent/'L03.2')
    ap.add_argument('--third',type=Path,default=HERE.parent/'L03.3')
    ap.add_argument('--fourth',type=Path,default=HERE.parent/'L03.4')
    ap.add_argument('--fifth',type=Path,default=HERE.parent/'L03.5')
    ap.add_argument('--sixth',type=Path,default=HERE.parent/'L03.6')
    ap.add_argument('--seventh',type=Path,default=HERE.parent/'L03.7')
    ap.add_argument("--eighth",type=Path,default=HERE.parent/"L03.8")
    ap.add_argument("--ninth",type=Path,default=HERE.parent/"L03.9")
    ap.add_argument("--tenth",type=Path,default=HERE.parent/"L03.10")
    ap.add_argument("--ledger",type=Path,help="Rebuild the separate vocalization review from L02.24")
    build(**vars(ap.parse_args()))
