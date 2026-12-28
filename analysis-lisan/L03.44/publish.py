"""Build the Lisān layer from the census, pinned history and explicit source-order assignments."""
from collect import *
import io,unicodedata
URL='https://habib-ibrahim.github.io/ArabicLiterature/'
WORK='openiti_360f74a2cb9aafbf822916ff'
FIELDS='ordinal rank passage passage_line page article article_line left right previous_if_initial next_if_final preceding_source_line_end parallel variant rule excerpt parent_reason prior_passage_end following_passage_start reference_basis excluded_reference reference_note headings_before headings_after ledger_lemma ledger_root ledger_pos comparison tier peer q_length linked_reader previous_note focus flags earlier_audit queued following_comment linked_ordinal'.split()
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
                   token=data['work']+f'.w{n:08}',reader=reader(data['work'],a['passage'],n),audit=URL+f'lisan-344.html?token={n}')
def queues(out,held,prior):
    fields='rank ordinal surface passage passage_line article rule audit'.split()
    check(len(prior)==9894 and all(int(r['ordinal'])in prior for r in held),'Previous holds')
    active=sorted(held,key=lambda r:int(r['ordinal']))
    check(len(set(int(r['ordinal'])for r in active))==len(active),'Duplicate hold')
    csvout(out/'active-holds.csv.gz',[{k:t[k]for k in fields}for t in active])
    first={}
    for t in active:
        w=t['surface']
        if w in first:first[w]['frequency']+=1
        else:first[w]=dict(surface=w,legacy_status=t['prior_status'],frequency=1,first_ordinal=int(t['ordinal']),
                passage=t['passage'],passage_source_line=t['passage_line'],article=t['article'],article_line=t['article_line'],example=t['excerpt'],reader=reader(WORK,t['passage'],int(t['ordinal'])))
    ranking=sorted(first.values(),key=lambda t:(-t['frequency'],t['first_ordinal']))
    csvout(out/'remaining-top-100.csv',ranking[:100])
    order='context ending prefix boundary division text verse variant choice following variants grammar citation name number repeat edge earlier parallel entry other_entry definition morphology siblings poetry bracket'.split()
    priority={}
    for t in held:
        w=t['surface']
        rank=order.index(t['focus'])+1
        marks=t['flags'].split()
        if t['focus'] not in ('bracket','verse'):
            if 'near'in marks or 'attlocal'in marks:rank=0
            if 'rootmatch'in marks and 'options' not in marks:rank=-1
        priority[w]=min(priority.get(w,rank),rank)
    sorted_all=sorted(ranking,key=lambda t:(priority[t['surface']],-t['frequency'],t['first_ordinal']))
    csvout(out/'next-100.csv',sorted_all[:100])
    queue=[];capacity=len(active)
    for t in sorted_all:
        if t['frequency']>capacity:continue
        queue.append({k:t[k]for k in ('surface','frequency','first_ordinal')})
        capacity-=t['frequency']
        if not capacity:break
    check(not capacity,'Next queue')
    csvout(out/'next-queue.csv.gz',queue)
    return dict(next_total=sum(r['frequency']for r in queue),next_forms=len(queue),next_100=sum(t['frequency']for t in sorted_all[:100]),
                remaining_blanks=len(active),remaining_spellings=len(first),unseen=0)
def links(full,lex,rows,choices,work):
    starts=[r[3]for r in full]
    result={}
    for t in rows:
        n=t['ordinal'];c=choices[n]
        if not c['linked_ordinal']:continue
        m=int(c['linked_ordinal'])
        p=bisect_right(starts,m)-1
        ln,page,article,start,body=full[p]
        words=body.split()
        i=m-start;w=words[i]
        stem=[c['linked_lemma'],c['linked_key'],c['linked_pos']]
        def core(v):
            index=-2 if v[2].endswith('@DMT')else -1
            return [x.split('@')[index]for x in v]
        check(m not in choices and any(ref==m and source=='Lisān' and core(fields)==stem for fields,ref,source in lex[w]),n)
        def compatible(surface,b):
            return b in surface or (b.endswith('ة') and (b[:-1]+'ت'in surface or b[:-1]+'ات'in surface))
        check(all(compatible(z,c['shared'])for z in [w,t['surface']]),n)
        result[str(n)]=dict(ordinal=n,surface=t['surface'],decision='Provisional' if c['lemma']else 'Hold',
                      shared_form=c['shared'],matched=w,other_ordinal=m,article=article,line=ln,passage=p,
                      context=' '.join(words[max(i-8,0):i]+['‹'+w+'›']+words[i+1:i+9]),
                      earlier_lemma=stem[0],earlier_key=stem[1],earlier_pos=stem[2],reader=reader(work,p,m))
    return result

