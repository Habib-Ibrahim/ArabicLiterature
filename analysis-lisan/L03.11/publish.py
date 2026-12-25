"""Build the L03.11 reader data and reproducible review exports. No third-party packages."""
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
CONTEXT='38f73ff1474703f0fc19d4a494f91f73a3566ad90612a97b11554b3d7bf4528d'
SUPPORT='d8217dbc5ed19e0f523c653cf37c7d83d4473331685ab6da7860c9525af8fbf5'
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
                      audit=SITE+'lisan-311.html?token='+r['ordinal']))
        item=results[-1]
        item['ledger_lemma'],item['ledger_root'],item['ledger_pos'],item['comparison']=comparison(item)
    return results

def export(rows,dest):
    dest.mkdir(exist_ok=False,parents=True)
    order='rank ordinal token surface prior_status decision lemma root_or_key pos variant rule note parent_reason excerpt prior_passage_end following_passage_start headings_before headings_after left right preceding_source_line_end previous_if_initial next_if_final passage passage_line page article article_line parallel reference_basis excluded_reference reference_note ledger_lemma ledger_root ledger_pos comparison reader audit'.split()
    for name,subset in [('all-1630',rows),('provisional-1428',[r for r in rows if r['variant']]),
                        ('held-202',[r for r in rows if not r['variant']]),
                        ('revisited-189',[r for r in rows if int(r['rank'])<=900]),
                        ('new-1441',[r for r in rows if int(r['rank'])>900])]:
        write(dest/(name+'.csv'),order,([r[c]for c in order] for r in subset))

