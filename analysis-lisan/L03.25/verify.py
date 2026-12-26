"""Verify the L03.25 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1280,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=2300),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==134,'Heading totals')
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
    check([n for n,r in by_id.items() if r['parallel']=='41:51:11']==[1257584,1257674],'Two quotations of the same words')
    check([n for n,r in by_id.items() if r['reference_basis']=='reading']==[1872161,2729451] and not by_id[2729451]['variant'],'Reading reports')
    check(by_id[1872161]['surface']=='جفالا' and by_id[1872161]['excluded_reference']=='13:17:31' and not by_id[1872161]['parallel'],'Reported variant')
    check(INHERITED=={2636464:'4:29:5'} and by_id[2636464]['reference_basis']=='gloss' and not by_id[2636464]['parallel']
          and by_id[2636464]['excluded_reference']=='2:188:2','Paraphrase and automatic match')
    check(by_id[2883646]['parallel']=='4:2:9' and by_id[2883646]['comparison']=='Same','Quotation in إلى')
    def variants(word):
        return [r['variant'] for r in rows if r['surface']==word]
    check(variants('يأخذن')==['2331']*4+['2331f']*4,'Emphatic and feminine plural')
    check(variants('عرضهم')==['2365t','2365','2365','2365n','2365n','2365n','2365s','2365n'],'Two nouns and two verbs')
    check(variants('والبجة')==['2373']+['2373i']*4+['2373']*3,'Two interpretations of the report')
    check(variants('العلج')==['2386h','2386','2386t','2386','2386','2386','2386h','2386'],'Animal, human and plant')
    check(variants('فعلنا')==['2330n']+['2330']*4+['2330w']+['2330']*2,'Deverbal noun, verb and quoted pattern')
    check(variants('النيدلان')==['2391','']+['2391']*6,'Bracketed repetition')
    check({n for n,r in by_id.items() if r['parent_reason'] and r['variant']}==
          {2428213,2428220,2352402,377958,2800095,2800374,215938,398559,2289868},'New proposals for earlier holds')
    split=by_id[648716]
    check(not split['variant'] and not split['left'] and not split['right'] and split['previous_if_initial'].endswith(' آ')
          and split['next_if_final'].startswith('نت '),'Broken verse')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==792 and len(seen-selected)==488,'Decision totals')
    check(len(summary)==394 and len(report)==len(VOCAB)==197,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:294],(294,480,9,471)),('new',summary[294:],(100,800,783,17))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-1115-1087-1011-990-972-883-866-865-827-784-len(selected)==stats['remaining_blanks']==108852,'Blank coverage')
    check(stats['cumulative_added']==77713+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==6,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'short':3,'fragment':1,'reading':2,'excluded':8,'gloss':1,'L03.1':2},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==2,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Same':3,'Open':2,'Different':1},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==26,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1169 and stats['internal_links']==sum(map(len,full['support'].values()))==2711,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    check([n for n,r in by_id.items() if r['comparison']=='Different']==[2741464],'One tag difference')
    diff=by_id[2741464]
    check(diff['parallel']=='43:36:11' and diff['lemma']==diff['ledger_lemma'] and diff['root_or_key']==diff['ledger_root']
          and (diff['pos'],diff['ledger_pos'])==('adjfaiil','adjsplmsinplu'),'Preserve distinct POS labels')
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
    examples={187488: '2301',
 187507: '2301v',
 187532: '2301s',
 187550: '2301s',
 187878: '2302',
 187879: '2303',
 189558: '2304',
 189653: '2305',
 192809: '2306',
 197164: '2307',
 197484: '2307v',
 197595: '2308',
 197670: '2307t',
 197968: '2308t',
 199501: '2309',
 202558: '2310',
 205429: '2311',
 205503: '2312',
 206558: '2313',
 206649: '2313h',
 206671: '',
 206674: '2313h',
 211498: '2314',
 211800: '2315',
 212909: '2316',
 213835: '2317',
 213861: '2318',
 215938: '2233r',
 221498: '2319',
 223161: '2320',
 223718: '2321',
 223723: '2321v',
 223774: '2321d',
 223775: '',
 223813: '2321w',
 227374: '2322',
 233533: '2323',
 234018: '2324',
 237032: '2325',
 241665: '2326',
 242783: '2327',
 242953: '2328',
 243395: '2329',
 245601: '2330n',
 247098: '2331',
 249241: '2332',
 250979: '2333',
 254222: '2334',
 255471: '2335',
 262854: '2336',
 263008: '2337',
 263625: '2338',
 268602: '2339',
 269732: '2340',
 269838: '2341',
 270112: '2342',
 273362: '2343n',
 278834: '2344',
 283196: '2345n',
 283198: '2345',
 288488: '2346',
 288864: '2347',
 290924: '2348',
 293243: '2349',
 304682: '2350',
 305414: '2351',
 307983: '2352',
 309254: '2353',
 309416: '2354',
 309457: '2354b',
 312628: '2355',
 312729: '',
 313299: '2356',
 314910: '2357',
 316831: '2358',
 321842: '2359',
 322996: '2360',
 326192: '2361',
 327161: '2362',
 327163: '2363',
 327958: '2364',
 329134: '2365t',
 331838: '2366',
 331932: '2367',
 332061: '2368v',
 333176: '2369',
 333270: '2369m',
 333488: '',
 334413: '2369i',
 337853: '2371',
 337946: '2371q',
 337990: '2371d',
 338093: '2371t',
 339227: '',
 339708: '2373',
 339829: '2373i',
 339855: '2373i',
 340239: '2374',
 341306: '2375',
 342499: '2376',
 348743: '2377p',
 349977: '2378',
 357615: '2379',
 360818: '2380',
 360821: '2380n',
 360828: '2380w',
 360830: '2380d',
 360832: '2380m',
 360919: '2380e',
 360925: '2380y',
 362821: '2381',
 366737: '2382',
 368066: '2373i',
 368094: '2373i',
 368138: '2373',
 368351: '2383',
 370063: '2384',
 370931: '2385',
 372234: '2386h',
 373596: '2387',
 374980: '2388',
 375177: '2388n',
 375392: '2388p',
 377412: '2389',
 377926: '2386',
 377958: '2016r',
 377984: '2386t',
 378396: '2384v',
 378912: '2312e',
 381110: '2390',
 383165: '2391',
 383166: '',
 383641: '2392',
 384679: '2393',
 387359: '2394',
 391170: '2395',
 392064: '2396',
 392083: '2396s',
 392262: '2396m',
 392384: '2396p',
 394352: '2397p',
 395458: '2398',
 396476: '2399',
 397420: '2400',
 398559: '2233r',
 404856: '2330',
 404872: '2330',
 422862: '2330',
 440988: '2365',
 459996: '2380',
 489155: '2363k',
 523491: '2331',
 545117: '2372',
 545158: '2368n',
 545347: '2372d',
 551653: '',
 551654: '',
 551655: '',
 562777: '2397p',
 612228: '2376p',
 621497: '',
 624542: '',
 633698: '2370',
 667788: '2370a',
 667793: '2370p',
 670672: '2331',
 716087: '2377',
 716144: '',
 722570: '2377',
 722580: '2377',
 722621: '2377p',
 754894: '',
 769646: '2382',
 784754: '2343',
 793349: '2355',
 807280: '2324h',
 829027: '2394p',
 842664: '2331',
 873027: '',
 882892: '',
 901270: '2355',
 908190: '',
 908347: '',
 972409: '2386',
 972488: '2386',
 979730: '2397p',
 980949: '',
 1035717: '2386',
 1042745: '2343n',
 1048869: '2387a',
 1064154: '2348t',
 1078554: '2339q',
 1079649: '2355',
 1114699: '2360v',
 1123072: '',
 1123076: '',
 1123104: '',
 1123109: '',
 1123123: '',
 1125201: '2310j',
 1125211: '2310p',
 1125223: '2310s',
 1132091: '2331f',
 1139787: '2391',
 1163339: '2340f',
 1244085: '2330',
 1252130: '2344b',
 1252612: '2344q',
 1252655: '2344n',
 1255103: '',
 1255313: '2313b',
 1257584: '2397',
 1257674: '2397',
 1257952: '2365',
 1259717: '2365n',
 1259727: '2365n',
 1259731: '2365n',
 1260409: '2365s',
 1277491: '2386h',
 1300285: '2331f',
 1308228: '2343',
 1370583: '',
 1391887: '2318n',
 1392215: '2318g',
 1399372: '2357p',
 1401197: '',
 1437794: '2301s',
 1476762: '2368',
 1476845: '2368s',
 1507839: '2335g',
 1507871: '2335h',
 1507874: '2335l',
 1507992: '2335n',
 1518911: '2391',
 1558956: '',
 1591537: '2330w',
 1592357: '2397p',
 1686103: '2307p',
 1687213: '2355',
 1707591: '2331f',
 1716688: '2343',
 1745002: '2316m',
 1745097: '',
 1745119: '2301s',
 1745560: '2316d',
 1745591: '2316',
 1745779: '2316',
 1745792: '2316p',
 1745801: '2316k',
 1778164: '2343n',
 1789038: '2391',
 1825173: '2382',
 1852114: '2382',
 1872017: '2324h',
 1872123: '2324',
 1872129: '2324',
 1872161: '2324z',
 1873146: '2319h',
 1882303: '2313',
 1886415: '',
 1886425: '',
 1911997: '',
 1911998: '',
 1912135: '',
 1912622: '2313',
 1934257: '2359q',
 1949934: '',
 1970454: '2377',
 1973099: '2382',
 1981416: '',
 1990148: '2316a',
 2062374: '2391',
 2062385: '2391',
 2062412: '2391',
 2065668: '2314s',
 2065857: '2314p',
 2067396: '2382',
 2072962: '2331f',
 2108314: '2328j',
 2108620: '',
 2117375: '2372p',
 2184328: '2386',
 2185022: '2301s',
 2248376: '',
 2289868: '1898r',
 2352402: '1946r',
 2352405: '2324w',
 2366264: '2377',
 2366276: '2377',
 2404589: '2382',
 2408872: '',
 2428213: '1891r',
 2428220: '1891r',
 2441368: '2397',
 2449057: '',
 2452836: '',
 2499846: '2338n',
 2501988: '2373',
 2502028: '2373',
 2512751: '',
 2539281: '2330',
 2539283: '2330',
 2546576: '2397p',
 2579388: '2365n',
 2606488: '',
 2607726: '2306b',
 2620974: '',
 2621199: '',
 2630672: '',
 2636464: '2355',
 2643736: '2355',
 2644142: '',
 2673521: '',
 2703370: '2343p',
 2729037: '2301s',
 2729451: '',
 2735896: '',
 2741464: '2382',
 2796656: '2332m',
 2796685: '2332q',
 2796912: '2332b',
 2800095: '2168r',
 2800374: '2168p',
 2800409: '',
 2802939: '2343',
 2803774: '',
 2883646: '2355'}
    unrestricted=[r['surface'] for r in read(HERE/'remaining-top-100.csv')]
    fresh=[r['surface'] for r in read(HERE/'next-100.csv')]
    check(unrestricted[0]=='صفر' and fresh==unrestricted[1:]+['نجت'],'Avoid counting older holds twice')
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
    prev=HERE.parent/'L03.24'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.24 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.24')
        for s,q in zip(summary[294:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-325.html').read_text('utf8')
        js=(site/'pages-lisan-325.js').read_text('utf8')
        tag='<script src="./pages-lisan-325.js?v=l03-25"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline325="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.25/citation-contexts.csv'
        check(page.count(csv_link)==1,'Expected the citation table link')
        page=page.replace(csv_link,'data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'citation-contexts.csv').read_bytes()).decode())
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds, {len(examples)} fixed examples and {len(controls):,} witness records.')





# These packs contain supporting passages but no targets in this release.
EVIDENCE_PACKS={32: '204bf4e7b43081b84777c8fd358f39b2fc86d4fe',
 512: '5b1e5b67d68f5e5c2bcd7aed74570911d52c7ce8',
 1248: '935a4d84db28faed0d9141d6bd2aef55147df6e6',
 1472: '15cc3e32ac3a4b278a1899a63db7227bb100b469',
 2176: '488a7491cb0961f9e5eeea4670f11d3166d8ede4',
 2272: '4f2d44f8384965a3a2c6e33af7f37640fbe55bff',
 2368: '545a8c9afc721d504ee21b91385dc1885fe287be',
 2528: 'f2b632e1fa55aa0e2deb625f341bec64bf6e3cf6',
 2752: '302146c13a97f61c2834b004781ae715b70d122b',
 3040: 'ac9a193ecee7c35f04a9c5de3aa92f5f7b5a2446',
 3488: 'b63b7bd1484bfbab871cce0668b7b41a297b1fed',
 4480: 'f0136f879bf018699cd6a539e6e6cf7d14c699d6',
 4896: 'a48ce7102ada6f981395768eb0123031e0bca74a',
 5632: '9ce83f381f41e3ef25464a83bf36fa7057d1d7af',
 5952: 'ea9de83d747442fbac764d6f2b18caf11c074aa9',
 6368: 'ba9ac3208ae73c2e75a8ebe7d2429b87bad26d2e',
 7136: 'edd7e54efd78f0b2db27b9b0d1901c1b0809f158',
 7168: 'c333441fbe4f66fc1845f91864d3368b7700be74',
 7360: '1b83096011877dc18f2bebebfc12120f58c3ac0b',
 9600: '24d2eda3599f35708e9a718f3d1f72c52faa3621',
 14048: 'fa0911d65cc393edefa6ce7042212f99b63fdba5',
 14272: '7a8c938d704799c4ecaf40bb3f57ebbcb179cc8a',
 16640: 'c7177c768e1ae84d9bdae8797dcc54bdea939ed5',
 17920: '3a92b6471a86aae68486fb4f3907b3d4a01b5a8c',
 18688: 'c1fb2c1b92196e19864ca6f1e4297fed6ec2bc11',
 19840: '5feebcd90b1cf98e8fda6e4976bdb80a4fa6cc2b',
 20832: 'a7cf6b2d5496362ac7d5bedcf969ef04b4638d95',
 21088: 'd7732a77cb770a324cd069eebd78174bce9baeaf',
 23232: 'aadfbea0de061a898cb3809ffd3a434af85be77f',
 23456: '89df82c6094e9e187be9041db685b240e29b9a78',
 24640: '85ddc579f0e36ade889f9c5d58ecd0d08f317c1a',
 24672: 'd53504a912e137c6a9a52519aee4253b125b1263',
 24704: '25654dd33a8c84d8544f70fa91a09fc1b4322cc3',
 24832: '5adb941d7474128826783e478342420bdfd7a35c',
 25024: 'ae34a699d1c914a62cac06bb13f4e88123ad6178',
 25376: '0081e33400ab37a34a21d2055bd55889d3dcaa86',
 28320: '1ae480c7d4c971ad7ab46e9fe3cc0ed7896005f2',
 28672: '336ff4f9fc541f17aa5b7969cc04d96908e6d49a',
 29152: '068fea08945dd93aa5a8bdf6deb8f5414f7e6439',
 29280: '00127b02d176216288e33fcbd97d140a2e4a53de',
 30336: 'b3f8d12c46125b75df3a851a4cc3c1a5f35ae67e',
 36256: 'bb20cafc3a81f02795398456f1de7682c4cc0816',
 38496: 'c3b2592b93c362b9c16832111229f96f9c602fa1',
 39552: '278d48e95e419c92e036ffb1995dcc23075852f4',
 40512: '3292b5266959cb939cfa717cda8507ef90463859',
 41728: '5d7148c021690102dc1776933906e54ee57dd00d',
 42304: 'e3a1b34e3b804c767b842550c2a7840befc55051',
 45376: 'f959d5aa57f1eb1de56292f6fa91e7282c1cb200',
 45920: '6abaf75e2c31c357958ae04baa43714c0269d290',
 47360: '38d6ac734bdcb7f89274a221a364ef6ccc37a006',
 48704: '7aeaac407c6bf3156babdcca1ee2253d795a955e',
 48768: 'fb601b25d052f4cccaf8015a1c9db080be97b95f',
 48864: '6a714dddd71761772241d7445f9ed6ada347a576',
 49024: '938d912e49654252bb587306a1c75e83c2dba2e2',
 49344: 'c5a4595fbcadf1665db4f0761c468c150f6cad22',
 51840: '669159e632379e4a5b40aa4a521de29679451d6c',
 52800: '8008035a3bd63dccae280aaae9ac73f8bbe16157',
 53312: '5efb977fda27146a6ae5392904c72df79a63c904',
 55232: '558e2c93d1b8e48c42d9f007c7aee0875fd709ca',
 55424: '75893a9d08a87d820a4e4fdda37ea60445b000f9',
 55872: '8698e960890f6a66841a9fb443b952a56ab227df',
 57152: '8fffb158117f89c4c706c740c67de83a569e01e3',
 58208: 'a8c44d59c4023ad2975c7662ce09e304a0014c3d',
 58848: '62f636cd448e9f7d9b27508a2b105876758889b7',
 59424: '13b071c2cf373debcaff287356e91e0355687a71',
 59520: 'a553ff7874044584b2b5a06f572439a9371cdddc',
 59552: 'c145823b5ed2f3ca323bdfbef79e55512378d7af',
 59648: '0226d5b68fdfa8754e2b912dc9b1cf42938bec92',
 61248: 'e2c584734ec162f2e8288cd39b0cd83e11febff7',
 62368: '672cd730146725f52b42c196f601e383d55334f6',
 68928: '9a1794c47a7cda9898e0e397f9f2d4cfff8c07a1',
 69536: '426317ee0722e3515298713ab560acb1de2a210c',
 72256: 'e40026f073a01e7c84cd173ae481119238821da1',
 72608: '70c2d917dc573c7b991f43362e0e7f9293675078',
 75136: '13b656f26f4a859c4208c9dc8bda7b3f2be1401a',
 76224: '4f440810f7fc4f81cbc7381e7bc1dc3bea23eda0',
 76512: '8fe0f2dc9721a2ee98c46ede8a039218eef8e598',
 77696: '44a309163db9ccbd61175ae1860c68b513ee4254',
 78592: '34851644113c4540c632914d46e0e4c9cd7f6fd9',
 80288: 'f0c89e99e6d88cb176d35c6898ac091be8c4ecf6',
 83072: '3551ac6027debab5a3be5722c810c40588040452',
 83328: '9c91ba72f8e746cb86d8469be459b4f4c496da96',
 84384: '863c47fa344134de6cbd0f7069f8d49702be3a71',
 86944: 'b6d188112824da1ed6c5539b198be64ce0a38852',
 87456: '5f8666e8aa9cab60e5c4022030ecbf5d667324dc',
 88736: '09a4b4a3178fa01d202f30fc5e1ca3bffc0a2bae',
 89216: '1fffbefc434ac13574438468dcd6c864c5cca3cb',
 89248: '2f16ff614fa998e14ef4b2312cb708174facddf7',
 89568: '6815957b6e8156aadb15a3bf96f3458b6ec2533f',
 90528: '8c2aa78591de12551bc5747932845a2effbaaf6b',
 90976: 'a576d394c53ab8555c0ba4da6dcfa76e74a2ea99',
 91616: 'ddb6130024a06165af7fcb7743078ed363ceadba',
 92928: '5792364f5940ecfb340d0dc4db59c0be9d8fa19c',
 93024: '63e8d4f45677baa82fc65bc75e1adbe2e9d47614',
 94784: '1b26f8efe06db1a1091ab28cc8e7f267455a9659',
 96032: 'e0e709d36441016554bf570ee3da656621b24d8e',
 96832: 'd5663e544b4dbc3ec15833673c696a3699a98954',
 98592: '30de08c6046a419761637df3e72108a464a041cf',
 98880: 'fe30c4d525575e7cd3cf539577ea5869cbfb7949',
 99040: '2327fe021494e7459ca71f08f3f542abe2937588',
 99616: '96d50e4af360585a6bfe2d8d4636007d0b03cb89',
 99648: '1f745f40093f610ce81824c986691b0569e36304',
 100480: 'fe0f52461dedffdc7b777bdd8a79d7d87a90f055',
 102080: '1ec8d9d406662635921ba6ee7b8f6e4c788945c7',
 102112: 'ceb838988d5f4c167dcc0e73a4d7bf392423fa9c',
 102656: '8f76f79669d1afbf67e5043eb5f547c590ed3265',
 102688: '6ddb32612a48836d2cc7ecfd518c5dc363c9eb54',
 102752: '281e1a2fc76f8586dcff181075f086ed531dc429',
 103616: 'e5e345787e7506c9b6cf73bf43452f2f080fadbf',
 105280: 'e37cee7817e2f4ffb935ea94490b64523223026a',
 107136: '11436de972f9f2e0c87b8b71998e78cc6fcc5e06',
 110656: '04e29f3d565a206cea9a1c461936638bddd7f4b3',
 111840: '9445d2e1c62a67c8d4d6d41ec2c6b7bd78955d1a',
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
 121600: '3ae6f309304e581a84c030cbfdf7fe58df32bbd9',
 123200: '54dfd19102b68d75fdc43952d000bfe68f79c143',
 124384: '92bff5687a5a43c2b89165ad6f88fae3df571297',
 125472: '0932b598085ed6c9ee4da39e8823e1893d751e73',
 126080: '29fa6a27a79fe9a0927adc9dddbc883126155c32',
 127072: '23775f61bd6e92bbe30f8ca11818a9143fb49232',
 127264: '410aef63b8e9e42be9a3c458563028051dec165c',
 127904: 'f19aa4c2263790bffd0c024e1348572333257a3d',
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
    check(set(requests)==set(pins) and len(pins)==985,'Reader pack coverage')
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
    check((passages,tokens)==(31520,716276),'Reader pack totals')
    print(f"Checked {len(controls)} targets and {len(links)} linked phrases in {len(pins)} reader packs.")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.25 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    p.add_argument('--packs',type=Path,help='Local reader directory containing the numbered .json.gz files')
    args=vars(p.parse_args())
    packs=args.pop('packs')
    verify(**args)
    if packs:
        verify_packs(packs)
