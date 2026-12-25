"""Verify the L03.15 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1369,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=1300),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==116,'Heading totals')
    check(any(r['ordinal']=='66024' and '6666 ### $ وطأ:' in r['headings_before'] for r in original),'Heading boundary')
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
        if r['surface']=='طه':
            check(r['pos']==r['ledger_pos']=='INL' and r['root_or_key']=='طه' and not r['ledger_root'],'Opening key')
        else:
            check(r['surface']=='حديدا' and r['root_or_key']==r['ledger_root']=='حدد' and
                  (r['pos'],r['ledger_pos'])==('noun','adjkabir'),'Iron in 17:50')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==1115 and len(seen-selected)==254,'Decision totals')
    check(len(summary)==256 and len(report)==len(VOCAB)==187,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:156],(156,247,5,242)),('new',summary[156:],(100,1122,1110,12))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-len(selected)==stats['remaining_blanks']==117929,'Blank coverage')
    check(stats['cumulative_added']==68313+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==17,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'L03.1':2,'short':7,'fragment':2,'opening':6,'gloss':13,'excluded':6},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==1,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Same':9,'Different':7,'Open':1},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==14,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1180 and stats['internal_links']==sum(map(len,full['support'].values()))==2040,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    check(Counter(r['surface'] for r in rows if r['comparison']=='Different')=={'طه':6,'حديدا':1},'Ledger differences')
    check(sum('|' in r['parallel'] for r in rows)==3,'Multiple references')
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
    examples={6086: '1324p',
 6128: '1324g',
 14419: '1325',
 14767: '1326p',
 26752: '1329',
 31037: '1331',
 36641: '1332',
 36669: '1333',
 42088: '1337',
 42193: '1330',
 42299: '1338',
 42317: '1330t',
 42439: '1336t',
 46239: '1340',
 62384: '1344',
 62432: '1344',
 62471: '1344',
 64562: '1348',
 66024: '1351',
 73800: '1339',
 76040: '1355',
 81467: '1357m',
 84993: '1358h',
 85079: '1358',
 85211: '1358p',
 86957: '1359',
 86999: '1359m',
 87019: '1359p',
 100713: '1328r',
 102597: '1363',
 105006: '1364',
 114044: '1366w',
 114068: '1366',
 114365: '1366c',
 126008: '1371r',
 126107: '1371',
 133822: '1363v',
 148483: '1376',
 148819: '1376n',
 149896: '1377',
 149995: '1377f',
 150123: '1377h',
 150134: '1377b',
 174668: '1384a',
 187545: '1387',
 192825: '1388',
 201829: '1391a',
 207903: '1392p',
 208100: '1392a',
 208136: '1392',
 233294: '1360s',
 233303: '1360',
 268197: '1257a',
 312729: '',
 326680: '1398',
 350429: '1350',
 350453: '1350a',
 366016: '1349h',
 379300: '1324',
 393525: '1391',
 438029: '1399',
 449545: '1323',
 462832: '1375',
 473889: '1368',
 474416: '1380',
 490581: '1349r',
 490693: '1349s',
 490697: '',
 490699: '1349',
 492365: '1381t',
 518973: '1341',
 520729: '1356',
 525922: '1389',
 526278: '1378',
 551531: '1341w',
 551653: '',
 551654: '',
 551655: '',
 577024: '1343',
 601114: '',
 615213: '1383p',
 624542: '',
 650421: '1346',
 667564: '1382s',
 691099: '1372',
 708499: '1328',
 727319: '1301',
 749652: '',
 753489: '1302',
 753550: '1302w',
 759010: '1274v',
 771987: '1344',
 794103: '1303',
 794542: '1303n',
 817966: '1304',
 818038: '1304',
 843117: '1373',
 853262: '1304',
 873027: '',
 875492: '22z',
 904025: '',
 961006: '1325p',
 963763: '1391',
 980813: '1306',
 1018005: '1370d',
 1022380: '1393',
 1071511: '1309',
 1090261: '1362',
 1097730: '1335',
 1105307: '1387d',
 1110805: '1361',
 1110978: '1361i',
 1123072: '',
 1123076: '',
 1123109: '',
 1123123: '',
 1131955: '1302q',
 1144973: '1379',
 1163577: '1308',
 1163633: '1308p',
 1190103: '1327',
 1212590: '1342',
 1245059: '1394',
 1279625: '1029q',
 1285958: '1312',
 1289248: '1353',
 1289263: '1352',
 1289530: '1352j',
 1289656: '1312p',
 1289694: '1312g',
 1316497: '1313',
 1316968: '1314p',
 1325695: '1390',
 1336285: '1369',
 1342640: '1355g',
 1365010: '1393b',
 1366911: '1346a',
 1370583: '',
 1381783: '1385',
 1458966: '',
 1470452: '',
 1475072: '1310a',
 1475107: '1310',
 1475130: '1310q',
 1504350: '1382w',
 1512724: '1396',
 1513105: '1396d',
 1519764: '',
 1520150: '1388c',
 1546321: '1309v',
 1546338: '1309v',
 1554544: '1316',
 1554672: '1316h',
 1562742: '',
 1573677: '1317',
 1574080: '1317a',
 1574651: '1389p',
 1582703: '1382',
 1608968: '1229s',
 1613562: '',
 1614386: '1400',
 1639272: '1381',
 1644648: '1323a',
 1644870: '1337',
 1674479: '1367e',
 1725228: '1315',
 1725300: '1315',
 1731766: '1397',
 1737552: '1367',
 1777704: '1345',
 1788596: '1383c',
 1788616: '1383b',
 1788811: '1383',
 1789034: '1383n',
 1789479: '1383f',
 1829787: '1319',
 1926579: '1374',
 1926582: '1374',
 1926604: '1374',
 1928938: '1374',
 1933417: '1337r',
 1984754: '1359a',
 1987564: '1354',
 1989676: '',
 2004509: '1321',
 2004676: '1321m',
 2047508: '1315',
 2112689: '1307',
 2127147: '1318',
 2127653: '1357',
 2131983: '1309p',
 2138514: '1326',
 2190414: '1386',
 2199556: '1336f',
 2199573: '1336',
 2274345: '1343k',
 2290290: '1347n',
 2290615: '1347',
 2302955: '1367w',
 2336536: '1320',
 2351269: '1305',
 2355802: '1384',
 2376731: '1314',
 2407705: '1322',
 2408008: '1322k',
 2408872: '',
 2410538: '1328p',
 2414916: '1313p',
 2449057: '',
 2452836: '',
 2499239: '1334',
 2512718: '1351g',
 2512727: '1351',
 2512751: '',
 2512755: '1351',
 2512762: '1351g',
 2512780: '1351',
 2512785: '1351',
 2512819: '1351',
 2512839: '1351g',
 2542578: '1370q',
 2542664: '1370',
 2571954: '1311',
 2572692: '1365',
 2582255: '1361u',
 2606488: '',
 2648612: '1311c',
 2648638: '1311r',
 2667291: '1306r',
 2725668: '1351t',
 2740940: '1395',
 2821543: '1388a',
 2842371: '1307n',
 2852307: '1334',
 2859480: ''}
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
    prev=HERE.parent/'L03.14'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.14 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.14')
        for s,q in zip(summary[156:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-315.html').read_text('utf8')
        js=(site/'pages-lisan-315.js').read_text('utf8')
        tag='<script src="./pages-lisan-315.js?v=l03-15"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline315="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.15/citation-contexts.csv'
        check(page.count(csv_link)==1,'Expected the citation table link')
        page=page.replace(csv_link,'data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'citation-contexts.csv').read_bytes()).decode())
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds and {len(examples)} controls.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.15 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    verify(**vars(p.parse_args()))