def assemble(rows,support_path=HERE/'support.csv'):
    by=defaultdict(list)
    variants=defaultdict(list)
    for r in rows:
        by[int(r['rank'])].append(r)
        variants[r['variant'],r['rule']].append(r)
    check(len(by)==217 and set(range(901,1001))<=set(by),'Ranks')
    summary=[]
    for i,rs in sorted(by.items()):
        accepted=[r for r in rs if r['variant']]
        counts=Counter(r['variant'] for r in accepted)
        summary.append([i,rs[0]['surface'],rs[0]['prior_status'],len(rs),len(accepted),len(rs)-len(accepted),
                        ' | '.join(k+' × '+str(n) for k,n in counts.most_common()),(accepted or rs)[0]['ordinal'],
                        SITE+'lisan-311.html?rank='+str(i)])
    report=[]
    for (key,rule),rs in sorted(variants.items()):
        if not key:
            continue
        r=rs[0]
        report.append([r['rank'],key,*VOCAB[key],rule,len(rs),r['ordinal'],r['left'],r['right'],NOTES[rule],r['audit']])
    report.sort(key=lambda t:(int(t[0]),t[1],t[6]))
    meta=dict(release='L03.11',work=WORK,source=SOURCE,summary=[x[:6]for x in summary],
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
    check(len(support)==758 and sum(map(len,support.values()))==868,'Internal evidence')
    full=dict(**meta,support=support,fields=META,rows=[[int(r[c]) if c in ('ordinal','rank','passage','passage_line','article_line') and r[c]
                                         else r[c] for c in META]for r in rows])
    return summary,report,reader,full

def build(source_dir,prior,parent,second,third,fourth,fifth,sixth,seventh,eighth,ninth,dest):
    check(digest((source_dir/'contexts.csv').read_bytes())==CONTEXT,'Wrong contexts')
    check(digest((prior/'next-100.csv').read_bytes())==QUEUE,'Wrong starting queue')
    check(digest((prior/'checksums.json').read_bytes())=='2ffd6e56862d59c566233a145dd58de5d5e4687d55f5142b34b006584a0bd16f','Different L03.1')
    check(digest((fourth/'checksums.json').read_bytes())=='df2ff94f5ea913c7f7c48e0b86fc7ab2c3727237cbf93e1a826ac24d28b6444c','Different L03.4')
    check(digest((fifth/'checksums.json').read_bytes())=='5d74419d8800485ac280afa66ae55a6dc59381189e67a115974ae6a790051ffb','Different L03.5')
    check(digest((sixth/'checksums.json').read_bytes())=='e1f3160dff1718de72f4d6b77158fe3586744fccdfbad52fb4386c4349cfa51b','Different L03.6')
    check(digest((seventh/'checksums.json').read_bytes())=='4420956fc2be0f1897a9e447bfe5935251b496e7b03eed1c651e91e16f93b89a','Different L03.7')
    check(digest((eighth/'checksums.json').read_bytes())=='65a3c62d31dec0d72a589573b0750a9b28dc2838f6bc94e7a557be1afac1da42','Different L03.8')
    check(digest((ninth/'checksums.json').read_bytes())=='ec97324a86524fb9d17b9b37b9bbf280db7beed193efb346b749eed83cea0ab1','Different L03.9')
    check(digest((parent/'checksums.json').read_bytes())=='7251e761f7d8caa19d34d40bfddd602acc280e2d554b6c73c81770f37dfce909','Different L03.10')
    check(digest((second/'checksums.json').read_bytes())=='e182ea246906706adcd514a3b822d0d7fc6a890acec51d8b548c31f4a0b07873','Different L03.2')
    check(digest((third/'checksums.json').read_bytes())=='f2b2262715ea18f9fef7d83d4f50f588914e3dd1c6d224a740e0f4970fc9da31','Different L03.3')
    for folder,files in [(ninth,['coverage.csv']),(eighth,['coverage.csv']),(seventh,['coverage.csv']),(sixth,['coverage.csv']),(fifth,['coverage.csv']),(fourth,['coverage.csv']),(third,['coverage.csv']),(second,['coverage.csv']),(prior,['blank-forms.csv.xz']),(parent,['coverage.csv','next-100.csv'])]:
        checks=json.loads((folder/'checksums.json').read_bytes())
        for file in files:
            check(checks[file]==digest((folder/file).read_bytes()),file)
    ctx=read(source_dir/'contexts.csv')
    rows=assess(ctx)
    summary,report,reader,full=assemble(rows,source_dir/'support.csv')
    dest.mkdir(exist_ok=True,parents=True)
    total=sum(x[4] for x in summary)
    check(len(rows)==1630 and total==1428,'Unexpected totals')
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
    check(remaining==122835 and len(changes)==1000,'Blank census')
    stats=dict(release='L03.11',source_sha256=SOURCE,reader_tokens=2908903,source_queue=len(rows),provisional=total,
               held=len(rows)-total,previous_blanks=124263,remaining_blanks=remaining,remaining_spellings=len(updated),
               cumulative_added=total+63094,complete_spellings=sum(x[5]==0 for x in summary),
               all_top_100=sum(int(x['frequency'])for x in updated[:100]),next_100_new=sum(int(x['frequency'])for x in new),
               selected_by_prior=dict(Counter(r['prior_status']for r in rows if r['variant'])),
               reference_review=dict(Counter(r['reference_basis']for r in rows if r['reference_basis'])),
               positions_with_headings=sum(bool(r['headings_before'] or r['headings_after']) for r in rows),
               ledger_comparison=dict(Counter(r['comparison']for r in rows if r['parallel'])),
               bracketed=sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows),
               internal_links=868,supported_positions=len(full["support"]),variants=len(report),parallel_positions=sum(bool(r['parallel']) for r in rows),
               queues={label:dict(spellings=len(ss),positions=sum(x[3]for x in ss),provisional=sum(x[4]for x in ss),
                                  held=sum(x[5]for x in ss)) for label,ss in [('revisited',summary[:117]),('new',summary[117:])]},
               lookup_sha256=digest(encode(full)),reader_sha256=digest(encode(reader)),contexts_sha256=CONTEXT)
    (dest/'summary.json').write_bytes((json.dumps(stats,indent=2,ensure_ascii=False)+'\n').encode())
    print(stats)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source_dir',type=Path)
    ap.add_argument('dest',type=Path)
    ap.add_argument('--prior',type=Path,default=HERE.parent/'L03.1')
    ap.add_argument('--parent',type=Path,default=HERE.parent/'L03.10')
    ap.add_argument('--second',type=Path,default=HERE.parent/'L03.2')
    ap.add_argument('--third',type=Path,default=HERE.parent/'L03.3')
    ap.add_argument('--fourth',type=Path,default=HERE.parent/'L03.4')
    ap.add_argument('--fifth',type=Path,default=HERE.parent/'L03.5')
    ap.add_argument('--sixth',type=Path,default=HERE.parent/'L03.6')
    ap.add_argument('--seventh',type=Path,default=HERE.parent/'L03.7')
    ap.add_argument("--eighth",type=Path,default=HERE.parent/"L03.8")
    ap.add_argument("--ninth",type=Path,default=HERE.parent/"L03.9")
    build(**vars(ap.parse_args()))
