"""Reconstruct every outstanding Lisān position from the source, legacy packs and 51 releases."""
import argparse, csv, gzip, hashlib, json, lzma, re, sys
from pathlib import Path
from bisect import bisect_right
from collections import Counter,defaultdict
HERE=Path(__file__).resolve().parent
def check(ok,why):
    if not ok: raise ValueError(why)
def digest(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(gzip.decompress(p.read_bytes()))
def pack(p,a):p.write_bytes(gzip.compress(json.dumps(a,ensure_ascii=False,separators=(',',':')).encode(),compresslevel=5,mtime=0))
def read(p):
    with p.open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def gzrows(p):
    with gzip.open(p,'rt',encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def xz(p):
    with lzma.open(p,'rt',encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))

def previous_holds(history):
    prior={int(t['ordinal']):t for t in gzrows((history/'L03.51')/'active-holds.csv.gz')}
    check(len(prior)==7551 and list(prior)==sorted(prior),'Open positions')
    for layer,count,parts in [(44,7241,7),(46,120,1),(47,87,1),(48,23,1),(49,22,1),(50,23,1),(51,35,1)]:
        last=history/f'L03.{layer}'
        data=load(last/'reader.json.gz')
        panel={n:(rank,key)for n,rank,v,key in data['ids']if not v}
        fields=json.loads(gzip.decompress(b''.join((last/f'lookup.json.gz.part{i:02}').read_bytes() for i in range(1,parts+1))))
        check(fields['notes']==data['notes'] and fields['summary']==data['summary'],'Parent')
        vocab={r[0]:r[1] for r in data['summary']}
        used=set()
        for row in fields['rows']:
            a=dict(zip(fields['fields'],row,strict=True))
            n=a['ordinal']
            if a['variant'] or n not in prior or f'lisan-3{layer}.html?' not in prior[n]['audit']:continue
            check(n not in used and panel[n]==(a['rank'],a['rule']) and vocab[a['rank']]==prior[n]['surface'],n)
            check(all(str(a[k])==prior[n][k]for k in ('rank','ordinal','article','passage','passage_line','rule')),n)
            prior[n].update({k:str(v)for k,v in a.items()},note=data['notes'][a['rule']])
            used.add(n)
        check(len(used)==count,'Holds from '+last.name)
    check(all(t.get('note')for t in prior.values()),'Prior notes')
    return prior

def collect(history,source,site,ledger,out):
    base=history/'L03.1'
    sys.path.insert(0,str(base.resolve()))
    from compare import legacy,ARABIC,physical_lines,passages,quran,WORK,SOURCE
    out.mkdir(exist_ok=True,parents=True)
    spec=json.loads((HERE/'history.json').read_bytes())
    for i in range(1,52):
        d=history/f'L03.{i}'
        pins=(d/'checksums.json').read_bytes()
        check(digest(pins)==spec[str(i)],d.name)
        needed=(['articles.csv.xz','comparison.csv.xz','hadith.json','decisions.jsonl','legacy-packs.csv','blank-forms.csv.xz','compare.py','rebuild.py'] if i==1 else ['reader.json.gz'])+['next-100.csv']
        if i==33:needed+=['coverage.csv']
        if i==34:needed+=['coverage.csv.gz']
        if i==35:needed+=['coverage.csv.gz']
        if i==36:needed+=['coverage.csv.gz']
        if i==37:needed+=['coverage.csv.gz']
        if i==38:needed+=['held-earlier.csv.gz','held-new.csv.gz','reference-review.csv','next-queue.csv.gz','coverage.csv.gz']
        if i==39:needed+=['held-new.csv.gz','reference-review.csv','next-queue.csv.gz','coverage.csv.gz','unseen.csv.gz','remaining-top-100.csv']
        if i==40:needed+=['held-new.csv.gz','held-revisited.csv.gz','recovered.csv.gz','active-holds.csv.gz','next-queue.csv.gz','coverage.csv.gz']
        if i==41:needed+=['active-holds.csv.gz','next-queue.csv.gz']+[f'lookup.json.gz.part{j:02}'for j in range(1,8)]
        if i==42:needed+=['active-holds.csv.gz','next-queue.csv.gz']+[f'lookup.json.gz.part{j:02}'for j in range(1,7)]
        if i==43:needed+=['active-holds.csv.gz','next-queue.csv.gz']+[f'lookup.json.gz.part{j:02}'for j in range(1,8)]
        if i==44:needed+=['active-holds.csv.gz','next-queue.csv.gz','summary.json','hold-groups.csv','boundaries.csv','edge-matches.csv.gz','all-matches.csv.gz','inflections.csv.gz']+[f'lookup.json.gz.part{j:02}'for j in range(1,8)]
        if i==45:needed+=['active-holds.csv.gz','next-queue.csv.gz','summary.json','reviewed.csv.gz','comparisons.csv.gz','lookup.json.gz.part01','suspected.csv','sources.json','source-lines.csv.gz','review.tsv']
        if i==46:needed+=['active-holds.csv.gz','next-queue.csv.gz','summary.json','reviewed.csv.gz','comparisons.csv.gz','lookup.json.gz.part01','check-next.csv','sources.json','source-lines.csv.gz','review.tsv','collation.tsv']
        if i in (47,48,49,50,51):needed+=['active-holds.csv.gz','next-queue.csv.gz','summary.json','reviewed.csv.gz','lookup.json.gz.part01','source-lines.csv.gz','review.tsv','collation.tsv','sources.json']
        if i>=50:needed+=['next-200.csv']
        for f in needed:check(digest((d/f).read_bytes())==json.loads(pins)[f],(d.name,f))
    q=quran(ledger)
    forms=xz(base/'blank-forms.csv.xz')
    prior=previous_holds(history)

    selected={r[0]for r in json.loads((base/'hadith.json').read_bytes())['examples']}
    selected.update(json.loads(row)['ordinal']for row in(base/'decisions.jsonl').read_bytes().splitlines())
    history_forms=[]; lex={}
    for i in range(1,52):
        parent=history/f'L03.{i}'
        if i<=31:history_forms.extend(t['surface']for t in read(parent/'next-100.csv'))
        if i==1:continue
        layer=load(parent/'reader.json.gz')
        for n,rank,v,rule in layer['ids']:
            if not v:continue
            check(n not in selected,('Repeated decision',i,n))
            selected.add(n)
            lex[n]=layer['readings'][v]
    history_forms.extend(t['surface']for t in read(history/'L03.33/coverage.csv') if int(t['rank'])>3100)
    history_forms.extend(t['surface']for t in gzrows(history/'L03.34/coverage.csv.gz') if int(t['rank'])>6926)
    history_forms.extend(t['surface']for t in gzrows(history/'L03.35/coverage.csv.gz') if int(t['rank'])>12378)
    history_forms.extend(t['surface']for t in gzrows(history/'L03.36/coverage.csv.gz') if int(t['rank'])>19974)
    history_forms.extend(t['surface']for t in gzrows(history/'L03.37/coverage.csv.gz') if int(t['rank'])>29784)
    history_forms.extend(t['surface']for t in gzrows(history/'L03.38/coverage.csv.gz') if int(t['rank'])>42587)
    history_forms.extend(t['surface']for t in gzrows(history/'L03.39/coverage.csv.gz'))
    history_forms.extend(t['surface']for t in gzrows(history/'L03.40/coverage.csv.gz') if int(t['rank'])>57411)
    check(len(selected)==179806 and not selected&prior.keys() and len(prior)==7551,'Prior decisions')
    check(len(history_forms)==len(forms)==64567 and set(history_forms)=={t['surface']for t in forms},'Spelling history')
    ranks={w:i for i,w in enumerate(history_forms,1)}
    queue=gzrows(d/'next-queue.csv.gz')
    counts=Counter(t['surface']for t in prior.values())
    check(len(queue)==6603 and all(counts[t['surface']]==int(t['frequency'])for t in queue),'Queue frequencies')
    check([t['surface']for t in queue[:200]]==[t['surface']for t in read(d/'next-200.csv')],'Priorities')
    queued={t['surface']for t in queue}
    check(sum(t['surface'] in queued for t in prior.values())==7551,'Queued forms')
    answers={int(t['ordinal']):t for t in xz(base/'comparison.csv.xz') if t['surface'] in ranks}
    articles=xz(base/'articles.csv.xz')
    starts=[int(r['line'])for r in articles]
    table,ids,packs=legacy(site)
    check(packs==[[int(t['start']),int(t['end']),t['git_blob']]for t in read(base/'legacy-packs.csv')],'Base analyses')
    lines=physical_lines(source)
    parts=list(passages(lines))
    check(len(parts)==132076,'Passages')
    full=[]; formLex={}; available=Counter(); targets=[];start=0; marked=0; skipped=0
    right=defaultdict(list)
    for k,item in enumerate(q):right[item['Surface']].append(k)
    for p,(i,page,body)in enumerate(parts):
        m=list(ARABIC.finditer(body)); words=[e[0] for e in m]
        k=bisect_right(starts,i)-1
        a=articles[k] if k>=0 and int(articles[k]['end_line'])>=i else None
        art=a['headword'] if a else ''
        full.append([i,page,art,start+1,' '.join(words)])
        for j,w in enumerate(words):
            n=start+j+1
            r=table[ids[n-1]]
            if n in selected:
                if n in lex:
                    check(lex[n][0]==w,n)
                    formLex.setdefault(w,{}).setdefault(tuple(lex[n][1:]),[n,'Lisān'])
                if r[0]or r[5]:skipped+=1
                continue
            if r[0]or r[5]:
                if w not in formLex:
                    formLex[w]={tuple(r[:3] if r[0]else r[5:8]):[n,'Form' if r[0]else 'Candidate']}
                continue
            available[w]+=1
            rank=ranks.get(w)
            if not rank:continue
            check(not any(r[:3]+r[5:8]),n)
            check(n in prior,'Unexpected open ordinal '+str(n))
            if n in prior:check(prior[n]['surface']==w and int(prior[n]['rank'])==rank and int(prior[n]['passage_line'])==i,n)
            check(int(prior[n]['passage'])==p and prior[n]['article']==art,n)
            excerpt=body[m[max(j-19,0)].start():m[j].start()]+'‹'+w+'›'+body[m[j].end():m[min(j+19,len(m)-1)].end()]
            bracket=body[:m[j].start()].rstrip().endswith('[') and body[m[j].end():].lstrip().startswith(']')
            if bracket:
                if j==0:excerpt=body[body.rfind('[',0,m[j].start()):m[j].start()]+excerpt
                if j==len(words)-1:excerpt+=body[m[j].end():body.index(']',m[j].end())+1]
            left=' '.join(words[max(j-10,0):j]);after=' '.join(words[j+1:j+11])
            h=''
            if j<10 and p and i>parts[p-1][0]+1:
                h=' '.join(lines[l].strip() for l in range(parts[p-1][0]+1,i)if lines[l].lstrip().startswith('##'))
            following=''
            if len(words)-j<=10 and p+1<len(parts):
                following=' ⟡ '.join(str(l)+' '+lines[l].strip() for l in range(i+1,parts[p+1][0])if lines[l].lstrip().startswith('##'))
            if h:h=' ⟡ '.join(str(l)+' '+lines[l].strip() for l in range(parts[p-1][0]+1,i)if lines[l].lstrip().startswith('##'))
            matches=[]
            for b in right.get(w,[]):
                verse=q[b]['QAC'].rsplit(':',1)[0];l=u=0
                while j-l>0 and b-l>0 and q[b-l-1]['QAC'].rsplit(':',1)[0]==verse and q[b-l-1]['Surface']==words[j-l-1]:l+=1
                while j+u+1<len(words) and b+u+1<len(q) and q[b+u+1]['QAC'].rsplit(':',1)[0]==verse and q[b+u+1]['Surface']==words[j+u+1]:u+=1
                if l+u:matches.append((l+u+1,b,l,u))
            best=max([s[0]for s in matches],default=0)
            hits=[[q[b]['QAC'],l,u,*[q[b][z]for z in ('Lemma','Root','POS')]]for length,b,l,u in matches if length==best]
            old=answers.get(n,{}).get('reference','')
            check((best>=5)==bool(old) and (not old or set(old.split('|'))<=set(y[0]for y in hits)),('Verse alignment',n,old,best))
            t=dict(rank=rank,ordinal=n,surface=w,passage=p,passage_line=i,page=page,article=art,article_line=int(a['line'])if a else 0,
                   slot=j,prior_status=r[3],left=left,right=after,excerpt=excerpt,heading=h,following=following,bracket=bracket,
                   parent_reason=prior[n]['rule'] if n in prior else '',q_length=best,hits=hits)
            check(t['excerpt']==prior[n]['excerpt'] and t['left']==prior[n]['left'] and t['right']==prior[n]['right'],n)
            t['queued']=w in queued
            targets.append(t)
        start+=len(words)
    check(start==2908903 and skipped==135 and sum(available.values())==7551 and len(available)==6603,'Gap census')
    check(len(targets)==7551 and [t['ordinal'] for t in targets]==list(prior),'Open ordinals')
    counts=Counter(t['surface']for t in targets)
    check(counts==available and len(counts)==6603,'All spellings')
    check(179806-135+len(targets)==187222,'All original gaps')
    targets=[t for t in targets if t['queued']]
    check(len(targets)==7551 and {r['surface']for r in targets}==queued,'Batch')
    pack(out/'targets.gz',targets);pack(out/'text.gz',full)
    pack(out/'lex.gz',{w:[[list(v),*f]for v,f in vals.items()]for w,vals in formLex.items()})
    print('Checked 51 releases, 258 packs,',start,'tokens,',len(targets),'gaps,',len(counts),'spellings')
    print('Exact matches',Counter(r['q_length']for r in targets),'brackets',sum(r['bracket']for r in targets))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for arg in ['history','source','site','ledger','out']:ap.add_argument(arg,type=Path)
    collect(**vars(ap.parse_args()))
