"""Reproduce the L03.45 decisions and spelling comparisons. Never edit the base."""
from collect import *
import io

URL = 'https://habib-ibrahim.github.io/ArabicLiterature/'
EDITION = 'L03.45'
MAIN = 'نفحلها فتأبيه تهاله سلقيته وتغوج'.split()
RELATED = 'وسلقيته فتيبيه تيبيه تأبيه جعبيته'.split()
def encode(obj):
    return json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode()
def z(data):
    return gzip.compress(data,compresslevel=9,mtime=0)
def tsv(name):
    with (HERE/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f,delimiter='\t'))
def csvbytes(rows):
    buf=io.StringIO(newline='')
    out=csv.DictWriter(buf,fieldnames=list(rows[0]))
    out.writeheader()
    out.writerows(rows)
    return buf.getvalue().encode('utf-8-sig')
def csvout(path,rows):
    data=csvbytes(rows)
    path.write_bytes(z(data) if path.suffix=='.gz' else data)
def path_to(work,p,n):
    return f'{URL}?work={work}&passage={p}&token={work}.w{n:08}'
def screen(r,s):
    """Classify one code point difference or an adjacent exchange, preserving hamza."""
    if r==s or abs(len(r)-len(s))>1:return ''
    j=0
    while j<min(len(r),len(s)) and r[j]==s[j]:j+=1
    if len(r)==len(s):
        if r[j+1:]==s[j+1:]:return 'substitution'
        if r[j:j+2]==s[j:j+2][::-1] and r[j+2:]==s[j+2:]:return 'transposition'
    elif len(r)>len(s) and r[j+1:]==s[j:]:return 'deletion'
    elif len(r)<len(s) and r[j:]==s[j+1:]:return 'insertion'
    return ''

