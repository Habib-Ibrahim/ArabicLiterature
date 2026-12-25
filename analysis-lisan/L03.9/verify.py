"""Verify the L03.9 package offline and regenerate the CSV exports."""
from publish import *


def verify(rebuilt=None,output=None,offline=None,ledger=None):
    checks=json.loads((HERE/'checksums.json').read_bytes())
    for name,value in checks.items():
        check(Path(name).name==name and digest((HERE/name).read_bytes())==value,'Checksum '+name)
        if rebuilt and name!='controls.csv' and name.endswith(('.csv','.json','.gz')):
            a,b=(p.joinpath(name).read_bytes() for p in (HERE,rebuilt))
            if name.endswith('.gz'):
                a,b=gzip.decompress(a),gzip.decompress(b)
            check(a==b,'Rebuild '+name)
    stats=json.loads((HERE/'summary.json').read_bytes())
    payload={}
    for name in ('lookup','reader'):
        data=gzip.decompress((HERE/(name+'.json.gz')).read_bytes())
        check(digest(data)==stats[name+'_sha256'],'Reader digest')
        payload[name]=json.loads(data)
    full=payload['lookup']
    check(full['fields']==META and len(full['rows'])==1908,'Rows')
    lookup={x[0]:x for x in full['summary']}
    seen=set()
    original=[]
    prev=0
    for row in full['rows']:
        vals=dict(zip(META,row,strict=True))
        n=vals['ordinal']
        i,w,status,*_=lookup[vals['rank']]
        check(prev<n<=2908903 and 0<=vals['passage']<132076 and status in ('ambiguous','unresolved_candidate'),'Invalid row')
        prev=n
        seen.add(n)
        token=WORK+f'.w{n:08d}'
        original.append(dict(rank=str(i),ordinal=str(n),token=token,passage=str(vals['passage']),
            passage_line=str(vals['passage_line']),page=vals['page'],article=vals['article'],
            article_line=str(vals['article_line']),surface=w,prior_status=status,
            left=vals['left'],right=vals['right'],previous_if_initial=vals['previous_if_initial'],
            next_if_final=vals['next_if_final'],preceding_source_line_end=vals['preceding_source_line_end'],
            parallel='' if n in CANDIDATES else vals['parallel'],reader=SITE+f'?work={WORK}&passage='+str(vals['passage'])+'&token='+token,
            excerpt=vals['excerpt'],parent_reason=vals['parent_reason'],
            prior_passage_end=vals['prior_passage_end'],following_passage_start=vals['following_passage_start'],
            headings_before=vals['headings_before'],headings_after=vals['headings_after']))
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=700),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==119,'Heading totals')
    check(any(r['ordinal']=='1795243' and '189017 ### $ حمك:' in r['headings_after'] for r in original),'Heading boundary')
    import io
    buf=io.StringIO(newline='')
    writer=csv.DictWriter(buf,fieldnames=list(original[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(original)
    check(digest(buf.getvalue().encode('utf-8-sig'))==CONTEXT,'Source contexts differ')
    if ledger:
        verify_ledger(original,ledger)
    rows=assess(original)
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==1721 and len(seen-selected)==187,'Decision totals')
    check(len(summary)==208 and len(report)==len(VOCAB)==274,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:108],(108,184,20,164)),('new',summary[108:],(100,1724,1701,23))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-len(selected)==stats['remaining_blanks']==125809,'Blank coverage')
    check(stats['cumulative_added']==59827+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==27,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'L03.1':8,'short':10,'fragment':5,'spelling':4,'gloss':7,'excluded':19},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==4,'Open parallels')
    check(stats['supported_positions']==len(full['support'])==178 and stats['internal_links']==sum(map(len,full['support'].values()))==196,'Internal links')
    review=read(HERE/'reference-review.csv')
    check({int(a['ordinal']) for a in review}==set(CANDIDATES),'References')
    wanted=[r for r in rows if int(r['ordinal'])in CANDIDATES]
    check(all(all(r[k]==v for k,v in a.items())for r,a in zip(wanted,review,strict=True)),'Reference table')
    for file,col,test in [('held','variant',False),('parallels','parallel',True)]:
        actual=read(HERE/(file+'.csv'))
        wanted=[r for r in rows if bool(r[col])==test]
        check(all(all(r[k]==v for k,v in a.items())for r,a in zip(wanted,actual,strict=True)),file)
    for name,total in [('remaining-top-100',stats['all_top_100']),('next-100',stats['next_100_new'])]:
        queue=read(HERE/(name+'.csv'))
        check(len({q['surface']for q in queue})==100 and sum(int(q['frequency'])for q in queue)==total,'Queue '+name)
        if name=='next-100':
            check(not set(q['surface']for q in queue).intersection(x[1]for x in summary),'Repeated spelling')
    examples={421089:'118h', 807188:'210m', 2671052:'302n', 2072077:'346n', 2355816:'416q', 1763200:'469s',
              1763203:'469d', 670681:'553a', 378092:'612m', 2887541:'', 1795243:'642w', 1795057:'',
              1299424:'', 1258854:'666r', 2055954:'670p', 2679483:'675s', 833858:'702', 2824194:'702',
              917054:'706r', 1539197:'706l', 1847869:'712s', 259774:'714c', 1071403:'714c', 1645253:'719l',
              1667378:'', 2706727:'719', 972743:'720d', 1325531:'720', 662414:'724m', 2834510:'724v',
              2230260:'727w', 2668507:'', 2667758:'729r', 683678:'733w', 1228518:'733b', 746293:'735',
              908843:'735w', 749872:'738p', 170459:'', 566836:'747p', 566932:'747', 567058:'747g',
              71410:'751', 2647299:'751m', 705324:'752b', 232869:'755', 441554:'755v', 2416918:'755t',
              2417649:'755m', 2665836:'756n', 1663842:'', 1663933:'758n', 117719:'759l', 965101:'759',
              1131622:'759a', 179073:'765', 288394:'765v', 1700507:'765b', 2407517:'768a', 2408074:'768',
              2408099:'768r', 1988039:'773u', 2087343:'779v', 2245685:'779d', 1904765:'780b', 2163124:'785',
              2670160:'785d', 2573903:'787t', 2888756:'787', 1382210:'788f', 290346:'792', 82605:'798',
              137011:'798n', 2454590:'798a', 2906530:'799a', 251441:'800v', 588204:'800n', 21540:'791',
              122638:'702', 299661:'763', 543652:'702', 627163:'757', 627165:'757', 627184:'757',
              679787:'774', 679798:'774', 837185:'778', 837191:'778', 899494:'774', 906149:'702',
              906192:'702', 946140:'763', 1025813:'', 1052246:'702', 1370583:'', 1478437:'702',
              1524374:'702', 1587465:'774', 1607039:'702', 1890435:'702', 1936011:'702', 1936159:'702',
              2063442:'786', 2093400:'786', 2093451:'786', 2182492:'786', 2182495:'786', 2182645:'786',
              2182656:'786', 2188911:'791', 2188995:'791', 2282731:'702', 2286376:'774', 2287109:'788',
              2291334:'791', 2291370:'791', 2291384:'791', 2439046:'786', 2460893:'774', 2466000:'786',
              2496285:'', 2496286:'', 2710670:'702', 2737922:'791', 2824205:'702', 2872011:'702',
              2872157:'702', 2874898:'774', 2899132:'774'}
    found={int(r['ordinal']):r['variant']for r in rows if int(r['ordinal'])in examples}
    check(examples==found,'Regression '+str(set(examples.items())-set(found.items())))
    controls=read(HERE/'controls.csv')
    check(len(controls)==len(examples) and {int(r['ordinal']):r['variant'] for r in controls}==examples,'Controls')
    actual={int(r['ordinal']):r for r in rows}
    for r in controls:
        at=actual[int(r['ordinal'])]
        check(all(r[k]==at[k] for k in ('surface','passage','variant','rule','decision','audit'))
              and int(r['text_pack'])==int(r['passage'])//32*32 and len(r['text_blob'])==40,'Witness '+r['ordinal'])
    prev=HERE.parent/'L03.8'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.8 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.8')
        for s,q in zip(summary[108:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
    seventh=HERE.parent/'L03.7'
    if (seventh/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((seventh/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.7')
    sixth=HERE.parent/'L03.6'
    if (sixth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((sixth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.6')
    fifth=HERE.parent/'L03.5'
    if (fifth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((fifth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.5')
    fourth=HERE.parent/'L03.4'
    if (fourth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((fourth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.4')
    third=HERE.parent/'L03.3'
    if (third/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((third/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.3')
    second=HERE.parent/'L03.2'
    if (second/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((second/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.2')
    parent=HERE.parent/'L03.1'
    if (parent/'next-100.csv').is_file():
        check(digest((parent/'next-100.csv').read_bytes())==QUEUE,'Parent queue')
        old={r[0]for r in json.loads((parent/'hadith.json').read_bytes())['examples']}
        old.update(json.loads(r)['ordinal'] for r in (parent/'decisions.jsonl').read_bytes().splitlines())
        check(len(old)==9601 and seen.isdisjoint(old),'Overlap with L03.1')
    if output:
        export(rows,output)
    if offline:
        import base64
        site=HERE.parents[1]
        page=(site/'lisan-39.html').read_text('utf8')
        js=(site/'pages-lisan-39.js').read_text('utf8')
        tag='<script src="./pages-lisan-39.js?v=l03-9"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline39="'+data+'";</script>\n<script>'+js+'</script>'
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds and {len(examples)} controls.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.9 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    verify(**vars(p.parse_args()))
