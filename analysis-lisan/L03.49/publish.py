"""Reproduce the L03.49 decisions and spelling comparisons. Never edit the base."""
from collect import *
import io

URL = 'https://habib-ibrahim.github.io/ArabicLiterature/'
EDITION = 'L03.49'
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
def assemble(history,scratch,source,out):
    base=history/'L03.48'
    sys.path.insert(0,str((history/'L03.1').resolve()))
    from compare import WORK, SOURCE, physical_lines, ARABIC
    check(digest((base/'checksums.json').read_bytes())==json.loads((HERE/'history.json').read_bytes())['48'],'Parent')
    pins=json.loads((base/'checksums.json').read_bytes())
    for f in pins:check(digest((base/f).read_bytes())==pins[f],f)
    prior=previous_holds(history)
    rows={t['ordinal']:t for t in load(scratch/'targets.gz')}
    full=load(scratch/'text.gz')
    lines=physical_lines(source)
    starts=[p[3]for p in full]
    check(list(rows)==list(prior) and len(rows)==8069 and len(full)==132076,'Source census')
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
    forms={q['surface']:i for i,q in enumerate(read(base/'next-100.csv'),1)}
    top={n:forms[t['surface']]for n,t in rows.items()if t['surface']in forms}
    targets=sorted(top)
    check(len(top)==198 and len(forms)==100,'Scope')
    decisions=tsv('review.tsv')
    manual={int(t['ordinal']):t for t in decisions}
    check(list(manual)==targets and len(manual)==len(decisions),'Decisions')
    exact={n for n,d in manual.items()if d['lemma']}
    scans={int(t['ordinal']):t for t in tsv('collation.tsv')}
    check(scans.keys()<=top.keys() and len(scans)==len(tsv('collation.tsv'))==198,'Collation')
    pairs=defaultdict(list)
    spell=defaultdict(list)
    for n in targets:spell[rows[n]['surface']].append(n)
    for w,occ in spell.items():
        check(len(occ) in (1,2),'Spelling frequency')
        for n in occ:
            for other in occ:
                if n==other:continue
                y=citation(n,other)
                check(y['matched']==w,n)
                pairs[n].append(dict(**y,surface=w,kind='same_spelling'))
    check(sum(map(len,pairs.values()))==196,'Cross references')
    def closing(line,offset):
        for i in range(line,min(line+130,len(lines))):
            m=re.search(r'PageV([0-9]+)P([0-9]+)',lines[i][offset:] if i==line else lines[i])
            if m:return int(m[1]),int(m[2]),i
        raise ValueError(line)
    layer=dict(release=EDITION,work=WORK,source=SOURCE,summary=[],readings={},notes={},ids=[])
    positions=[];evidence=[];physical=[];comparison=[]
    by=defaultdict(list)
    for n in targets:
        t=rows[n];old=prior[n];w=t['surface'];rank=t['rank']
        check(old['surface']==w and old['excerpt']==t['excerpt'] and old['rule']=='?'+str(n),n)
        line,offset,text=raw(n)
        vol,pg,end=closing(line,offset)
        physical.append(dict(ordinal=n,surface=w,source_line=line,offset=offset,raw=text,volume=vol,page_end=pg,marker_line=end))
        item=manual[n];img=scans.get(n,{})
        method='priority'
        suggestion=item['check_reading']or img.get('parallel','')
        check(w==item['surface'] and (not suggestion or suggestion in {y['matched']for y in pairs[n]}),n)
        if img:
            check((vol,pg,method,w)==(int(img['volume']),int(img['print_page']),img['group'],img['surface']),('Marker',n,vol,pg))
            link=f'https://archive.org/details/FP10576/{vol:02}_{10575+vol}/page/n{pg-1}/mode/1up'
            check(int(img['leaf'])==pg-1 and img['scan']==link and img['crop_file']==f'lines/{n}.png',n)
            status=img['assessment']
            check((n in (1462811,1649293,1660137,2712590))==(status=='extra'),n)
            check(status in {'retained','different','extra','faint'},n)
            check((status!='retained'or img['print_reading']==w)and(status!='different'or img['print_reading'] not in ('',w)),n)
            check(bool(img['print_reading'])==(status!='extra') and (status!='extra' or t['bracket'] or n==1660137),n)
            check(status=='retained' or n not in exact,n)
            png=(HERE/img['crop_file']).read_bytes()
            check(digest(png)==img['crop_sha256'] and png[:8]==bytes.fromhex('89504e470d0a1a0a'),n)
            check(re.fullmatch('[a-f0-9]{64}',img['page_sha256']),n)
            for off,axis in [(16,'width'),(20,'height')]:
                length=int.from_bytes(png[off:off+4],'big')
                start=int(img['x' if off==16 else 'y'])
                check(0<=start and length==int(img['crop_'+axis])>0 and start+length<=int(img[axis]),n)
        fields=[item[k]for k in ('lemma','root_or_key','pos')]
        if n in exact:
            check(len(set(v.count('@')for v in fields))==1 and all(all(v.split('@'))for v in fields),n)
            check(not item['check_reading']and method=='priority',n)
            layer['readings'][str(n)]=[w,*fields]
        else:check(not any(fields),n)
        anchors=item['sources']
        check(not anchors or all(k in sources for k in anchors.split(',')),n)
        current=item['note']
        check(len(current)>=30 and current!=old['note'],n)
        if item['check_reading']:
            current='للمقابلة في الطبعة «'+w+'» و«'+suggestion+'». '+current
        p=t['passage']
        context=[]
        if t['heading']:context.append(t['heading'])
        elif len(t['left'].split())<8 and p:context.append('… '+' '.join(full[p-1][-1].split()[-16:]))
        if len(t['right'].split())<8 and p+1<len(full) and not t['following']:context.append(' '.join(full[p+1][-1].split()[:16])+' …')
        category='analysis' if n in exact else 'open'
        v=str(n)if n in exact else ''
        rule=v or '?'+str(n)
        layer['ids'].append([n,rank,v,rule])
        layer['notes'][rule]=current
        record=dict(rank=rank,ordinal=n,surface=w,decision='Provisional'if v else 'Hold',lemma=fields[0],
                    root_or_key=fields[1],pos=fields[2],note=current,prior_status=t['prior_status'],passage=t['passage'],
                    passage_line=t['passage_line'],page=t['page'],article=t['article'],article_line=t['article_line'],
                    left=t['left'],right=t['right'],variant=v,rule=rule,excerpt=t['excerpt'],parent_reason=old['rule'],
                    tier=method,previous_note=old['note'],focus='proposal'if v else old['focus'],
                    flags=' '.join([method,category]+([img['assessment']]if img else [])+(['bracket']if t['bracket']else [])),earlier_audit=old['audit'],
                    token=WORK+f'.w{n:08}',reader=path_to(WORK,t['passage'],n),audit=URL+f'lisan-349.html?token={n}',
                    source_line=line,compare=suggestion,sources=anchors,queue_rank=top.get(n,''),outcome=category,
                    volume=vol,page_end=pg,scan=img.get('scan',''),print_reading=img.get('print_reading',''),
                    assessment=img.get('assessment',''),
                    target_scan=f'https://archive.org/details/FP10576/{vol:02}_{10575+vol}/page/n{pg-1}/mode/1up' if category=='missing' else '',
                    adjacent=' | '.join(context),crop_file=img.get('crop_file',''),
                    line_image=URL+'analysis-lisan/'+EDITION+'/'+img['crop_file'] if img.get('crop_file') else '')
        by[rank].append(record);positions.append(record);comparison.extend(pairs.get(n,[]))
    coverage=[]
    for rank,group in sorted(by.items()):
        r=group[0];w=r['surface'];k=sum(bool(t['variant'])for t in group)
        check(all(t['surface']==w and t['prior_status']==r['prior_status']for t in group),rank)
        layer['summary'].append([rank,w,r['prior_status'],len(group),k,len(group)-k])
        coverage.append(dict(rank=rank,surface=w,legacy_status=r['prior_status'],positions=len(group),provisional=k,
                             held=len(group)-k,variants=len({tuple(t[c]for c in ('lemma','root_or_key','pos'))for t in group if t['variant']}),
                             audit=URL+f'lisan-349.html?rank={rank}'))
    updated={r['ordinal']:r for r in positions}
    active=[];first={};groups=defaultdict(list)
    for n,t in rows.items():
        if n in exact:continue
        record=updated.get(n,prior[n])
        active.append({k:record[k]for k in 'rank ordinal surface passage passage_line article rule audit'.split()})
        w=t['surface'];groups[record['focus']].append(w)
        if w in first:first[w]['frequency']+=1
        else:first[w]=dict(surface=w,legacy_status=t['prior_status'],frequency=1,first_ordinal=n,passage=t['passage'],
             passage_source_line=t['passage_line'],article=t['article'],article_line=t['article_line'],example=t['excerpt'],
             reader=path_to(WORK,t['passage'],n))
    oldq=gzrows(base/'next-queue.csv.gz')
    touched={t['surface']for t in positions}
    order=sorted([r['surface']for r in oldq if r['surface']in first],key=lambda w:w in touched)
    priority=[first[w] for w in order]
    queue=[{k:t[k]for k in ('surface','frequency','first_ordinal')}for t in priority]
    check(len(active)==8069-len(exact) and len(first)==len(queue)and sum(t['frequency']for t in queue)==len(active),'Active')
    stats=Counter(t['tier']for t in positions)
    check(stats==dict(priority=198),stats)
    selected=[r for r in positions if r['variant']]
    hold=[r for r in positions if not r['variant']]
    collated=[r for r in positions if r['scan']]
    scanned=[r for r in positions if r['scan']]
    uncertain=[r for r in collated if r['assessment'] in ('faint',)]
    # Anchor the missing clause to the preceding word. It has no new token ID.
    neighbours=[]
    for owner,n,w,reading,action in [
            (1663842,1663843,'عير','حزق عير','Omission after anchor'),
            (1695583,1695585,'الإراقه','الإراقة','Spelling'),
            (1695583,1695586,'والهراقه','والهراقة','Spelling'),
            (2606511,2606517,'حقوه','','Extra bracketed token')]:
        p,_,a,words,j=locate(n)
        line,offset,text=raw(n)
        vol,pg,end=closing(line,offset)
        t=updated[owner]
        check(n not in top and words[j]==w and (p,vol,pg)==(t['passage'],t['volume'],t['page_end']),n)
        if n==2606517:check(words[j-1:j+2]==['حقوه','حقوه','عن'] and text[offset-1:offset+5]=='[حقوه]',n)
        if n==1663843:check(words[j-1:j+2]==['حزق','عير','قد'],n)
        neighbours.append(dict(ordinal=n,surface=w,print_reading=reading,owner_ordinal=owner,owner_surface=t['surface'],
            volume=vol,print_page=pg,passage=p,source_line=line,offset=offset,raw=text,scan=t['scan'],line_image=t['line_image'],
            reader=path_to(WORK,p,n),audit=t['audit'],action=action))
    # Additional contextual evidence outside this batch, including parallels in other entries.
    for rank,m,width in [(3,1292318,3),(8,1704770,2),(9,2490804,3),(12,1745093,2),(25,1663867,3),
                         (25,1663889,3),(31,2811298,5),(45,716091,5),(45,722555,3),(48,445203,4),
                         (49,2884609,2),(52,2047969,2),(61,1076442,4),(61,1372227,4),(63,2309301,6),(65,2351036,2)]:
        for n in targets:
            if top[n]==rank:evidence.append(citation(n,m,width))
    for n,m,width in [(1271635,1271651,1),(1466738,1466723,3),(2187949,2187959,3),(2446571,2446665,3),
                      (2446571,2446670,4),(2642734,2642730,4),(2689386,2689349,3),(2247851,2247863,3)]:
        check(n in top and m not in top,n)
        evidence.append(citation(n,m,width))
    totals=Counter(x['kind']for x in comparison)
    tables={'context-differences.csv':neighbours,'decisions.csv.gz':decisions,'recovered.csv.gz':selected,'coverage.csv.gz':coverage,
            'reviewed.csv.gz':positions,'comparisons.csv.gz':comparison,
            'collation.csv':collated,'uncertain.csv':uncertain,
            'differences.csv':[r for r in collated if r['assessment']in ('different','extra')],
            'retained.csv':[r for r in collated if r['assessment']=='retained'],
            'priority.csv.gz':[r for r in positions if r['queue_rank']],
            'held.csv.gz':hold,'source-lines.csv.gz':physical,'active-holds.csv.gz':active,
            'hold-groups.csv':[dict(focus=k,positions=len(v),spellings=len(set(v)))for k,v in sorted(groups.items(),key=lambda x:-len(x[1]))],
            'next-queue.csv.gz':queue,'next-100.csv':priority[:100],
            'remaining-top-100.csv':sorted(first.values(),key=lambda t:(-t['frequency'],t['first_ordinal']))[:100]}
    for f,records in tables.items():
        if records:csvout(out/f,records)
        else:
            check(f=='uncertain.csv',f)
            (out/f).write_bytes(','.join(positions[0]).encode('utf-8-sig')+bytes((13,10)))
    reader=encode(layer)
    (out/'reader.json.gz').write_bytes(z(reader))
    keys=[k for k in positions[0]if k not in ('surface','decision','lemma','root_or_key','pos','note','prior_status','token','reader','audit')]
    details=dict(**layer,fields=keys,rows=[[r[k]for k in keys]for r in positions],comparisons=comparison,
                 evidence=evidence,sources=sources,context_flags=neighbours,
                 main=['بأعنقك','فرياض','وبذا','سنوان','حزق','أهريق','سدوم','اطنائي'],related=[])
    lookup=encode(details)
    (out/'lookup.json.gz.part01').write_bytes(z(lookup))
    summary=dict(release=EDITION,positions=len(positions),forms=len(by),returning=len(positions),new=0,
                 provisional=len(selected),held=len(hold),outside=len(rows)-len(positions),screened=len(rows),
                 methods=stats,comparisons=totals,comparison_positions=sum(bool(v)for v in pairs.values()),neighbour_flags=len(neighbours),context_witnesses=len(evidence),printed=len(scanned),
                 printed_pages=len({r['scan']for r in scanned}),printing=Counter(r['assessment']for r in collated),
                 line_images=len(scanned),uncertain=len(uncertain),priority_positions=len(top),priority_provisional=len(top.keys()&exact),
                 scanned_priorities=len(scans),scanned_forms=len({r["surface"]for r in scanned}),unique_crops=len({t["crop_sha256"]for t in scans.values()}),proposed_spellings=len({r['surface']for r in selected}),
                 fully_proposed=len(touched-first.keys()),original_gaps_proposed=179153+len(selected),
                 cumulative_selected=179288+len(selected),revisions=135,remaining_blanks=len(active),
                 remaining_spellings=len(first),next_forms=len(queue),next_total=len(active),unseen=0,
                 next_100=sum(t['frequency']for t in priority[:100]),reader_sha256=digest(reader),lookup_sha256=digest(lookup),parts=1)
    (out/'summary.json').write_bytes((json.dumps(summary,indent=2)+'\n').encode())
    check(Counter(t["surface"]for t in positions)=={t['surface']:int(t['frequency'])for t in read(base/'next-100.csv')},'Priority frequencies')
    check(len(scans)==len(targets)==198 and summary["printed_pages"]==127 and summary["unique_crops"]==158,'Facsimiles')
    print(summary)
if __name__=='__main__':
    assemble(*map(Path,sys.argv[1:]))

