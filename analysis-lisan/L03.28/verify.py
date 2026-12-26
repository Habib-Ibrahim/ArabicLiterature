"""Verify the L03.28 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1221,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=2600),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==115,'Heading totals')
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
    check([n for n,r in by_id.items() if r['parallel']]==[25045,25126,589630,754894,1370583,1381758,1486544,2639141,2639166,2639220],'Direct quotations')
    check([n for n,r in by_id.items() if r['reference_basis']=='reading']==[25072,2639192,2729451],'Reported readings')
    check([n for n,r in by_id.items() if r['reference_basis']=='gloss']==[1382372],'Illustrative example')
    check(len(items)==70 and len([t for t in items if t['role']=='other'])==44,'Comparison table')
    def variants(word):
        return [r['variant'] for r in rows if r['surface']==word]
    check(variants('بعني')==['2659','2659','2659p']+['2659']*4,'Sale or quoted word')
    check(variants('بالعنبر')==['2676','2676p']+['2676']*5,'Name or substance')
    check(variants('هواجر')==['2688']*2+['2688n']*3+['2688']*2,'Heat or speech')
    check(variants('الخبيبة')==['2689','2689','2689m','2689m','2689w','2689t','2689r'],'Five uses')
    check(variants('وعدده')==['2699','2699','2699v','2699','2699v','2699v','2699'],'Number or verb')
    check({n for n,r in by_id.items() if r['parent_reason'] and r['variant']}=={1483255,537066,36637},'Earlier holds')
    split=by_id[648716]
    check(not split['variant'] and not split['left'] and not split['right'] and split['previous_if_initial'].endswith(' آ')
          and split['next_if_final'].startswith('نت '),'Broken verse')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==711 and len(seen-selected)==510,'Decision totals')
    check(len(summary)==420 and len(report)==len(VOCAB)==169,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:320],(320,497,3,494)),('new',summary[320:],(100,724,708,16))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-1115-1087-1011-990-972-883-866-865-827-784-792-790-801-len(selected)==stats['remaining_blanks']==106550,'Blank coverage')
    check(stats['cumulative_added']==80096+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==10,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'short':7,'fragment':1,'reading':3,'excluded':12,'gloss':1,'L03.1':2},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==2,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Open':2,'Same':8},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==30,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1141 and stats['internal_links']==sum(map(len,full['support'].values()))==2351,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    check(all(r['comparison']=='Same' if r['variant'] else r['comparison']=='Open' for r in rows if r['parallel']),'Preserve unanswered comparisons')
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
    examples={633: '2625',
 4081: '2626',
 6367: '2627',
 7024: '2628',
 8047: '2629',
 10250: '2630',
 10350: '2631',
 12418: '2633',
 12513: '2634',
 14133: '2635',
 14721: '2636',
 16629: '2637',
 17986: '2638',
 18666: '2639',
 18910: '2640',
 19501: '2641',
 20066: '2642',
 20100: '',
 20144: '2644',
 20316: '2645',
 25045: '2646',
 25072: '2646',
 25126: '2646',
 26251: '2647',
 26343: '2648',
 29641: '2649',
 30873: '2650',
 36637: '2188r',
 37139: '',
 37181: '2652',
 37949: '2653',
 40088: '2654',
 42653: '2655',
 46473: '2656',
 46868: '2657',
 48189: '2658',
 49277: '2659',
 49834: '2660',
 51103: '2661',
 51373: '2662',
 55016: '2663',
 56867: '2664',
 57515: '2665',
 59299: '2666',
 60180: '2667',
 61743: '2668',
 63330: '2669',
 64844: '2670',
 66193: '2671',
 66432: '2672p',
 66541: '2672',
 69969: '2673',
 71208: '',
 72665: '2675',
 73069: '2676',
 77366: '2677',
 77870: '',
 77873: '',
 78039: '2679',
 78056: '2679h',
 78069: '2679h',
 79397: '2680',
 79739: '2681d',
 79782: '2682',
 79790: '2683',
 79805: '2682p',
 81706: '2684',
 81975: '2685',
 83776: '2686',
 84638: '2687',
 86194: '2688',
 93607: '2689',
 93613: '2689',
 93910: '2690',
 95577: '2691',
 96227: '2692',
 97339: '2693',
 98506: '2694',
 98909: '2695',
 100229: '',
 101221: '2697',
 104386: '2698',
 104999: '2699',
 105945: '2700t',
 114083: '2689m',
 114110: '2689m',
 114124: '2689w',
 114361: '2689t',
 114481: '2689r',
 171010: '2688',
 184214: '2648n',
 221049: '2676p',
 221074: '2700',
 224707: '2677',
 226498: '2676',
 241323: '2666',
 243397: '2693',
 243411: '2693',
 243711: '2693l',
 244743: '2693g',
 245014: '2693g',
 286581: '',
 300018: '',
 312729: '',
 362731: '2671p',
 364464: '2699',
 378181: '2695',
 378197: '2695',
 383166: '',
 426161: '2678',
 470315: '2692',
 495430: '2625k',
 537066: '2179r',
 545406: '2681',
 551653: '',
 551654: '',
 551655: '',
 566160: '2680',
 589630: '2699v',
 621497: '',
 624542: '',
 673160: '',
 699358: '2692',
 714953: '2697',
 716144: '',
 742388: '2699',
 754894: '',
 758183: '2643',
 833172: '2653n',
 851866: '2697n',
 851959: '2698n',
 873027: '',
 881430: '2679',
 947961: '2697q',
 980949: '',
 984862: '2674',
 987553: '2666a',
 987588: '2666v',
 987952: '2666a',
 987968: '2666',
 988116: '2666d',
 1004344: '2643',
 1011973: '2688n',
 1012053: '2688n',
 1012100: '2688n',
 1038561: '2691',
 1038575: '2691',
 1097117: '2643',
 1099562: '2668s',
 1099724: '2668m',
 1123072: '',
 1123076: '',
 1123104: '',
 1123109: '',
 1123123: '',
 1165632: '2679',
 1208288: '2632',
 1223858: '2688',
 1259304: '2692',
 1262447: '2697',
 1296265: '2694n',
 1307462: '',
 1337493: '2678l',
 1355921: '2688',
 1370583: '',
 1375864: '2683a',
 1380530: '2637',
 1381758: '2699v',
 1382372: '2699v',
 1385558: '2695',
 1385611: '2696',
 1391493: '2676',
 1401197: '',
 1463605: '2680',
 1483238: '',
 1483255: '1797r',
 1483295: '',
 1483365: '2679',
 1483367: '',
 1483472: '',
 1483475: '',
 1483507: '',
 1483526: '',
 1486544: '2691k',
 1503405: '2656n',
 1567644: '2643',
 1599433: '2643',
 1603349: '',
 1613878: '2696',
 1613918: '2696',
 1613939: '2696',
 1636891: '2640a',
 1664189: '2639n',
 1664495: '2639g',
 1753761: '2676',
 1777815: '2601',
 1777836: '2601',
 1778009: '2601a',
 1778056: '2601a',
 1778147: '2601a',
 1778176: '2692',
 1778374: '2601',
 1778384: '2601a',
 1778570: '',
 1785713: '2602',
 1785719: '2602',
 1785774: '2602',
 1785929: '2602',
 1785947: '2602',
 1785957: '2602',
 1799655: '2676',
 1800722: '2603',
 1800724: '2603',
 1800747: '2603',
 1800756: '2603',
 1810871: '2604',
 1810887: '2604',
 1818719: '2602',
 1819926: '2602',
 1884190: '2605',
 1884200: '2605',
 1884239: '2605',
 1884262: '2605',
 1884281: '2605',
 1884289: '2605',
 1886415: '',
 1886425: '',
 1902852: '2674',
 1902879: '2674',
 1914605: '2690d',
 1925029: '2606',
 1973917: '2607',
 1990651: '2608',
 1990753: '2608s',
 1990772: '2608n',
 1991097: '2609',
 2016947: '2610',
 2017309: '2610p',
 2017383: '2610n',
 2044593: '2611',
 2044621: '2611',
 2044639: '2611',
 2044657: '2611',
 2044681: '2611',
 2044699: '2611',
 2044720: '2611a',
 2044736: '2611n',
 2065752: '2603',
 2110516: '2676',
 2119115: '2612',
 2122774: '2613',
 2126963: '2654',
 2127059: '2654',
 2127066: '2654d',
 2127112: '',
 2158080: '2605',
 2158108: '2605',
 2161597: '2614',
 2161792: '2614a',
 2161797: '2614p',
 2161943: '2693',
 2170629: '2700',
 2227986: '2691s',
 2228291: '2615',
 2228362: '2615n',
 2239643: '2616',
 2239733: '2616k',
 2245840: '2617',
 2245873: '2617',
 2245904: '2617',
 2245907: '2617',
 2245913: '2617f',
 2245937: '',
 2246068: '',
 2246104: '2617',
 2283238: '2603',
 2303699: '2700t',
 2303701: '2700',
 2305861: '2643',
 2313299: '2613g',
 2314521: '2677z',
 2314582: '2677k',
 2314589: '2677k',
 2314657: '2677',
 2315002: '2677s',
 2371297: '2618',
 2371298: '2618',
 2371300: '2618',
 2371301: '',
 2371640: '2618m',
 2371726: '2618m',
 2371753: '2618m',
 2371756: '2618m',
 2381857: '2674',
 2384932: '2603',
 2389506: '2699',
 2393572: '2697',
 2408872: '',
 2409847: '2695',
 2422098: '2691',
 2425123: '',
 2437833: '2696',
 2444416: '2697w',
 2447765: '2680',
 2447822: '2680',
 2449057: '',
 2452836: '',
 2473772: '',
 2474753: '2679',
 2474755: '',
 2482134: '',
 2502673: '2654',
 2502752: '2654',
 2508547: '',
 2512751: '',
 2514083: '',
 2514086: '',
 2514212: '2619',
 2514327: '2619t',
 2514493: '2619t',
 2514745: '2619t',
 2514981: '2619a',
 2547497: '',
 2549099: '2625n',
 2572132: '2620',
 2579415: '2695',
 2579956: '2621',
 2594527: '2637',
 2594926: '2637',
 2594939: '2637',
 2594973: '2637',
 2595000: '2637',
 2596654: '2622',
 2606488: '',
 2620334: '2623',
 2620974: '',
 2621199: '',
 2630672: '',
 2636830: '2614d',
 2639141: '2646',
 2639166: '2646',
 2639192: '2646',
 2639220: '2646',
 2647453: '2622n',
 2648666: '2622t',
 2652023: '',
 2652843: '2700t',
 2679159: '2603',
 2689771: '2659p',
 2708386: '2604',
 2712764: '2604p',
 2712803: '2604',
 2712811: '2604',
 2712933: '2604',
 2713016: '2604',
 2718922: '',
 2729451: '',
 2740554: '2691',
 2744078: '2680',
 2745706: '2619',
 2755521: '2700t',
 2803774: '',
 2807061: '2651',
 2823419: '2624',
 2844176: '2607n',
 2844388: '2607b',
 2844893: '2696',
 2848786: '2680',
 2867978: '2656v'}
    unrestricted=[r['surface'] for r in read(HERE/'remaining-top-100.csv')]
    fresh=[r['surface'] for r in read(HERE/'next-100.csv')]
    check(unrestricted[0]=='صفر' and fresh==unrestricted[1:]+['الخبيت'],'Avoid counting older holds twice')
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
    prev=HERE.parent/'L03.27'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.27 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.27')
        for s,q in zip(summary[320:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
    twentysixth=HERE.parent/'L03.26'
    if (twentysixth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((twentysixth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.26')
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
        page=(site/'lisan-328.html').read_text('utf8')
        js=(site/'pages-lisan-328.js').read_text('utf8')
        tag='<script src="./pages-lisan-328.js?v=l03-28"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline328="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.28/citation-contexts.csv'
        check(page.count(csv_link)==1,'Expected the citation table link')
        page=page.replace(csv_link,'data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'citation-contexts.csv').read_bytes()).decode())
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds, {len(examples)} fixed examples and {len(controls):,} witness records.')





# These packs contain supporting passages but no targets in this release.
EVIDENCE_PACKS={256: '5f7e852d2ab017149a8c792c63e6ff2b5298c7ec',
 512: '5b1e5b67d68f5e5c2bcd7aed74570911d52c7ce8',
 1248: '935a4d84db28faed0d9141d6bd2aef55147df6e6',
 1472: '15cc3e32ac3a4b278a1899a63db7227bb100b469',
 2176: '488a7491cb0961f9e5eeea4670f11d3166d8ede4',
 2528: 'f2b632e1fa55aa0e2deb625f341bec64bf6e3cf6',
 3616: '6602ebebd48edcd4f62a056f8f5d910a6fd5e66d',
 4896: 'a48ce7102ada6f981395768eb0123031e0bca74a',
 5632: '9ce83f381f41e3ef25464a83bf36fa7057d1d7af',
 5952: 'ea9de83d747442fbac764d6f2b18caf11c074aa9',
 6368: 'ba9ac3208ae73c2e75a8ebe7d2429b87bad26d2e',
 7136: 'edd7e54efd78f0b2db27b9b0d1901c1b0809f158',
 11520: '4675071aab61bd337184bce9dd1010f1b93a65fe',
 14048: 'fa0911d65cc393edefa6ce7042212f99b63fdba5',
 16416: '187800df571745ff9d675ea6e20d932d580668af',
 17376: '84ae195c5229d62f963ad497f9df7994b575dd84',
 17920: '3a92b6471a86aae68486fb4f3907b3d4a01b5a8c',
 18688: 'c1fb2c1b92196e19864ca6f1e4297fed6ec2bc11',
 19840: '5feebcd90b1cf98e8fda6e4976bdb80a4fa6cc2b',
 20832: 'a7cf6b2d5496362ac7d5bedcf969ef04b4638d95',
 21152: '5903cd08264bad8a2fbd26c6702578f87aefcd4a',
 23232: 'aadfbea0de061a898cb3809ffd3a434af85be77f',
 23264: '8ff9001c88120ff818f2783c5f3c84f516a83b81',
 23456: '89df82c6094e9e187be9041db685b240e29b9a78',
 24640: '85ddc579f0e36ade889f9c5d58ecd0d08f317c1a',
 24672: 'd53504a912e137c6a9a52519aee4253b125b1263',
 24704: '25654dd33a8c84d8544f70fa91a09fc1b4322cc3',
 24832: '5adb941d7474128826783e478342420bdfd7a35c',
 25024: 'ae34a699d1c914a62cac06bb13f4e88123ad6178',
 25376: '0081e33400ab37a34a21d2055bd55889d3dcaa86',
 25952: '39427cb9c30d7a44286fa01eef0d3cd5ed731808',
 26080: '86b764ba669e8b591f6e75afcd6c9c53e310b469',
 26528: '1b568faccf5bffdf9ad39702e1da2847b0b18b97',
 28672: '336ff4f9fc541f17aa5b7969cc04d96908e6d49a',
 29664: 'b5f00560add45c2e82160d07372ae56c9b74a6bf',
 32608: 'd5ba780e403f6124e360f7a779c411f4e8128408',
 32704: '2ee58da37ea12bd3ba1744cd9c1ea0bba143f2a9',
 34464: 'f8a10f276c9d4f0402f397bda9891169fd0c06b5',
 35488: 'd9558782f018b2f07217400d164cc52ad06738a3',
 36256: 'bb20cafc3a81f02795398456f1de7682c4cc0816',
 36640: '53a21db810da057db81ecb84cbdaba2e1ebbaa70',
 38464: '88b5e7d3342236856fc8ab8ae8457f0a23c8e7b9',
 38496: 'c3b2592b93c362b9c16832111229f96f9c602fa1',
 41728: '5d7148c021690102dc1776933906e54ee57dd00d',
 42304: 'e3a1b34e3b804c767b842550c2a7840befc55051',
 45920: '6abaf75e2c31c357958ae04baa43714c0269d290',
 47040: '7712e0268373821ed64709a6d11c8dddd988d3bc',
 47360: '38d6ac734bdcb7f89274a221a364ef6ccc37a006',
 48704: '7aeaac407c6bf3156babdcca1ee2253d795a955e',
 48768: 'fb601b25d052f4cccaf8015a1c9db080be97b95f',
 48864: '6a714dddd71761772241d7445f9ed6ada347a576',
 48896: 'de2f71b69cddc0aebc749e4cc090c157cd7f32d5',
 49024: '938d912e49654252bb587306a1c75e83c2dba2e2',
 49472: 'c4cb0b77b37c18b358587d80b0b9438d29078121',
 50112: 'cfa3db4ddc8e418e2ed5c7596566c89c072b16a6',
 51296: 'f5f5e9e608c0d92b8e6e07e318f254cbb9d24890',
 52800: '8008035a3bd63dccae280aaae9ac73f8bbe16157',
 53312: '5efb977fda27146a6ae5392904c72df79a63c904',
 55232: '558e2c93d1b8e48c42d9f007c7aee0875fd709ca',
 55424: '75893a9d08a87d820a4e4fdda37ea60445b000f9',
 55680: 'e94afa6472db48e3d0a1c99c4d9902276878b38d',
 57152: '8fffb158117f89c4c706c740c67de83a569e01e3',
 57664: '3d1af5bddd198ba993c3e776d5855c1ea9cd7056',
 58208: 'a8c44d59c4023ad2975c7662ce09e304a0014c3d',
 58848: '62f636cd448e9f7d9b27508a2b105876758889b7',
 59520: 'a553ff7874044584b2b5a06f572439a9371cdddc',
 59552: 'c145823b5ed2f3ca323bdfbef79e55512378d7af',
 61760: '43ab8449142ca2f01fb1e534f60d6e3ae63207b8',
 61824: '81a0c7293617cd124f00f6c310584bd3325b8b9e',
 62368: '672cd730146725f52b42c196f601e383d55334f6',
 65600: 'ffc60976c6542c4ff860386c48a246ad4ede307b',
 69344: '1d405fd48ef003188af619fb70c13db4ed484818',
 69536: '426317ee0722e3515298713ab560acb1de2a210c',
 70240: '9daf6c2d9c914baddcdb0e1091f2b3b70a622fc8',
 71488: '71630265b57a302b743349572142205ff57ea5b6',
 72256: 'e40026f073a01e7c84cd173ae481119238821da1',
 72608: '70c2d917dc573c7b991f43362e0e7f9293675078',
 75136: '13b656f26f4a859c4208c9dc8bda7b3f2be1401a',
 76224: '4f440810f7fc4f81cbc7381e7bc1dc3bea23eda0',
 76512: '8fe0f2dc9721a2ee98c46ede8a039218eef8e598',
 77696: '44a309163db9ccbd61175ae1860c68b513ee4254',
 79296: 'dfc526e18ae0cb55b275b92170d4343d4db1b907',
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
 94112: '86a5300ef2a571cc862f227da2065f97e011d927',
 94784: '1b26f8efe06db1a1091ab28cc8e7f267455a9659',
 96864: 'b1947bfb0b0dd801c69cbf8edca099f9d8432729',
 97152: '4bab39409170cab15f4b7751e168dfa435bd3f3c',
 98464: 'ba718755acdc6532ac7054b471555411f980de1f',
 98784: '448599ca2fe2280dd42bd70294da419395f0bd6f',
 98880: 'fe30c4d525575e7cd3cf539577ea5869cbfb7949',
 99040: '2327fe021494e7459ca71f08f3f542abe2937588',
 99616: '96d50e4af360585a6bfe2d8d4636007d0b03cb89',
 99648: '1f745f40093f610ce81824c986691b0569e36304',
 99872: '4b611266e34fa78ee1de884aa8d16fdad6c19cfd',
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
 111136: '3658fe74e7b8118562897e6cc59b3b534dee913c',
 112096: '291dce0878c5cfd5c626eab30878304cb7b8ace8',
 114656: '121c9caf867f40a8d5f89edfba9e2c855074d6a7',
 115008: '9b956a1189523a85e5421b1f5790208a838080b0',
 115680: '9675c0af02db469e0f6b44e3b2258f1a3beae2db',
 116256: 'c4bf0261dbec84ba513d85438a7051f4e4f4b1a9',
 116672: '63b1dcfd2bbdee6488b65d637fdb038f42603a0e',
 117216: 'eaf4c074d7e708b44d310305eb6f39c5303d4e73',
 119424: '74450ff83ce507875a22ff49e373405f21117ac1',
 121408: '319fa4678ce4dd8974d34e77facb35a48d099423',
 121600: '3ae6f309304e581a84c030cbfdf7fe58df32bbd9',
 123360: '12ea506013a158f23e2d36f2c68489ed15b40e13',
 124384: '92bff5687a5a43c2b89165ad6f88fae3df571297',
 124576: '08c2b8e1f7650500ed1be6c740e8b097535c0f12',
 125472: '0932b598085ed6c9ee4da39e8823e1893d751e73',
 127264: '410aef63b8e9e42be9a3c458563028051dec165c',
 127904: 'f19aa4c2263790bffd0c024e1348572333257a3d'}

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
    check(set(requests)==set(pins) and len(pins)==901,'Reader pack coverage')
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
    check((passages,tokens)==(28832,670497),'Reader pack totals')
    print(f"Checked {len(controls)} targets and {len(links)} linked phrases in {len(pins)} reader packs.")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.28 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    p.add_argument('--packs',type=Path,help='Local reader directory containing the numbered .json.gz files')
    args=vars(p.parse_args())
    packs=args.pop('packs')
    verify(**args)
    if packs:
        verify_packs(packs)
