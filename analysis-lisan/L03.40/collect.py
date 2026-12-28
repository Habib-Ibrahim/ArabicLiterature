"""Recreate the source census and context records for the 7,156 final unseen positions and 2,844 returns."""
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
# Surface differences linked to a specific verse and token.
# Each tuple gives the address, the local spelling, the ledger spelling, role and evidence.
# Surface differences linked to a specific verse and token.
# Each tuple gives the address, the local spelling, the ledger spelling, role and evidence.
# Surface differences linked to a specific verse and token.
# Each tuple gives the address, the local spelling, the ledger spelling, role and evidence.
ALIGNED={
 2249443:('2:61:20','وثومها','وفومها','variant','نقل المعجم قراءة عبد الله بالثاء وشرح مناسبة الثوم للعدس والبصل.'),
 2409704:('26:210:4','الشياطون','الشياطين','variant','في «وما تنزلت به الشياطون» حكاية قراءة الحسن بالواو مع تعقيب ثعلب.'),
 2557543:('11:27:19','بادىء','بادي','variant','نصّ على الهمز لأبي عمرو في مقابل ترك الهمز. يتغيّر الاشتقاق أيضا.'),
 2647292:('4:142:13','يراوون','يراءون','variant','قراءة منسوبة إلى ابن عباس. تعيّن «الناس» موضع النساء.'),
 2744099:('20:18:4','أتوكؤا','أتوكأ','spelling','في «هي عصاي أتوكؤا عليها» كتبت الهمزة على الواو وزيدت ألف في الشاهد.'),
 2824978:('53:12:1','أفتمرونه','أفتمارونه','variant','بعد «وقرئ» حكاية من الثلاثي. يرد الشاهد بتمامه ثم يأتي التفريق بين القراءتين.'),
 2825006:('53:12:1','أفتمرونه','أفتمارونه','variant','قوبلت بقراءة المدّ، ومعنى هذه القراءة في التفسير «أفتجحدونه».'),
 2825013:('53:12:1','أفتمرونه','أفتمارونه','variant','شرح المبرّد هذه القراءة بالدفع، وجعل «على» في موضع «عن».'),
 2880924:('76:18:4','وسلسبيلا','سلسبيلا','prefix','واو الشارح لعطف شاهد الفاصلة على «قواريرا» من الآية الخامسة عشرة.')}
