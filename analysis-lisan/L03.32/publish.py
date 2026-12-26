"""Build the L03.32 reader data and reproducible review exports. No third-party packages."""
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
CONTEXT='7afceefb8b38246b55b82f146f758ccae0456671a94962dc5ffdf0ced20b785f'
SUPPORT='6ef7944179c398aedb1273b1afabb3b5de123ee91c6b401c48f32f5cc4a59573'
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

# Keep all occurrences for comparison, including the non-citations.
CITATION_FIELDS='rank ordinal token surface role parallel reference_basis excluded_reference reference_note comparison lemma root_or_key pos ledger_lemma ledger_root ledger_pos variant note excerpt reader audit'.split()

def citation_contexts(rows):
    counts={'ميت': 1, 'التناد': 3, 'الأحبة': 7, 'البسوس': 7, 'نفطويه': 7, 'مترفيها': 7, 'الربيض': 7, 'المحتظر': 1, 'وخفية': 7, 'بالآخرة': 7, 'سوادة': 7, 'والإماء': 7, 'صلصال': 7, 'تبعا': 1, 'الأجرد': 1, 'طه': 1, 'خزية': 1, 'عتيا': 1}
    items=[dict(r,role='quotation' if r['parallel'] else r['reference_basis'] or 'other')
           for r in rows if int(r['ordinal']) in CANDIDATES or int(r['rank'])>3000 and r['surface'] in counts]
    check(Counter(r['surface'] for r in items)==counts,'Citation sample')
    check(Counter(r['role'] for r in items)=={'quotation': 13, 'excluded': 15, 'reading': 5, 'gloss': 5, 'other': 42},'Citation roles')
    return [[r[k] for k in CITATION_FIELDS] for r in items]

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
                      audit=SITE+'lisan-332.html?token='+r['ordinal']))
        item=results[-1]
        item['ledger_lemma'],item['ledger_root'],item['ledger_pos'],item['comparison']=comparison(item)
    return results

def export(rows,dest):
    dest.mkdir(exist_ok=False,parents=True)
    order='rank ordinal token surface prior_status decision lemma root_or_key pos variant rule note parent_reason excerpt prior_passage_end following_passage_start headings_before headings_after left right preceding_source_line_end previous_if_initial next_if_final passage passage_line page article article_line parallel reference_basis excluded_reference reference_note ledger_lemma ledger_root ledger_pos comparison reader audit'.split()
    for name,subset in [('all-1241',rows),('provisional-651',[r for r in rows if r['variant']]),
                        ('held-590',[r for r in rows if not r['variant']]),
                        ('revisited-541',[r for r in rows if int(r['rank'])<=3000]),
                        ('new-700',[r for r in rows if int(r['rank'])>3000])]:
        write(dest/(name+'.csv'),order,([r[c]for c in order] for r in subset))

