"""Recreate the source census and context records for the 5,000 new gaps at ranks 52,412 through 57,411."""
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
# Two passages with a checked difference in writing or initial particle.
ALIGNED={
 1843071:('12:100:12','هذا تأويل رءياي من قبل','هذا تأويل رؤياي من قبل',2),
 1986437:('7:155:1','كاختار موسى قومه سبعين رجلا','واختار موسى قومه سبعين رجلا',0)}
ADDITIONAL={
 1821570:('excluded','60:10:39','يمثّل بالامتساك قبل «وقرئ» ثم ينتقل إلى «ولا تمسكوا بعصم الكوافر».'),
 1826005:('reading','22:67:4','من بيان الفرق بين موضع النسك ومصدره عند توجيه ضبط «منسكا».'),
 1839685:('gloss','9:10:7','في تفسير الذمّة بعد «لا يرقبون في مؤمن إلا ولا ذمة».'),
 1840904:('reading','33:33:22','مثال نحويّ في توجيه نصب «أهل البيت» على المدح.'),
 1890802:('gloss','2:230:4','شرح للتطليقتين والحلّ، ولا ترد اللفظة في الآية.'),
 1903296:('excluded','2:189:19','ينتهي الشاهد عند «اتقى» ثم يعود إلى فعل خذعل.'),
 1922600:('gloss','76:14:4','شرح لتذليل القطوف في «وذللت قطوفها تذليلا».'),
 1930875:('gloss','26:111:5','من ذكر الجمع ولزوم أداة التعريف قبل «واتبعك الأرذلون».'),
 1980064:('gloss','7:150:13','قوله «أي أسبقتم» تفسير لـ«أعجلتم» في آخر الفقرة السابقة.'),
 1980910:('gloss','17:11:8','من عبارة الشارح للانتقال إلى «وكان الإنسان عجولا».'),
 2014984:('excluded','23:24:14','تفسير الفعل قبل «وفي التنزيل العزيز». يأتي النقل بعده.'),
 2039037:('gloss','15:30:4|38:73:4','حكاية لفظ التوكيد بعد الباء. وردت جملة «فسجد الملائكة كلهم أجمعون» في موضعين.'),
 2058936:('excluded','49:12:18','«أيحب أحدكم أن» استهلال الحديث هنا، وتختلف بقيّته عن الآية.'),
 2076805:('excluded','19:31:9','«ما دمت حيا» في بيت شعر ينتهي بـ«إلا الجمال».'),
 2091077:('gloss','18:49:9','«وا فضيحتاه» في بيان معنى الندبة قبل «يا ويلتنا».'),
 2115259:('gloss','6:154:5','إعادة للفظ مع واو الشرح في إعراب «تماما» مفعولا له.'),
 2127224:('excluded','89:20:1','اسم الحيّ في ختام جلهم. «وتحبون المال حبا جما» في فقرة أخرى.'),
 2169590:('excluded','7:56:11','اسم قبل كلام الأزهري في تاء «رحمت».'),
 2179004:('reading','18:97:2','ذكر سين الاستفعال في مناقشة قراءة حمزة.'),
 2189269:('gloss','25:63:12','«ولا نجاهلكم» من قول أبي منصور في تفسير السلام.'),
 2189277:('gloss','25:63:12','«وقصدا لا لغو فيه» في شرح «قالوا سلاما» في الفرقان قبل الانتقال إلى هود.')}
def align(q,targets,full):
    by_id={r['ordinal']:r for r in targets}
    locations=defaultdict(list)
    for j,item in enumerate(q):locations[item['QAC']].append(j)
    for n,(role,ref,note)in ADDITIONAL.items():
        check(n in by_id and not by_id[n]['hits'] and all(k in locations for k in ref.split('|')),n)
    for n,(ref,local,verse,d)in ALIGNED.items():
        t=by_id[n]
        words=t['left'].split()+[t['surface']]+t['right'].split()
        a=len(t['left'].split())-d
        z,=locations[ref]
        count=len(local.split())
        segment=q[z-d:z-d+count]
        check(a>=0 and words[a:a+count]==local.split() and not t['hits'] and not t['q_length'],n)
        check(' '.join(r['Surface']for r in segment)==verse and all(r['QAC'].rsplit(':',1)[0]==ref.rsplit(':',1)[0]for r in segment),ref)
        check(sum(x!=y for x,y in zip(local.split(),verse.split(),strict=True))==1,ref)
        t['aligned']=[ref,d,count-1-d,*[q[z][k]for k in ('Lemma','Root','POS')]]
    t=by_id[2115264]
    check(full[t['passage']-1][4].endswith('ثم آتينا موسى الكتاب تماما على الذي أحسن'),'Preceding quotation')
    check([h[0]for h in t['hits']]==['6:154:9','7:145:9'],'Two references')
