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
                   token=data['work']+f'.w{n:08}',reader=reader(data['work'],a['passage'],n),audit=URL+f'lisan-340.html?token={n}')
def reference(r):
    n=r['ordinal']
    basis=parallel=excluded=note=''
    if n in ADDITIONAL:
        basis,excluded,note=ADDITIONAL[n]
    elif n in ALIGNED:
        ref,local,verse,basis,reason=ALIGNED[n]
        check(not r['hits'] and r['aligned'][0]==ref,n)
        parallel=ref
        note=f'في اللسان «{local}» وفي سجلّ المصحف «{verse}». '+reason
    elif r['hits']:
        loc=[h[0]for h in r['hits']]
        basis='extended' if r['q_length']>=5 else 'short'
        parallel='|'.join(loc)
        if n==2906217:
            check(loc==['7:63:1','7:69:1'],n)
            note='استشهد بدخول الاستفهام على واو العطف. الكلمات الثماني مشتركة بين آيتي الأعراف، فأثبتنا العنوانين.'
        else:
            check(len(loc)==1,n)
            note='طول التطابق المتتابع بالكلمات في هذا الموضع '+str(r['q_length'])+'.'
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
def source_queues(out,older,current):
    # All untouched positions remain in their original layers. Revisited
    # positions either leave the queue or move to the latest hold record.
    holds=sorted([*older,*current],key=lambda t:int(t['ordinal']))
    check(len(holds)==len({int(t['ordinal'])for t in holds}),'Repeated hold')
    fields=['rank','ordinal','surface','passage','passage_line','article','rule','audit']
    csvout(out/'active-holds.csv.gz',[{k:t[k]for k in fields}for t in holds])
    def rank_forms(records):
        first={}
        for t in records:
            w=t['surface']
            if w in first:first[w]['frequency']+=1
            else:first[w]=dict(surface=w,legacy_status=t['prior_status'],frequency=1,first_ordinal=int(t['ordinal']),
               passage=t['passage'],passage_source_line=t['passage_line'],article=t['article'],article_line=t['article_line'],example=t['excerpt'],reader=t['reader'])
        return sorted(first.values(),key=lambda t:(-t['frequency'],t['first_ordinal']))
    ranking=rank_forms(holds)
    check(sum(t['frequency']for t in ranking)==len(holds),'Frequency')
    csvout(out/'remaining-top-100.csv',ranking[:100])
    order=rank_forms(older)
    check(len(older)==10379 and not {t['surface']for t in older}&{t['surface']for t in current},'Untouched')
    csvout(out/'next-100.csv',order[:100])
    queue=[]
    available=10000
    for r in order:
        if r['frequency']>available:continue
        queue.append({key:r[key]for key in ('surface','frequency','first_ordinal')})
        available-=r['frequency']
        if not available:break
    check(not available,'Next returns')
    csvout(out/'next-queue.csv.gz',queue)
    return dict(remaining_blanks=len(holds),remaining_spellings=len(ranking),
                held_overall=len(holds),unseen=0,next_forms=len(queue),next_new=0,next_total=10000,next_100=sum(r['frequency']for r in order[:100]))

# The first two reports have an immediate restatement with al-. For عمم
# link the explanation in أمم and make the cross-article nature explicit.
ART={n+j:(p,d+j,w) for n,p,d in [(696940,30701,696947),(2104158,95747,2104165),(2236573,95747,2104165)]
     for j,w in [(0,'البر'),(1,'الصيام'),(3,'السفر')]}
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
    check(len(result)==9,'Article contrasts')
    other=[dict(role=role,note=note,**example(p,n,z)) for p,n,z,role,note in [
       (30701,696952,'أبدل','برر','يورد ابن جني تفسير الإبدال بعد الحديث.'),
       (95747,2104162,'أي','أمم','يشرح الكلمات الثلاث بأداة التعريف «ال» ويذكر ألف الوصل.'),
       (102090,2236573,'امبر','عمم','ينقل عن ابن الأثير هذا الاستعمال في الكلام على لغات العرب. المقابلة بلفظ «ال» لهذه الرواية مأخوذة من أمم.'),
       (82123,1816919,'امفرسك','فرسك','قارن سؤال شمر «ما الفرسك؟» في الدفعة السابقة.')]]
    return result,other

