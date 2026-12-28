"""Build the Lisān layer from the census, pinned history and explicit source-order assignments."""
from collect import *
import io,unicodedata
URL='https://habib-ibrahim.github.io/ArabicLiterature/'
FIELDS='ordinal rank passage passage_line page article article_line left right previous_if_initial next_if_final preceding_source_line_end parallel variant rule excerpt parent_reason prior_passage_end following_passage_start reference_basis excluded_reference reference_note headings_before headings_after ledger_lemma ledger_root ledger_pos comparison tier peer q_length linked_reader previous_note'.split()
REASONS={
'bracket':'وردت الكلمة بين معقوفين. تُراجع وظيفة الإضافة قبل إدخالها في التحليل.',
'anchor':'لم نجد في موادّ هذه المواضع ما يكفي لإثبات المفتاح المقترح للرسم. يُراجع الاشتقاق والضبط.',
'roots':'يلزم الفصل بين احتمالات الاشتقاق في هذه المادة قبل إثبات الجذر.',
'repeat':'توالي صورتين متماثلتين مع العطف أو دونه. قد يميّز الضبط بينهما، فلا نعمّم قراءة واحدة.',
'name':'يحتاج حمل اللفظ على العَلَمية إلى قرينة أوضح في السياق.',
'context':'لا يكفي الرسم وحده لتعيين المدخل والضبط في هذا السياق.'}
NOTES={
'ledger':'اقتراح بمقارنة الصيغة بسجل المصحف، مع إبقاء المقارنة مستقلة.',
'pattern':'حكاية وزن صرفي. المفتاح هو صيغة الوزن.',
'name':'اقتراح في باب الأعلام أو النسب. يُستعمل الاسم مفتاحًا، ولا يثبت به اتحاد المسمّى في الشواهد.',
'local':'قراءة مقترحة في هذا الاستعمال.',
'form':'اقتراح على مستوى الرسم والقسم، من غير تعيين الحركات أو حسم الفروق الدلالية.',
'morph':'تحليل صرفي مقترح للصيغة. يُراجع الضبط في الشاهد.'}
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
                   token=data['work']+f'.w{n:08}',reader=reader(data['work'],a['passage'],n),audit=URL+f'lisan-339.html?token={n}')
def reference(r):
    n=r['ordinal']
    basis=parallel=excluded=note=''
    if n in ADDITIONAL:
        basis,excluded,note=ADDITIONAL[n]
    elif n in ALIGNED:
        ref,local,verse,d=ALIGNED[n]
        check(not r['hits'] and r['aligned'][0]==ref,n)
        basis,parallel=('spelling' if n==1843071 else 'prefix'),ref
        note=f'في اللسان «{local}» وفي سجلّ المصحف «{verse}». '
        note+=('يختلف كرسي الهمزة.' if n==1843071 else 'الكاف للمثال في شرح حذف الواسطة. في مطلع الآية واو العطف.')
    elif r['hits']:
        loc=[h[0]for h in r['hits']]
        basis='extended' if r['q_length']>=5 else 'short'
        parallel=loc[0]
        if n==2115264:
            check(loc==['6:154:9','7:145:9'],n)
            excluded=loc[1]
            note='ترد «وتفصيلا لكل شيء» أيضا في الأعراف. يحسم السياق الإحالة إلى الأنعام، إذ تقدّم «ثم آتينا موسى الكتاب تماما على الذي أحسن». في السجل يختلف وسم التفصيل بين الموضعين.'
        else:
            check(len(loc)==1,n)
            note='تطابق في '+str(r['q_length'])+' كلمات متتابعة من الآية، منها الكلمة المبيّنة.'
    ledger=['','',''];compare=''
    if parallel:
        selected=[r['aligned']]if n in ALIGNED else r['hits']
        vals={tuple(h[3:])for h in selected if h[0]in parallel.split('|')}
        check(len(vals)==1 and set(parallel.split('|'))<={h[0]for h in selected},n)
        ledger=list(vals.pop())
        local=r['reading']
        canon=lambda a:[unicodedata.normalize('NFC',s)for s in a]
        compare='Open' if not local else 'Same' if local==ledger else 'Canonical' if canon(local)==canon(ledger) else 'Different'
    r.update(reference_basis=basis,parallel=parallel,excluded_reference=excluded,reference_note=note,
             ledger_lemma=ledger[0],ledger_root=ledger[1],ledger_pos=ledger[2],comparison=compare)