def assemble(rows,support_path=HERE/'support.csv'):
    by=defaultdict(list)
    variants=defaultdict(list)
    for r in rows:
        by[int(r['rank'])].append(r)
        variants[r['variant'],r['rule']].append(r)
    check(len(by)==461 and set(range(3001,3101))<=set(by),'Ranks')
    summary=[]
    for i,rs in sorted(by.items()):
        accepted=[r for r in rs if r['variant']]
        counts=Counter(r['variant'] for r in accepted)
        summary.append([i,rs[0]['surface'],rs[0]['prior_status'],len(rs),len(accepted),len(rs)-len(accepted),
                        ' | '.join(k+' × '+str(n) for k,n in counts.most_common()),(accepted or rs)[0]['ordinal'],
                        SITE+'lisan-332.html?rank='+str(i)])
    report=[]
    for (key,rule),rs in sorted(variants.items()):
        if not key:
            continue
        r=rs[0]
        report.append([r['rank'],key,*VOCAB[key],rule,len(rs),r['ordinal'],r['left'],r['right'],NOTES[rule],r['audit']])
    report.sort(key=lambda t:(int(t[0]),t[1],t[6]))
    meta=dict(release='L03.32',work=WORK,source=SOURCE,summary=[x[:6]for x in summary],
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
    check(len(support)==1165 and sum(map(len,support.values()))==2607,'Internal evidence')
    full=dict(**meta,support=support,fields=META,rows=[[int(r[c]) if c in ('ordinal','rank','passage','passage_line','article_line') and r[c]
                                         else r[c] for c in META]for r in rows])
    return summary,report,reader,full

def build(source_dir,prior,parent,second,third,fourth,fifth,sixth,seventh,eighth,ninth,tenth,eleventh,twelfth,thirteenth,fourteenth,fifteenth,sixteenth,seventeenth,eighteenth,nineteenth,twentieth,twentyfirst,twentysecond,twentythird,twentyfourth,twentyfifth,twentysixth,twentyseventh,twentyeighth,twentyninth,thirtieth,dest,ledger=None):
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
    check(digest((eleventh/'checksums.json').read_bytes())=='1b554aaa03e76f0ab4e5883bab38b050d1dfc961b4b4bc65dbe033b43f77f156','Different L03.11')
    check(digest((twelfth/'checksums.json').read_bytes())=='8022403e22692267885dd4e28bf028fe9f7de74ec13a87ae906f4ee493335773','Different L03.12')
    check(digest((thirteenth/'checksums.json').read_bytes())=='a1559e27359f88228a52042f1a2af6e3f0cdce1349649a487d7ee306f61cf2ba','Different L03.13')
    check(digest((fourteenth/'checksums.json').read_bytes())=='eeb79fdb4ac9ca291fa97f0f02dc4cf73991a167dd1293b2b0beda49e91a8230','Different L03.14')
    check(digest((fifteenth/'checksums.json').read_bytes())=='1fb1c49e389825c282548994cbc880329480c0863bb9ee408c3797d07c752f08','Different L03.15')
    check(digest((sixteenth/'checksums.json').read_bytes())=='a2a3962bc09ae08b7d69005bb5631a4ac339f584c55ee62e0edea7854187d513','Different L03.16')
    check(digest((seventeenth/'checksums.json').read_bytes())=='736eb68fbc1154edd0f3d7e707d8c02f0a0a348d2ce276f8fe11b42a840f2f17','Different L03.17')
    check(digest((eighteenth/'checksums.json').read_bytes())=='752689b5c7fa388d1becbe83982571fdd952543f3bb4a888e0e537abcf74a465','Different L03.18')
    check(digest((nineteenth/'checksums.json').read_bytes())=='accc825dd716c51fbfc3deabd9beb1584551e9aa0ec7099db385f2e26e9be6cb','Different L03.19')
    check(digest((twentieth/'checksums.json').read_bytes())=='ffd85e372304ec645e034a237732cc608480bed0bc7764de4fe25abb69d63fcd','Different L03.20')
    check(digest((twentyfirst/'checksums.json').read_bytes())=='4dbaf56a91c017992750f8be7c0938cab7f3aae88d4fead48e969e4b1ff0183c','Different L03.21')
    check(digest((twentysecond/'checksums.json').read_bytes())=='3f41df21447d316fd9c9f7811593d3559883532473dab20eab908b56993fe0b0','Different L03.22')
    check(digest((twentythird/'checksums.json').read_bytes())=='f7a6fb65f3212d3cf41fc37b05575eca4e1150ba8eff357f3fcb836c1adbd040','Different L03.23')
    check(digest((twentyfourth/'checksums.json').read_bytes())=='e63c3eb9ed2448d1f399a80a590858851333cc3b7c0ebfc85c2bf1d396f4080a','Different L03.24')
    check(digest((twentyfifth/'checksums.json').read_bytes())=='19ce46df0dc423b4a087864c6bbbd136222401ddc4e5c3e6be0b2a1fef1fd082','Different L03.25')
    check(digest((twentysixth/'checksums.json').read_bytes())=='a0da234439d7c932b1b7bc71098764757de713794927417fd01370f9bc184a35','Different L03.26')
    check(digest((twentyseventh/'checksums.json').read_bytes())=='bea281f951eb472ee77f2f37418d223eb7eee87fe629ef8c35c37afa0257a0ee','Different L03.27')
    check(digest((twentyeighth/'checksums.json').read_bytes())=='28d0dc5abdfedffba90b1941d39e37998ba906834fa83eafdc82316d00c2a657','Different L03.28')
    check(digest((twentyninth/'checksums.json').read_bytes())=='b0d7a7749e22cdf2f68fd707e9005838cecab3a7632e15f7ac1a90512d40e9e1','Different L03.29')
    check(digest((thirtieth/'checksums.json').read_bytes())=='71bd703ca38686627cb6a584e370eb77e007a8bb126f6014e95926b627fde4f8','Different L03.30')
    check(digest((parent/'checksums.json').read_bytes())=='a9059255d2f6fdd5c8f7ad85ce67d6f3e653f8ad55b5bf74904b6125eae83804','Different L03.31')
    check(digest((second/'checksums.json').read_bytes())=='e182ea246906706adcd514a3b822d0d7fc6a890acec51d8b548c31f4a0b07873','Different L03.2')
    check(digest((third/'checksums.json').read_bytes())=='f2b2262715ea18f9fef7d83d4f50f588914e3dd1c6d224a740e0f4970fc9da31','Different L03.3')
    for folder,files in [(thirtieth,['coverage.csv']),(twentyninth,['coverage.csv']),(twentyeighth,['coverage.csv']),(twentyseventh,['coverage.csv']),(twentysixth,['coverage.csv']),(twentyfifth,['coverage.csv']),(twentyfourth,['coverage.csv']),(twentythird,['coverage.csv']),(twentysecond,['coverage.csv']),(twentyfirst,['coverage.csv']),(twentieth,['coverage.csv']),(nineteenth,['coverage.csv']),(eighteenth,['coverage.csv']),(seventeenth,['coverage.csv']),(sixteenth,['coverage.csv']),(fifteenth,['coverage.csv']),(fourteenth,['coverage.csv']),(thirteenth,['coverage.csv']),(twelfth,['coverage.csv']),(eleventh,['coverage.csv']),(tenth,['coverage.csv']),(ninth,['coverage.csv']),(eighth,['coverage.csv']),(seventh,['coverage.csv']),(sixth,['coverage.csv']),(fifth,['coverage.csv']),(fourth,['coverage.csv']),(third,['coverage.csv']),(second,['coverage.csv']),(prior,['blank-forms.csv.xz']),(parent,['coverage.csv','next-100.csv'])]:
        checks=json.loads((folder/'checksums.json').read_bytes())
        for file in files:
            check(checks[file]==digest((folder/file).read_bytes()),file)
    ctx=read(source_dir/'contexts.csv')
    rows=assess(ctx)
    summary,report,reader,full=assemble(rows,source_dir/'support.csv')
    dest.mkdir(exist_ok=True,parents=True)
    if ledger:
        from references import verify_ledger
        verify_ledger(ctx,ledger,source_dir/'support.csv')
    write(dest/'citation-contexts.csv',CITATION_FIELDS,citation_contexts(rows))
    total=sum(x[4] for x in summary)
    check(len(rows)==1241 and total==651,'Unexpected totals')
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
    changes.update({r['surface']:int(r['provisional'])for r in read(eleventh/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(twelfth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(thirteenth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(fourteenth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(fifteenth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(sixteenth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(seventeenth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(eighteenth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(nineteenth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(twentieth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(twentyfirst/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(twentysecond/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(twentythird/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(twentyfourth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(twentyfifth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(twentysixth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(twentyseventh/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(twentyeighth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(twentyninth/'coverage.csv')})
    changes.update({r['surface']:int(r['provisional'])for r in read(thirtieth/'coverage.csv')})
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
    check(remaining==103830 and len(changes)==3100,'Blank census')
    stats=dict(release='L03.32',source_sha256=SOURCE,reader_tokens=2908903,source_queue=len(rows),provisional=total,
               held=len(rows)-total,previous_blanks=104481,remaining_blanks=remaining,remaining_spellings=len(updated),
               cumulative_added=total+82876,complete_spellings=sum(x[5]==0 for x in summary),
               all_top_100=sum(int(x['frequency'])for x in updated[:100]),next_100_new=sum(int(x['frequency'])for x in new),
               selected_by_prior=dict(Counter(r['prior_status']for r in rows if r['variant'])),
               reference_review=dict(Counter(r['reference_basis']for r in rows if r['reference_basis'])),
               positions_with_headings=sum(bool(r['headings_before'] or r['headings_after']) for r in rows),
               ledger_comparison=dict(Counter(r['comparison']for r in rows if r['parallel'])),
               bracketed=sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows),
               internal_links=2607,supported_positions=len(full["support"]),variants=len(report),parallel_positions=sum(bool(r['parallel']) for r in rows),
               queues={label:dict(spellings=len(ss),positions=sum(x[3]for x in ss),provisional=sum(x[4]for x in ss),
                                  held=sum(x[5]for x in ss)) for label,ss in [('revisited',summary[:361]),('new',summary[361:])]},
               lookup_sha256=digest(encode(full)),reader_sha256=digest(encode(reader)),contexts_sha256=CONTEXT)
    (dest/'summary.json').write_bytes((json.dumps(stats,indent=2,ensure_ascii=False)+'\n').encode())
    print(stats)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source_dir',type=Path)
    ap.add_argument('dest',type=Path)
    ap.add_argument('--prior',type=Path,default=HERE.parent/'L03.1')
    ap.add_argument('--parent',type=Path,default=HERE.parent/'L03.31')
    ap.add_argument('--second',type=Path,default=HERE.parent/'L03.2')
    ap.add_argument('--third',type=Path,default=HERE.parent/'L03.3')
    ap.add_argument('--fourth',type=Path,default=HERE.parent/'L03.4')
    ap.add_argument('--fifth',type=Path,default=HERE.parent/'L03.5')
    ap.add_argument('--sixth',type=Path,default=HERE.parent/'L03.6')
    ap.add_argument('--seventh',type=Path,default=HERE.parent/'L03.7')
    ap.add_argument("--eighth",type=Path,default=HERE.parent/"L03.8")
    ap.add_argument("--ninth",type=Path,default=HERE.parent/"L03.9")
    ap.add_argument("--tenth",type=Path,default=HERE.parent/"L03.10")
    ap.add_argument("--ledger",type=Path,help="Replay verse checks against L02.24")
    ap.add_argument("--eleventh",type=Path,default=HERE.parent/"L03.11")
    ap.add_argument("--twelfth",type=Path,default=HERE.parent/"L03.12")
    ap.add_argument("--thirteenth",type=Path,default=HERE.parent/"L03.13")
    ap.add_argument("--fourteenth",type=Path,default=HERE.parent/"L03.14")
    ap.add_argument("--fifteenth",type=Path,default=HERE.parent/"L03.15")
    ap.add_argument("--sixteenth",type=Path,default=HERE.parent/"L03.16")
    ap.add_argument("--seventeenth",type=Path,default=HERE.parent/"L03.17")
    ap.add_argument("--eighteenth",type=Path,default=HERE.parent/"L03.18")
    ap.add_argument("--nineteenth",type=Path,default=HERE.parent/"L03.19")
    ap.add_argument("--twentieth",type=Path,default=HERE.parent/"L03.20")
    ap.add_argument("--twentyfirst",type=Path,default=HERE.parent/"L03.21")
    ap.add_argument("--twentysecond",type=Path,default=HERE.parent/"L03.22")
    ap.add_argument("--twentythird",type=Path,default=HERE.parent/"L03.23")
    ap.add_argument("--twentyfourth",type=Path,default=HERE.parent/"L03.24")
    ap.add_argument("--twentyfifth",type=Path,default=HERE.parent/"L03.25")
    ap.add_argument("--twentysixth",type=Path,default=HERE.parent/"L03.26")
    ap.add_argument("--twentyseventh",type=Path,default=HERE.parent/"L03.27")
    ap.add_argument("--twentyeighth",type=Path,default=HERE.parent/"L03.28")
    ap.add_argument("--twentyninth",type=Path,default=HERE.parent/"L03.29")
    ap.add_argument("--thirtieth",type=Path,default=HERE.parent/"L03.30")
    build(**vars(ap.parse_args()))
