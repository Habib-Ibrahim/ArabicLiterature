"""Verify the L03.31 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1225,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=2900),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==112,'Heading totals')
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
    check([n for n,r in by_id.items() if r['parallel']]==[514311,515118,640601,754894,810165,1370583,1797882,2880905],'Direct quotations')
    check([n for n,r in by_id.items() if r['reference_basis']=='reading']==[640612,640617,640675,640690,2421993,2729451],'Reported readings')
    check([n for n,r in by_id.items() if r['reference_basis']=='gloss']==[640589,640632,1061395,1797892,2422034],'Explanations')
    check(len(items)==76 and len([t for t in items if t['role']=='other'])==43,'Comparison table')
    def variants(word):
        return [r['variant'] for r in rows if r['surface']==word]
    check(variants('مسنفة')==['','','2902','2902','2902p','2902','2902y'],'Active, passive and year of drought')
    check(variants('والسند')==['2930t','2930a','2930b','2930','2930','2930p','2930'],'Cloth, ascent, dress, people and place')
    check(variants('الظنونا')==['2959a']+['2959']*6,'Adjective and plural noun')
    check(variants('لطيمة')==['2983','2983s','2983s','2983c','2983','2983','2983b'],'Perfume, market, caravan and container')
    check(variants('الأحفاض')==['2985']*3+['2985c']*2+['2985','2985y'],'Preposition and interpretation')
    check(variants('ثنته')==['2994','2994k','2994','2994','2994b','2994v','2994g'],'Anatomy, restraint and dual inflection')
    check(variants('التناد')==['','2997','','2997d','2997l','2997d',''],'Verse boundary and morphology')
    check({n for n,r in by_id.items() if r['parent_reason'] and r['variant']}=={1769234,1769247,1394476,2017648,192712,2448247,2474755,792239},'Earlier holds')
    split=by_id[648716]
    check(not split['variant'] and not split['left'] and not split['right'] and split['previous_if_initial'].endswith(' آ')
          and split['next_if_final'].startswith('نت '),'Broken verse')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==684 and len(seen-selected)==541,'Decision totals')
    check(len(summary)==451 and len(report)==len(VOCAB)==201,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:351],(351,525,8,517)),('new',summary[351:],(100,700,676,24))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-1115-1087-1011-990-972-883-866-865-827-784-792-790-801-711-690-695-len(selected)==stats['remaining_blanks']==104481,'Blank coverage')
    check(stats['cumulative_added']==82192+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==8,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'short':2,'fragment':2,'reading':6,'excluded':14,'gloss':5,'L03.1':4},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==2,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Open':2,'Same':3,'Different':3},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==36,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1149 and stats['internal_links']==sum(map(len,full['support'].values()))==2549,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    check(all(r['comparison']==('Different' if int(r['ordinal']) in (514311,515118,1797882) else 'Same') if r['variant'] else r['comparison']=='Open' for r in rows if r['parallel']),'Preserve unanswered comparisons')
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
    examples={182844: '',
 192712: '1928r',
 285562: '',
 300018: '',
 312729: '',
 383166: '',
 430578: '2901t',
 431862: '',
 432144: '2903',
 432678: '2904',
 432715: '2904',
 432728: '2904',
 432746: '2904',
 433563: '2905',
 433917: '2906',
 433922: '2906',
 442739: '2907',
 449750: '',
 456311: '2909',
 456789: '2910',
 456818: '2911',
 456843: '2912f',
 457243: '2913s',
 457576: '2914',
 460346: '2915',
 462065: '2916',
 462156: '2917',
 462994: '2918',
 463536: '2919',
 464011: '2920',
 465771: '2921',
 466362: '2922',
 467521: '2923',
 468701: '2924',
 470078: '',
 470247: '2926',
 470402: '2926r',
 471355: '2927',
 471753: '2928',
 471806: '2928',
 471844: '2928',
 471910: '2928',
 477641: '2925',
 477664: '2925',
 477961: '2929',
 480063: '2930t',
 482050: '2931',
 482330: '2932',
 482351: '2932c',
 482390: '',
 488075: '2933',
 488111: '2933q',
 488120: '2933m',
 488803: '2934',
 491355: '2935',
 491357: '2936',
 493728: '2937',
 493781: '2938',
 493783: '2937f',
 493835: '2937n',
 496083: '2939h',
 496676: '2940',
 496971: '2941',
 497577: '2942',
 499920: '2943',
 501257: '2944',
 504455: '2945',
 506333: '2901',
 508807: '2947',
 509595: '2948',
 510784: '2949',
 510788: '2949',
 510852: '2949',
 510989: '2949p',
 511154: '2949p',
 511209: '',
 513603: '2950',
 513665: '2951',
 514311: '2952',
 514930: '2953',
 515118: '2952',
 517207: '2954',
 518188: '2955',
 518312: '2956',
 518481: '2957',
 518486: '2957',
 518535: '2958',
 518612: '2956p',
 520440: '2959a',
 524798: '2960',
 526204: '2961p',
 527350: '2903',
 533850: '2962',
 539376: '2962t',
 539377: '2962t',
 539450: '2964',
 539471: '2962',
 539479: '2962',
 539487: '2962h',
 545331: '2965',
 545939: '2966',
 546832: '2967',
 547718: '2968',
 550221: '2969',
 551653: '',
 551654: '',
 551655: '',
 557284: '2970p',
 557435: '2971',
 557445: '2970',
 557789: '2971b',
 557798: '2971b',
 557827: '2971b',
 557849: '2972',
 557892: '2971b',
 558006: '2970d',
 564237: '2973',
 564259: '2973p',
 564854: '2930a',
 565148: '2930b',
 565326: '2930',
 565960: '2930',
 566008: '2930p',
 567005: '2974',
 571084: '2912',
 576448: '2975e',
 579164: '2976',
 579249: '2976f',
 579262: '2976v',
 579833: '2977',
 581010: '2978',
 587000: '2979t',
 588136: '2980',
 588140: '2980n',
 588163: '2980c',
 588168: '2980h',
 588881: '2949s',
 590456: '2981',
 591063: '2982',
 591304: '2973w',
 591636: '2983',
 592362: '2925',
 593983: '2984',
 596122: '2985',
 597747: '2970d',
 600010: '2986',
 604963: '2987',
 605003: '2987',
 606344: '2988',
 610336: '2989',
 611486: '2988',
 611493: '2988',
 611525: '2988s',
 611527: '2988k',
 611555: '',
 611564: '2988k',
 611587: '2962',
 621226: '',
 621227: '',
 621228: '',
 621497: '',
 622383: '2991',
 624542: '',
 628085: '2971',
 628101: '2971',
 630857: '2992a',
 630953: '2992',
 630967: '2992',
 630993: '2992',
 633215: '2993',
 633591: '2994',
 635976: '2989',
 636886: '2903',
 636888: '2903',
 636904: '2903',
 636950: '2903',
 636961: '2903',
 638789: '2995n',
 638908: '2996',
 639120: '2996f',
 639163: '2996m',
 639288: '2996',
 639358: '2996',
 639373: '2996',
 640589: '',
 640601: '2997',
 640612: '',
 640617: '2997d',
 640632: '2997l',
 640675: '2997d',
 640690: '',
 646616: '2947',
 647392: '2998',
 647395: '2998',
 647409: '2998',
 649188: '2999',
 649424: '2970',
 649771: '3000',
 660194: '2941',
 687915: '2968',
 687924: '2968',
 691737: '2961',
 704513: '2990',
 712087: '2989',
 712095: '2989',
 712125: '2989',
 714557: '2989v',
 715874: '3000',
 715880: '3000',
 715891: '3000',
 716144: '',
 717561: '2941',
 728609: '2913',
 737167: '2986',
 740136: '2931n',
 747419: '2957p',
 748238: '2995',
 754894: '',
 775244: '2967',
 784176: '2920m',
 789313: '2912',
 792239: '2502r',
 795732: '2912',
 810165: '2959',
 821660: '2964',
 873027: '',
 901292: '2946',
 928095: '3000',
 928798: '2913',
 928922: '2913',
 947800: '2960g',
 947816: '2941',
 950325: '2948l',
 980949: '',
 989640: '',
 1015399: '2930',
 1016119: '2904',
 1016131: '2904',
 1023018: '2968',
 1023048: '2968',
 1023104: '2968',
 1023118: '2968',
 1051680: '2915',
 1060847: '2933f',
 1061395: '2952',
 1065846: '2931n',
 1071242: '2992',
 1071256: '2992',
 1082890: '2935',
 1082894: '2935',
 1082899: '2935',
 1082921: '2935',
 1082960: '',
 1083134: '2935',
 1123072: '',
 1123076: '',
 1123104: '',
 1123109: '',
 1123123: '',
 1125993: '2948l',
 1167917: '2979',
 1240108: '2908',
 1240443: '2908',
 1247598: '2985',
 1247619: '2985',
 1247621: '2985c',
 1247625: '2985c',
 1247642: '2985',
 1247650: '2985y',
 1261821: '2941g',
 1263670: '2941w',
 1269290: '',
 1269292: '',
 1269300: '',
 1269325: '',
 1269327: '',
 1269342: '2909',
 1314455: '2947',
 1315756: '2922',
 1315805: '2922',
 1316872: '2922n',
 1316875: '2922',
 1316882: '2922',
 1320081: '2936h',
 1320116: '2936b',
 1320120: '2936s',
 1320152: '2936h',
 1320191: '2936',
 1320209: '2936',
 1333163: '2953',
 1346549: '2927',
 1358837: '2947m',
 1360408: '2967m',
 1366855: '2987k',
 1366858: '2987k',
 1367076: '2987',
 1367397: '',
 1370454: '2953',
 1370463: '2953',
 1370583: '',
 1394476: '525r',
 1401197: '',
 1411927: '',
 1413115: '2916w',
 1413141: '2916',
 1413179: '2916',
 1421174: '2941',
 1435505: '2908',
 1478792: '2953',
 1483367: '',
 1527564: '2967m',
 1531446: '2964',
 1531576: '2994k',
 1532152: '2927',
 1536936: '2991',
 1561040: '2977d',
 1561134: '2977q',
 1563224: '2957',
 1578488: '2902',
 1578546: '2902',
 1578560: '2902p',
 1578601: '2902',
 1578877: '2902y',
 1588103: '2967',
 1596370: '2957m',
 1603349: '',
 1606507: '2928p',
 1613529: '2964',
 1616544: '2992a',
 1618053: '2915',
 1636274: '2912',
 1658195: '2916',
 1675460: '2996p',
 1677861: '2901',
 1709238: '3000',
 1709325: '3000',
 1720496: '2967m',
 1721809: '2991v',
 1729879: '2947m',
 1729901: '2947w',
 1729943: '2947',
 1747887: '2939',
 1747896: '2939',
 1748008: '2939r',
 1748010: '2939r',
 1748036: '2939p',
 1769234: '408r',
 1769247: '408r',
 1797882: '2963',
 1797892: '2963',
 1805797: '2989',
 1837632: '2975s',
 1837651: '2975',
 1837996: '2975',
 1838019: '2975',
 1847582: '2948',
 1864278: '2910',
 1864328: '2910',
 1864330: '2910',
 1865121: '2910b',
 1865125: '2910b',
 1875515: '2998c',
 1875556: '2998',
 1875568: '2998',
 1875595: '2998',
 1885073: '2939h',
 1886415: '',
 1886425: '',
 1902916: '2931',
 1949555: '2922',
 1956286: '2991v',
 1960008: '2955c',
 1960029: '2955c',
 1960060: '2955c',
 1961869: '2991',
 1979143: '2901',
 1993143: '2970',
 1998207: '',
 1998893: '2905',
 1998910: '2905',
 1999002: '2905',
 1999021: '',
 1999024: '2905',
 1999033: '2905',
 2017648: '525r',
 2026673: '2927',
 2026703: '2927',
 2026742: '2927c',
 2026896: '2927',
 2030139: '2948',
 2031704: '2964',
 2031730: '2964',
 2031737: '2964c',
 2095971: '2957p',
 2121341: '',
 2128152: '2908',
 2128195: '2908',
 2128223: '2908',
 2130869: '2990',
 2130902: '2990',
 2130917: '2990s',
 2147670: '2955',
 2155121: '2987',
 2159869: '2948',
 2165561: '2957p',
 2166632: '2986',
 2169348: '2931',
 2206636: '2925',
 2212217: '2915',
 2212280: '',
 2212351: '2915',
 2215184: '2975',
 2229385: '2916s',
 2229407: '2916s',
 2269561: '2955c',
 2280655: '2983s',
 2280742: '2983s',
 2280848: '2983c',
 2280986: '2983',
 2281000: '2983',
 2353355: '2994',
 2353414: '2994',
 2353486: '2994b',
 2365966: '2953',
 2371301: '',
 2374522: '2975',
 2378326: '2983b',
 2402720: '2948',
 2408872: '',
 2408876: '2944s',
 2409157: '2944t',
 2409170: '2944t',
 2409174: '2944',
 2409196: '2944',
 2409268: '2944',
 2411451: '2931n',
 2421993: '2959',
 2422034: '2959',
 2425123: '',
 2425375: '2940d',
 2425834: '2940p',
 2425849: '2940p',
 2426174: '2940',
 2426360: '2940v',
 2426370: '2940v',
 2442356: '2901',
 2444148: '2901',
 2447306: '2904',
 2448247: '2297r',
 2449057: '',
 2452836: '',
 2458207: '2967m',
 2473772: '',
 2474755: '2439r',
 2482980: '2991',
 2483682: '2991',
 2504132: '2914k',
 2509443: '2912',
 2509576: '2912',
 2512751: '',
 2519742: '2913',
 2522444: '2931',
 2544558: '2925',
 2601409: '2928',
 2606488: '',
 2620974: '',
 2621199: '',
 2630672: '',
 2635506: '2906',
 2635513: '2906',
 2635530: '2906',
 2641892: '2978m',
 2645133: '2986m',
 2645199: '2986m',
 2645248: '2986m',
 2645335: '2986m',
 2681882: '2970',
 2687463: '2913',
 2687475: '2913',
 2717155: '2955',
 2720202: '2915',
 2729451: '',
 2759561: '2994v',
 2773606: '2906',
 2778390: '2928',
 2803774: '',
 2851507: '2906d',
 2855431: '2901t',
 2861584: '2910',
 2880905: '2959',
 2908438: '2994g'}
    unrestricted=[r['surface'] for r in read(HERE/'remaining-top-100.csv')]
    fresh=[r['surface'] for r in read(HERE/'next-100.csv')]
    check(unrestricted[0]=='صفر' and fresh==unrestricted[1:]+['مزعم'],'Avoid counting older holds twice')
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
    prev=HERE.parent/'L03.30'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.30 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.30')
        for s,q in zip(summary[351:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
    twentyninth=HERE.parent/'L03.29'
    if (twentyninth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((twentyninth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.29')
    twentyeighth=HERE.parent/'L03.28'
    if (twentyeighth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((twentyeighth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.28')
    twentyseventh=HERE.parent/'L03.27'
    if (twentyseventh/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((twentyseventh/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.27')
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
        page=(site/'lisan-331.html').read_text('utf8')
        js=(site/'pages-lisan-331.js').read_text('utf8')
        tag='<script src="./pages-lisan-331.js?v=l03-31"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline331="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.31/citation-contexts.csv'
        check(page.count(csv_link)==1,'Expected the citation table link')
        page=page.replace(csv_link,'data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'citation-contexts.csv').read_bytes()).decode())
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds, {len(examples)} fixed examples and {len(controls):,} witness records.')





# These packs contain supporting passages but no targets in this release.
EVIDENCE_PACKS={512: '5b1e5b67d68f5e5c2bcd7aed74570911d52c7ce8',
 768: 'cabb800c1b20b2fde9d42f67d2dd1a28ee369024',
 1248: '935a4d84db28faed0d9141d6bd2aef55147df6e6',
 1472: '15cc3e32ac3a4b278a1899a63db7227bb100b469',
 2176: '488a7491cb0961f9e5eeea4670f11d3166d8ede4',
 2272: '4f2d44f8384965a3a2c6e33af7f37640fbe55bff',
 2368: '545a8c9afc721d504ee21b91385dc1885fe287be',
 2528: 'f2b632e1fa55aa0e2deb625f341bec64bf6e3cf6',
 4480: 'f0136f879bf018699cd6a539e6e6cf7d14c699d6',
 4896: 'a48ce7102ada6f981395768eb0123031e0bca74a',
 5632: '9ce83f381f41e3ef25464a83bf36fa7057d1d7af',
 5952: 'ea9de83d747442fbac764d6f2b18caf11c074aa9',
 6368: 'ba9ac3208ae73c2e75a8ebe7d2429b87bad26d2e',
 7136: 'edd7e54efd78f0b2db27b9b0d1901c1b0809f158',
 7168: 'c333441fbe4f66fc1845f91864d3368b7700be74',
 11520: '4675071aab61bd337184bce9dd1010f1b93a65fe',
 14272: '7a8c938d704799c4ecaf40bb3f57ebbcb179cc8a',
 15520: '6e7b787f6f11b42ab30b4e76597cd04d05a4b044',
 16416: '187800df571745ff9d675ea6e20d932d580668af',
 16480: '0a5adab44a8365d4b827e639f7d339ec97f4c220',
 17376: '84ae195c5229d62f963ad497f9df7994b575dd84',
 17920: '3a92b6471a86aae68486fb4f3907b3d4a01b5a8c',
 18272: 'f45e21b82792dd6d4123217901c577066fa78b3f',
 18688: 'c1fb2c1b92196e19864ca6f1e4297fed6ec2bc11',
 19840: '5feebcd90b1cf98e8fda6e4976bdb80a4fa6cc2b',
 21088: 'd7732a77cb770a324cd069eebd78174bce9baeaf',
 21152: '5903cd08264bad8a2fbd26c6702578f87aefcd4a',
 23232: 'aadfbea0de061a898cb3809ffd3a434af85be77f',
 24640: '85ddc579f0e36ade889f9c5d58ecd0d08f317c1a',
 24704: '25654dd33a8c84d8544f70fa91a09fc1b4322cc3',
 25024: 'ae34a699d1c914a62cac06bb13f4e88123ad6178',
 26528: '1b568faccf5bffdf9ad39702e1da2847b0b18b97',
 28800: '1368c66403568d80705892a05444814b336892bb',
 29280: '00127b02d176216288e33fcbd97d140a2e4a53de',
 29664: 'b5f00560add45c2e82160d07372ae56c9b74a6bf',
 32608: 'd5ba780e403f6124e360f7a779c411f4e8128408',
 32704: '2ee58da37ea12bd3ba1744cd9c1ea0bba143f2a9',
 34304: '8dd74f73dd365bec99f9fb3bcf1a7f6484e593da',
 34464: 'f8a10f276c9d4f0402f397bda9891169fd0c06b5',
 34720: '15cc9909d9c35775c14107fc1d2abf47a89218da',
 35488: 'd9558782f018b2f07217400d164cc52ad06738a3',
 36256: 'bb20cafc3a81f02795398456f1de7682c4cc0816',
 38464: '88b5e7d3342236856fc8ab8ae8457f0a23c8e7b9',
 38496: 'c3b2592b93c362b9c16832111229f96f9c602fa1',
 38688: 'f3ebcddb9ec04332fe2138beb7e4b402d367df80',
 41728: '5d7148c021690102dc1776933906e54ee57dd00d',
 42304: 'e3a1b34e3b804c767b842550c2a7840befc55051',
 44704: '2702518bc67eb57f35d31c1abc75487bbde9fb8d',
 45376: 'f959d5aa57f1eb1de56292f6fa91e7282c1cb200',
 45920: '6abaf75e2c31c357958ae04baa43714c0269d290',
 47360: '38d6ac734bdcb7f89274a221a364ef6ccc37a006',
 48704: '7aeaac407c6bf3156babdcca1ee2253d795a955e',
 48768: 'fb601b25d052f4cccaf8015a1c9db080be97b95f',
 48864: '6a714dddd71761772241d7445f9ed6ada347a576',
 48896: 'de2f71b69cddc0aebc749e4cc090c157cd7f32d5',
 49024: '938d912e49654252bb587306a1c75e83c2dba2e2',
 49792: '33ba349ad94df8bb58e97d41abe2b0740d7461e4',
 50112: 'cfa3db4ddc8e418e2ed5c7596566c89c072b16a6',
 51296: 'f5f5e9e608c0d92b8e6e07e318f254cbb9d24890',
 51392: 'c226cd63ac243f8445a3399f6e1c2a4df6314681',
 52800: '8008035a3bd63dccae280aaae9ac73f8bbe16157',
 53312: '5efb977fda27146a6ae5392904c72df79a63c904',
 55424: '75893a9d08a87d820a4e4fdda37ea60445b000f9',
 56384: 'd5f852938822b16309930f0ab840ebaa4ff63901',
 57152: '8fffb158117f89c4c706c740c67de83a569e01e3',
 57664: '3d1af5bddd198ba993c3e776d5855c1ea9cd7056',
 58208: 'a8c44d59c4023ad2975c7662ce09e304a0014c3d',
 58848: '62f636cd448e9f7d9b27508a2b105876758889b7',
 59424: '13b071c2cf373debcaff287356e91e0355687a71',
 59520: 'a553ff7874044584b2b5a06f572439a9371cdddc',
 61088: 'c831e25e104f0ad834ce497fa27182671d15c73e',
 61760: '43ab8449142ca2f01fb1e534f60d6e3ae63207b8',
 61824: '81a0c7293617cd124f00f6c310584bd3325b8b9e',
 63552: 'b30761303dc26803efe29b7809a46d8c372b0b30',
 65600: 'ffc60976c6542c4ff860386c48a246ad4ede307b',
 67968: '1da6daf5e9ebb792cdee906aa68fc6ad82ae3b3f',
 69056: '7b32dfb4f47ee56e168bfbbe2ad9ea6eb6e4a1b0',
 69344: '1d405fd48ef003188af619fb70c13db4ed484818',
 70240: '9daf6c2d9c914baddcdb0e1091f2b3b70a622fc8',
 70272: '9beaa5cb95bc284add29b56a1d4959de34f96087',
 71488: '71630265b57a302b743349572142205ff57ea5b6',
 72096: 'fdc644603172f99572f98f3a8e9e616d5aa95ba2',
 72256: 'e40026f073a01e7c84cd173ae481119238821da1',
 72608: '70c2d917dc573c7b991f43362e0e7f9293675078',
 75136: '13b656f26f4a859c4208c9dc8bda7b3f2be1401a',
 76224: '4f440810f7fc4f81cbc7381e7bc1dc3bea23eda0',
 76512: '8fe0f2dc9721a2ee98c46ede8a039218eef8e598',
 77696: '44a309163db9ccbd61175ae1860c68b513ee4254',
 78048: '03069f77fd35d28d70d12074eb402b27c06c5c7e',
 79296: 'dfc526e18ae0cb55b275b92170d4343d4db1b907',
 80224: '1373ff350722dd5a689fa5eaccdfbc83639d7276',
 80288: 'f0c89e99e6d88cb176d35c6898ac091be8c4ecf6',
 80640: 'd447fe436bc0b12fb914b25b3a6ef44c13ea9c9e',
 80704: '1eff50b10816b6d57fd68cc2fd12c0195ba1a1af',
 81344: '77ccea165f1fcf586a53a421b688f93180cbc744',
 83072: '3551ac6027debab5a3be5722c810c40588040452',
 86944: 'b6d188112824da1ed6c5539b198be64ce0a38852',
 88896: '8ac3b9be3edca78c5fdb66e6de9e824042ff1261',
 89216: '1fffbefc434ac13574438468dcd6c864c5cca3cb',
 89568: '6815957b6e8156aadb15a3bf96f3458b6ec2533f',
 91136: 'ef62ef569a43ad9c5997436c55f95c827c0bd1e0',
 92928: '5792364f5940ecfb340d0dc4db59c0be9d8fa19c',
 93728: '61159262c80930753a7b2eea78ab6866b4933b6f',
 93856: '8bf44177bae6a032c83a9b966843938c8616f252',
 94784: '1b26f8efe06db1a1091ab28cc8e7f267455a9659',
 95008: '723562be4b79a2c6c55230f9214ff2053d4a336b',
 97152: '4bab39409170cab15f4b7751e168dfa435bd3f3c',
 97440: '3e4c037c47763fcc80e051d23a4f7eb5c1f105fd',
 98464: 'ba718755acdc6532ac7054b471555411f980de1f',
 98784: '448599ca2fe2280dd42bd70294da419395f0bd6f',
 99040: '2327fe021494e7459ca71f08f3f542abe2937588',
 99072: 'bff367b18a39a2e5a28a1d3af2cfc58688cc199a',
 99648: '1f745f40093f610ce81824c986691b0569e36304',
 100480: 'fe0f52461dedffdc7b777bdd8a79d7d87a90f055',
 102080: '1ec8d9d406662635921ba6ee7b8f6e4c788945c7',
 102112: 'ceb838988d5f4c167dcc0e73a4d7bf392423fa9c',
 102144: 'd31f2f6253074380904ede0c627a6184879dae4d',
 102656: '8f76f79669d1afbf67e5043eb5f547c590ed3265',
 102688: '6ddb32612a48836d2cc7ecfd518c5dc363c9eb54',
 102752: '281e1a2fc76f8586dcff181075f086ed531dc429',
 103616: 'e5e345787e7506c9b6cf73bf43452f2f080fadbf',
 104544: 'd2c4c1fe3d4af8f804fed2783bdfc8ddb1664a3a',
 105280: 'e37cee7817e2f4ffb935ea94490b64523223026a',
 105952: 'b5a2c7b5e940f0c681b21459f3c18801ac34ff3f',
 107136: '11436de972f9f2e0c87b8b71998e78cc6fcc5e06',
 107808: '66133c9f6dd5f4cf500e2a22eee5163e0b069f38',
 108896: 'eadc36ec1ffba74a878d6c106f79a1b897468769',
 110656: '04e29f3d565a206cea9a1c461936638bddd7f4b3',
 111392: '8011321edec03919362eb5193384db8ef23fa78b',
 111424: 'be03e7cbf8c975ee81feb11143051c5fd267d217',
 111840: '9445d2e1c62a67c8d4d6d41ec2c6b7bd78955d1a',
 112096: '291dce0878c5cfd5c626eab30878304cb7b8ace8',
 114080: '65655c47f807d729162f613da04ac96a94474763',
 114240: 'bdd115b82c2956777c26e4615a534e29137dfe37',
 114432: '1dc60863eba651c2c9c52640cf1887f4e925b0c4',
 114656: '121c9caf867f40a8d5f89edfba9e2c855074d6a7',
 115680: '9675c0af02db469e0f6b44e3b2258f1a3beae2db',
 116256: 'c4bf0261dbec84ba513d85438a7051f4e4f4b1a9',
 116672: '63b1dcfd2bbdee6488b65d637fdb038f42603a0e',
 117216: 'eaf4c074d7e708b44d310305eb6f39c5303d4e73',
 119424: '74450ff83ce507875a22ff49e373405f21117ac1',
 120320: '848d8f1f12f2745c89722f972ce371bdd23f995f',
 121376: '9c912f45b94653fed21964b5d492615dbc85bffb',
 121408: '319fa4678ce4dd8974d34e77facb35a48d099423',
 121600: '3ae6f309304e581a84c030cbfdf7fe58df32bbd9',
 123360: '12ea506013a158f23e2d36f2c68489ed15b40e13',
 124384: '92bff5687a5a43c2b89165ad6f88fae3df571297',
 124576: '08c2b8e1f7650500ed1be6c740e8b097535c0f12',
 125472: '0932b598085ed6c9ee4da39e8823e1893d751e73',
 125600: '47736ba4e999cd1de510c1cbe17a25eb9ddbc774',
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
    check(set(requests)==set(pins) and len(pins)==940,'Reader pack coverage')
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
    check((passages,tokens)==(30060,675816),'Reader pack totals')
    print(f"Checked {len(controls)} targets and {len(links)} linked phrases in {len(pins)} reader packs.")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.31 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    p.add_argument('--packs',type=Path,help='Local reader directory containing the numbered .json.gz files')
    args=vars(p.parse_args())
    packs=args.pop('packs')
    verify(**args)
    if packs:
        verify_packs(packs)