def build(scratch,history,out):
    out.mkdir(exist_ok=True,parents=True)
    rows=load(scratch/'targets.gz')
    full=load(scratch/'text.gz')
    prior=previous_holds(history)
    last=load(history/'L03.42/reader.json.gz')
    work=last['work']
    check(work==WORK,'Book')
    statuses={r[0]:r[2]for r in last['summary']}
    parent=load(history/'L03.43/reader.json.gz')
    check(parent['source']==last['source'] and parent['work']==work,'Parent')
    statuses.update({r[0]:r[2] for r in parent['summary']})
    words={};notes={};summary=[];coverage=[];by=defaultdict(list)
    choices={int(t['ordinal']):t for t in gzrows(HERE/'decisions.csv.gz')}
    check(list(choices)==[t['ordinal']for t in rows] and len(rows)==9894,'Positions')
    for t in rows:
        n=t['ordinal'];z=str(n);w=t['surface'];p=t['passage'];s=t['slot']
        by[t['rank']].append(t)
        before=prior[n];c=choices[n]
        check(w==before['surface']==c['surface']==full[p][4].split()[s] and full[p][3]+s==n,n)
        check(before['rule']==t['parent_reason'] and not before['variant'] and c['note'],n)
        v=z if c['lemma']else ''
        rule=v or '?'+z
        notes[rule]=c['note']
        check(('bracket'in c['flags'].split())==t['bracket'] and ('beyond'in c['flags'].split())!=t['queued'],n)
        if v:
            check(not t['bracket'] and c['focus']=='proposal',n)
            fields=[c[k]for k in ('lemma','root_or_key','pos')]
            check(len(set(x.count('@')for x in fields))==1 and all(all(x.split('@'))for x in fields),n)
            words[v]=[w,*fields]
        else:
            fields=[]
            check(not c['root_or_key']and not c['pos']and c['focus']!='proposal',n)
        prior_end=' '.join(full[p-1][4].split()[-12:])if s<10 and p else ''
        following=full[p+1][4].split() if p+1<len(full) else []
        next_start=' '.join(following[:15])if len(t['right'].split())<10 else ''
        t.update(variant=v,tier=c['method'],rule=rule,reading=fields,prior_passage_end=prior_end,
                 following_passage_start=next_start,previous_if_initial='',next_if_final='',preceding_source_line_end='',
                 headings_before=t['heading'],headings_after=t['following'],previous_note=before['note'],focus=c['focus'],
                 flags=c['flags'],earlier_audit=before['audit'],queued=int(t['queued']),linked_ordinal=c['linked_ordinal'],
                 following_comment=' '.join(following[:35])if not t['right']and not t['following']else '')
        for k in ('reference_basis','parallel','excluded_reference','reference_note','ledger_lemma','ledger_root','ledger_pos','comparison'):
            t[k]=before[k]
        if t['hits']:
            check(t['reference_basis'] and set(h[0]for h in t['hits'])&set((t['parallel']or t['excluded_reference']).split('|')),n)
        check(not t['parallel']or not v,'Do not silently reassign ledger links')
    for rank,rs in sorted(by.items()):
        w=rs[0]['surface'];status=rs[0]['prior_status']
        check(all((r['surface'],r['prior_status'])==(w,status)for r in rs),rank)
        n=sum(bool(t['variant'])for t in rs)
        summary.append([rank,w,status,len(rs),n,len(rs)-n])
        coverage.append(dict(rank=rank,surface=w,legacy_status=status,positions=len(rs),provisional=n,held=len(rs)-n,
                             variants=len({tuple(t['reading'])for t in rs if t['variant']}),audit=URL+f'lisan-344.html?rank={rank}'))
        for t in rs:
            others=[r for r in rs if r['passage']!=t['passage']and not r['bracket']]
            score=lambda r:(bool(r['variant']),r['article']==t['article'],len(r['left'])+len(r['right']),-r['ordinal'])
            t['peer']=max(others,key=score)['ordinal']if others else 0
    check(len(by)==8446,'Spellings')
    lex=load(scratch/'lex.gz')
    lexical=links(full,lex,rows,choices,work)
    from inflect import compare as inflections
    inflected=inflections(rows,lex,full,URL,work)
    csvout(out/'inflections.csv.gz',list(inflected.values()))
    del lex
    for t in rows:t['linked_reader']=lexical.get(str(t['ordinal']),{}).get('reader','')
    layer=dict(release='L03.44',work=work,source=last['source'],summary=summary,readings=words,notes=notes)
    ids=[[r[k]for k in ('ordinal','rank','variant','rule')]for r in rows]
    reader_bytes=encode(dict(**layer,ids=ids))
    (out/'reader.json.gz').write_bytes(zipped(reader_bytes))
    from concordance import concordance
    from evidence import compare
    articles=xz(history/'L03.1/articles.csv.xz')
    extra=concordance(by,articles,full,URL,work)
    e=compare(rows,full,articles)
    from contexts import define
    cues=define(rows,full,URL,work)
    spans={r['ordinal']:r for r in read(HERE/'source-spans.csv')}
    from attest import attest
    examples=attest(rows,full,URL,work)
    csvout(out/'related.csv.gz',list(examples.values()))
    from neighbours import nearby
    neighbours=nearby(rows)
    brackets=[]
    for t in rows:
        n=t['ordinal'];z=str(n)
        if z in spans:
            rec=spans[z];b=full[t['passage']]
            i=int(rec['start'])-b[3];j=int(rec['end'])-b[3]+1
            check(0<=i<=t['slot']<j<=len(b[4].split()) and ' '.join(b[4].split()[i:j])==rec['source'] and t['surface']==rec['surface'] and notes[t['rule']]==rec['note'],n)
        check(('span'in t['flags'].split())==(z in spans) and ('cue'in t['flags'].split())==(z in cues),n)
        check(('near'in t['flags'].split())==bool(z in cues and cues[z]['local']),n)
        marks=t['flags'].split()
        check(('attested'in marks)==(z in examples),n)
        check(('attlocal'in marks)==bool(z in examples and examples[z]['local']),n)
        check(('multiple'in marks)==bool(z in examples and ' 'in examples[z]['headings']),n)
        check(('inflection'in marks)==(z in inflected),n)
        if 'finite'in marks or 'nominal'in marks:
            a=inflected[z]
            check(t['variant']and a['key']in t['reading'][1].split('@')and a['pos']in t['reading'][2].split('@'),n)
        if not t['bracket']:continue
        typ='before'if t['left'].split()[-1:]==[t['surface']]else 'after'if t['right'].split()[:1]==[t['surface']]else 'separate'
        check('br_'+typ in t['flags'].split() and not t['variant'],n)
        other=neighbours[n]
        check(other['relationship'] in marks,n)
        if other['neighbour']:
            seq=full[t['passage']]
            check(0<=other['neighbour']-seq[3]<len(seq[4].split()) and seq[4].split()[other['neighbour']-seq[3]]==other['nearby_form'],n)
        brackets.append(dict(**other,nearby_reader=reader(work,t['passage'],other['neighbour']) if other['neighbour'] else '',ordinal=n,surface=t['surface'],repeat=typ,article=t['article'],passage=t['passage'],
                             excerpt=t['excerpt'],note=notes[t['rule']],reader=reader(work,t['passage'],n)))
    csvout(out/'brackets.csv.gz',brackets)
    csvout(out/'contexts.csv.gz',list(cues.values()))
    groups=e['pairs']
    pairs={key:group[0]for key,group in groups.items()}
    alternatives={key:group[1:]for key,group in groups.items()if len(group)>1}
    flattened=[item for group in groups.values()for item in group]
    openings=e['openings']
    lookup=dict(**layer,pairs=pairs,alternatives=alternatives,concordance=extra,openings=openings,edges=e['edges'],boundaries=e['boundaries'],
                lexical=lexical,inflected=inflected,related=examples,cues=cues,spans=spans,fields=FIELDS,rows=[[r[k]for k in FIELDS]for r in rows])
    lookup_bytes=encode(lookup)
    blob=zipped(lookup_bytes)
    chunks=[blob[j:j+540000] for j in range(0,len(blob),540000)]
    for j,b in enumerate(chunks,1):(out/f'lookup.json.gz.part{j:02}').write_bytes(b)
    data=list(export(lookup))
    selected=[r for r in data if r['variant']]
    held=[r for r in data if not r['variant']]
    refs=[r for r in data if r['reference_basis']]
    csvout(out/'coverage.csv.gz',coverage)
    csvout(out/'openings.csv.gz',[entry for matches in openings.values()for entry in matches])
    csvout(out/'concordance.csv.gz',list(extra.values()))
    csvout(out/'all-matches.csv.gz',flattened)
    csvout(out/'earlier-forms.csv.gz',list(lexical.values()))
    csvout(out/'boundaries.csv',[dict(**t,source_context=prior[int(n)]['excerpt'],note=choices[int(n)]['note'],decision=choices[int(n)]['focus'])for n,t in e['boundaries'].items()])
    csvout(out/'edge-matches.csv.gz',list(e['edges'].values()))
    csvout(out/'reference-review.csv',refs)
    csvout(out/'priority-review.csv.gz',[t for t in data if t['tier']=='priority'])
    csvout(out/'recovered.csv.gz',selected)
    counts=queues(out,held,prior)
    group_counts=Counter(t['focus']for t in held)
    csvout(out/'hold-groups.csv',[dict(focus=k,positions=x,spellings=len({t['surface']for t in held if t['focus']==k}))for k,x in group_counts.most_common()])
    reasons=Counter(t['tier']for t in selected)
    check(len(held)+len(selected)==9894 and sum(r['queued']for r in data)==9894,'Total')
    stats=dict(release='L03.44',positions=len(data),forms=len(by),returning=9894,new=0,provisional=len(selected),held=len(held),
        outside=0,inflected_positions=len(inflected),neighbours=Counter(r["relationship"]for r in brackets),related_positions=len(examples),brackets=Counter(r['repeat']for r in brackets),cue_positions=len(cues),cue_local=sum(r['local']for r in cues.values()),span_positions=len(spans),
        targeted=sum(t['tier'] in ('priority','specific')for t in data),targeted_proposed=reasons['priority']+reasons['specific'],
        groups=group_counts,methods=reasons,proposed_spellings=len({r['surface']for r in selected}),fully_proposed=sum(not t['held']for t in coverage),
        original_gaps_proposed=177328+len(selected),cumulative_selected=177463+len(selected),revisions=135,
        flags=Counter(x for t in data for x in t['flags'].split()),peers=sum(bool(t['peer'])for t in data),pair_rows=len(pairs),
        all_matches=len(flattened),additional_matches=len(flattened)-len(pairs),several=len(alternatives),
        edge_matches=len(e['edges']),boundary_matches=len(e['boundaries']),linked_positions=len(lexical),
        pair_changes=sum(not t['same'] for t in pairs.values()),matched_forms=len(extra),opening_pairs=sum(map(len,openings.values())),
        open_forms=len(openings),unmarked=sum(not re.search('[ً-ٰٟ]',t['lemma'])for t in selected),
        reviewed=len(refs),parallels=sum(bool(t['parallel'])for t in refs),q_matches=sum(bool(t['hits'])for t in rows),
        reader_sha256=digest(reader_bytes),lookup_sha256=digest(lookup_bytes),parts=len(chunks),**counts)
    print(json.dumps(stats,indent=2))
    (out/'summary.json').write_bytes((json.dumps(stats,indent=2)+'\n').encode())
if __name__=='__main__':build(*map(Path,sys.argv[1:]))