def build(scratch,history,out):
    out.mkdir(exist_ok=True,parents=True)
    rows=load(scratch/'targets.gz')
    full=load(scratch/'text.gz')
    parent=history/'L03.39'
    prior=previous_holds(history)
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
    check(set(groups)==set(by) and len(by)==8233,'Ranks')
    returns={t['ordinal']for t in rows if t['parent_reason']}
    check(len(returns)==2844 and returns<=set(prior) and len(prior)==13223,'Returns')
    check({i for i in by if i>57411}==set(range(57412,64568)),'Last new ranks')
    summary=[];coverage=[]
    for i,rs in sorted(by.items()):
        w=rs[0]['surface'];status=rs[0]['prior_status']
        check(all((r['surface'],r['prior_status'])==(w,status)for r in rs),i)
        proposals=0
        for r,v in zip(rs,groups[i],strict=True):
            n=r['ordinal'];p=r['passage'];slot=r['slot']
            check(full[p][3]+slot==n and full[p][4].split()[slot]==w and full[p][0]==r['passage_line'],n)
            if v.startswith('?'):
                tier=v[1:];rule='?'+str(n) if tier=='prior' or n in custom else v
                notes[rule]=prior[n]['note'] if tier=='prior' else custom.get(n,REASONS[tier])
                v=''
                if tier=='name':tier='uncertain_name'
            else:
                check(ranks[v]==i and words[v][0]==w and not r['bracket'] and (n in prior)==(tiers[v]=='recovered'),n)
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
                             variants=len({r['variant']for r in rs if r['variant']}),audit=URL+f'lisan-340.html?rank={i}'))
        for r in rs:
            key=r['reading'][1].split('@') if r['reading']else []
            others=[t for t in rs if t['passage']!=r['passage'] and not t['bracket']]
            def score(t):
                return (t['article'] in key, bool(t['variant']),t['left']!=r['left'] or t['right']!=r['right'],len(t['left'])+len(t['right']),-t['ordinal'])
            r['peer']=max(others,key=score)['ordinal'] if others else 0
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
    for source,file,method in [('affixes.txt','affix-forms.csv','affix'),('comparables.txt','earlier-forms.csv','comparable')]:
        found=[]
        for line in lines(source):
            v,no,z,p,ln,art,b=line.split('\t')
            no,p,ln=map(int,(no,p,ln))
            entry=full[p]
            check((entry[0],entry[2])==(ln,art) and no>=entry[3] and entry[4].split()[no-entry[3]]==z,v)
            check(tiers[v] in (method,'recovered') and b in bases(z) and b in bases(words[v][0]),v)
            core=stem(words[v][1:])
            check(any(n==no and mode=='Lisān' and stem(fields)==core for fields,n,mode in lex[z]),v)
            check(v not in links_by_code and str(no)in notes[v],v)
            links_by_code[v]=reader(work,p,no)
            found.append(dict(variant=v,surface=words[v][0],shared_form=b,earlier_surface=z,earlier_ordinal=no,passage=p,
                                passage_line=ln,article=art,reader=links_by_code[v]))
        csvout(out/file,found)
        if method=='affix':affixes=found
        else:comparable=found
    for r in rows:
        r['linked_reader']=links_by_code.get(r['variant'],'')
        r['previous_note']=prior[r['ordinal']]['note'] if r['tier']=='recovered' else ''
    layer=dict(release='L03.40',work=work,source=last['source'],summary=summary,readings=words,notes=notes)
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
    check(set(map(int,pairs))==set(kinds),'Reviewed comparisons')
    classified={n:kinds[int(n)] for n in pairs}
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
    csvout(out/'held-new.csv.gz',[r for r in held if not r['parent_reason']])
    csvout(out/'held-revisited.csv.gz',[r for r in held if r['parent_reason']])
    csvout(out/'recovered.csv.gz',[r for r in data if r['tier']=='recovered'])
    peers={r['ordinal']:r for r in data}
    follow=[]
    for r in data:
        if not r['parent_reason']:continue
        n=r['ordinal']
        old=prior[n]
        check((int(old['passage']),old['surface'],old['rule'])==(r['passage'],r['surface'],r['parent_reason']),n)
        other=peers.get(r['peer'],{})
        follow.append(dict(rank=r['rank'],ordinal=n,surface=r['surface'],decision=r['decision'],earlier_audit=old['audit'],
            previous_note=old['note'],article=r['article'],context=r['excerpt'],count=len(by[r['rank']]),
            peer=other.get('ordinal',''),peer_article=other.get('article',''),peer_context=other.get('excerpt',''),
            peer_reader=other.get('reader',''),comparison_count=len(groups.get(str(n),[])),opening_count=len(openings.get(str(r['rank']),[])),
            note=r['note'],audit=r['audit']))
    csvout(out/'revisit-review.csv.gz',follow)
    csvout(out/'comparison-review.csv',[dict(category=classified[str(t['ordinal'])],note=t['note'],**pairs[str(t['ordinal'])]) for t in data if str(t['ordinal']) in pairs])
    csvout(out/'reference-candidates.csv',[dict(ordinal=r['ordinal'],surface=r['surface'],ref=h[0],selected=int(h[0]in r['parallel'].split('|')),
            contiguous=r['q_length'],lemma=h[3],root=h[4],pos=h[5],note=r['reference_note'])for r in rows for h in r['hits']+([r['aligned']]if r.get('aligned')else [])])
    csvout(out/'reference-review.csv',refs);csvout(out/'parallels.csv',direct)
    csvout(out/'coverage.csv.gz',coverage)
    csvout(out/'readings.csv.gz',[dict(variant=c,rank=ranks[c],surface=w,lemma=l,root_or_key=k,pos=t,tier=tiers[c],note=notes[c]) for c,(w,l,k,t) in words.items()])
    counts=source_queues(out,[r for n,r in prior.items()if n not in returns],held)
    selected=len(data)-len(held)
    check(len(data)==len(set(r['ordinal']for r in data))==10000 and counts['remaining_blanks']==20379-selected,'Totals')
    stats=dict(release='L03.40',positions=len(data),forms=len(by),new=7156,returning=2844,untouched=10379,comparable_variants=len(comparable),previous_holds=len(prior),article_forms=len(article_forms),comparison_types=Counter(classified.values()),provisional=selected,held=len(held),new_holds=sum(r['rank']>57411 for r in held),
               recovered=sum(t['tier']=='recovered' for t in data),linked_variants=len(links),
               held_spellings=len({r['rank']for r in held}),new_held_spellings=len({r['rank']for r in held if r['rank']>57411}),
               variants=len(words),fully_proposed=sum(t['held']==0 for t in coverage),cumulative_selected=166978+selected,
               original_gaps_proposed=166843+selected,revisions=135,tiers=Counter(r['tier']for r in data),peers=sum(bool(r['peer']) for r in data),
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
