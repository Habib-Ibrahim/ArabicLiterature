"""Verify the L03.27 package offline and regenerate the CSV exports."""
from publish import *
from references import INHERITED,verify_ledger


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
    check(full['fields']==META and len(full['rows'])==1298,'Rows')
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
            parallel=INHERITED.get(n,'') if n in CANDIDATES else vals['parallel'],reader=SITE+f'?work={WORK}&passage='+str(vals['passage'])+'&token='+token,
            excerpt=vals['excerpt'],parent_reason=vals['parent_reason'],
            prior_passage_end=vals['prior_passage_end'],following_passage_start=vals['following_passage_start'],
            headings_before=vals['headings_before'],headings_after=vals['headings_after']))
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=2500),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==133,'Heading totals')
    check(any(r['ordinal']=='2204959' and '231986 ### $ صذم:' in r['headings_before'] and r['headings_before'].endswith('ولا') and r['excerpt']=='يقال ‹سدوم›' for r in original),'Heading boundary')
    import io
    buf=io.StringIO(newline='')
    writer=csv.DictWriter(buf,fieldnames=list(original[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(original)
    check(digest(buf.getvalue().encode('utf-8-sig'))==CONTEXT,'Source contexts differ')
    if ledger:
        verify_ledger(original,ledger)
    rows=assess(original)
    items=read(HERE/'citation-contexts.csv')
    check(list(items[0])==CITATION_FIELDS and [list(r.values()) for r in items]==citation_contexts(rows),'Citation table')
    by_id={int(r['ordinal']):r for r in rows}
    check([n for n,r in by_id.items() if r['parallel']]==[754894,1160162,1272708,1370583,1650192,2751974,2752042],'Direct quotations')
    check([n for n,r in by_id.items() if r['reference_basis']=='reading']==[2729451,2752086],'Reading reports')
    check([n for n,r in by_id.items() if r['reference_basis']=='gloss']==[1769959,2752069],'Explanations')
    check(len(items)==86 and len([t for t in items if t['role']=='other'])==56,'Comparison table')
    def variants(word):
        return [r['variant'] for r in rows if r['surface']==word]
    check(variants('الصيدن')==['2553r','2553','2553','2553','2553m','2553','2553','2553s'],'Animal, king and stones')
    check(variants('والصيدن')==['2581','2581s','2581','2581n','2581p','2581n','2581n','2581m'],'Conjunction and multiple senses')
    check(variants('خفان')==['2575','2575p','2575p','2575','2575','2575','2575','2575p'],'Dual or place')
    check(variants('الزئبق')==['2594']*6+['','2594'],'Perfume passage')
    check(variants('وقرىء')==['2542']*8 and all(not r['parallel'] and r['reference_basis']=='excluded' for r in rows if r['surface']=='وقرىء'),'Reports introducing readings')
    check({n for n,r in by_id.items() if r['parent_reason'] and r['variant']}==
          {206671,848088,1069005,1218272,1255103,1481852,1800704,1970748,2724911},'New proposals for earlier holds')
    split=by_id[648716]
    check(not split['variant'] and not split['left'] and not split['right'] and split['previous_if_initial'].endswith(' آ')
          and split['next_if_final'].startswith('نت '),'Broken verse')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==801 and len(seen-selected)==497,'Decision totals')
    check(len(summary)==416 and len(report)==len(VOCAB)==174,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:316],(316,498,9,489)),('new',summary[316:],(100,800,792,8))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-1115-1087-1011-990-972-883-866-865-827-784-792-790-len(selected)==stats['remaining_blanks']==107261,'Blank coverage')
    check(stats['cumulative_added']==79295+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==7,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'short':5,'fragment':1,'reading':2,'excluded':19,'gloss':2,'L03.1':1},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==2,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Open':2,'Different':3,'Same':2},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==29,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1217 and stats['internal_links']==sum(map(len,full['support'].values()))==2514,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    check([n for n,r in by_id.items() if r['comparison']=='Different']==[1650192,2751974,2752042],'Silk tag differences')
    for n in (1650192,2751974,2752042):
        diff=by_id[n]
        check(diff['parallel']=='76:21:3' and diff['lemma']==diff['ledger_lemma'] and diff['root_or_key']==diff['ledger_root']
              and (diff['pos'],diff['ledger_pos'])==('noun','ismadah'),'Preserve distinct POS labels')
    check(all(str(n) in full['support'] for n,r in by_id.items() if not r['parent_reason'] or r['variant']),'Links for new and revisited proposals')
    check(sum('|' in r['parallel'] for r in rows)==1,'Multiple references')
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
    examples={206671: '2313r',
 264184: '',
 300018: '',
 312729: '',
 383166: '',
 551653: '',
 551654: '',
 551655: '',
 621497: '',
 624542: '',
 716144: '',
 754894: '',
 779509: '2501b',
 779684: '2501',
 779699: '2501',
 792139: '2502',
 792171: '2502n',
 792196: '2502v',
 792203: '2502',
 792224: '2502k',
 792239: '',
 792242: '2502v',
 792299: '2502v',
 792408: '2503',
 792494: '2503',
 793304: '2504',
 810194: '2505',
 816628: '2506',
 822466: '2507',
 825146: '2508',
 826041: '2509',
 834701: '2510',
 837557: '2511',
 848088: '2098r',
 863782: '2513',
 870704: '2514',
 873027: '',
 888819: '2516',
 891061: '2517',
 894193: '2518',
 895190: '2519',
 895478: '2519n',
 903353: '2520',
 916240: '2521',
 916529: '2522',
 916588: '2521k',
 923427: '2523',
 924475: '2524',
 925377: '2525',
 925951: '2525t',
 925961: '2525c',
 926383: '2525z',
 926417: '2525d',
 926466: '',
 926467: '',
 926688: '2525p',
 930723: '2519t',
 934158: '2526',
 937031: '2527',
 954376: '2529',
 955440: '2530',
 958265: '2531',
 960323: '2532',
 960392: '2532a',
 960423: '2532p',
 972159: '2533',
 980880: '2534',
 980949: '',
 991352: '2516b',
 1016959: '2535',
 1017002: '',
 1021537: '',
 1038441: '2537',
 1040538: '2538',
 1042267: '2539',
 1052445: '2540',
 1053219: '2541',
 1065957: '2542',
 1069005: '1964r',
 1069062: '2539',
 1069069: '2539',
 1069079: '2539',
 1076610: '2543',
 1077919: '2528g',
 1111583: '2544',
 1112269: '2545p',
 1112935: '2546',
 1114349: '2547',
 1114520: '2547a',
 1114564: '2547b',
 1116406: '2548',
 1123072: '',
 1123076: '',
 1123104: '',
 1123109: '',
 1123123: '',
 1132427: '2549',
 1133692: '2550',
 1149680: '2551',
 1160162: '2543',
 1160215: '2543',
 1160367: '2543',
 1160373: '2543',
 1160511: '2543a',
 1160590: '2543',
 1168330: '2552',
 1178807: '2553r',
 1180935: '2554',
 1181518: '2555a',
 1190609: '2505',
 1202353: '2556',
 1204864: '2557',
 1205430: '2509c',
 1213340: '2558',
 1217181: '2559',
 1218272: '2136r',
 1218376: '',
 1218382: '',
 1255103: '2313r',
 1263485: '2560',
 1263577: '2560n',
 1272708: '2528',
 1274512: '2561',
 1279319: '2539',
 1281096: '2562',
 1295953: '2563',
 1308914: '2564',
 1319594: '2565',
 1341406: '2566',
 1343560: '2567',
 1345078: '2505',
 1352687: '2542',
 1364424: '2568',
 1364790: '2569w',
 1366036: '2568',
 1366101: '2568',
 1370583: '',
 1379927: '2570',
 1391065: '2503',
 1401197: '',
 1405645: '2571',
 1412876: '2505',
 1431233: '2572',
 1437644: '2573',
 1449770: '2536',
 1450226: '2536a',
 1450277: '2536a',
 1450608: '2536',
 1450857: '2536',
 1450935: '2536',
 1454569: '2574',
 1457477: '2575',
 1462728: '2505',
 1462731: '2505',
 1478936: '2576',
 1481546: '2577',
 1481852: '2082r',
 1490750: '2578a',
 1490771: '2578',
 1492767: '2536',
 1506316: '2579',
 1521262: '2580',
 1524278: '2504',
 1531990: '2510t',
 1550720: '2575p',
 1554928: '2581',
 1562954: '2529m',
 1564504: '2582',
 1566244: '2583',
 1566253: '2583',
 1566265: '2583',
 1566271: '2583',
 1566326: '2583g',
 1566331: '2583',
 1566334: '2583',
 1566395: '2583t',
 1569417: '2508n',
 1579545: '2539',
 1603349: '',
 1607445: '2504',
 1607473: '2504',
 1607512: '2504',
 1607547: '2504',
 1613912: '2584',
 1618050: '2585',
 1630234: '2586p',
 1630337: '2586',
 1645792: '2503',
 1650192: '2544',
 1660906: '2587',
 1673662: '2588',
 1673736: '2588n',
 1677591: '2589',
 1677633: '2589n',
 1677800: '2589',
 1679168: '2590',
 1681050: '2589v',
 1681051: '2589v',
 1684253: '2591',
 1686250: '2592',
 1688452: '2518',
 1689009: '2593',
 1691607: '2570a',
 1696319: '2594',
 1697501: '2595',
 1700423: '2594',
 1700448: '2594',
 1700460: '2594',
 1700493: '2594',
 1700594: '2594',
 1715954: '2518t',
 1715973: '2518t',
 1716071: '2518t',
 1716248: '2518',
 1719368: '2501',
 1723122: '2507d',
 1736717: '2596',
 1736933: '2597',
 1737152: '2597p',
 1737496: '2556a',
 1740126: '2598',
 1744226: '2505',
 1752162: '2522v',
 1752761: '2599',
 1753753: '',
 1760387: '2568',
 1764588: '2589n',
 1764594: '2589',
 1765425: '2589n',
 1769927: '2544',
 1769959: '2544',
 1772124: '2600',
 1790377: '2504',
 1794543: '2501',
 1800704: '1052r',
 1805870: '2533',
 1805882: '2533',
 1805953: '2533',
 1805961: '2533',
 1848996: '2503a',
 1877061: '2598',
 1886415: '',
 1886425: '',
 1904098: '2554a',
 1904263: '2554b',
 1908121: '2518',
 1908465: '2518',
 1952434: '2579p',
 1957342: '2521c',
 1966326: '2581s',
 1970748: '1964r',
 1971285: '2548s',
 1987464: '2571h',
 1987802: '2555a',
 1987833: '2555',
 1987891: '2555',
 1988068: '2555b',
 1988078: '2555b',
 1988141: '2555a',
 1988162: '2555c',
 2021863: '2542',
 2038006: '2575p',
 2056880: '2575',
 2078923: '2598',
 2110551: '2503',
 2110687: '2503',
 2128511: '2524a',
 2128953: '2524p',
 2130750: '2569',
 2137737: '2533',
 2144692: '2568',
 2190165: '2542',
 2190331: '2598',
 2213983: '2564v',
 2221894: '2531a',
 2227955: '2571v',
 2228103: '2571n',
 2252011: '2542',
 2260735: '2575',
 2279694: '2505',
 2304410: '2575',
 2353930: '2568',
 2361720: '2568',
 2369915: '2501',
 2370602: '2575',
 2398777: '2501',
 2406650: '2542',
 2408205: '2538p',
 2408872: '',
 2412384: '2553',
 2412395: '2553',
 2412409: '2553',
 2412425: '2581',
 2412436: '2581n',
 2412449: '2581p',
 2412481: '2581n',
 2412486: '2581n',
 2412495: '2581m',
 2412509: '2553m',
 2412525: '',
 2412545: '2553',
 2412573: '2553',
 2412627: '2553s',
 2413100: '2533',
 2425122: '2515r',
 2425123: '',
 2440814: '2503',
 2443849: '2568',
 2449057: '',
 2452836: '',
 2473772: '',
 2473797: '2556',
 2473831: '2556',
 2473836: '2556',
 2473843: '2556',
 2473847: '2556',
 2484907: '2545',
 2512751: '',
 2520065: '2600',
 2520327: '2600',
 2520402: '2600',
 2523378: '2600',
 2523391: '2600',
 2523473: '2600',
 2523529: '2600',
 2606488: '',
 2606962: '2539',
 2620974: '',
 2621199: '',
 2630672: '',
 2643722: '2504',
 2646448: '2575p',
 2671274: '2594',
 2677014: '2580n',
 2677138: '2580b',
 2724829: '2539',
 2724911: '1964r',
 2727281: '2543',
 2729451: '',
 2751974: '2544',
 2752042: '2544',
 2752069: '2544',
 2752086: '2544',
 2767235: '2501',
 2790062: '2515',
 2803774: '',
 2849699: '2512',
 2856611: '2598',
 2872360: '2542',
 2873175: '2542',
 2893863: '2598',
 2893865: '2598',
 2893867: '2598'}
    unrestricted=[r['surface'] for r in read(HERE/'remaining-top-100.csv')]
    fresh=[r['surface'] for r in read(HERE/'next-100.csv')]
    check(unrestricted[0]=='صفر' and fresh==unrestricted[1:]+['الهجيم'],'Avoid counting older holds twice')
    check(set(examples.values())==set(VOCAB)|{""},"Missing variant control")
    found={int(r['ordinal']):r['variant']for r in rows if int(r['ordinal'])in examples}
    check(examples==found,'Regression '+str(set(examples.items())-set(found.items())))
    controls=read(HERE/'controls.csv')
    check(len(controls)==len(rows) and {int(r['ordinal']) for r in controls}==seen,'Controls')
    actual={int(r['ordinal']):r for r in rows}
    for r in controls:
        at=actual[int(r['ordinal'])]
        check(all(r[k]==at[k] for k in ('surface','passage','variant','rule','decision','audit'))
              and int(r['text_pack'])==int(r['passage'])//32*32 and len(r['text_blob'])==40,'Witness '+r['ordinal'])
    prev=HERE.parent/'L03.26'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.26 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.26')
        for s,q in zip(summary[316:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
    twentyfifth=HERE.parent/'L03.25'
    if (twentyfifth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((twentyfifth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.25')
    twentyfourth=HERE.parent/'L03.24'
    if (twentyfourth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((twentyfourth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.24')
    twentythird=HERE.parent/'L03.23'
    if (twentythird/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((twentythird/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.23')
    twentysecond=HERE.parent/'L03.22'
    if (twentysecond/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((twentysecond/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.22')
    twentyfirst=HERE.parent/'L03.21'
    if (twentyfirst/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((twentyfirst/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.21')
    twentieth=HERE.parent/'L03.20'
    if (twentieth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((twentieth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.20')
    nineteenth=HERE.parent/'L03.19'
    if (nineteenth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((nineteenth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.19')
    eighteenth=HERE.parent/'L03.18'
    if (eighteenth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((eighteenth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.18')
    seventeenth=HERE.parent/'L03.17'
    if (seventeenth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((seventeenth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.17')
    sixteenth=HERE.parent/'L03.16'
    if (sixteenth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((sixteenth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.16')
    fifteenth=HERE.parent/'L03.15'
    if (fifteenth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((fifteenth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.15')
    fourteenth=HERE.parent/'L03.14'
    if (fourteenth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((fourteenth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.14')
    thirteenth=HERE.parent/'L03.13'
    if (thirteenth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((thirteenth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.13')
    twelfth=HERE.parent/'L03.12'
    if (twelfth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((twelfth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.12')
    eleventh=HERE.parent/'L03.11'
    if (eleventh/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((eleventh/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.11')
    tenth=HERE.parent/'L03.10'
    if (tenth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((tenth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.10')
    ninth=HERE.parent/'L03.9'
    if (ninth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((ninth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.9')
    eighth=HERE.parent/'L03.8'
    if (eighth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((eighth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.8')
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
        page=(site/'lisan-327.html').read_text('utf8')
        js=(site/'pages-lisan-327.js').read_text('utf8')
        tag='<script src="./pages-lisan-327.js?v=l03-27"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline327="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.27/citation-contexts.csv'
        check(page.count(csv_link)==1,'Expected the citation table link')
        page=page.replace(csv_link,'data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'citation-contexts.csv').read_bytes()).decode())
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds, {len(examples)} fixed examples and {len(controls):,} witness records.')





# These packs contain supporting passages but no targets in this release.
EVIDENCE_PACKS={512: '5b1e5b67d68f5e5c2bcd7aed74570911d52c7ce8',
 1248: '935a4d84db28faed0d9141d6bd2aef55147df6e6',
 1472: '15cc3e32ac3a4b278a1899a63db7227bb100b469',
 2176: '488a7491cb0961f9e5eeea4670f11d3166d8ede4',
 2272: '4f2d44f8384965a3a2c6e33af7f37640fbe55bff',
 2368: '545a8c9afc721d504ee21b91385dc1885fe287be',
 2528: 'f2b632e1fa55aa0e2deb625f341bec64bf6e3cf6',
 3136: 'a6e1b6bb1e8c9e4e607eda7b4489d7c80c649507',
 4480: 'f0136f879bf018699cd6a539e6e6cf7d14c699d6',
 4896: 'a48ce7102ada6f981395768eb0123031e0bca74a',
 5632: '9ce83f381f41e3ef25464a83bf36fa7057d1d7af',
 5952: 'ea9de83d747442fbac764d6f2b18caf11c074aa9',
 6368: 'ba9ac3208ae73c2e75a8ebe7d2429b87bad26d2e',
 7136: 'edd7e54efd78f0b2db27b9b0d1901c1b0809f158',
 7168: 'c333441fbe4f66fc1845f91864d3368b7700be74',
 11520: '4675071aab61bd337184bce9dd1010f1b93a65fe',
 14048: 'fa0911d65cc393edefa6ce7042212f99b63fdba5',
 16416: '187800df571745ff9d675ea6e20d932d580668af',
 17376: '84ae195c5229d62f963ad497f9df7994b575dd84',
 17920: '3a92b6471a86aae68486fb4f3907b3d4a01b5a8c',
 18688: 'c1fb2c1b92196e19864ca6f1e4297fed6ec2bc11',
 19840: '5feebcd90b1cf98e8fda6e4976bdb80a4fa6cc2b',
 20832: 'a7cf6b2d5496362ac7d5bedcf969ef04b4638d95',
 21088: 'd7732a77cb770a324cd069eebd78174bce9baeaf',
 21152: '5903cd08264bad8a2fbd26c6702578f87aefcd4a',
 23232: 'aadfbea0de061a898cb3809ffd3a434af85be77f',
 23264: '8ff9001c88120ff818f2783c5f3c84f516a83b81',
 23456: '89df82c6094e9e187be9041db685b240e29b9a78',
 24352: '2287d86e2088e50a066a3e48b510e3618cc3ca92',
 24640: '85ddc579f0e36ade889f9c5d58ecd0d08f317c1a',
 24672: 'd53504a912e137c6a9a52519aee4253b125b1263',
 24704: '25654dd33a8c84d8544f70fa91a09fc1b4322cc3',
 24832: '5adb941d7474128826783e478342420bdfd7a35c',
 25024: 'ae34a699d1c914a62cac06bb13f4e88123ad6178',
 25184: '6acf62c85897fbb6e2429b184e723bb759871778',
 25376: '0081e33400ab37a34a21d2055bd55889d3dcaa86',
 26528: '1b568faccf5bffdf9ad39702e1da2847b0b18b97',
 28672: '336ff4f9fc541f17aa5b7969cc04d96908e6d49a',
 29280: '00127b02d176216288e33fcbd97d140a2e4a53de',
 29664: 'b5f00560add45c2e82160d07372ae56c9b74a6bf',
 31616: 'f4638ae119c6ddd4e186ce6ad03fb7e2d6232400',
 32608: 'd5ba780e403f6124e360f7a779c411f4e8128408',
 32704: '2ee58da37ea12bd3ba1744cd9c1ea0bba143f2a9',
 34464: 'f8a10f276c9d4f0402f397bda9891169fd0c06b5',
 35488: 'd9558782f018b2f07217400d164cc52ad06738a3',
 36256: 'bb20cafc3a81f02795398456f1de7682c4cc0816',
 38464: '88b5e7d3342236856fc8ab8ae8457f0a23c8e7b9',
 38496: 'c3b2592b93c362b9c16832111229f96f9c602fa1',
 38688: 'f3ebcddb9ec04332fe2138beb7e4b402d367df80',
 42304: 'e3a1b34e3b804c767b842550c2a7840befc55051',
 45920: '6abaf75e2c31c357958ae04baa43714c0269d290',
 47360: '38d6ac734bdcb7f89274a221a364ef6ccc37a006',
 48704: '7aeaac407c6bf3156babdcca1ee2253d795a955e',
 49024: '938d912e49654252bb587306a1c75e83c2dba2e2',
 49472: 'c4cb0b77b37c18b358587d80b0b9438d29078121',
 50112: 'cfa3db4ddc8e418e2ed5c7596566c89c072b16a6',
 51296: 'f5f5e9e608c0d92b8e6e07e318f254cbb9d24890',
 51392: 'c226cd63ac243f8445a3399f6e1c2a4df6314681',
 52800: '8008035a3bd63dccae280aaae9ac73f8bbe16157',
 53312: '5efb977fda27146a6ae5392904c72df79a63c904',
 55424: '75893a9d08a87d820a4e4fdda37ea60445b000f9',
 57152: '8fffb158117f89c4c706c740c67de83a569e01e3',
 57664: '3d1af5bddd198ba993c3e776d5855c1ea9cd7056',
 58208: 'a8c44d59c4023ad2975c7662ce09e304a0014c3d',
 58848: '62f636cd448e9f7d9b27508a2b105876758889b7',
 59424: '13b071c2cf373debcaff287356e91e0355687a71',
 59552: 'c145823b5ed2f3ca323bdfbef79e55512378d7af',
 61760: '43ab8449142ca2f01fb1e534f60d6e3ae63207b8',
 62368: '672cd730146725f52b42c196f601e383d55334f6',
 65600: 'ffc60976c6542c4ff860386c48a246ad4ede307b',
 69344: '1d405fd48ef003188af619fb70c13db4ed484818',
 69536: '426317ee0722e3515298713ab560acb1de2a210c',
 70240: '9daf6c2d9c914baddcdb0e1091f2b3b70a622fc8',
 72256: 'e40026f073a01e7c84cd173ae481119238821da1',
 72608: '70c2d917dc573c7b991f43362e0e7f9293675078',
 75136: '13b656f26f4a859c4208c9dc8bda7b3f2be1401a',
 76224: '4f440810f7fc4f81cbc7381e7bc1dc3bea23eda0',
 76512: '8fe0f2dc9721a2ee98c46ede8a039218eef8e598',
 77696: '44a309163db9ccbd61175ae1860c68b513ee4254',
 79296: 'dfc526e18ae0cb55b275b92170d4343d4db1b907',
 80224: '1373ff350722dd5a689fa5eaccdfbc83639d7276',
 80288: 'f0c89e99e6d88cb176d35c6898ac091be8c4ecf6',
 80704: '1eff50b10816b6d57fd68cc2fd12c0195ba1a1af',
 83072: '3551ac6027debab5a3be5722c810c40588040452',
 86944: 'b6d188112824da1ed6c5539b198be64ce0a38852',
 88736: '09a4b4a3178fa01d202f30fc5e1ca3bffc0a2bae',
 89216: '1fffbefc434ac13574438468dcd6c864c5cca3cb',
 89568: '6815957b6e8156aadb15a3bf96f3458b6ec2533f',
 90528: '8c2aa78591de12551bc5747932845a2effbaaf6b',
 92928: '5792364f5940ecfb340d0dc4db59c0be9d8fa19c',
 93024: '63e8d4f45677baa82fc65bc75e1adbe2e9d47614',
 93728: '61159262c80930753a7b2eea78ab6866b4933b6f',
 93856: '8bf44177bae6a032c83a9b966843938c8616f252',
 94784: '1b26f8efe06db1a1091ab28cc8e7f267455a9659',
 96864: 'b1947bfb0b0dd801c69cbf8edca099f9d8432729',
 97152: '4bab39409170cab15f4b7751e168dfa435bd3f3c',
 98464: 'ba718755acdc6532ac7054b471555411f980de1f',
 98784: '448599ca2fe2280dd42bd70294da419395f0bd6f',
 98880: 'fe30c4d525575e7cd3cf539577ea5869cbfb7949',
 99040: '2327fe021494e7459ca71f08f3f542abe2937588',
 99616: '96d50e4af360585a6bfe2d8d4636007d0b03cb89',
 99648: '1f745f40093f610ce81824c986691b0569e36304',
 100480: 'fe0f52461dedffdc7b777bdd8a79d7d87a90f055',
 102080: '1ec8d9d406662635921ba6ee7b8f6e4c788945c7',
 102112: 'ceb838988d5f4c167dcc0e73a4d7bf392423fa9c',
 102144: 'd31f2f6253074380904ede0c627a6184879dae4d',
 102656: '8f76f79669d1afbf67e5043eb5f547c590ed3265',
 102688: '6ddb32612a48836d2cc7ecfd518c5dc363c9eb54',
 102752: '281e1a2fc76f8586dcff181075f086ed531dc429',
 103616: 'e5e345787e7506c9b6cf73bf43452f2f080fadbf',
 104352: '56e7ae371082c0366ba4e7700955cda96edfd043',
 104544: 'd2c4c1fe3d4af8f804fed2783bdfc8ddb1664a3a',
 105280: 'e37cee7817e2f4ffb935ea94490b64523223026a',
 105952: 'b5a2c7b5e940f0c681b21459f3c18801ac34ff3f',
 107808: '66133c9f6dd5f4cf500e2a22eee5163e0b069f38',
 108896: 'eadc36ec1ffba74a878d6c106f79a1b897468769',
 110656: '04e29f3d565a206cea9a1c461936638bddd7f4b3',
 110752: '6f7d96b2901b31d355c94b649a2cb271e191c52c',
 112096: '291dce0878c5cfd5c626eab30878304cb7b8ace8',
 114432: '1dc60863eba651c2c9c52640cf1887f4e925b0c4',
 114656: '121c9caf867f40a8d5f89edfba9e2c855074d6a7',
 115008: '9b956a1189523a85e5421b1f5790208a838080b0',
 115680: '9675c0af02db469e0f6b44e3b2258f1a3beae2db',
 116256: 'c4bf0261dbec84ba513d85438a7051f4e4f4b1a9',
 117216: 'eaf4c074d7e708b44d310305eb6f39c5303d4e73',
 119424: '74450ff83ce507875a22ff49e373405f21117ac1',
 121376: '9c912f45b94653fed21964b5d492615dbc85bffb',
 121408: '319fa4678ce4dd8974d34e77facb35a48d099423',
 123360: '12ea506013a158f23e2d36f2c68489ed15b40e13',
 124384: '92bff5687a5a43c2b89165ad6f88fae3df571297',
 124576: '08c2b8e1f7650500ed1be6c740e8b097535c0f12',
 125472: '0932b598085ed6c9ee4da39e8823e1893d751e73',
 127264: '410aef63b8e9e42be9a3c458563028051dec165c',
 128416: '4a656846848f7b423b0f72e58fad8d702d60222e'}

def verify_packs(directory):
    """Check selected words and linked phrases against a local copy of the pinned reader packs."""
    controls=read(HERE/'controls.csv')
    links=read(HERE/'support.csv')
    pins=EVIDENCE_PACKS.copy()
    requests=defaultdict(list)
    for r in controls:
        start=int(r['text_pack'])
        check(pins.setdefault(start,r['text_blob'])==r['text_blob'],'Inconsistent pack '+str(start))
        requests[start].append((int(r['passage']),int(r['ordinal']),[r['surface']]))
    check(len(links)==len({(r['target'],r['first_ordinal'],r['phrase']) for r in links}),'Repeated evidence')
    for r in links:
        k=int(r['first_ordinal'])
        check(not k<=int(r['target'])<k+len(r['phrase'].split()),'Self-reference')
        p=int(r['passage'])
        requests[p//32*32].append((p,int(r['first_ordinal']),r['phrase'].split()))
    check(set(requests)==set(pins) and len(pins)==886,'Reader pack coverage')
    passages=tokens=0
    for start,items in sorted(requests.items()):
        raw=(directory/f'{start}.json.gz').read_bytes()
        oid=hashlib.sha1(b'blob '+str(len(raw)).encode()+bytes([0])+raw).hexdigest()
        check(oid==pins[start],'Different reader pack '+str(start))
        records=json.loads(gzip.decompress(raw))
        check(len(records)==min(32,132076-start),'Reader pack length')
        for offset,record in enumerate(records):
            check(record['passage']['index']==start+offset,'Reader passage order')
            passages+=1
            tokens+=len(record['tokens'])
        for p,n,words in items:
            by_id=dict(records[p-start]['tokens'])
            check(all(by_id.get(n+j)==w for j,w in enumerate(words)),'Reader token '+str(n))
    check((passages,tokens)==(28352,640130),'Reader pack totals')
    print(f"Checked {len(controls)} targets and {len(links)} linked phrases in {len(pins)} reader packs.")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.27 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    p.add_argument('--packs',type=Path,help='Local reader directory containing the numbered .json.gz files')
    args=vars(p.parse_args())
    packs=args.pop('packs')
    verify(**args)
    if packs:
        verify_packs(packs)