def collect(history,source,site,ledger,out):
    base=history/'L03.1'
    sys.path.insert(0,str(base.resolve()))
    from compare import legacy,ARABIC,physical_lines,passages,quran,WORK,SOURCE
    out.mkdir(exist_ok=True,parents=True)
    spec=json.loads((HERE/'history.json').read_bytes())
    for i in range(1,39):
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
        for f in needed:check(digest((d/f).read_bytes())==json.loads(pins)[f],(d.name,f))
    q=quran(ledger)
    forms=xz(base/'blank-forms.csv.xz')
    prior={int(r['ordinal']):r for r in gzrows(d/'held-earlier.csv.gz')+gzrows(d/'held-new.csv.gz')}
    selected={r[0]for r in json.loads((base/'hadith.json').read_bytes())['examples']}
    selected.update(json.loads(row)['ordinal']for row in(base/'decisions.jsonl').read_bytes().splitlines())
    history_forms=[]; lex={}
    for i in range(1,39):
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
    history_forms.extend(t['surface']for t in gzrows(d/'coverage.csv.gz') if int(t['rank'])>42587)
    check(len(selected)==162921 and not selected&prior.keys() and len(prior)==12280,'Prior decisions')
    check(set(history_forms)=={t['surface']for t in forms[:52411]} and len(history_forms)==52411,'Previous rankings')
    new=forms[52411:57411]
    check([{k:t[k]for k in ('surface','frequency','first_ordinal')}for t in forms[52411:60131]]==gzrows(d/'next-queue.csv.gz'),'Full parent queue')
    check([r['surface'] for r in new[:100]]==[r['surface']for r in read(d/'next-100.csv')],'Opening queue')
    check(sum(int(t['frequency'])for t in new)==5000,'Batch boundary')
    ranks={w:i for i,w in enumerate(history_forms+[r['surface']for r in new],1)}
    check(len(ranks)==57411,'Spellings')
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
            check((rank<=52411)==(n in prior),'Unexpected open rank '+str(n))
            if n in prior:check(prior[n]['surface']==w and int(prior[n]['rank'])==rank and int(prior[n]['passage_line'])==i,n)
            if n in prior:continue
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
            targets.append(t)
        start+=len(words)
    check(start==2908903 and skipped==135 and sum(available.values())==24436 and len(available)==21673,'Gap census')
    check(len(targets)==5000 and len({t['ordinal']for t in targets})==5000 and len(set(t['rank'] for t in targets))==5000,'Unique targets')
    counts=Counter(t['surface']for t in targets)
    check(sum(available[w]for w in history_forms)==12280 and sum(available[w]for w in ranks)==17280 and not prior.keys()&{t['ordinal']for t in targets} and all(counts[t['surface']]==int(t['frequency'])for t in new),'Partial spelling')
    past=set(history_forms)
    check([w for w,_ in sorted(((w,x)for w,x in available.items()if w not in past),key=lambda t:-t[1])[:5000]]==[t['surface']for t in new],'Ordering')
    align(q,targets,full)
    pack(out/'targets.gz',targets);pack(out/'text.gz',full)
    pack(out/'lex.gz',{w:[[list(v),*f]for v,f in vals.items()]for w,vals in formLex.items()})
    print('Checked 38 releases, 258 packs,',start,'tokens,',len(targets),'gaps,',len(counts),'spellings')
    print('Exact matches',Counter(r['q_length']for r in targets),'brackets',sum(r['bracket']for r in targets))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for arg in ['history','source','site','ledger','out']:ap.add_argument(arg,type=Path)
    collect(**vars(ap.parse_args()))
