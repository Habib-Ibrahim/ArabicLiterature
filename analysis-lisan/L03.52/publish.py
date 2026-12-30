"""Reproduce the L03.52 decisions and spelling comparisons. Never edit the base."""
from collect import *
import io

URL = 'https://habib-ibrahim.github.io/ArabicLiterature/'
EDITION = 'L03.52'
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
    base=history/'L03.51'
    sys.path.insert(0,str((history/'L03.1').resolve()))
    from compare import WORK, SOURCE, physical_lines, ARABIC
    check(digest((base/'checksums.json').read_bytes())==json.loads((HERE/'history.json').read_bytes())['51'],'Parent')
    pins=json.loads((base/'checksums.json').read_bytes())
    for f in pins:check(digest((base/f).read_bytes())==pins[f],f)
    prior=previous_holds(history)
    rows={t['ordinal']:t for t in load(scratch/'targets.gz')}
    full=load(scratch/'text.gz')
    lines=physical_lines(source)
    starts=[p[3]for p in full]
    check(list(rows)==list(prior) and len(rows)==7551 and len(full)==132076,'Source census')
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
    forms={q['surface']:i for i,q in enumerate(gzrows(base/'next-queue.csv.gz')[:400],1)}
    top={n:forms[t['surface']]for n,t in rows.items()if t['surface']in forms}
    targets=sorted(top)
    check(len(top)==400 and len(forms)==400,'Scope')
    decisions=tsv('review.tsv')
    manual={int(t['ordinal']):t for t in decisions}
    check(list(manual)==targets and len(manual)==len(decisions),'Decisions')
    exact={n for n,d in manual.items()if d['lemma']}
    scans={int(t['ordinal']):t for t in tsv('collation.tsv')}
    check(scans.keys()<=top.keys() and len(scans)==len(tsv('collation.tsv'))==400,'Collation')
    pairs=defaultdict(list)
    # All matches in the complete reader, regardless of earlier analysis status.
    owner_for={rows[n]['surface']:n for n in targets}
    for _,_,_,start,body in full:
        for i,w in enumerate(body.split()):
            n=owner_for.get(w)
            if n and n!=start+i:
                y=citation(n,start+i)
                check(y['matched']==w and start+i not in top,n)
                pairs[n].append(dict(**y,surface=w,kind='same_spelling'))
    check(len(owner_for)==400 and sorted(top.values())==list(range(1,401)),'Priority order')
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
            leaf=pg-1
            link=f'https://archive.org/details/FP10576/{vol:02}_{10575+vol}/page/n{leaf}/mode/1up'
            check(int(img['leaf'])==leaf and img['scan']==link and img['crop_file']==f'lines/{n}.png',n)
            status=img['assessment']
            expected={443439: ('different', 'تقدم'), 452435: ('different', 'ألفاظ'), 522339: ('different', 'عدواء'), 582102: ('faint', 'يغتاط؟'), 594745: ('different', 'يخرج'), 646587: ('different', 'مهرودتين'), 717725: ('different', 'مأخوذ'), 723477: ('faint', 'دقيلا؟'), 750657: ('different', 'قذذ'), 755859: ('different', 'جذع'), 760985: ('different', 'حويرا'), 801882: ('different', 'بتقديم'), 847073: ('different', 'جذع'), 870489: ('different', 'ذعر'), 876735: ('different', 'ظهرا'), 882785: ('different', 'ذقنه'), 893714: ('different', 'ينتج'), 940690: ('different', 'غدتان'), 973443: ('different', 'زائدتان'), 978141: ('different', 'لتأكلني'), 981955: ('different', 'فتح'), 1026072: ('faint', 'أتيقن؟'), 1030460: ('different', 'ظبيا'), 1089024: ('faint', 'ويجيئون؟'), 1126178: ('different', 'وساسه'), 1126672: ('different', 'فعلى'), 1127481: ('different', 'الأزد'), 1135792: ('different', 'مجته'), 1160472: ('faint', 'هههه؟'), 1163045: ('different', 'فيقمح'), 1179698: ('different', 'رواهش'), 1193585: ('different', 'ركايا'), 1223238: ('different', 'يقطع'), 1232523: ('faint', 'دليزاذ؟')}
            check((status,img['print_reading'])==expected.get(n,('retained',w)),n)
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
                    token=WORK+f'.w{n:08}',reader=path_to(WORK,t['passage'],n),audit=URL+f'lisan-352.html?token={n}',
                    source_line=line,compare=suggestion,sources=anchors,queue_rank=top.get(n,''),outcome=category,
                    volume=vol,page_end=pg,scan=img.get('scan',''),print_reading=img.get('print_reading',''),
                    assessment=img.get('assessment',''),
                    target_scan=f'https://archive.org/details/FP10576/{vol:02}_{10575+vol}/page/n{leaf}/mode/1up' if category=='missing' else '',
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
                             audit=URL+f'lisan-352.html?rank={rank}'))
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
    check(len(active)==7551-len(exact) and len(first)==len(queue)and sum(t['frequency']for t in queue)==len(active),'Active')
    stats=Counter(t['tier']for t in positions)
    check(stats==dict(priority=400),stats)
    selected=[r for r in positions if r['variant']]
    hold=[r for r in positions if not r['variant']]
    collated=[r for r in positions if r['scan']]
    scanned=[r for r in positions if r['scan']]
    uncertain=[r for r in collated if r['assessment'] in ('faint',)]
    # Adjacent word IDs stay outside priority counts, even when part of one printed word.
    neighbours=[]
    for owner,n,w,reading,action in [(876735, 876736, 'ر', 'ظهرا', 'Middle fragment'), (876735, 876737, 'ا', 'ظهرا', 'Final fragment')]:
        p,_,a,words,j=locate(n)
        line,offset,text=raw(n)
        vol,pg,end=closing(line,offset)
        t=updated[owner]
        check(n not in top and words[j]==w and (vol,pg)==(t['volume'],t['page_end']),n)
        check(n==owner+len(neighbours)+1 and reading==t['print_reading'],n)
        neighbours.append(dict(ordinal=n,surface=w,print_reading=reading,owner_ordinal=owner,owner_surface=t['surface'],
            volume=vol,print_page=pg,passage=p,source_line=line,offset=offset,raw=text,scan=t['scan'],line_image=t['line_image'],
            reader=path_to(WORK,p,n),audit=t['audit'],action=action))
    # Contextual comparisons are pointers, not independent votes for a lemma.
    index={top[n]:n for n in targets}
    references=defaultdict(list)
    for a,b in [(8, 9), (18, 385), (35, 360), (40, 41), (47, 48), (59, 60), (72, 89), (92, 93), (92, 94), (92, 95), (93, 94), (93, 95), (94, 95), (101, 102), (101, 103), (102, 103), (122, 123), (147, 178), (158, 159), (165, 166), (165, 167), (166, 167), (181, 182), (203, 204), (242, 243), (250, 251), (261, 262), (288, 289), (291, 292), (308, 309), (323, 324), (323, 325), (324, 325), (352, 353), (354, 355), (361, 362), (361, 363), (362, 363), (367, 388), (372, 373), (372, 374), (373, 374), (378, 379)]:
        references[index[a]].append(index[b])
        references[index[b]].append(index[a])
    for rank,m in [(196, 876736), (196, 876737)]:
        references[index[rank]].append(m)
    for n in targets:
        for key in ('note','previous_note'):
            for m in re.findall(r'الموضع ([0-9]+)',prior[n].get(key,'')):
                references[n].append(int(m))
        for m in dict.fromkeys(references[n]):
            if m==n or any(y['other_ordinal']==m for y in pairs[n]):continue
            evidence.append(citation(n,m))
    totals=Counter(x['kind']for x in comparison)
    tables={'context-differences.csv':neighbours,'decisions.csv.gz':decisions,'recovered.csv.gz':selected,'coverage.csv.gz':coverage,
            'reviewed.csv.gz':positions,'comparisons.csv.gz':comparison,'parallels.csv.gz':evidence,
            'collation.csv':collated,'uncertain.csv':uncertain,
            'differences.csv':[r for r in collated if r['assessment']in ('different','extra')],
            'retained.csv':[r for r in collated if r['assessment']=='retained'],
            'priority.csv.gz':sorted(positions,key=lambda t:t['queue_rank']),
            'held.csv.gz':hold,'source-lines.csv.gz':physical,'active-holds.csv.gz':active,
            'hold-groups.csv':[dict(focus=k,positions=len(v),spellings=len(set(v)))for k,v in sorted(groups.items(),key=lambda x:-len(x[1]))],
            'next-queue.csv.gz':queue,'next-400.csv':priority[:400],'next-100.csv':priority[:100],'next-200.csv':priority[:200],
            'remaining-top-100.csv':sorted(first.values(),key=lambda t:(-t['frequency'],t['first_ordinal']))[:100]}
    for f,records in tables.items():
        if records:csvout(out/f,records)
        elif f=='comparisons.csv.gz':
            head='ordinal,other_ordinal,matched,article,passage,line,context,reader,surface,kind'
            (out/f).write_bytes(z((head+chr(13)+chr(10)).encode('utf-8-sig')))
        else:
            check(f=='uncertain.csv',f)
            (out/f).write_bytes(','.join(positions[0]).encode('utf-8-sig')+bytes((13,10)))
    reader=encode(layer)
    (out/'reader.json.gz').write_bytes(z(reader))
    keys=[k for k in positions[0]if k not in ('surface','decision','lemma','root_or_key','pos','note','prior_status','token','reader','audit')]
    details=dict(**layer,fields=keys,rows=[[r[k]for k in keys]for r in positions],comparisons=comparison,
                 evidence=evidence,sources=sources,context_flags=neighbours,
                 main=['فيحة', 'تقجم', 'ألفاط', 'دليزاذ', 'وصطر', 'ظه', 'زكايا', 'دليزاد'],related=[])
    lookup=encode(details)
    (out/'lookup.json.gz.part01').write_bytes(z(lookup))
    summary=dict(release=EDITION,positions=len(positions),forms=len(by),returning=len(positions),new=0,
                 provisional=len(selected),held=len(hold),outside=len(rows)-len(positions),screened=len(rows),
                 methods=stats,comparisons=totals,comparison_positions=sum(bool(v)for v in pairs.values()),neighbour_flags=len(neighbours),context_witnesses=len(evidence),printed=len(scanned),
                 printed_pages=len({r['scan']for r in scanned}),printing=Counter(r['assessment']for r in collated),
                 line_images=len(scanned),uncertain=len(uncertain),priority_positions=len(top),priority_provisional=len(top.keys()&exact),
                 scanned_priorities=len(scans),scanned_forms=len({r["surface"]for r in scanned}),unique_crops=len({t["crop_sha256"]for t in scans.values()}),proposed_spellings=len({r['surface']for r in selected}),
                 fully_proposed=len(touched-first.keys()),original_gaps_proposed=179671+len(selected),
                 cumulative_selected=179806+len(selected),revisions=135,remaining_blanks=len(active),
                 remaining_spellings=len(first),next_forms=len(queue),next_total=len(active),unseen=0,
                 next_400=sum(t['frequency']for t in priority[:400]),next_200=sum(t['frequency']for t in priority[:200]),next_100=sum(t['frequency']for t in priority[:100]),reader_sha256=digest(reader),lookup_sha256=digest(lookup),parts=1)
    (out/'summary.json').write_bytes((json.dumps(summary,indent=2)+'\n').encode())
    check(Counter(t["surface"]for t in positions)=={t['surface']:int(t['frequency'])for t in gzrows(base/'next-queue.csv.gz')[:400]},'Priority frequencies')
    check(len(scans)==len(targets)==400 and summary["printed_pages"]==343 and summary["unique_crops"]==378,'Facsimiles')
    print(summary)
if __name__=='__main__':
    assemble(*map(Path,sys.argv[1:]))