ADDITIONAL={
 2288208:('gloss','3:81:6','شرح «لما آتيتكم» بتركيب «لمهما آتيتكم». اللفظ المفسِّر ليس في الآية.'),
 2422035:('gloss','33:67:8','حكاية مثال الوقف بالألف بين «الظنونا» و«الرسولا»، والواو للعطف في الشرح.'),
 2773157:('gloss','7:16:3','«فبما أضللتني» أحد القولين في معنى «أغويتني» قبل شرح «لأقعدنّ».'),
 2824986:('gloss','53:12:1','«أفتجادلونه» شرح «أفتمارونه» بالمدّ.'),
 2825008:('gloss','53:12:1','«أفتجحدونه» شرح «أفتمرونه» بالقصر.'),
 2860027:('gloss','6:71:19','شرح «واستهوته الشياطين» قبل إيراد الشاهد المصدّر بالكاف واسم الموصول.'),
 2895051:('gloss','2:215:3|2:219:17','الباء الداخلة على «ينفقون» من شرح العامل في «ماذا». ورد التركيب في موضعين بالبقرة.'),
 300018:('excluded','25:49:1','الكلمة في كلام سيبويه قبل «وفي التنزيل العزيز».'),
 640589:('gloss','40:32:6','شرح يوم القيامة قبل «وفي التنزيل» في مادة ندد.'),
 640612:('reading','40:32:6','وصف تخفيف الدال عند القرّاء، ويلي ذلك استثناء الضحّاك.'),
 640690:('reading','40:32:6','بعد «من قرأ» يجيز ابن سيده الاشتقاق من المضاعف أو النداء. لا يعيّن الرسم هذا الوجه.'),
 2188631:('reading','16:16:2','بعد «وقرأ بعضهم» يصفها بأنها قراءة شاذّة، فلا يُعمّم ضبط المفرد.'),
 2290748:('reading','16:16:2','سبق حكاية القراءة ذكر الجمع والشذوذ في مادة نجم.'),
 2290793:('reading','16:16:2','ينسبها إلى الحسن ويصرّح باحتمال التثقيل أو حذف الواو.'),
 2222716:('split','41:44:9','فُصلت همزة الاستفهام عن «أعجمي» في اللسان. تقابلهما كلمة واحدة في السجل.'),
 2357815:('excluded','1:7:9','الرسم المراجع في نسبة القارئ ويليه «ولا الضألين».'),
 2366087:('gloss','21:91:2|66:12:5','«أعفته» تفسير «أحصنت فرجها»، والعبارة مشتركة بين آيتين.'),
 2388927:('excluded','96:19:3','«لا تطعه» تفسير «لا ترغنن له في ذلك». لا قرينة على النقل من العلق.'),
 2400894:('gloss','9:60:3','شرح ترتيب الفقير والمسكين ثم استشهد بآية الصدقات.'),
 2439716:('gloss','57:14:8','تفسير الفتنة بالاستعمال فيها، وعطف «أنمتموها» وجها آخر.'),
 2447687:('gloss','43:13:20','فسّر «مقرنين» بمطيقين.'),
 2719033:('gloss','9:30:14','«أي يضارعون» تفسير «يضاهون» قبل استئناف «قول الذين كفروا».'),
 2745629:('gloss','15:91:4','تفسير «جعلوا القرآن عضين» بالتجزئة.'),
 2805817:('hypothesis','18:33:3','مثال مثنّى صرّح بنفيه بعد «كلتا الجنتين آتت أكلها».'),
 2805936:('excluded','26:222:5|45:7:4','شاهد شعري على إفراد الخبر بعد كلا. «أفاك أثيم» مشتركة بين موضعين.'),
 2872398:('gloss','8:72:25','قال الفراء «يريد ما لكم من مواريثهم من شيء» شارحا الولاية.'),
 2908579:('hypothesis','14:22:33','«بمصرخيني» أصل مقدّر قبل حذف النون للإضافة. لفظ الشاهد «بمصرخي».')}
def align(q,targets,full):
    by_id={r['ordinal']:r for r in targets}
    locations={r['QAC']:r for r in q}
    for n,(role,ref,note)in ADDITIONAL.items():
        check(n in by_id and all(k in locations for k in ref.split('|')),n)
        check(not by_id[n]['hits'] or {x[0]for x in by_id[n]['hits']}==set(ref.split('|')),n)
    for n,(ref,local,verse,role,note)in ALIGNED.items():
        t=by_id[n]
        hit=locations[ref]
        check(t['surface']==local and hit['Surface']==verse and local!=verse and not t['hits'] and not t['q_length'],n)
        t['aligned']=[ref,0,0,*[hit[k]for k in ('Lemma','Root','POS')]]
    t=by_id[2906217]
    check([h[0]for h in t['hits']]==['7:63:1','7:69:1'] and t['q_length']==8,'Shared quotation')
    t=by_id[2222716]
    check(t['surface']=='ء' and t['right']=='أعجمي وعربي' and locations['41:44:9']['Surface']=='أأعجمي','Split hamza')

def previous_holds(history):
    older=history/'L03.38'
    rows=gzrows(older/'held-earlier.csv.gz')+gzrows(older/'held-new.csv.gz')+gzrows(history/'L03.39/held-new.csv.gz')
    prior={int(r['ordinal']):r for r in sorted(rows,key=lambda t:int(t['ordinal']))}
    check(len(rows)==len(prior)==13223,'Active holds')
    return prior

