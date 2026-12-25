"""Verify the L03.16 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1354,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=1400),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==114,'Heading totals')
    check(any(r['ordinal']=='251778' and '26021 ### $ نرب:' in r['headings_before'] for r in original),'Heading boundary')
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
    for r in rows:
        if r['comparison']!='Different':
            continue
        check(r['lemma']==r['ledger_lemma'],'Unexpected lemma difference')
        check(r['surface']=='لحديث' and r['root_or_key']==r['ledger_root']=='ل@حدث' and
              (r['pos'],r['ledger_pos'])==('hrfgrr@ismtak','hrfgrr@adjkabir'),'Speech in 33:53')
    check(Counter(r['rule'] for r in rows if r['surface'] in {'عضرس','العضرس'})==
          {'?1039':5,'1432t':2,'1432':6,'1432h':2,'?1432':1},'Plant and hail')
    check(Counter(r['rule'] for r in rows if r['surface']=='والقطر')==
          {'1500a':3,'1500':4,'1500c':2,'1500b':1,'1500s':1},'Copper and fabric')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==1087 and len(seen-selected)==267,'Decision totals')
    check(len(summary)==263 and len(report)==len(VOCAB)==202,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:163],(163,254,4,250)),('new',summary[163:],(100,1100,1083,17))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-1115-len(selected)==stats['remaining_blanks']==116842,'Blank coverage')
    check(stats['cumulative_added']==69428+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==7,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'L03.1':4,'short':3,'gloss':5,'excluded':5},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==1,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Same':5,'Different':1,'Open':1},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==16,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1104 and stats['internal_links']==sum(map(len,full['support'].values()))==2014,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    check(Counter(r['surface'] for r in rows if r['comparison']=='Different')=={'لحديث':1},'Ledger differences')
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
    examples={74091: '965m',
 237637: '1401n',
 251778: '1405',
 251855: '1405a',
 255916: '1406',
 291533: '1414',
 296518: '1415',
 299836: '1417',
 308906: '1421',
 309346: '1422b',
 309405: '1422w',
 309940: '1423a',
 312729: '',
 328832: '1426',
 338415: '1401p',
 339472: '1401n',
 339475: '1401n',
 339693: '1401',
 339785: '1401e',
 343684: '1431',
 348670: '1432t',
 348679: '1432',
 348895: '1430',
 349029: '1430h',
 364114: '1436',
 369884: '',
 369890: '',
 370157: '1430p',
 381861: '1440',
 421710: '1402r',
 423542: '1402',
 435962: '1427',
 442548: '1448p',
 443869: '1449',
 443902: '1450',
 444096: '1451',
 466088: '1404',
 471839: '1455p',
 498458: '1409s',
 501620: '1459',
 507570: '1410',
 518948: '',
 518950: '',
 518980: '1463',
 519150: '1463m',
 539886: '1456',
 543930: '1466',
 543979: '1466n',
 544602: '1467',
 551653: '',
 551654: '',
 551655: '',
 567558: '1457n',
 571389: '1438',
 585708: '1469',
 587926: '1403',
 587934: '1429',
 588029: '1403n',
 588038: '1429n',
 588517: '1420',
 624542: '',
 637765: '1470',
 641128: '1472t',
 647011: '1473',
 647919: '1475',
 661420: '1423',
 662229: '1428p',
 663528: '1478',
 663611: '1479',
 676981: '1480',
 691394: '1482s',
 691530: '1482',
 695189: '1403p',
 702500: '1443i',
 702557: '1448',
 703611: '1448n',
 715027: '1483p',
 743026: '1481j',
 743187: '1481',
 743459: '1481n',
 743510: '1486',
 743741: '1486p',
 743750: '1486n',
 743759: '1486m',
 769596: '1488',
 770330: '1489',
 785568: '1419',
 792622: '1430g',
 794145: '1465',
 796356: '1468',
 796976: '1407',
 817699: '1472',
 821650: '',
 825138: '1447',
 840844: '1493o',
 840853: '1493',
 840860: '1493l',
 841563: '1493h',
 848471: '1494j',
 848487: '1494j',
 848528: '1494',
 857199: '1490',
 857213: '1490m',
 860657: '1454',
 873027: '',
 877358: '1443e',
 877560: '1492',
 878024: '1443',
 878890: '1432h',
 889760: '1442a',
 889807: '1442n',
 920611: '1497',
 920700: '1497m',
 920966: '1497f',
 924889: '1457',
 955038: '1500',
 955215: '1500c',
 955313: '1500c',
 955326: '1500b',
 955478: '1500s',
 955795: '1500a',
 958039: '1445',
 958694: '1445b',
 972165: '1479g',
 980013: '1441s',
 983742: '1452',
 989351: '1487',
 998874: '1401',
 1015197: '1413',
 1043013: '1437t',
 1055442: '1491',
 1055487: '1491',
 1055978: '1491',
 1056126: '1491',
 1069774: '1424',
 1070914: '1401p',
 1081778: '1416',
 1081824: '1416t',
 1094197: '1474',
 1094741: '1425',
 1123072: '',
 1123076: '',
 1123104: '',
 1123105: '1432',
 1123109: '',
 1123123: '',
 1123185: '1432',
 1123286: '1432h',
 1127162: '1442',
 1132640: '1485',
 1188598: '',
 1206270: '1432',
 1206713: '1499',
 1222184: '1492g',
 1236658: '1487a',
 1239305: '1439',
 1239324: '1439m',
 1249062: '',
 1259377: '1441',
 1336945: '1422s',
 1346818: '573m',
 1359900: '1444d',
 1367486: '1478m',
 1370583: '',
 1385569: '1403g',
 1391053: '1484',
 1421629: '1446',
 1421844: '1446h',
 1432159: '1468a',
 1438632: '1449d',
 1438757: '1449i',
 1438763: '',
 1470525: '',
 1533104: '1412',
 1541140: '1462',
 1541869: '1462s',
 1542329: '1495',
 1562742: '1316g',
 1566258: '1464',
 1566466: '1464n',
 1566526: '1464f',
 1566531: '1464a',
 1569377: '1447v',
 1569446: '1447w',
 1592578: '1435',
 1644712: '1408',
 1684162: '1401p',
 1687693: '1428',
 1707975: '1453',
 1775894: '1406i',
 1777420: '1406b',
 1805979: '1479x',
 1835372: '1444t',
 1885099: '1458',
 1922540: '1491',
 1922560: '1491',
 1922583: '1491',
 1925294: '1476d',
 1926907: '1476',
 1927214: '1492t',
 1927864: '1476g',
 1934123: '1455',
 1940303: '1444',
 1956510: '',
 2002030: '1441m',
 2016069: '1452',
 2039013: '1409',
 2169382: '1461',
 2185913: '1478c',
 2186142: '1498',
 2199522: '1471',
 2199744: '1471b',
 2229826: '',
 2246646: '',
 2261234: '1411',
 2261263: '1411b',
 2289888: '1477',
 2289907: '1477t',
 2315596: '1498c',
 2322306: '1473p',
 2349530: '1474h',
 2354994: '1483j',
 2355047: '1483',
 2358697: '1422',
 2393635: '1437g',
 2393730: '1437',
 2397270: '1418',
 2397729: '1418k',
 2408759: '1459n',
 2408872: '',
 2436419: '1461g',
 2443588: '',
 2449057: '',
 2450364: '1411g',
 2451931: '1438m',
 2452050: '1438f',
 2452836: '',
 2474539: '1432',
 2498652: '1460',
 2498862: '1432t',
 2498871: '1432',
 2512751: '',
 2596779: '1452',
 2606488: '',
 2630672: '',
 2630691: '1496',
 2630778: '1496r',
 2630802: '1496p',
 2687323: '',
 2689615: '',
 2697542: '1416r',
 2705787: '747g',
 2709268: '1494j',
 2766433: '1460g',
 2807561: '1445a',
 2822509: '1434r',
 2822634: '1434',
 2908752: '1433'}
    check(set(examples.values())==set(VOCAB)|{""},"Missing variant control")
    found={int(r['ordinal']):r['variant']for r in rows if int(r['ordinal'])in examples}
    check(examples==found,'Regression '+str(set(examples.items())-set(found.items())))
    controls=read(HERE/'controls.csv')
    check(len(controls)==len(examples) and {int(r['ordinal']):r['variant'] for r in controls}==examples,'Controls')
    actual={int(r['ordinal']):r for r in rows}
    for r in controls:
        at=actual[int(r['ordinal'])]
        check(all(r[k]==at[k] for k in ('surface','passage','variant','rule','decision','audit'))
              and int(r['text_pack'])==int(r['passage'])//32*32 and len(r['text_blob'])==40,'Witness '+r['ordinal'])
    prev=HERE.parent/'L03.15'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.15 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.15')
        for s,q in zip(summary[163:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-316.html').read_text('utf8')
        js=(site/'pages-lisan-316.js').read_text('utf8')
        tag='<script src="./pages-lisan-316.js?v=l03-16"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline316="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.16/citation-contexts.csv'
        check(page.count(csv_link)==1,'Expected the citation table link')
        page=page.replace(csv_link,'data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'citation-contexts.csv').read_bytes()).decode())
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds and {len(examples)} controls.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.16 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    verify(**vars(p.parse_args()))
