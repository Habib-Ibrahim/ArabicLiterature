"""Verify the L03.17 package offline and regenerate the CSV exports."""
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=1500),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==123,'Heading totals')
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
    for r in rows:
        if r['comparison']!='Different':
            continue
        check(r['root_or_key']==r['ledger_root'],'Unexpected root difference')
        if r['surface']=='بفاحشة':
            check(r['lemma']==r['ledger_lemma'] and (r['pos'],r['ledger_pos'])==
                  ('hrfgrr@ismfemplutak','hrfgrr@ismspl'),'Fahisha classification')
        else:
            check(r['ordinal']=='33194' and (r['lemma'],r['ledger_lemma'],r['pos'],r['ledger_pos'])==
                  ('شَنْآن','شَنَآن','noun','ismmas1'),'Nominal reading in Maida')
    check(Counter(r['rule'] for r in rows if r['surface']=='سدوم')==
          {'1530w':2,'1530':3,'1530p':4,'?1530':2},'Sudum contexts')
    check(Counter(r['rule'] for r in rows if r['surface']=='لذا')==
          {'1576':7,'1576d':1,'1576m':1,'?1576':1},'Lam and dha')
    check(any(r['ordinal']=='2123172' and r['parallel']=='5:2:29' and any(
          int(link['target'])==2123172 and link['passage']=='96649' and
          link['phrase'].endswith('أن تعتدوا') for link in read(HERE/'support.csv')) for r in rows),'Maida explanation')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==1011 and len(seen-selected)==287,'Decision totals')
    check(len(summary)==273 and len(report)==len(VOCAB)==196,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:173],(173,267,5,262)),('new',summary[173:],(100,1031,1006,25))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-1115-1087-len(selected)==stats['remaining_blanks']==115831,'Blank coverage')
    check(stats['cumulative_added']==70515+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==22,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'L03.1':6,'short':14,'fragment':2,'gloss':13,'excluded':6},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==1,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Same':14,'Different':7,'Open':1},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==18,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1110 and stats['internal_links']==sum(map(len,full['support'].values()))==1797,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    check(Counter(r['surface'] for r in rows if r['comparison']=='Different')=={'بفاحشة':6,'شنآن':1},'Ledger differences')
    check(sum('|' in r['parallel'] for r in rows)==7,'Multiple references')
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
    examples={4560: '1532',
 6147: '1535',
 6485: '1536',
 10812: '1538',
 13649: '1539',
 16701: '',
 16702: '',
 16729: '1540',
 17411: '1543',
 17459: '1544',
 17736: '1545',
 17881: '1546s',
 19509: '1547',
 22344: '1549',
 28244: '1550',
 28815: '1551s',
 30605: '1552',
 32431: '1553',
 33015: '1555',
 33071: '1555n',
 33179: '1555',
 33189: '1555',
 33194: '1555n',
 33413: '1555',
 33856: '1555w',
 33860: '1555w',
 38975: '1557',
 39236: '1557v',
 40234: '1559p',
 43306: '',
 44446: '1560',
 45677: '1563',
 49423: '1564',
 53353: '1566',
 56826: '1567',
 65094: '1568',
 69653: '1570',
 69666: '',
 69709: '1570a',
 69718: '',
 72628: '1571a',
 72645: '1571',
 74087: '1572',
 75716: '1573',
 75806: '1571d',
 81884: '1575',
 83747: '1577',
 84010: '1578b',
 88823: '',
 88993: '1579v',
 89102: '1579c',
 95907: '1580',
 105739: '1581',
 106128: '1582',
 106256: '1577a',
 106272: '1577d',
 106313: '1577g',
 107191: '1583n',
 112188: '1585',
 112241: '',
 113818: '1586',
 114319: '1586t',
 114399: '1586g',
 114409: '1587a',
 114889: '1588',
 119487: '1589p',
 127509: '1554',
 127989: '1592',
 128243: '1593',
 132121: '1595',
 134440: '1559',
 135226: '1596',
 136404: '1597',
 140083: '1578',
 140448: '1598',
 140546: '1598s',
 140659: '1599',
 141126: '1598h',
 144150: '1600g',
 144166: '1600j',
 146402: '1533',
 147315: '1589',
 155885: '1548',
 183770: '1551',
 184095: '1551n',
 187871: '1568s',
 188505: '',
 193337: '',
 209219: '1541',
 209356: '1541n',
 209586: '1541p',
 229677: '1584',
 272965: '1575a',
 291751: '',
 299876: '1537a',
 312729: '',
 318272: '1600',
 416101: '1594',
 471968: '1576',
 503249: '1587',
 551653: '',
 551654: '',
 551655: '',
 554427: '1562',
 566962: '747s',
 620016: '1546',
 620205: '1546t',
 624542: '',
 673101: '1576m',
 673150: '',
 710980: '1558',
 755370: '',
 787322: '1556',
 794347: '1556a',
 807053: '1565',
 819778: '1559c',
 820410: '1536a',
 873027: '',
 883478: '1579',
 893966: '1598m',
 895514: '1547c',
 980948: '1534',
 980949: '',
 985643: '1501',
 1006199: '1590',
 1016694: '1590a',
 1018072: '1502',
 1018127: '1502f',
 1018204: '1502h',
 1019690: '1503',
 1024066: '1504g',
 1041416: '1554p',
 1043373: '1505',
 1050533: '1506',
 1055290: '1507',
 1071528: '1508d',
 1071568: '1508h',
 1071579: '1508',
 1071589: '1508a',
 1073765: '1509',
 1079524: '1510a',
 1091266: '1512',
 1101498: '1582a',
 1101558: '1582n',
 1101712: '1511',
 1112463: '1512p',
 1114377: '1512v',
 1119336: '1513',
 1119578: '1513b',
 1119599: '1545a',
 1121497: '1131c',
 1122643: '1514m',
 1122685: '1514c',
 1123072: '',
 1123076: '',
 1123104: '',
 1123109: '',
 1123123: '',
 1130812: '1514',
 1166248: '1515m',
 1166325: '1515',
 1185832: '1510',
 1185903: '1510',
 1217654: '1544a',
 1221250: '',
 1239046: '1516w',
 1245082: '1517',
 1245229: '1517a',
 1245247: '',
 1245899: '',
 1245900: '1583',
 1245915: '',
 1262751: '',
 1295321: '1518',
 1312972: '1548m',
 1321907: '1519',
 1322514: '1548v',
 1334512: '1520',
 1337172: '1521',
 1345610: '1539g',
 1364952: '1522a',
 1370583: '',
 1385607: '1524',
 1405734: '1581a',
 1459759: '1542',
 1470525: '1480d',
 1479892: '1566n',
 1519764: '1396s',
 1540667: '1504',
 1593191: '1510',
 1593551: '1510',
 1608129: '1507',
 1630549: '1507',
 1630633: '1507',
 1630709: '1507',
 1633586: '1537',
 1641256: '1516',
 1737328: '1519m',
 1760398: '1561',
 1762928: '',
 1770905: '1507',
 1787069: '1575p',
 1818792: '1520m',
 1819708: '1525m',
 1819768: '1525',
 1866601: '1573c',
 1921036: '1576d',
 1945904: '1527',
 1964574: '1528r',
 1969788: '1528',
 1987508: '1572f',
 1988481: '1510',
 2045653: '1526',
 2046272: '1507',
 2061321: '',
 2075856: '1533p',
 2113545: '1542g',
 2123172: '1555',
 2123351: '1555',
 2162600: '1526w',
 2163277: '1526p',
 2187751: '1530w',
 2187864: '1530',
 2187876: '1530p',
 2187949: '',
 2187978: '1530p',
 2187988: '1530p',
 2188015: '1530p',
 2204959: '',
 2221533: '1540w',
 2233576: '1507',
 2245866: '1230a',
 2249359: '1529',
 2249414: '1529',
 2249473: '1529',
 2249483: '1529',
 2249491: '1529',
 2249495: '1529t',
 2249532: '1529',
 2315288: '1523',
 2315299: '1523b',
 2324051: '1569',
 2331843: '',
 2333896: '1507',
 2347209: '1510',
 2365945: '1510',
 2408872: '',
 2420694: '1574',
 2449057: '',
 2452836: '',
 2468577: '1565p',
 2487308: '',
 2500410: '1581f',
 2500454: '1581d',
 2543568: '1502y',
 2555981: '1507',
 2560964: '1522',
 2576356: '1524f',
 2606488: '',
 2615083: '1537',
 2630672: '',
 2652474: '1531',
 2652586: '1531k',
 2674359: '1543a',
 2687414: '1504m',
 2743278: '1542p',
 2790451: '1571m',
 2803774: '',
 2884493: '1591'}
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
    prev=HERE.parent/'L03.16'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.16 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.16')
        for s,q in zip(summary[173:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-317.html').read_text('utf8')
        js=(site/'pages-lisan-317.js').read_text('utf8')
        tag='<script src="./pages-lisan-317.js?v=l03-17"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline317="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.17/citation-contexts.csv'
        check(page.count(csv_link)==1,'Expected the citation table link')
        page=page.replace(csv_link,'data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'citation-contexts.csv').read_bytes()).decode())
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds, {len(examples)} fixed examples and {len(controls):,} witness records.')


# These packs contain supporting passages but no targets in this release.
EVIDENCE_PACKS={2368: '545a8c9afc721d504ee21b91385dc1885fe287be',
 4896: 'a48ce7102ada6f981395768eb0123031e0bca74a',
 5952: 'ea9de83d747442fbac764d6f2b18caf11c074aa9',
 6368: 'ba9ac3208ae73c2e75a8ebe7d2429b87bad26d2e',
 6880: '06a680493ecd9efaaf0ea1800941f366b16e5eaf',
 17920: '3a92b6471a86aae68486fb4f3907b3d4a01b5a8c',
 19840: '5feebcd90b1cf98e8fda6e4976bdb80a4fa6cc2b',
 20832: 'a7cf6b2d5496362ac7d5bedcf969ef04b4638d95',
 23456: '89df82c6094e9e187be9041db685b240e29b9a78',
 24640: '85ddc579f0e36ade889f9c5d58ecd0d08f317c1a',
 24672: 'd53504a912e137c6a9a52519aee4253b125b1263',
 24832: '5adb941d7474128826783e478342420bdfd7a35c',
 25376: '0081e33400ab37a34a21d2055bd55889d3dcaa86',
 28672: '336ff4f9fc541f17aa5b7969cc04d96908e6d49a',
 29280: '00127b02d176216288e33fcbd97d140a2e4a53de',
 31488: '430be656bda6128470da03a57e9d906b81b81892',
 32704: '2ee58da37ea12bd3ba1744cd9c1ea0bba143f2a9',
 36256: 'bb20cafc3a81f02795398456f1de7682c4cc0816',
 38464: '88b5e7d3342236856fc8ab8ae8457f0a23c8e7b9',
 41728: '5d7148c021690102dc1776933906e54ee57dd00d',
 47360: '38d6ac734bdcb7f89274a221a364ef6ccc37a006',
 49024: '938d912e49654252bb587306a1c75e83c2dba2e2',
 51296: 'f5f5e9e608c0d92b8e6e07e318f254cbb9d24890',
 53312: '5efb977fda27146a6ae5392904c72df79a63c904',
 55424: '75893a9d08a87d820a4e4fdda37ea60445b000f9',
 57152: '8fffb158117f89c4c706c740c67de83a569e01e3',
 58848: '62f636cd448e9f7d9b27508a2b105876758889b7',
 59424: '13b071c2cf373debcaff287356e91e0355687a71',
 59520: 'a553ff7874044584b2b5a06f572439a9371cdddc',
 67328: '33126da72c553dc274af7a40de3e5dbbaca4332b',
 72256: 'e40026f073a01e7c84cd173ae481119238821da1',
 76224: '4f440810f7fc4f81cbc7381e7bc1dc3bea23eda0',
 80224: '1373ff350722dd5a689fa5eaccdfbc83639d7276',
 83072: '3551ac6027debab5a3be5722c810c40588040452',
 89216: '1fffbefc434ac13574438468dcd6c864c5cca3cb',
 89248: '2f16ff614fa998e14ef4b2312cb708174facddf7',
 89568: '6815957b6e8156aadb15a3bf96f3458b6ec2533f',
 90528: '8c2aa78591de12551bc5747932845a2effbaaf6b',
 91104: '387ea58dc3cc36dbb35e36588628d5fe6098e6a2',
 92384: 'be966d48abe78406c4e7599c0817379e9ed5b79e',
 96832: 'd5663e544b4dbc3ec15833673c696a3699a98954',
 97376: 'c46b9b43c67ea57f8906fdb2c1e7a9ada7e55c4f',
 98880: 'fe30c4d525575e7cd3cf539577ea5869cbfb7949',
 99616: '96d50e4af360585a6bfe2d8d4636007d0b03cb89',
 99648: '1f745f40093f610ce81824c986691b0569e36304',
 100480: 'fe0f52461dedffdc7b777bdd8a79d7d87a90f055',
 103616: 'e5e345787e7506c9b6cf73bf43452f2f080fadbf',
 105280: 'e37cee7817e2f4ffb935ea94490b64523223026a',
 105952: 'b5a2c7b5e940f0c681b21459f3c18801ac34ff3f',
 107808: '66133c9f6dd5f4cf500e2a22eee5163e0b069f38',
 112096: '291dce0878c5cfd5c626eab30878304cb7b8ace8',
 114656: '121c9caf867f40a8d5f89edfba9e2c855074d6a7',
 115008: '9b956a1189523a85e5421b1f5790208a838080b0',
 121408: '319fa4678ce4dd8974d34e77facb35a48d099423',
 121600: '3ae6f309304e581a84c030cbfdf7fe58df32bbd9',
 127264: '410aef63b8e9e42be9a3c458563028051dec165c'}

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
    for r in links:
        p=int(r['passage'])
        requests[p//32*32].append((p,int(r['first_ordinal']),r['phrase'].split()))
    check(set(requests)==set(pins) and len(pins)==819,'Reader pack coverage')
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
    check((passages,tokens)==(26208,593464),'Reader pack totals')
    print(f"Checked {len(controls)} targets and {len(links)} linked phrases in {len(pins)} reader packs.")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.17 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    p.add_argument('--packs',type=Path,help='Local reader directory containing the numbered .json.gz files')
    args=vars(p.parse_args())
    packs=args.pop('packs')
    verify(**args)
    if packs:
        verify_packs(packs)