def lines(name):
    if name=='vocabulary.txt':return gzip.decompress((HERE/'vocabulary.txt.gz').read_bytes()).decode().splitlines()
    return (HERE/name).read_text('utf8').splitlines()
def source_queues(history,out,holds,coverage):
    pool=xz(history/'L03.1/blank-forms.csv.xz')
    tail=pool[57411:]
    check(len(tail)==7156 and all(t['frequency']=='1'for t in tail),'Tail census')
    check(not ({r['surface']for r in coverage}|{t['surface']for t in holds})&{t['surface']for t in tail},'Queue overlap')
    csvout(out/'next-100.csv',tail[:100])
    first={}
    for r in holds:
        w=r['surface']
        if w in first:first[w]['frequency']+=1
        else:first[w]=dict(surface=w,legacy_status=r['prior_status'],frequency=1,first_ordinal=r['ordinal'],passage=r['passage'],passage_source_line=r['passage_line'],article=r['article'],article_line=r['article_line'],example=r['excerpt'],reader=r['reader'])
    ranking=sorted(list(first.values())+tail,key=lambda a:(-int(a['frequency']),int(a['first_ordinal'])))
    csvout(out/'remaining-top-100.csv',ranking[:100])
    queue=[{key:t[key]for key in ('surface','frequency','first_ordinal')}for t in tail]
    csvout(out/'next-queue.csv.gz',queue[:5000])
    csvout(out/'unseen.csv.gz',queue)
    return dict(remaining_blanks=sum(int(r['frequency'])for r in ranking),remaining_spellings=len(ranking),
                held_overall=len(holds),unseen=len(tail),next_forms=5000,next_new=5000,next_total=5000,next_100=100)

# Each entry links one target to its definite form elsewhere and to the author's description.
ART={
 1816918:(20474,458793,'القمح'),1816919:(82123,1816928,'الفرسك'),
 1816920:(8654,209218,'العنب'),1816921:(57512,1296163,'الحماط'),2104199:(70562,1579955,'بالسيف')}
def cross_refs(rows,full,work):
    def example(p,n,z):
        line,_,a,start,txt=full[p]
        words=txt.split()
        j=n-start
        check(j>=0 and words[j]==z,(p,n,z))
        return dict(form=z,article=a,line=line,ordinal=n,passage=p,
                    context=' '.join(words[max(0,j-7):j]+['‹'+z+'›']+words[j+1:j+9]),reader=reader(work,p,n))
    result={}
    for t in rows:
        n=t['ordinal']
        if n not in ART:continue
        ex=example(*ART[n])
        check(t['surface'].replace('ام','ال',1)==ex['form'] and 'ART' in t['reading'][2].split('@'),n)
        result[str(n)]=dict(target=n,surface=t['surface'],**ex)
    check(len(result)==5,'Article contrasts')
    other=[dict(role=role,note=note,**example(p,n,z)) for p,n,z,role,note in [
       (95746,2104158,'امبر','example','تسبق الحديث عبارة «تكون أم بلغة بعض أهل اليمن بمعنى الألف واللام». ويأتي بعدها تفسير الكلمات الثلاث.'),
       (95749,2104224,'للتعريف','explanation','يعرض المعجم اختلاف التأويل في الميم والألف بعد بيت «يرمي ورائي بامسيف وامسلمه».'),
       (95748,2104200,'وامسلمه','L03.34','سبق فصل أداة التعريف في «وامسلمه» في الدفعة ٣٤.'),
       (95749,2104311,'وامسلمة','review','تُراجع الدفعة ٣٦، إذ لم تفصل الأداة في «وامسلمة» عند مناقشة الرسم.'),
       (82123,1816931,'امتين','review','في «هو امتين عندكم» يُراجع ترشيح الفعل مَتَّ في التحليل السابق. السياق يرجّح اسم الثمر مع أداة التعريف.')]]
    return result,other

