"""Verify the L03.23 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1291,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=2100),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==127,'Heading totals')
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
    check([n for n,r in by_id.items() if r['parallel']=='60:10:41']==[972118,1821537,1821582,2229267],'Four quotation positions')
    check([n for n,r in by_id.items() if r['reference_basis']=='gloss']==[962586,972119,1371668],'Three explanations')
    check([n for n,r in by_id.items() if r['reference_basis']=='reading']==[2729451] and not by_id[2729451]['variant'],'Open reading report')
    check(by_id[2180]['parallel']=='42:2:1' and by_id[2180]['pos']=='INL' and by_id[2180]['ledger_root']=='','Isolated letters')
    check([r['variant'] for r in rows if r['surface']=='الكوافر']==
          ['2108','2108p','2108','2108','2108p','2108','2108','2108p','2108'],'People and date palms')
    check([r['variant'] for r in rows if r['surface']=='قرناء']==
          ['2138']*3+['2138a']*4+['2138','2138a'],'Plural and feminine singular')
    check(Counter(r['variant']for r in rows if r['surface']=='الكمين')=={'2104':7,'2104k':2},'Sleeves and ambush')
    check(all(r['pos']=='f3l01@WAW@f3l01'for r in rows if r['surface']=='عزوجل'),'Joined formula')
    check([r['variant']for r in rows if r['surface']=='عميت']==
          ['2197','2197','2197n','2197a','2197','2197','2197','2197v'],'Root and verbal inflection')
    check({n for n,r in by_id.items() if r['parent_reason'] and r['variant']}==
          {622660,834415,2318287,2375492,2448331,2565160,2741287},'New proposals for earlier holds')
    split=by_id[648716]
    check(not split['variant'] and not split['left'] and not split['right'] and split['previous_if_initial'].endswith(' آ')
          and split['next_if_final'].startswith('نت '),'Broken verse')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==827 and len(seen-selected)==464,'Decision totals')
    check(len(summary)==366 and len(report)==len(VOCAB)==196,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:266],(266,423,7,416)),('new',summary[266:],(100,868,820,48))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-1115-1087-1011-990-972-883-866-865-len(selected)==stats['remaining_blanks']==110428,'Blank coverage')
    check(stats['cumulative_added']==76102+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==17,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'short':11,'fragment':1,'verse':1,'reading':1,'excluded':1,'L03.1':4,'gloss':3},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==2,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Same':10,'Open':2,'Different':5},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==23,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1178 and stats['internal_links']==sum(map(len,full['support'].values()))==2118,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    differences=[r for r in rows if r['comparison']=='Different']
    check({int(r['ordinal']) for r in differences}=={2180,21537,962564,1371641,2189013},'Ledger differences')
    for r in differences:
        check(r['lemma']==r['ledger_lemma'] and
              ((r['surface']=='عسق' and r['root_or_key']=='عسق' and r['pos']==r['ledger_pos']) or
               (r['surface'] in ('تبيعا','كبيرهم') and r['root_or_key']==r['ledger_root'] and
                r['pos']==r['ledger_pos'].replace('adjkabir','adjfaiil'))),'Field comparison')
    check(all(str(n) in full['support'] for n,r in by_id.items() if not r['parent_reason'] or r['variant']),'Evidence for new and revisited proposals')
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
    examples={17: '2169',
 1183: '2170',
 1205: '2170',
 1764: '2170',
 2036: '2170',
 2089: '2170',
 2180: '2171q',
 2243: '2170',
 2503: '2172',
 3269: '2170',
 4356: '2170',
 6069: '2173',
 6117: '2174',
 6279: '2175',
 6996: '2176',
 10685: '2177',
 10713: '2177h',
 11203: '2178',
 13371: '2179',
 17185: '2180',
 20116: '2181',
 21537: '2182',
 21926: '2183',
 22167: '2184',
 25971: '2185',
 26031: '2186',
 35638: '2187',
 36637: '',
 37131: '2188w',
 37139: '',
 37162: '2188',
 38260: '2189',
 40756: '2190',
 41351: '2191',
 41771: '2192',
 43398: '2193',
 44463: '2194',
 50090: '2195',
 51403: '2196',
 54150: '2197',
 57005: '2198',
 59204: '2199',
 59293: '2200',
 72980: '2197',
 255642: '2179',
 289063: '2197n',
 289126: '2197a',
 312729: '',
 537066: '',
 551653: '',
 551654: '',
 551655: '',
 559870: '2197',
 621497: '',
 622660: '1934r',
 624542: '',
 716144: '',
 754894: '',
 834415: '2074r',
 854246: '2101',
 873027: '',
 879607: '2102',
 882821: '2103',
 907274: '2104',
 916231: '2105j',
 916452: '2105',
 942620: '2106',
 956091: '2107n',
 962564: '2182',
 962586: '2182',
 963641: '2182',
 969565: '2108',
 971835: '2108p',
 972118: '2108',
 972119: '2108',
 974845: '2109',
 976978: '2110',
 980949: '',
 981090: '2182',
 986290: '2111n',
 987289: '',
 987551: '2113a',
 987615: '2113',
 987946: '2113s',
 988130: '2113d',
 994632: '2111',
 1015839: '2114',
 1015997: '2108p',
 1026557: '2182',
 1030859: '2115',
 1031227: '',
 1031240: '2101a',
 1031404: '',
 1031407: '',
 1032746: '2116v',
 1037449: '2104',
 1039795: '2179',
 1058319: '2117',
 1070407: '2118d',
 1074897: '2182',
 1088564: '',
 1088569: '2119a',
 1091333: '2120',
 1097750: '2121',
 1107842: '2122',
 1111769: '2123',
 1114503: '2124e',
 1123072: '',
 1123076: '',
 1123104: '',
 1123109: '',
 1123123: '',
 1125175: '2125',
 1128855: '2126',
 1138316: '2127',
 1144607: '2120r',
 1166636: '2128',
 1169172: '2129',
 1169285: '2129p',
 1170698: '2107',
 1172839: '2130',
 1173009: '2130n',
 1173069: '',
 1173070: '',
 1173200: '2130h',
 1179089: '2185h',
 1182141: '2131',
 1187207: '2132',
 1192121: '2133',
 1192186: '2134',
 1198491: '2135',
 1207662: '2104',
 1218124: '2136',
 1218202: '2124',
 1218272: '',
 1218316: '2124p',
 1218347: '2136e',
 1218376: '',
 1218382: '',
 1218861: '2135h',
 1247560: '2137',
 1247723: '2137j',
 1247741: '2137b',
 1250947: '2197',
 1279199: '2138',
 1279221: '2138',
 1279245: '2138',
 1292983: '2139p',
 1293002: '2139',
 1293198: '2139v',
 1302187: '2140',
 1321950: '2141',
 1322065: '2141a',
 1331398: '2179',
 1334952: '2111q',
 1340491: '2179c',
 1340606: '2179v',
 1370583: '',
 1371026: '2140k',
 1371243: '2140',
 1371295: '2140',
 1371301: '2140',
 1371641: '2140q',
 1371668: '2140q',
 1373843: '2187p',
 1375750: '2142p',
 1401197: '',
 1403786: '2140',
 1406267: '2171',
 1409521: '2143',
 1409625: '',
 1409701: '',
 1409702: '',
 1409703: '',
 1409801: '2143p',
 1423284: '2104',
 1428675: '',
 1438602: '2114m',
 1443011: '2144',
 1501377: '',
 1501379: '2119c',
 1501391: '2119d',
 1501398: '2119e',
 1501404: '2119d',
 1501695: '2119f',
 1510475: '2145',
 1510626: '',
 1518414: '',
 1518620: '2112',
 1525565: '',
 1531738: '2147h',
 1531740: '2147',
 1531869: '',
 1556983: '2146',
 1572693: '2148',
 1594103: '2149',
 1610161: '2116',
 1610310: '2116m',
 1613194: '2150',
 1620854: '2112f',
 1621303: '2112s',
 1674805: '2151',
 1681300: '2151n',
 1681959: '2142',
 1695404: '2152',
 1696294: '2153',
 1736170: '2171',
 1736201: '2171n',
 1736215: '2171p',
 1736305: '2171',
 1758666: '2154',
 1769956: '2104',
 1807132: '2118',
 1813056: '2171',
 1814256: '2171h',
 1821537: '2108',
 1821582: '2108',
 1839067: '2102d',
 1869622: '2147v',
 1869954: '2155',
 1871162: '2108p',
 1884137: '2156e',
 1884209: '2156',
 1884311: '2156c',
 1884358: '2156t',
 1886414: '2157',
 1886415: '',
 1886425: '',
 1886431: '2157',
 1886463: '2158a',
 1886481: '2158',
 1886489: '2157',
 1886498: '2157',
 1886510: '2157',
 1886515: '2157',
 1896403: '2158b',
 1896411: '2158c',
 1958807: '2159',
 1958839: '2159d',
 1958895: '2159s',
 1958904: '2159m',
 1973776: '2133a',
 1973833: '',
 1973834: '',
 1973874: '2133n',
 2062463: '2160',
 2118964: '2161',
 2119435: '2161n',
 2119742: '2161z',
 2170177: '2125p',
 2179180: '2162',
 2189013: '2182',
 2193839: '2162a',
 2196270: '2163',
 2221551: '',
 2229267: '2108',
 2242331: '2154c',
 2245940: '',
 2246053: '',
 2246058: '',
 2246067: '',
 2248573: '2154j',
 2248576: '2154a',
 2252429: '2109a',
 2252761: '',
 2279100: '2120s',
 2318287: '1934r',
 2340249: '2104',
 2341821: '2200t',
 2343214: '2200d',
 2343389: '2200',
 2343425: '2200',
 2343438: '2200h',
 2343449: '2200p',
 2343453: '2200p',
 2350957: '',
 2351005: '',
 2351054: '2160m',
 2375492: '1989r',
 2403564: '2140',
 2408872: '',
 2419011: '2157',
 2426209: '2164',
 2444194: '2138a',
 2444292: '2138a',
 2445786: '2138a',
 2445815: '2138a',
 2446685: '2138',
 2446827: '2138a',
 2448331: '1634r',
 2449057: '',
 2452836: '',
 2453416: '',
 2453417: '',
 2453509: '',
 2453510: '',
 2453515: '',
 2453516: '',
 2453724: '2164s',
 2454559: '2104k',
 2454574: '2104k',
 2482134: '',
 2512751: '',
 2553939: '2165',
 2565160: '2071r',
 2567245: '2166',
 2606488: '',
 2630672: '',
 2714203: '2167',
 2714329: '2135q',
 2718922: '',
 2729436: '2165',
 2729449: '2165',
 2729451: '',
 2729461: '2165',
 2729531: '2165u',
 2729537: '2165',
 2740022: '2165',
 2740060: '2165',
 2741287: '2063r',
 2756366: '2197',
 2758379: '2197v',
 2762373: '2167d',
 2762376: '2167s',
 2778367: '2118a',
 2795494: '2168',
 2800095: '',
 2800316: '2168p',
 2800374: '',
 2800387: '2168q',
 2800409: '',
 2803774: '',
 2843742: '2163a',
 2844171: '2163b',
 2879947: '2104',
 2902565: ''}
    unrestricted=[r['surface'] for r in read(HERE/'remaining-top-100.csv')]
    fresh=[r['surface'] for r in read(HERE/'next-100.csv')]
    check(unrestricted[0]=='صفر' and fresh==unrestricted[1:]+['العنقفير'],'Avoid counting older holds twice')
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
    prev=HERE.parent/'L03.22'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.22 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.22')
        for s,q in zip(summary[266:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-323.html').read_text('utf8')
        js=(site/'pages-lisan-323.js').read_text('utf8')
        tag='<script src="./pages-lisan-323.js?v=l03-23"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline323="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.23/citation-contexts.csv'
        check(page.count(csv_link)==1,'Expected the citation table link')
        page=page.replace(csv_link,'data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'citation-contexts.csv').read_bytes()).decode())
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds, {len(examples)} fixed examples and {len(controls):,} witness records.')





# These packs contain supporting passages but no targets in this release.
EVIDENCE_PACKS={256: '5f7e852d2ab017149a8c792c63e6ff2b5298c7ec',
 512: '5b1e5b67d68f5e5c2bcd7aed74570911d52c7ce8',
 1248: '935a4d84db28faed0d9141d6bd2aef55147df6e6',
 2176: '488a7491cb0961f9e5eeea4670f11d3166d8ede4',
 2272: '4f2d44f8384965a3a2c6e33af7f37640fbe55bff',
 2368: '545a8c9afc721d504ee21b91385dc1885fe287be',
 2528: 'f2b632e1fa55aa0e2deb625f341bec64bf6e3cf6',
 4480: 'f0136f879bf018699cd6a539e6e6cf7d14c699d6',
 4672: '9653fef8e0fdd6f113474da6e6b4aec9c3bf1676',
 4896: 'a48ce7102ada6f981395768eb0123031e0bca74a',
 5952: 'ea9de83d747442fbac764d6f2b18caf11c074aa9',
 6368: 'ba9ac3208ae73c2e75a8ebe7d2429b87bad26d2e',
 8256: 'cf20349beb73314698d0c4f2a9368abc2c986c97',
 8512: '39078b54a558dfbf0ec97d95b1295b36ee56b4bb',
 11520: '4675071aab61bd337184bce9dd1010f1b93a65fe',
 13056: '98a76c926b614c7c99de354db5ca1321c06b7259',
 17920: '3a92b6471a86aae68486fb4f3907b3d4a01b5a8c',
 18688: 'c1fb2c1b92196e19864ca6f1e4297fed6ec2bc11',
 19840: '5feebcd90b1cf98e8fda6e4976bdb80a4fa6cc2b',
 20832: 'a7cf6b2d5496362ac7d5bedcf969ef04b4638d95',
 21088: 'd7732a77cb770a324cd069eebd78174bce9baeaf',
 23456: '89df82c6094e9e187be9041db685b240e29b9a78',
 24640: '85ddc579f0e36ade889f9c5d58ecd0d08f317c1a',
 24672: 'd53504a912e137c6a9a52519aee4253b125b1263',
 24704: '25654dd33a8c84d8544f70fa91a09fc1b4322cc3',
 24832: '5adb941d7474128826783e478342420bdfd7a35c',
 25024: 'ae34a699d1c914a62cac06bb13f4e88123ad6178',
 25184: '6acf62c85897fbb6e2429b184e723bb759871778',
 25376: '0081e33400ab37a34a21d2055bd55889d3dcaa86',
 28672: '336ff4f9fc541f17aa5b7969cc04d96908e6d49a',
 29280: '00127b02d176216288e33fcbd97d140a2e4a53de',
 32704: '2ee58da37ea12bd3ba1744cd9c1ea0bba143f2a9',
 34464: 'f8a10f276c9d4f0402f397bda9891169fd0c06b5',
 36256: 'bb20cafc3a81f02795398456f1de7682c4cc0816',
 38464: '88b5e7d3342236856fc8ab8ae8457f0a23c8e7b9',
 38496: 'c3b2592b93c362b9c16832111229f96f9c602fa1',
 40512: '3292b5266959cb939cfa717cda8507ef90463859',
 41728: '5d7148c021690102dc1776933906e54ee57dd00d',
 42304: 'e3a1b34e3b804c767b842550c2a7840befc55051',
 45376: 'f959d5aa57f1eb1de56292f6fa91e7282c1cb200',
 45920: '6abaf75e2c31c357958ae04baa43714c0269d290',
 47360: '38d6ac734bdcb7f89274a221a364ef6ccc37a006',
 47584: 'd4e16569481ca177fa092dbd8c91bf2bd09a6a92',
 48704: '7aeaac407c6bf3156babdcca1ee2253d795a955e',
 48864: '6a714dddd71761772241d7445f9ed6ada347a576',
 49024: '938d912e49654252bb587306a1c75e83c2dba2e2',
 51296: 'f5f5e9e608c0d92b8e6e07e318f254cbb9d24890',
 51424: '0e1e31e5db12c0521c3db4c58c96cf01d7b0b698',
 53312: '5efb977fda27146a6ae5392904c72df79a63c904',
 55424: '75893a9d08a87d820a4e4fdda37ea60445b000f9',
 57152: '8fffb158117f89c4c706c740c67de83a569e01e3',
 57664: '3d1af5bddd198ba993c3e776d5855c1ea9cd7056',
 58208: 'a8c44d59c4023ad2975c7662ce09e304a0014c3d',
 58848: '62f636cd448e9f7d9b27508a2b105876758889b7',
 59424: '13b071c2cf373debcaff287356e91e0355687a71',
 59520: 'a553ff7874044584b2b5a06f572439a9371cdddc',
 62368: '672cd730146725f52b42c196f601e383d55334f6',
 69440: '57246f4b2265f764548209d48b603cbd1bae6ea8',
 69536: '426317ee0722e3515298713ab560acb1de2a210c',
 70240: '9daf6c2d9c914baddcdb0e1091f2b3b70a622fc8',
 72256: 'e40026f073a01e7c84cd173ae481119238821da1',
 75136: '13b656f26f4a859c4208c9dc8bda7b3f2be1401a',
 80288: 'f0c89e99e6d88cb176d35c6898ac091be8c4ecf6',
 83072: '3551ac6027debab5a3be5722c810c40588040452',
 86944: 'b6d188112824da1ed6c5539b198be64ce0a38852',
 89216: '1fffbefc434ac13574438468dcd6c864c5cca3cb',
 89248: '2f16ff614fa998e14ef4b2312cb708174facddf7',
 89568: '6815957b6e8156aadb15a3bf96f3458b6ec2533f',
 90528: '8c2aa78591de12551bc5747932845a2effbaaf6b',
 92928: '5792364f5940ecfb340d0dc4db59c0be9d8fa19c',
 93856: '8bf44177bae6a032c83a9b966843938c8616f252',
 94784: '1b26f8efe06db1a1091ab28cc8e7f267455a9659',
 96832: 'd5663e544b4dbc3ec15833673c696a3699a98954',
 96896: '431fd81c3549256136556d549cde58247382476a',
 98912: 'cace9d912f7414b55cc54a439eab52e2afa0b05d',
 99040: '2327fe021494e7459ca71f08f3f542abe2937588',
 99616: '96d50e4af360585a6bfe2d8d4636007d0b03cb89',
 99648: '1f745f40093f610ce81824c986691b0569e36304',
 100480: 'fe0f52461dedffdc7b777bdd8a79d7d87a90f055',
 102080: '1ec8d9d406662635921ba6ee7b8f6e4c788945c7',
 102112: 'ceb838988d5f4c167dcc0e73a4d7bf392423fa9c',
 102656: '8f76f79669d1afbf67e5043eb5f547c590ed3265',
 102688: '6ddb32612a48836d2cc7ecfd518c5dc363c9eb54',
 103616: 'e5e345787e7506c9b6cf73bf43452f2f080fadbf',
 103776: 'ddcb62212d2773437cb6aa87e5caa51d685fd892',
 105280: 'e37cee7817e2f4ffb935ea94490b64523223026a',
 105952: 'b5a2c7b5e940f0c681b21459f3c18801ac34ff3f',
 107136: '11436de972f9f2e0c87b8b71998e78cc6fcc5e06',
 107808: '66133c9f6dd5f4cf500e2a22eee5163e0b069f38',
 112096: '291dce0878c5cfd5c626eab30878304cb7b8ace8',
 114656: '121c9caf867f40a8d5f89edfba9e2c855074d6a7',
 115008: '9b956a1189523a85e5421b1f5790208a838080b0',
 116256: 'c4bf0261dbec84ba513d85438a7051f4e4f4b1a9',
 116672: '63b1dcfd2bbdee6488b65d637fdb038f42603a0e',
 117216: 'eaf4c074d7e708b44d310305eb6f39c5303d4e73',
 119424: '74450ff83ce507875a22ff49e373405f21117ac1',
 121376: '9c912f45b94653fed21964b5d492615dbc85bffb',
 121600: '3ae6f309304e581a84c030cbfdf7fe58df32bbd9',
 127264: '410aef63b8e9e42be9a3c458563028051dec165c',
 127904: 'f19aa4c2263790bffd0c024e1348572333257a3d',
 128416: '4a656846848f7b423b0f72e58fad8d702d60222e',
 129888: '72724e9fd4513e4736fc525991ddabd6c9aa8398'}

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
    check(set(requests)==set(pins) and len(pins)==860,'Reader pack coverage')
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
    check((passages,tokens)==(27520,628790),'Reader pack totals')
    print(f"Checked {len(controls)} targets and {len(links)} linked phrases in {len(pins)} reader packs.")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.23 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    p.add_argument('--packs',type=Path,help='Local reader directory containing the numbered .json.gz files')
    args=vars(p.parse_args())
    packs=args.pop('packs')
    verify(**args)
    if packs:
        verify_packs(packs)
