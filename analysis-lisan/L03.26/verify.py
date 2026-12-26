"""Verify the L03.26 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1288,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=2400),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==104,'Heading totals')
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
    check([n for n,r in by_id.items() if r['parallel']]==[579035,754894,1370583],'Direct quotations')
    check([n for n,r in by_id.items() if r['reference_basis']=='reading']==[2729451] and not by_id[2729451]['variant'],'Reading report')
    check(by_id[2040654]['reference_basis']=='gloss' and not by_id[2040654]['parallel']
          and by_id[2040654]['excluded_reference']=='16:76:6','Definite form in commentary')
    check(len(items)==70 and len([t for t in items if t['role']=='other'])==50,'Comparison table')
    def variants(word):
        return [r['variant'] for r in rows if r['surface']==word]
    check(variants('مرحى')==['2404','2404a']+['2404']*4+['2404c','2404p'],'Exclamation, plural and names')
    check(variants('جلاله')==['2415','2415','2415s','2415','2415g','2415','2415','2415s'],'Three readings')
    check(variants('صلدا')==['2459','2459m','2459m','2459a','2459m','2459w','2459h','2459a'],'Adjectives and verbal nouns')
    check(variants('سواما')==['2489']*4+['2489t','2489','2489v','2489'],'Collective, dual and verbal noun')
    check(variants('عجافا')==['2442','2442d','2442','2442','','2442','2442','2442'],'Bracketed insertion')
    check(by_id[2192369]['variant']=='2453r' and by_id[2192370]['variant']=='935r'
          and by_id[2192369]['passage']==by_id[2192370]['passage'],'Paired stone terms')
    check({n for n,r in by_id.items() if r['parent_reason'] and r['variant']}==
          {371199,849836,1428675,1971976,2160807,2192370,2200300,2237791,2778333},'New proposals for earlier holds')
    split=by_id[648716]
    check(not split['variant'] and not split['left'] and not split['right'] and split['previous_if_initial'].endswith(' آ')
          and split['next_if_final'].startswith('نت '),'Broken verse')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==790 and len(seen-selected)==498,'Decision totals')
    check(len(summary)==405 and len(report)==len(VOCAB)==257,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:305],(305,488,9,479)),('new',summary[305:],(100,800,781,19))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-1115-1087-1011-990-972-883-866-865-827-784-792-len(selected)==stats['remaining_blanks']==108062,'Blank coverage')
    check(stats['cumulative_added']==78505+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==3,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'short':1,'fragment':2,'reading':1,'excluded':15,'gloss':1},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==2,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Open':2,'Different':1},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==27,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1206 and stats['internal_links']==sum(map(len,full['support'].values()))==2872,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    check([n for n,r in by_id.items() if r['comparison']=='Different']==[579035],'One tag difference')
    diff=by_id[579035]
    check(diff['parallel']=='2:264:27' and diff['lemma']==diff['ledger_lemma'] and diff['root_or_key']==diff['ledger_root']
          and (diff['pos'],diff['ledger_pos'])==('adjfa3l','adjsplmsinplu'),'Preserve distinct POS labels')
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
    examples={300018: '',
 301581: '',
 312729: '',
 371199: '2013r',
 383166: '',
 400006: '2401',
 401152: '2402',
 401652: '2403g',
 405003: '2404',
 407084: '2405',
 409106: '2406',
 409182: '2406p',
 409247: '2406t',
 409504: '2407y',
 409666: '2407',
 409711: '2407d',
 410137: '2408',
 410855: '2409q',
 411995: '2410',
 416852: '2411a',
 417048: '2412',
 417646: '2413',
 418648: '2414',
 426587: '2415',
 426974: '2415',
 427763: '2416',
 430628: '2417',
 434132: '2418',
 434447: '2419',
 435121: '2420',
 440272: '2421',
 444933: '2422b',
 444984: '2422',
 447043: '2423a',
 447191: '2423',
 452898: '2424',
 457692: '2425',
 462075: '2426',
 465659: '2427',
 467713: '2404a',
 467783: '2428',
 467871: '2404',
 467886: '2404',
 467902: '2404',
 467907: '2404',
 467958: '2428e',
 468005: '2429',
 468131: '2428m',
 468218: '2404c',
 471056: '2430',
 471767: '2431',
 472261: '2431t',
 473260: '2432',
 474517: '2433',
 474879: '2403',
 478783: '2434',
 479254: '2403',
 480599: '2435',
 484262: '2436',
 485764: '2437',
 491557: '',
 491624: '2439',
 499518: '2440s',
 499531: '2440',
 499584: '2440z',
 499590: '2440h',
 500312: '2441',
 500834: '2442',
 505688: '2443',
 513654: '2444',
 525812: '2445',
 527076: '2446',
 530579: '',
 530685: '2448',
 533469: '2449',
 540786: '2450',
 541311: '2451',
 551653: '',
 551654: '',
 551655: '',
 555310: '2452',
 559778: '2453',
 561561: '2454',
 561633: '2454s',
 561660: '2454m',
 571473: '2455',
 571705: '2456',
 572030: '2457',
 572084: '2457j',
 572086: '2457v',
 576906: '2458',
 579035: '2459',
 579163: '2459m',
 579200: '2459m',
 579209: '2459a',
 579265: '2459m',
 579339: '2459w',
 579348: '2459h',
 588743: '2460',
 588776: '2460',
 589865: '2461',
 590923: '2462',
 591629: '2463',
 591679: '2464',
 592050: '2465',
 592090: '2465a',
 594036: '2466',
 597909: '2467',
 599063: '2468',
 604590: '2460',
 605241: '2469',
 605249: '2470',
 606843: '2471',
 609511: '2424e',
 609862: '2424l',
 610029: '2424b',
 610044: '2424n',
 610086: '2424p',
 613767: '2472',
 621372: '2473',
 621497: '',
 621683: '2474',
 621710: '2475',
 621717: '2475c',
 621724: '2475a',
 621791: '2475w',
 621808: '2474a',
 621826: '2474v',
 624542: '',
 624670: '2476',
 624828: '2476s',
 625014: '2476p',
 631027: '2477',
 638963: '2478',
 639166: '2479',
 639199: '2479w',
 639312: '2479a',
 639320: '2479a',
 639328: '2479a',
 639349: '2479a',
 640543: '2479p',
 653745: '2480',
 664293: '2481',
 665127: '2482',
 665644: '2483w',
 672188: '2447n',
 672227: '2447b',
 672237: '2447p',
 692955: '2484',
 693244: '2478',
 696156: '2485p',
 696402: '2486',
 697941: '2487',
 699791: '2488n',
 700117: '2488d',
 701288: '2489',
 701761: '2489',
 703287: '2430',
 716144: '',
 723027: '2490',
 729186: '2491',
 729849: '2492',
 730007: '2492r',
 730049: '2492',
 730067: '2492',
 730276: '2492s',
 730377: '2492c',
 730420: '2492s',
 730820: '2493',
 732198: '2490f',
 737808: '2494',
 737938: '2494t',
 738258: '2494f',
 739783: '2495',
 739875: '2496',
 739882: '2496a',
 739883: '2496',
 739919: '2496',
 739944: '2496v',
 739949: '',
 740039: '2496b',
 743845: '2497',
 745832: '2498',
 754654: '2493',
 754674: '2493a',
 754690: '2493',
 754705: '2493a',
 754719: '2493a',
 754894: '',
 763614: '2499',
 771579: '2500',
 773497: '2489',
 789211: '2417a',
 789321: '2417m',
 789336: '2417d',
 803387: '2497d',
 803927: '2453',
 810631: '2449b',
 813188: '2412g',
 813222: '2412f',
 826690: '2415s',
 827813: '2486v',
 849836: '2099r',
 855510: '2401',
 863725: '2483',
 869822: '2460',
 869831: '2460',
 871657: '2443a',
 873027: '',
 879134: '2493',
 881432: '2439p',
 888783: '2420m',
 888878: '2420t',
 889301: '2420g',
 896603: '2409q',
 904860: '2464p',
 906199: '2478',
 906671: '2471r',
 946970: '2461',
 964758: '2423t',
 967488: '2442d',
 977564: '2414p',
 980949: '',
 997085: '2458',
 997148: '2458',
 1023508: '2489',
 1034345: '2430m',
 1065439: '2430m',
 1067252: '2451m',
 1070189: '2458',
 1070434: '2458',
 1085596: '2469m',
 1088564: '',
 1088742: '2488',
 1095189: '2416r',
 1095301: '2416a',
 1098661: '2411c',
 1113412: '2405',
 1114384: '2405',
 1114506: '2405',
 1114599: '2405t',
 1123072: '',
 1123076: '',
 1123104: '',
 1123109: '',
 1123123: '',
 1136729: '2403g',
 1165193: '2401',
 1175494: '2485',
 1175656: '2485n',
 1203828: '2489t',
 1205846: '2479p',
 1208451: '2402',
 1211628: '2401',
 1212010: '2411f',
 1230422: '2402',
 1230433: '2402',
 1230453: '2402',
 1230479: '2402',
 1230489: '2402',
 1267623: '2459a',
 1282141: '',
 1310117: '2452f',
 1325084: '2414l',
 1345505: '2481',
 1345553: '2481b',
 1345571: '2481d',
 1345578: '2481d',
 1345844: '2481t',
 1363625: '',
 1370412: '2416f',
 1370583: '',
 1377475: '2427',
 1378081: '2451d',
 1382649: '2453s',
 1401197: '',
 1406389: '2409',
 1408805: '2408s',
 1410550: '2434r',
 1412904: '2426r',
 1412921: '2426a',
 1413034: '2426n',
 1413207: '2426f',
 1428675: '2119r',
 1438891: '2443h',
 1441312: '2430m',
 1460081: '2403g',
 1460086: '2403g',
 1473048: '2498m',
 1473797: '2411',
 1483367: '',
 1483729: '2415',
 1485661: '2432l',
 1492133: '2433g',
 1492187: '',
 1501212: '',
 1501377: '',
 1501801: '',
 1523055: '2438',
 1525496: '2442',
 1531940: '2438d',
 1541509: '2466a',
 1542135: '2466r',
 1569828: '2489',
 1587800: '2402',
 1603284: '2442',
 1603349: '',
 1606359: '2478',
 1606395: '2478',
 1606425: '2478',
 1613956: '2444g',
 1614583: '2444k',
 1614647: '2444p',
 1629583: '',
 1629587: '',
 1631983: '',
 1642371: '2458',
 1654183: '2447',
 1659639: '2448a',
 1659661: '',
 1659690: '2448h',
 1675390: '2442',
 1685900: '2401',
 1746229: '2468c',
 1746232: '2468t',
 1746426: '2468a',
 1746469: '2468a',
 1746473: '2468f',
 1746507: '2468',
 1746509: '2468',
 1749649: '',
 1758619: '2496v',
 1760709: '2409f',
 1760811: '2409',
 1760821: '2409',
 1761099: '2409n',
 1775147: '2421h',
 1804054: '2481',
 1806514: '2442',
 1806554: '2442',
 1807266: '2460',
 1819200: '',
 1840165: '2478',
 1850413: '2458b',
 1850567: '2458b',
 1861034: '2409',
 1863661: '2450b',
 1872646: '2415g',
 1881890: '',
 1886415: '',
 1886425: '',
 1895079: '2484p',
 1915683: '2401',
 1921203: '2418g',
 1934575: '2401',
 1934635: '2445s',
 1940814: '2463c',
 1944755: '2429d',
 1948555: '',
 1953295: '2425r',
 1955507: '2484p',
 1965113: '2484',
 1971976: '86r',
 1987612: '2493',
 1994348: '2438s',
 2005645: '2469d',
 2040636: '2415',
 2040654: '2461',
 2061743: '2498t',
 2109977: '2461',
 2110072: '2461',
 2110120: '2461',
 2110133: '2461',
 2110139: '2461',
 2125074: '2410c',
 2130467: '',
 2158058: '',
 2160807: '455r',
 2181839: '2460',
 2181872: '2460',
 2192369: '2453r',
 2192370: '935r',
 2193218: '2453t',
 2193223: '2453t',
 2193231: '2453t',
 2196463: '2427',
 2196825: '2489v',
 2200300: '1972r',
 2202661: '2401',
 2237791: '1791r',
 2244451: '2484',
 2258923: '2491k',
 2258981: '',
 2258983: '',
 2280601: '2463m',
 2280632: '2463v',
 2285099: '2437h',
 2285180: '2437c',
 2315320: '2497p',
 2392750: '2405',
 2408872: '',
 2449057: '',
 2452836: '',
 2474755: '',
 2512751: '',
 2535827: '2405',
 2552933: '2415',
 2556039: '2449p',
 2557007: '2453s',
 2567582: '2427',
 2567592: '2427',
 2568589: '2427',
 2568595: '2427',
 2568631: '2427',
 2574522: '2405',
 2606488: '',
 2620974: '',
 2621199: '',
 2628259: '2422w',
 2630672: '',
 2634087: '',
 2654891: '2404p',
 2684932: '2481b',
 2687316: '',
 2706878: '2484',
 2706897: '2484p',
 2709165: '2415s',
 2715019: '2425a',
 2729451: '',
 2743142: '2478',
 2778333: '574r',
 2798439: '2489',
 2802203: '2430',
 2803774: '',
 2820217: '2436l',
 2833756: '2430a'}
    unrestricted=[r['surface'] for r in read(HERE/'remaining-top-100.csv')]
    fresh=[r['surface'] for r in read(HERE/'next-100.csv')]
    check(unrestricted[0]=='صفر' and fresh==unrestricted[1:]+['الأمقه'],'Avoid counting older holds twice')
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
    prev=HERE.parent/'L03.25'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.25 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.25')
        for s,q in zip(summary[305:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-326.html').read_text('utf8')
        js=(site/'pages-lisan-326.js').read_text('utf8')
        tag='<script src="./pages-lisan-326.js?v=l03-26"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline326="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.26/citation-contexts.csv'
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
 2400: '051084ff9852ad4d3684c5d8117f23e288a02e50',
 2528: 'f2b632e1fa55aa0e2deb625f341bec64bf6e3cf6',
 4480: 'f0136f879bf018699cd6a539e6e6cf7d14c699d6',
 4896: 'a48ce7102ada6f981395768eb0123031e0bca74a',
 5600: 'd566268e662df39d5830a55add53a26d25adcde9',
 5632: '9ce83f381f41e3ef25464a83bf36fa7057d1d7af',
 5952: 'ea9de83d747442fbac764d6f2b18caf11c074aa9',
 6368: 'ba9ac3208ae73c2e75a8ebe7d2429b87bad26d2e',
 7136: 'edd7e54efd78f0b2db27b9b0d1901c1b0809f158',
 7168: 'c333441fbe4f66fc1845f91864d3368b7700be74',
 9184: '4fe12830723866a7f1d82e51431db547763fdc62',
 9248: 'b78e43224b157ee8bd4995e8e9734881c66676f2',
 11520: '4675071aab61bd337184bce9dd1010f1b93a65fe',
 11680: '840e4ee81b78f4adc7e3d011f374b147b5bf2b0f',
 14048: 'fa0911d65cc393edefa6ce7042212f99b63fdba5',
 15456: '1f63dc0f42ea5e5c0145657d763a1df1b78e50a8',
 16416: '187800df571745ff9d675ea6e20d932d580668af',
 17376: '84ae195c5229d62f963ad497f9df7994b575dd84',
 17920: '3a92b6471a86aae68486fb4f3907b3d4a01b5a8c',
 18688: 'c1fb2c1b92196e19864ca6f1e4297fed6ec2bc11',
 19840: '5feebcd90b1cf98e8fda6e4976bdb80a4fa6cc2b',
 20000: '6054e0d41884c8f56b1fb10b2a8d919532a21580',
 23232: 'aadfbea0de061a898cb3809ffd3a434af85be77f',
 23264: '8ff9001c88120ff818f2783c5f3c84f516a83b81',
 24352: '2287d86e2088e50a066a3e48b510e3618cc3ca92',
 24640: '85ddc579f0e36ade889f9c5d58ecd0d08f317c1a',
 24672: 'd53504a912e137c6a9a52519aee4253b125b1263',
 24704: '25654dd33a8c84d8544f70fa91a09fc1b4322cc3',
 24832: '5adb941d7474128826783e478342420bdfd7a35c',
 25184: '6acf62c85897fbb6e2429b184e723bb759871778',
 27104: '7cd7c7903c5819597a77faa11ad0f1b449b86ec2',
 28672: '336ff4f9fc541f17aa5b7969cc04d96908e6d49a',
 29280: '00127b02d176216288e33fcbd97d140a2e4a53de',
 30944: 'fc78763fee008b1fa56867d7cf611e3bc6e284ee',
 31424: 'e49ab80a7f004867979faa7bdd2ff664d43913f0',
 31872: '1e2c7dea4b992e38a1d4a005a5d44d8680d2a265',
 32608: 'd5ba780e403f6124e360f7a779c411f4e8128408',
 32864: '67012737251422c4c226f57a5567ce6e5349d813',
 34464: 'f8a10f276c9d4f0402f397bda9891169fd0c06b5',
 35488: 'd9558782f018b2f07217400d164cc52ad06738a3',
 36256: 'bb20cafc3a81f02795398456f1de7682c4cc0816',
 38464: '88b5e7d3342236856fc8ab8ae8457f0a23c8e7b9',
 38496: 'c3b2592b93c362b9c16832111229f96f9c602fa1',
 38944: 'a09fe668824969cec363cf19bab55e6d378b28f7',
 40512: '3292b5266959cb939cfa717cda8507ef90463859',
 41728: '5d7148c021690102dc1776933906e54ee57dd00d',
 42304: 'e3a1b34e3b804c767b842550c2a7840befc55051',
 44512: '5f4bc9647c27f329717214cb88d0dab5e673f264',
 45120: '9ed90a86280100ba31e0c67561ea3cc5e46afffb',
 45376: 'f959d5aa57f1eb1de56292f6fa91e7282c1cb200',
 45920: '6abaf75e2c31c357958ae04baa43714c0269d290',
 47360: '38d6ac734bdcb7f89274a221a364ef6ccc37a006',
 48704: '7aeaac407c6bf3156babdcca1ee2253d795a955e',
 48768: 'fb601b25d052f4cccaf8015a1c9db080be97b95f',
 49024: '938d912e49654252bb587306a1c75e83c2dba2e2',
 49472: 'c4cb0b77b37c18b358587d80b0b9438d29078121',
 49632: '0b54ef5cdf589cf31b1752f4d487d47033481598',
 50112: 'cfa3db4ddc8e418e2ed5c7596566c89c072b16a6',
 51296: 'f5f5e9e608c0d92b8e6e07e318f254cbb9d24890',
 52800: '8008035a3bd63dccae280aaae9ac73f8bbe16157',
 53312: '5efb977fda27146a6ae5392904c72df79a63c904',
 55424: '75893a9d08a87d820a4e4fdda37ea60445b000f9',
 55776: '526a465abbd94fdd4e0e554bb97271329b89d3a2',
 55808: '96677717c52829600c07f1968a2a625318482a3d',
 57152: '8fffb158117f89c4c706c740c67de83a569e01e3',
 57664: '3d1af5bddd198ba993c3e776d5855c1ea9cd7056',
 58208: 'a8c44d59c4023ad2975c7662ce09e304a0014c3d',
 58848: '62f636cd448e9f7d9b27508a2b105876758889b7',
 59424: '13b071c2cf373debcaff287356e91e0355687a71',
 59520: 'a553ff7874044584b2b5a06f572439a9371cdddc',
 59552: 'c145823b5ed2f3ca323bdfbef79e55512378d7af',
 60864: '87b73590462902d00b813b08f1d085524e1c1b79',
 61760: '43ab8449142ca2f01fb1e534f60d6e3ae63207b8',
 62368: '672cd730146725f52b42c196f601e383d55334f6',
 65600: 'ffc60976c6542c4ff860386c48a246ad4ede307b',
 69344: '1d405fd48ef003188af619fb70c13db4ed484818',
 69536: '426317ee0722e3515298713ab560acb1de2a210c',
 70240: '9daf6c2d9c914baddcdb0e1091f2b3b70a622fc8',
 72608: '70c2d917dc573c7b991f43362e0e7f9293675078',
 74336: '9f13e48427a9a8c7d2b8f069ce02f39ef682f1dd',
 75136: '13b656f26f4a859c4208c9dc8bda7b3f2be1401a',
 76224: '4f440810f7fc4f81cbc7381e7bc1dc3bea23eda0',
 76512: '8fe0f2dc9721a2ee98c46ede8a039218eef8e598',
 77696: '44a309163db9ccbd61175ae1860c68b513ee4254',
 80224: '1373ff350722dd5a689fa5eaccdfbc83639d7276',
 80288: 'f0c89e99e6d88cb176d35c6898ac091be8c4ecf6',
 80672: 'bf34e88e70d5b81f1b427189d43bd3ffb1e43e96',
 83072: '3551ac6027debab5a3be5722c810c40588040452',
 84736: '084c305e96b05c3977206cb35d517cbdfe8bab54',
 84768: '1aa5b5db5ace32ff91ff0b8aa953a668ba031b25',
 86944: 'b6d188112824da1ed6c5539b198be64ce0a38852',
 89248: '2f16ff614fa998e14ef4b2312cb708174facddf7',
 89568: '6815957b6e8156aadb15a3bf96f3458b6ec2533f',
 90528: '8c2aa78591de12551bc5747932845a2effbaaf6b',
 92928: '5792364f5940ecfb340d0dc4db59c0be9d8fa19c',
 93024: '63e8d4f45677baa82fc65bc75e1adbe2e9d47614',
 93856: '8bf44177bae6a032c83a9b966843938c8616f252',
 94784: '1b26f8efe06db1a1091ab28cc8e7f267455a9659',
 96224: 'eefdeb3b012a041ea8d90e3831a9409c7515959a',
 96832: 'd5663e544b4dbc3ec15833673c696a3699a98954',
 96864: 'b1947bfb0b0dd801c69cbf8edca099f9d8432729',
 97152: '4bab39409170cab15f4b7751e168dfa435bd3f3c',
 97184: 'daaa79f76204dbbfce723df26e167be9fbf8b07d',
 98784: '448599ca2fe2280dd42bd70294da419395f0bd6f',
 98880: 'fe30c4d525575e7cd3cf539577ea5869cbfb7949',
 99040: '2327fe021494e7459ca71f08f3f542abe2937588',
 99616: '96d50e4af360585a6bfe2d8d4636007d0b03cb89',
 99872: '4b611266e34fa78ee1de884aa8d16fdad6c19cfd',
 100192: '2ae944863dc2e0e1728685ef79f6409395459008',
 100320: '9828ba4b937434c30e25820f09df56ee399da822',
 100480: 'fe0f52461dedffdc7b777bdd8a79d7d87a90f055',
 101024: '15e0ace56a37d6c875e80418232375b02ea480d5',
 102080: '1ec8d9d406662635921ba6ee7b8f6e4c788945c7',
 102112: 'ceb838988d5f4c167dcc0e73a4d7bf392423fa9c',
 102656: '8f76f79669d1afbf67e5043eb5f547c590ed3265',
 102688: '6ddb32612a48836d2cc7ecfd518c5dc363c9eb54',
 102752: '281e1a2fc76f8586dcff181075f086ed531dc429',
 103616: 'e5e345787e7506c9b6cf73bf43452f2f080fadbf',
 105216: 'c254a2618a019eb38b48aba3c9056a61a99a3135',
 105280: 'e37cee7817e2f4ffb935ea94490b64523223026a',
 105952: 'b5a2c7b5e940f0c681b21459f3c18801ac34ff3f',
 107136: '11436de972f9f2e0c87b8b71998e78cc6fcc5e06',
 107392: 'c647adf9caa54e110242ed6d5911029b3853c99b',
 107808: '66133c9f6dd5f4cf500e2a22eee5163e0b069f38',
 108896: 'eadc36ec1ffba74a878d6c106f79a1b897468769',
 110656: '04e29f3d565a206cea9a1c461936638bddd7f4b3',
 112096: '291dce0878c5cfd5c626eab30878304cb7b8ace8',
 114432: '1dc60863eba651c2c9c52640cf1887f4e925b0c4',
 114656: '121c9caf867f40a8d5f89edfba9e2c855074d6a7',
 115008: '9b956a1189523a85e5421b1f5790208a838080b0',
 115680: '9675c0af02db469e0f6b44e3b2258f1a3beae2db',
 116256: 'c4bf0261dbec84ba513d85438a7051f4e4f4b1a9',
 116672: '63b1dcfd2bbdee6488b65d637fdb038f42603a0e',
 119424: '74450ff83ce507875a22ff49e373405f21117ac1',
 121376: '9c912f45b94653fed21964b5d492615dbc85bffb',
 121504: '66aa186973e5d0e44f5fe68a62d5f436fd02c94a',
 121600: '3ae6f309304e581a84c030cbfdf7fe58df32bbd9',
 122144: '319f7e0d907bb3b1985acd6854d027d891edaddb',
 124384: '92bff5687a5a43c2b89165ad6f88fae3df571297',
 124576: '08c2b8e1f7650500ed1be6c740e8b097535c0f12',
 125472: '0932b598085ed6c9ee4da39e8823e1893d751e73',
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
    check(set(requests)==set(pins) and len(pins)==979,'Reader pack coverage')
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
    check((passages,tokens)==(31328,709968),'Reader pack totals')
    print(f"Checked {len(controls)} targets and {len(links)} linked phrases in {len(pins)} reader packs.")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.26 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    p.add_argument('--packs',type=Path,help='Local reader directory containing the numbered .json.gz files')
    args=vars(p.parse_args())
    packs=args.pop('packs')
    verify(**args)
    if packs:
        verify_packs(packs)