def build(scratch,history,out):
    out.mkdir(exist_ok=True,parents=True)
    rows=load(scratch/'targets.gz')
    full=load(scratch/'text.gz')
    parent=history/'L03.38'
    prior={int(r['ordinal']):r for r in gzrows(parent/'held-earlier.csv.gz')+gzrows(parent/'held-new.csv.gz')}
    check({r['ordinal']for r in rows if r.get('aligned')}==set(ALIGNED),'Aligned positions')
    check(set(ADDITIONAL)<={r['ordinal']for r in rows},'Supplementary review')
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
    check(set(groups)==set(by) and len(by)==5000,'Ranks')
    check(len(prior)==12280 and not set(prior)&{r['ordinal']for r in rows},'Earlier holds remain separate')
    check(set(by)==set(range(52412,57412)),'New ranks')
    summary=[];coverage=[]
    for i,rs in sorted(by.items()):
        w=rs[0]['surface'];status=rs[0]['prior_status']
        check(all((r['surface'],r['prior_status'])==(w,status)for r in rs),i)
        proposals=0
        for r,v in zip(rs,groups[i],strict=True):
            n=r['ordinal'];p=r['passage'];slot=r['slot']
            check(full[p][3]+slot==n and full[p][4].split()[slot]==w and full[p][0]==r['passage_line'],n)
            if v.startswith('?'):
                tier=v[1:];rule='?'+str(n) if n in custom else v
                notes[rule]=custom.get(n,REASONS[tier])
                v=''
                if tier=='name':tier='uncertain_name'
            else:
                check(ranks[v]==i and words[v][0]==w and not r['bracket'] and not r['parent_reason'],n)
                rule=v;tier=tiers[v];proposals+=1
            prev=' '.join(full[p-1][4].split()[-10:]) if slot<10 and p else ''
            nxt=' '.join(full[p+1][4].split()[:10]) if len(r['right'].split())<10 and p+1<len(full) else ''
            r.update(variant=v,tier=tier,rule=rule,reading=words[v][1:] if v else [],prior_passage_end=prev,
                     following_passage_start=nxt,previous_if_initial='',next_if_final='',preceding_source_line_end='',
                     headings_before=r['heading'],headings_after=r['following'])
            reference(r)
        holds=len(rs)-proposals
        summary.append([i,w,status,len(rs),proposals,holds])
        coverage.append(dict(rank=i,surface=w,legacy_status=status,positions=len(rs),provisional=proposals,held=holds,
                             variants=len({r['variant']for r in rs if r['variant']}),audit=URL+f'lisan-339.html?rank={i}'))
        for r in rs:r['peer']=0
    links=[]
    lex=load(scratch/'lex.gz')
    for line in lines('links.txt'):
        v,no,z,p,ln,art,b=line.split('\t')
        no,p,ln=map(int,(no,p,ln))
        entry=full[p]
        check((entry[0],entry[2])==(ln,art) and no>=entry[3] and entry[4].split()[no-entry[3]]==z,v)
        check(tiers[v]=='linked' and z!=words[v][0] and z.endswith(b) and words[v][0].endswith(b),v)
        core=[u.split('@')[-1]for u in words[v][1:]]
        check(any(n==no and mode=='Lisān' and [u.split('@')[-1]for u in fields]==core for fields,n,mode in lex[z]),v)
        links.append(dict(variant=v,surface=words[v][0],shared_form=b,earlier_surface=z,earlier_ordinal=no,passage=p,
                          passage_line=ln,article=art,reader=reader(work,p,no)))
    check(len(links)==len({t['variant']for t in links})==sum(t=='linked'for t in tiers.values()),'Links')
    csvout(out/'linked-forms.csv',links)
    links_by_code={r['variant']:r['reader']for r in links}
    # In these links the common form may have a different prefix AND suffix.
    def stem(fields):
        idx=-2 if fields[-1].endswith('@DMT') else -1
        return [v.split('@')[idx] for v in fields]
    def bases(surface):
        for pfx in ('','ال','وال','فال','بال','كال','لل','وبال','ولل','و','ف','ب','ل','ك','وب','ول'):
            if not surface.startswith(pfx):continue
            base=surface[len(pfx):]
            yield base
            if pfx.endswith(('ال','لل')):continue
            for suffix in 'هما كما ها هم كن هن كم نا ني ه ك ي'.split():
                if not base.endswith(suffix):continue
                core=base[:-len(suffix)]
                yield core
                if core.endswith('ت'):yield core[:-1]+'ة'
    affixes=[]
    for line in lines('affixes.txt'):
        v,no,z,p,ln,art,b=line.split('\t')
        no,p,ln=map(int,(no,p,ln))
        entry=full[p]
        check((entry[0],entry[2])==(ln,art) and no>=entry[3] and entry[4].split()[no-entry[3]]==z,v)
        check(tiers[v] in ('affix','recovered') and z!=words[v][0] and b in bases(z) and b in bases(words[v][0]),v)
        core=stem(words[v][1:])
        check(any(n==no and mode=='Lisān' and stem(fields)==core for fields,n,mode in lex[z]),v)
        check(v not in links_by_code and str(no)in notes[v],v)
        links_by_code[v]=reader(work,p,no)
        affixes.append(dict(variant=v,surface=words[v][0],shared_form=b,earlier_surface=z,earlier_ordinal=no,passage=p,
                            passage_line=ln,article=art,reader=links_by_code[v]))
    check({t['variant']for t in affixes}=={v for v in tiers if notes[v].startswith('اقتراح آلي بمقابلة')},'Affix records')
    csvout(out/'affix-forms.csv',affixes)
    for r in rows:
        r['linked_reader']=links_by_code.get(r['variant'],'')
        r['previous_note']=''
    layer=dict(release='L03.39',work=work,source=last['source'],summary=summary,readings=words,notes=notes)
    ids=[[r[k]for k in ('ordinal','rank','variant','rule')]for r in rows]
    reader_bytes=encode(dict(**layer,ids=ids))
    (out/'reader.json.gz').write_bytes(zipped(reader_bytes))
    from concordance import concordance,open_matches
    articles=xz(history/'L03.1/articles.csv.xz')
    extra=concordance(by,articles,full,URL,work)
    openings=open_matches(by,articles,URL)
    csvout(out/'openings.csv.gz',[entry for matches in openings.values()for entry in matches])
    csvout(out/'concordance.csv.gz',list(extra.values()))
    from passages import ranked_pairs
    groups=ranked_pairs(rows,full,URL,work)
    pairs={key:group[0] for key,group in groups.items()}
    alternatives={key:group[1:] for key,group in groups.items() if len(group)>1}
    flattened=[item for group in groups.values()for item in group]
    csvout(out/'passage-pairs.csv.gz',list(pairs.values()))
    csvout(out/'all-matches.csv.gz',flattened)
    kinds={int(i):c for i,c in (l.split()for l in lines('comparisons.txt'))}
    check({t['rank'] for t in pairs.values()}==set(kinds),'Reviewed comparisons')
    classified={n:kinds[v['rank']] for n,v in pairs.items()}
    article_forms,related=cross_refs(rows,full,work)
    csvout(out/'article-forms.csv',list(article_forms.values()))
    csvout(out/'article-context.csv',related)
    lookup=dict(**layer,pairs=pairs,alternatives=alternatives,concordance=extra,openings=openings,
                classified=classified,articleForms=article_forms,related=related,fields=FIELDS,rows=[[r[k]for k in FIELDS]for r in rows])
    lookup_bytes=encode(lookup)
    blob=zipped(lookup_bytes)
    chunks=[blob[j:j+540000] for j in range(0,len(blob),540000)]
    for j,b in enumerate(chunks,1):(out/f'lookup.json.gz.part{j:02}').write_bytes(b)
    data=list(export(lookup))
    held=[r for r in data if not r['variant']]
    refs=[r for r in data if r['reference_basis']]
    direct=[r for r in refs if r['parallel']]
    csvout(out/'held-new.csv.gz',held)
    csvout(out/'comparison-review.csv',[dict(category=classified[str(t['ordinal'])],note=t['note'],**pairs[str(t['ordinal'])]) for t in data if str(t['ordinal']) in pairs])
    csvout(out/'reference-candidates.csv',[dict(ordinal=r['ordinal'],surface=r['surface'],ref=h[0],selected=int(h[0]==r['parallel']),
            contiguous=r['q_length'],lemma=h[3],root=h[4],pos=h[5],note=r['reference_note'])for r in rows for h in r['hits']+([r['aligned']]if r.get('aligned')else [])])
    csvout(out/'reference-review.csv',refs);csvout(out/'parallels.csv',direct)
    csvout(out/'coverage.csv.gz',coverage)
    csvout(out/'readings.csv.gz',[dict(variant=c,rank=ranks[c],surface=w,lemma=l,root_or_key=k,pos=t,tier=tiers[c],note=notes[c]) for c,(w,l,k,t) in words.items()])
    counts=source_queues(history,out,list(prior.values())+held,coverage)
    selected=len(data)-len(held)
    check(len(data)==len(set(r['ordinal']for r in data))==5000 and counts['remaining_blanks']==24436-selected,'Totals')
    stats=dict(release='L03.39',positions=len(data),forms=len(by),new=5000,returning=0,previous_holds=len(prior),article_forms=len(article_forms),comparison_types=Counter(classified.values()),provisional=selected,held=len(held),new_holds=sum(r['rank']>52411 for r in held),
               recovered=sum(t['tier']=='recovered' for t in data),linked_variants=len(links),
               held_spellings=len({r['rank']for r in held}),new_held_spellings=len({r['rank']for r in held if r['rank']>52411}),
               variants=len(words),fully_proposed=sum(t['held']==0 for t in coverage),cumulative_selected=162921+selected,
               original_gaps_proposed=162786+selected,revisions=135,tiers=Counter(r['tier']for r in data),peers=sum(bool(r['peer']) for r in data),
               affix_variants=len(affixes),pair_rows=len(pairs),differing_pairs=sum(not a['same'] for a in pairs.values()),
               all_matches=len(flattened),additional_matches=len(flattened)-len(pairs),several=len(alternatives),
               any_different=sum(any(not v['same'] for v in group) for group in groups.values()),
               mixed_matches=sum(len({v['same']for v in group})>1 for group in groups.values()),
               open_forms=len(openings),opening_pairs=sum(map(len,openings.values())),
               open_rows=sum(str(t['rank']) in openings for t in held),
               open_previous=sum(str(t['rank']) in openings and bool(t['parent_reason'])for t in held),
               matched_forms=len(extra),matched_rows=sum(str(r['rank']) in extra for r in data),
               unmarked=sum(bool(r['variant']) and not re.search('[ً-ٰٟ]',r['lemma'])for r in data),
               recovered_spellings=len({r['rank']for r in data if r['tier']=='recovered'}),
               brackets=sum(r['bracket']for r in rows),headings=sum(bool(r['heading']or r['following'])for r in rows),
               matches=sum(bool(r['hits'])for r in rows),reviewed=len(refs),parallels=len(direct),roles=Counter(r['reference_basis']for r in refs),
               comparisons=Counter(r['comparison']for r in direct),reader_sha256=digest(reader_bytes),lookup_sha256=digest(lookup_bytes),parts=len(chunks),**counts)
    print(json.dumps(stats,indent=2))
    (out/'summary.json').write_bytes((json.dumps(stats,indent=2)+'\n').encode())
if __name__=='__main__':build(*map(Path,sys.argv[1:]))
