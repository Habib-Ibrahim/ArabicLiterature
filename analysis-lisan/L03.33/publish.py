"""Build the Lisān layer from the census, pinned history and explicit source-order assignments."""
from collect import *
import io,unicodedata
URL='https://habib-ibrahim.github.io/ArabicLiterature/'
FIELDS='ordinal rank passage passage_line page article article_line left right previous_if_initial next_if_final preceding_source_line_end parallel variant rule excerpt parent_reason prior_passage_end following_passage_start reference_basis excluded_reference reference_note headings_before headings_after ledger_lemma ledger_root ledger_pos comparison tier peer q_length'.split()
REASONS={
'bracket':'وردت الكلمة بين معقوفين. تُراجع وظيفة الإضافة قبل إدخالها في التحليل.',
'anchor':'لم نجد في موادّ هذه المواضع ما يكفي لإثبات المفتاح المقترح للرسم. يُراجع الاشتقاق والضبط.',
'roots':'يلزم الفصل بين احتمالات الاشتقاق في هذه المادة قبل إثبات الجذر.',
'repeat':'توالي صورتين متماثلتين مع العطف أو دونه. قد يميّز الضبط بينهما، فلا نعمّم قراءة واحدة.',
'name':'يحتاج حمل اللفظ على العَلَمية إلى قرينة أوضح في السياق.',
'context':'لا يكفي الرسم وحده لتعيين المدخل والضبط في هذا السياق.'}
NOTES={
'pattern':'حكاية وزن صرفي. المفتاح هو صيغة الوزن.',
'name':'اقتراح في باب الأعلام أو النسب. يُستعمل الاسم مفتاحًا، ولا يثبت به اتحاد المسمّى في الشواهد.',
'local':'قراءة مقترحة في هذا الاستعمال.',
'form':'اقتراح على مستوى الرسم والقسم، من غير تعيين الحركات أو حسم الفروق الدلالية.',
'morph':'تحليل صرفي مقترح للصيغة. يُراجع الضبط في الشاهد.'}
GLOSS={234853,235030,235906,317816,352941,353907,1386678,1406520,1589177,1976932,2041795,2041824,2072636,2123005,2232285,2550197,2605989,2606067,2657520,2860056,2860059,2882764,1197230,2507170}
READING={235000,297185,325643,353901,559369,559399,559425,559460,1055566,2497401,2497448}
EXCLUDE={417654,607266,1155463,1155611,1381798,1616152,2685541}
def encode(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def zipped(b):return gzip.compress(b,compresslevel=9,mtime=0)
def table(rows):
    buffer=io.StringIO(newline='')
    writer=csv.DictWriter(buffer,fieldnames=list(rows[0]),lineterminator='\r\n')
    writer.writeheader()
    writer.writerows(rows)
    return buffer.getvalue().encode('utf-8-sig')
def csvout(p,rows):
    raw=table(rows)
    p.write_bytes(zipped(raw) if p.suffix=='.gz' else raw)
def reader(work,p,n):return f'{URL}?work={work}&passage={p}&token={work}.w{n:08}'
def export(data):
    summary={x[0]:x for x in data['summary']}
    for row in data['rows']:
        a=dict(zip(FIELDS,row,strict=True))
        n=a['ordinal']
        _,w,status,*_=summary[a['rank']]
        v=a['variant']
        _,l,k,t=data['readings'][v] if v else [w,'','','']
        yield dict(rank=a.pop('rank'),ordinal=a.pop('ordinal'),surface=w,decision='Provisional'if v else 'Hold',
                   lemma=l,root_or_key=k,pos=t,note=data['notes'][a['rule']],prior_status=status,**a,
                   token=data['work']+f'.w{n:08}',reader=reader(data['work'],a['passage'],n),audit=URL+f'lisan-333.html?token={n}')
def reference(r,previous):
    n=r['ordinal']
    basis=parallel=excluded=note=''
    if n in previous:
        a=previous[n]
        basis,parallel,excluded,note=[a[k]for k in ('reference_basis','parallel','excluded_reference','reference_note')]
    elif r['hits']:
        loc='|'.join(h[0]for h in r['hits'])
        if n in EXCLUDE:basis,excluded,note='excluded',loc,'التقاء لفظي في سياق آخر. لا نعدّه نقلاً مباشرًا.'
        elif n in GLOSS:basis,excluded,note='gloss',loc,'اللفظ في سياق الشرح أو إعادة العبارة، ففصلناه عن النقل المباشر.'
        elif n in READING:basis,excluded,note='reading',loc,'في حكاية وجه من وجوه القراءة أو توجيهه. لا ننقل ضبط السجل إلى الشاهد.'
        else:
            parallel=loc
            basis='extended' if r['q_length']>=5 else 'short' if r['q_length']>=3 else 'fragment'
            note='موازاة داخل الآية في '+str(r['q_length'])+' كلمات. الإحالة إلى موضع الكلمة في سجلّ المصحف.'
            if n==2233463:
                parallel='36:81:14';excluded='15:86:5';basis='boundary'
                note='في عنوان مادة علم «قال الله عز وجل وهو»، وتتابع الفقرة «الخلاق العليم». ترجّح «وهو» آية يس.'
            if n==559389:note='سياق «حتى إذا بلغ بين السدين» في حكاية القراءة. يُراجع ضبط السين في بقية المواضع.'
            if n in {2093402,2093453,2182497,2182647}:note='سبق «طعام الأثيم» ذكر شجرة الزقوم من الآية السابقة في الدخان.'
            if n in {2143995,2540690}:note='في الشاهد «ولا يسئل حميم حميما» يختلف رسم الفعل. ثبتت الموازاة في الكلمتين الأخيرتين.'
    ledger=['','',''];compare=''
    if parallel:
        vals={tuple(h[3:])for h in r['hits']if h[0]in parallel.split('|')}
        check(len(vals)==1 and set(parallel.split('|'))<={h[0]for h in r['hits']},n)
        ledger=list(vals.pop())
        local=r['reading']
        canon=lambda a:[unicodedata.normalize('NFC',s)for s in a]
        compare='Open' if not local else 'Same' if local==ledger else 'Canonical' if canon(local)==canon(ledger) else 'Different'
    r.update(reference_basis=basis,parallel=parallel,excluded_reference=excluded,reference_note=note,
             ledger_lemma=ledger[0],ledger_root=ledger[1],ledger_pos=ledger[2],comparison=compare)
def lines(name):return (HERE/name).read_text('utf8').splitlines()
def source_queues(history,out,holds,coverage):
    pool=xz(history/'L03.1/blank-forms.csv.xz')
    tail=pool[6926:]
    check(len(tail)==61849-4208 and sum(int(a['frequency'])for a in tail)==83830,'Tail census')
    check(not {r['surface']for r in coverage}&{t['surface']for t in tail},'Queue overlap')
    csvout(out/'next-100.csv',tail[:100])
    first={}
    for r in holds:
        w=r['surface']
        if w in first:first[w]['frequency']+=1
        else:first[w]=dict(surface=w,legacy_status=r['prior_status'],frequency=1,first_ordinal=r['ordinal'],passage=r['passage'],passage_source_line=r['passage_line'],article=r['article'],article_line=r['article_line'],example=r['excerpt'],reader=r['reader'])
    ranking=sorted(list(first.values())+tail,key=lambda a:(-int(a['frequency']),int(a['first_ordinal'])))
    csvout(out/'remaining-top-100.csv',ranking[:100])
    limit=20000-len(holds)
    k=0
    while limit>=int(tail[k]['frequency']):
        limit-=int(tail[k]['frequency']);k+=1
    csvout(out/'next-queue.csv.gz',[{key:t[key]for key in ('surface','frequency','first_ordinal')}for t in tail[:k]])
    return dict(remaining_blanks=sum(int(r['frequency'])for r in ranking),remaining_spellings=len(ranking),
                next_forms=k,next_new=20000-len(holds)-limit,next_total=20000-limit,next_100=sum(int(r['frequency'])for r in tail[:100]))
def build(scratch,history,out):
    out.mkdir(exist_ok=True,parents=True)
    rows=load(scratch/'targets.gz')
    full=load(scratch/'text.gz')
    parent=history/'L03.32'
    prior={int(r['ordinal']):r for r in read(parent/'held.csv')}
    prevqt={int(r['ordinal']):r for r in read(parent/'reference-review.csv')if r['decision']=='Hold'}
    last=load(parent/'reader.json.gz')
    work=last['work']
    words={};ranks={};notes={};tiers={}
    for row in lines('vocabulary.txt'):
        code,i,w,l,k,t,tier,note=row.split('\t')
        check(code not in words and len(l.split('@'))==len(k.split('@'))==len(t.split('@')),code)
        words[code]=[w,l,k,t];ranks[code]=int(i)
        notes[code]=NOTES[tier] if note=='-' else note
        tiers[code]=tier
    custom={int(k):v for k,v in (s.split('\t')for s in lines('holds.txt'))}
    groups={int(i):vs for i,*vs in map(str.split,lines('groups.txt'))}
    by=defaultdict(list)
    for r in rows:by[r['rank']].append(r)
    check(set(groups)==set(range(3101,6927)) and len(by)==4208,'Ranks')
    check(len(prior)==590 and len(prevqt)==10 and {r['ordinal'] for r in rows if r['rank']<=3100}==set(prior),'Earlier positions')
    check((GLOSS|READING|EXCLUDE)<={r['ordinal']for r in rows if r['hits']},'Match exceptions')
    summary=[];coverage=[]
    for i,rs in sorted(by.items()):
        w=rs[0]['surface'];status=rs[0]['prior_status']
        check(all((r['surface'],r['prior_status'])==(w,status)for r in rs),i)
        proposals=0
        for r,v in zip(rs,groups[i] if i>3100 else ['?prior']*len(rs),strict=True):
            n=r['ordinal'];p=r['passage'];slot=r['slot']
            check(full[p][3]+slot==n and full[p][4].split()[slot]==w and full[p][0]==r['passage_line'],n)
            if v.startswith('?'):
                tier=v[1:];rule='?'+str(n) if tier=='prior' or n in custom else v
                notes[rule]=prior[n]['note'] if tier=='prior' else custom.get(n,REASONS[tier])
                v=''
                if tier=='name':tier='uncertain_name'
            else:
                check(ranks[v]==i and words[v][0]==w and not r['bracket'] and n not in prior,n)
                rule=v;tier=tiers[v];proposals+=1
            prev=' '.join(full[p-1][4].split()[-10:]) if slot<10 and p else ''
            nxt=' '.join(full[p+1][4].split()[:10]) if len(r['right'].split())<10 and p+1<len(full) else ''
            r.update(variant=v,tier=tier,rule=rule,reading=words[v][1:] if v else [],prior_passage_end=prev,
                     following_passage_start=nxt,previous_if_initial='',next_if_final='',preceding_source_line_end='',
                     headings_before=r['heading'],headings_after=r['following'])
            reference(r,prevqt)
        holds=len(rs)-proposals
        summary.append([i,w,status,len(rs),proposals,holds])
        coverage.append(dict(rank=i,surface=w,legacy_status=status,positions=len(rs),provisional=proposals,held=holds,
                             variants=len({r['variant']for r in rs if r['variant']}),audit=URL+f'lisan-333.html?rank={i}'))
        for r in rs:
            key=r['reading'][1].split('@') if r['reading']else []
            others=[t for t in rs if t['passage']!=r['passage'] and not t['bracket']]
            def score(t):
                return (t['article'] in key, t['variant']==r['variant'],t['left']!=r['left'] or t['right']!=r['right'],len(t['left'])+len(t['right']))
            r['peer']=max(others,key=score)['ordinal'] if others else 0
    layer=dict(release='L03.33',work=work,source=last['source'],summary=summary,readings=words,notes=notes)
    ids=[[r[k]for k in ('ordinal','rank','variant','rule')]for r in rows]
    reader_bytes=encode(dict(**layer,ids=ids))
    (out/'reader.json.gz').write_bytes(zipped(reader_bytes))
    lookup=dict(**layer,fields=FIELDS,rows=[[r[k]for k in FIELDS]for r in rows])
    lookup_bytes=encode(lookup)
    blob=zipped(lookup_bytes)
    chunks=[blob[j:j+540000] for j in range(0,len(blob),540000)]
    for j,b in enumerate(chunks,1):(out/f'lookup.json.gz.part{j:02}').write_bytes(b)
    data=list(export(lookup))
    held=[r for r in data if not r['variant']]
    refs=[r for r in data if r['reference_basis']]
    direct=[r for r in refs if r['parallel']]
    csvout(out/'held.csv.gz',held);csvout(out/'reference-review.csv',refs);csvout(out/'parallels.csv',direct)
    csvout(out/'coverage.csv',coverage)
    csvout(out/'readings.csv',[dict(variant=c,rank=ranks[c],surface=w,lemma=l,root_or_key=k,pos=t,tier=tiers[c],note=notes[c]) for c,(w,l,k,t) in words.items()])
    counts=source_queues(history,out,held,coverage)
    selected=len(data)-len(held)
    check(len(data)==len(set(r['ordinal']for r in data))==20000 and counts['remaining_blanks']==103830-selected,'Totals')
    stats=dict(release='L03.33',positions=len(data),forms=len(by),new=19410,returning=590,provisional=selected,held=len(held),new_holds=len(held)-590,
               held_spellings=len({r['rank']for r in held}),new_held_spellings=len({r['rank']for r in held if r['rank']>3100}),
               variants=len(words),fully_proposed=sum(t['held']==0 for t in coverage),cumulative_selected=83527+selected,
               original_gaps_proposed=83392+selected,revisions=135,tiers=Counter(r['tier']for r in data),peers=sum(bool(r['peer']) for r in data),
               brackets=sum(r['bracket']for r in rows),headings=sum(bool(r['heading']or r['following'])for r in rows),
               matches=sum(bool(r['hits'])for r in rows),reviewed=len(refs),parallels=len(direct),roles=Counter(r['reference_basis']for r in refs),
               comparisons=Counter(r['comparison']for r in direct),reader_sha256=digest(reader_bytes),lookup_sha256=digest(lookup_bytes),parts=len(chunks),**counts)
    print(json.dumps(stats,indent=2))
    (out/'summary.json').write_bytes((json.dumps(stats,indent=2)+'\n').encode())
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