def assemble(history,scratch,source,out):
    base=history/'L03.44'
    sys.path.insert(0,str((history/'L03.1').resolve()))
    from compare import WORK, SOURCE, physical_lines, ARABIC
    check(digest((base/'checksums.json').read_bytes())==json.loads((HERE/'history.json').read_bytes())['44'],'Parent')
    pins=json.loads((base/'checksums.json').read_bytes())
    for f in pins:check(digest((base/f).read_bytes())==pins[f],f)
    prior=previous_holds(history)
    rows={t['ordinal']:t for t in load(scratch/'targets.gz')}
    full=load(scratch/'text.gz')
    lines=physical_lines(source)
    starts=[p[3]for p in full]
    check(list(rows)==list(prior) and len(rows)==8668 and len(full)==132076,'Source census')
    check([r['surface']for r in read(base/'next-100.csv')[:5]]==MAIN,'First five')
    sources=json.loads((HERE/'sources.json').read_bytes())
    out.mkdir(exist_ok=True,parents=True)
    def locate(n):
        p=bisect_right(starts,n)-1
        ln,page,article,start,body=full[p]
        words=body.split()
        j=n-start
        check(0<=j<len(words),n)
        return p,ln,article,words,j
    def raw(n):
        p,ln,article,words,j=locate(n)
        k=0
        for line in range(ln,min(len(lines),ln+500)):
            for match in ARABIC.finditer(lines[line]):
                check(match[0]==words[k],(n,line,words[k],match[0]))
                if k==j:return line,match.start(),lines[line]
                k+=1
        raise ValueError(n)
    def citation(n,m,width=1):
        p,line,a,ws,j=locate(m)
        w=' '.join(ws[j:j+width])
        ctx=' '.join(ws[max(0,j-8):j]+['‹'+w+'›']+ws[j+width:j+width+9])
        return dict(ordinal=n,other_ordinal=m,matched=w,article=a,passage=p,line=line,context=ctx,reader=path_to(WORK,p,m))
    pairs=defaultdict(list)
    totals={}
    for file,kind in [('all-matches.csv.gz','flanked'),('edge-matches.csv.gz','edge'),('boundaries.csv','boundary')]:
        table=read(base/file)if file.endswith('.csv')else gzrows(base/file)
        count=0
        for x in table:
            n=int(x['ordinal']);m=int(x['other_ordinal'])
            if n not in rows:continue
            t=rows[n]
            check(x['surface']==t['surface'],n)
            if kind=='boundary':
                check(x['matched'].replace(' ','')==t['surface'],n)
                op='space'
            else:
                op=screen(t['surface'],x['matched'])
                if not op:continue
            p,ln,a,ws,j=locate(m)
            width=len(x['matched'].split())
            y=citation(n,m,width)
            check(y['matched']==x['matched']and y['reader']==x['reader']and a==x['article']and p!=t['passage'],m)
            if kind=='flanked':
                l=len(x['shared_left'].split());r=len(x['shared_right'].split())
            else:l=int(x['left']);r=int(x['right'])
            if l:check(ws[j-l:j]==t['left'].split()[-l:],(n,'left'))
            if r:check(ws[j+width:j+width+r]==t['right'].split()[:r],(n,'right'))
            pairs[n].append(dict(**y,surface=t['surface'],kind=kind,operation=op,left=l,right=r))
            count+=1
        totals[kind]=count
    check(len(pairs)==228 and sum(totals.values())==262,'Comparisons')
    proposals={}
    for item in tsv('readings.tsv'):
        for label in item['ordinals'].split(','):
            n=int(label)
            check(n in rows and item['surface']==rows[n]['surface'] and n not in proposals,n)
            proposals[n]=item
    focus=set(MAIN+RELATED)
    exact={n for n,t in rows.items()if t['surface']in focus}
    check(exact==proposals.keys() and len(exact)==28 and len(exact&pairs.keys())==4,'Complete examples')
    check(sum(w in MAIN for rec in full for w in rec[4].split())==18,'All five across the text')
    checks={int(r['ordinal']):r for r in tsv('review.tsv')}
    check(len(checks)==len(tsv('review.tsv')) and checks.keys()<=pairs.keys()-exact,'Notes')
    targets=sorted(exact|pairs.keys())
    layer=dict(release=EDITION,work=WORK,source=SOURCE,summary=[],readings={},notes={},ids=[])
    positions=[];evidence=[];physical=[];comparison=[];decisions=[]
    by=defaultdict(list)
    for n in targets:
        t=rows[n];old=prior[n];w=t['surface'];rank=t['rank']
        check(old['surface']==w and old['excerpt']==t['excerpt'] and old['rule']=='?'+str(n),n)
        line,offset,text=raw(n)
        physical.append(dict(ordinal=n,surface=w,source_line=line,offset=offset,raw=text))
        item=proposals.get(n) or checks.get(n) or {}
        suggestion=item.get('compare','')
        if suggestion:
            check(w==item['surface']and suggestion in {y['matched']for y in pairs[n]},n)
        if n in proposals:
            method='five' if w in MAIN else 'related'
            for m in map(int,item['anchors'].split(',')):
                if m!=n:evidence.append(citation(n,m))
            fields=[item[k]for k in ('lemma','root_or_key','pos')]
            check(len(set(v.count('@')for v in fields))==1 and all(all(v.split('@'))for v in fields),n)
            layer['readings'][str(n)]=[w,*fields]
        else:
            method=item.get('assessment','contrast')
            fields=['','','']
        anchors=item.get('sources','')
        check(not anchors or all(k in sources for k in anchors.split(',')),n)
        current=item.get('note')
        if not current:
            words='، '.join(dict.fromkeys('«'+y['matched']+'»' for y in pairs[n]))
            current=f'يقابل «{w}» في شاهد آخر {words}. نتيجة بحث آلي في السياق. لم يُحسم إن كان الفرق رواية أو خطأ.'
        mark={'letter':'اشتباه في الرسم','space':'اشتباه في الفصل','caution':'وجه يحتاج مقابلة'}
        if method in mark:current=mark[method]+' بين «'+w+'» و«'+suggestion+'». '+current
        v=str(n)if n in exact else ''
        rule=v or '?'+str(n)
        layer['ids'].append([n,rank,v,rule])
        layer['notes'][rule]=current
        record=dict(rank=rank,ordinal=n,surface=w,decision='Provisional'if v else 'Hold',lemma=fields[0],
                    root_or_key=fields[1],pos=fields[2],note=current,prior_status=t['prior_status'],passage=t['passage'],
                    passage_line=t['passage_line'],page=t['page'],article=t['article'],article_line=t['article_line'],
                    left=t['left'],right=t['right'],variant=v,rule=rule,excerpt=t['excerpt'],parent_reason=old['rule'],
                    tier=method,previous_note=old['note'],focus='proposal'if v else old['focus'],
                    flags=' '.join([method]+(['bracket']if t['bracket']else [])),earlier_audit=old['audit'],
                    token=WORK+f'.w{n:08}',reader=path_to(WORK,t['passage'],n),audit=URL+f'lisan-345.html?token={n}',
                    source_line=line,compare=suggestion,sources=anchors)
        by[rank].append(record)
        positions.append(record)
        decisions.append({k:record[k] for k in 'ordinal surface lemma root_or_key pos focus note flags compare'.split()}|{'method':method})
        comparison.extend(pairs[n])
    coverage=[]
    for rank,group in sorted(by.items()):
        r=group[0];w=r['surface'];k=sum(bool(t['variant'])for t in group)
        check(all(t['surface']==w and t['prior_status']==r['prior_status']for t in group),rank)
        layer['summary'].append([rank,w,r['prior_status'],len(group),k,len(group)-k])
        coverage.append(dict(rank=rank,surface=w,legacy_status=r['prior_status'],positions=len(group),provisional=k,
                             held=len(group)-k,variants=len({tuple(t[c]for c in ('lemma','root_or_key','pos'))for t in group if t['variant']}),
                             audit=URL+f'lisan-345.html?rank={rank}'))
    updated={r['ordinal']:r for r in positions}
    active=[];first={};groups=defaultdict(list)
    for n,t in rows.items():
        if n in exact:continue
        record=updated.get(n,prior[n])
        active.append({k:record[k]for k in 'rank ordinal surface passage passage_line article rule audit'.split()})
        w=t['surface'];groups[prior[n]['focus']].append(w)
        if w in first:first[w]['frequency']+=1
        else:first[w]=dict(surface=w,legacy_status=t['prior_status'],frequency=1,first_ordinal=n,passage=t['passage'],
             passage_source_line=t['passage_line'],article=t['article'],article_line=t['article_line'],example=t['excerpt'],
             reader=path_to(WORK,t['passage'],n))
    oldq=gzrows(base/'next-queue.csv.gz')
    queue=[r for r in oldq if r['surface']not in focus]
    priority=[first[r['surface']]for r in queue]
    check(len(active)==8640 and len(first)==len(queue)==7333 and all(int(q['frequency'])==r['frequency'] and
          int(q['first_ordinal'])==r['first_ordinal']for q,r in zip(queue,priority)),'Open list')
    stats=Counter(t['tier']for t in positions)
    check(stats==dict(five=18,related=10,letter=17,space=8,caution=13,contrast=186),stats)
    selected=[r for r in positions if r['variant']]
    hold=[r for r in positions if not r['variant']]
    suspects=[r for r in hold if r['tier']in ('letter','space')]
    tables={'decisions.csv.gz':decisions,'recovered.csv.gz':selected,'coverage.csv.gz':coverage,
            'reviewed.csv.gz':positions,'suspected.csv':suspects,'comparisons.csv.gz':comparison,
            'evidence.csv':evidence,'source-lines.csv.gz':physical,'active-holds.csv.gz':active,
            'hold-groups.csv':[dict(focus=k,positions=len(v),spellings=len(set(v)))for k,v in sorted(groups.items(),key=lambda x:-len(x[1]))],
            'next-queue.csv.gz':queue,'next-100.csv':priority[:100],
            'remaining-top-100.csv':sorted(first.values(),key=lambda t:(-t['frequency'],t['first_ordinal']))[:100]}
    for f,records in tables.items():csvout(out/f,records)
    reader=encode(layer)
    (out/'reader.json.gz').write_bytes(z(reader))
    keys=[k for k in positions[0]if k not in ('surface','decision','lemma','root_or_key','pos','note','prior_status','token','reader','audit')]
    details=dict(**layer,fields=keys,rows=[[r[k]for k in keys]for r in positions],comparisons=comparison,
                 evidence=evidence,sources=sources,main=MAIN,related=RELATED)
    lookup=encode(details)
    (out/'lookup.json.gz.part01').write_bytes(z(lookup))
    summary=dict(release=EDITION,positions=len(positions),forms=len(by),returning=len(positions),new=0,
                 provisional=len(selected),held=len(hold),outside=len(active)-len(hold),screened=len(rows),
                 methods=stats,comparisons=totals,comparison_positions=len({x["ordinal"]for x in comparison}),evidence=len(evidence),
                 proposed_spellings=len(focus),fully_proposed=len(focus),original_gaps_proposed=178554+len(selected),
                 cumulative_selected=178689+len(selected),revisions=135,remaining_blanks=len(active),
                 remaining_spellings=len(first),next_forms=len(queue),next_total=len(active),unseen=0,
                 next_100=sum(t['frequency']for t in priority[:100]),reader_sha256=digest(reader),lookup_sha256=digest(lookup),parts=1)
    (out/'summary.json').write_bytes((json.dumps(summary,indent=2)+'\n').encode())
    print(summary)
if __name__=='__main__':
    assemble(*map(Path,sys.argv[1:]))