def revisit(prior,history):
    # Revisit whole spellings in descending order of unresolved frequency.
    counts=Counter(r['surface']for r in prior.values())
    ranked=counts.most_common()
    check(ranked[:100]==[(r['surface'],int(r['frequency']))for r in read(history/'L03.39/remaining-top-100.csv')],'Priorities')
    capacity=2844
    chosen=set()
    for w,n in ranked:
        if n>capacity:continue
        chosen.add(w)
        capacity-=n
        if capacity==0:break
    check(len(chosen)==1077 and not capacity,'Return selection')
    return chosen

def collect(history,source,site,ledger,out):
    base=history/'L03.1'
    sys.path.insert(0,str(base.resolve()))
    from compare import legacy,ARABIC,physical_lines,passages,quran,WORK,SOURCE
    out.mkdir(exist_ok=True,parents=True)
    spec=json.loads((HERE/'history.json').read_bytes())
    for i in range(1,40):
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
        for f in needed:check(digest((d/f).read_bytes())==json.loads(pins)[f],(d.name,f))
    q=quran(ledger)
    forms=xz(base/'blank-forms.csv.xz')
    prior=previous_holds(history)
    revisit_forms=revisit(prior,history)
    selected={r[0]for r in json.loads((base/'hadith.json').read_bytes())['examples']}
    selected.update(json.loads(row)['ordinal']for row in(base/'decisions.jsonl').read_bytes().splitlines())
    history_forms=[]; lex={}
    for i in range(1,40):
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
    history_forms.extend(t['surface']for t in gzrows(d/'coverage.csv.gz'))
    check(len(selected)==166978 and not selected&prior.keys() and len(prior)==13223,'Prior decisions')
    check(set(history_forms)=={t['surface']for t in forms[:57411]} and len(history_forms)==57411,'Previous rankings')
    new=forms[57411:]
    check([{k:t[k]for k in ('surface','frequency','first_ordinal')}for t in new]==gzrows(d/'unseen.csv.gz') and gzrows(d/'unseen.csv.gz')[:5000]==gzrows(d/'next-queue.csv.gz'),'Full parent queue')
    check([r['surface'] for r in new[:100]]==[r['surface']for r in read(d/'next-100.csv')],'Opening queue')
    check(sum(int(t['frequency'])for t in new)==7156,'Batch boundary')
    ranks={w:i for i,w in enumerate(history_forms+[r['surface']for r in new],1)}
    check(len(ranks)==64567,'Spellings')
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
            check((rank<=57411)==(n in prior),'Unexpected open rank '+str(n))
            if n in prior:check(prior[n]['surface']==w and int(prior[n]['rank'])==rank and int(prior[n]['passage_line'])==i,n)
            if n in prior and w not in revisit_forms:continue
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
    check(start==2908903 and skipped==135 and sum(available.values())==20379 and len(available)==17616,'Gap census')
    check(len(targets)==10000 and len({t['ordinal']for t in targets})==10000 and len(set(t['rank'] for t in targets))==8233,'Unique targets')
    counts=Counter(t['surface']for t in targets)
    check(sum(available[w]for w in history_forms)==13223 and all(counts[w]==available[w]for w in revisit_forms) and all(counts[t['surface']]==int(t['frequency'])for t in new),'Partial spelling')
    past=set(history_forms)
    check([w for w,_ in sorted(((w,x)for w,x in available.items()if w not in past),key=lambda t:-t[1])[:7156]]==[t['surface']for t in new],'Ordering')

    align(q,targets,full)
    align(q,targets,full)
    align(q,targets,full)
    pack(out/'targets.gz',targets);pack(out/'text.gz',full)
    pack(out/'lex.gz',{w:[[list(v),*f]for v,f in vals.items()]for w,vals in formLex.items()})
    print('Checked 39 releases, 258 packs,',start,'tokens,',len(targets),'gaps,',len(counts),'spellings')
    print('Exact matches',Counter(r['q_length']for r in targets),'brackets',sum(r['bracket']for r in targets))
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    for arg in ['history','source','site','ledger','out']:ap.add_argument(arg,type=Path)
    collect(**vars(ap.parse_args()))
