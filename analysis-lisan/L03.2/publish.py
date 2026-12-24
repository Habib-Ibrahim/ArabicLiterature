"""Build the L03.2 reader data and reproducible review exports. No third-party packages."""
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

WORK='openiti_360f74a2cb9aafbf822916ff'
SOURCE='34fa56710a5b701532a34cb70f8fe440b261e80ae3c40d9667d18b65be7ed86d'
SITE='https://habib-ibrahim.github.io/ArabicLiterature/'
CONTEXT='b848341773d5df1bb953d658c0664e7b532ed7ab06ea89a48b188e0bec428455'
LABELS=['rank','surface','prior_status','positions','provisional','held','variants','example','review']
META=['ordinal','rank','passage','passage_line','page','article','article_line','left','right',
      'previous_if_initial','next_if_final','preceding_source_line_end','parallel','variant','rule']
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
    for r in rows:
        key,rule=classify(r)
        if key:
            word,lemma,root,pos=VOCAB[key]
            check(word==r['surface'] and rule in NOTES and lemma and root and pos,'Bad selection '+r['ordinal'])
        else:
            check(rule in REASONS,'Bad hold '+r['ordinal'])
            lemma=root=pos=''
        results.append(dict(**r,variant=key,rule=rule,decision='Provisional' if key else 'Hold',
                      lemma=lemma,root_or_key=root,pos=pos,note=(NOTES if key else REASONS)[rule],
                      audit=SITE+'lisan-32.html?token='+r['ordinal']))
    return results

def export(rows,dest):
    dest.mkdir(exist_ok=False,parents=True)
    order='rank ordinal token surface prior_status decision lemma root_or_key pos variant rule note left right preceding_source_line_end previous_if_initial next_if_final passage passage_line page article article_line parallel reader audit'.split()
    for name,subset in [('all-29292',rows),('provisional-27370',[r for r in rows if r['variant']]),
                        ('held-1922',[r for r in rows if not r['variant']])]:
        write(dest/(name+'.csv'),order,([r[c]for c in order] for r in subset))

def assemble(rows):
    by=defaultdict(list)
    variants=defaultdict(list)
    for r in rows:
        by[int(r['rank'])].append(r)
        variants[r['variant'],r['rule']].append(r)
    check(set(by)==set(range(1,101)),'Ranks')
    summary=[]
    for i,rs in sorted(by.items()):
        accepted=[r for r in rs if r['variant']]
        counts=Counter(r['variant'] for r in accepted)
        check(len(accepted)>0,'Unexamined spelling')
        summary.append([i,rs[0]['surface'],rs[0]['prior_status'],len(rs),len(accepted),len(rs)-len(accepted),
                        ' | '.join(k+' × '+str(n) for k,n in counts.most_common()),accepted[0]['ordinal'],
                        SITE+'lisan-32.html?rank='+str(i)])
    report=[]
    for (key,rule),rs in sorted(variants.items()):
        if not key:
            continue
        r=rs[0]
        report.append([r['rank'],key,*VOCAB[key],rule,len(rs),r['ordinal'],r['left'],r['right'],NOTES[rule],r['audit']])
    report.sort(key=lambda t:(int(t[0]),t[1],t[6]))
    meta=dict(release='L03.2',work=WORK,source=SOURCE,summary=[x[:6]for x in summary],
              readings=VOCAB,notes={**NOTES,**REASONS})
    ids=[[int(r['ordinal']),int(r['rank']),r['variant'],r['rule']] for r in rows]
    reader=dict(**meta,ids=ids)
    full=dict(**meta,fields=META,rows=[[int(r[c]) if c in ('ordinal','rank','passage','passage_line','article_line') and r[c]
                                         else r[c] for c in META]for r in rows])
    return summary,report,reader,full

def build(source_dir,prior,dest):
    check(digest((source_dir/'contexts.csv').read_bytes())==CONTEXT,'Wrong contexts')
    check(digest((prior/'next-100.csv').read_bytes())==QUEUE,'Wrong starting queue')
    check(digest((prior/'checksums.json').read_bytes())=='2ffd6e56862d59c566233a145dd58de5d5e4687d55f5142b34b006584a0bd16f','Different L03.1')
    ctx=read(source_dir/'contexts.csv')
    rows=assess(ctx)
    summary,report,reader,full=assemble(rows)
    dest.mkdir(exist_ok=True,parents=True)
    total=sum(x[4] for x in summary)
    check(len(rows)==29292 and total==27370,'Unexpected totals')
    packed(dest/'reader.json.gz',reader)
    packed(dest/'lookup.json.gz',full)
    write(dest/'coverage.csv',LABELS,summary)
    write(dest/'readings.csv','rank variant surface lemma root_or_key pos rule count example left right note audit'.split(),report)
    for name,selection in [('parallels',[r for r in rows if r['parallel']]),
                           ('source-links',[r for r in rows if r['rule'].startswith('Source')])]:
        cols='ordinal surface decision variant rule lemma root_or_key pos left right preceding_source_line_end parallel passage_line audit'.split()
        write(dest/(name+'.csv'),cols,[[r[k]for k in cols]for r in selection])
    changes=Counter(r['surface'] for r in rows if r['variant'])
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
    check(remaining==150386 and len(changes)==100,'Blank census')
    stats=dict(release='L03.2',source_sha256=SOURCE,reader_tokens=2908903,source_queue=len(rows),provisional=total,
               held=len(rows)-total,previous_blanks=177756,remaining_blanks=remaining,remaining_spellings=len(updated),
               cumulative_added=total+9601,complete_spellings=sum(x[5]==0 for x in summary),
               all_top_100=sum(int(x['frequency'])for x in updated[:100]),next_100_new=sum(int(x['frequency'])for x in new),
               selected_by_prior=dict(Counter(r['prior_status']for r in rows if r['variant'])),
               rules=dict(Counter(r['rule'] for r in rows)),
               lookup_sha256=digest(encode(full)),reader_sha256=digest(encode(reader)),contexts_sha256=CONTEXT)
    (dest/'summary.json').write_bytes((json.dumps(stats,indent=2,ensure_ascii=False)+'\n').encode())
    print(stats)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source_dir',type=Path)
    ap.add_argument('dest',type=Path)
    ap.add_argument('--prior',type=Path,default=HERE.parent/'L03.1')
    build(**vars(ap.parse_args()))
