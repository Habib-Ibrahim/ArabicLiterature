"""Verify the L03.32 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1241,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=3000),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==114,'Heading totals')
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
    check([n for n,r in by_id.items() if r['parallel']]==[687584,687741,687790,754894,807370,933214,1051291,1311797,1370583,1440623,1964872,2104831,2624037],'Direct quotations')
    check([n for n,r in by_id.items() if r['reference_basis']=='reading']==[640612,640690,687687,687760,2729451],'Reported readings')
    check([n for n,r in by_id.items() if r['reference_basis']=='gloss']==[640589,687641,687792,1964876,2352888],'Explanations')
    check(len(items)==80 and len([t for t in items if t['role']=='other'])==42,'Comparison table')
    def variants(word):
        return [r['variant'] for r in rows if r['surface']==word]
    check(variants('البسوس')==['3022']*3+['3022b','','3022','3022'],'Woman and camel')
    check(variants('والأبهر')==['3033','3033','3033b','3033b','3033f','3033b','3033'],'Vein, bow and feather')
    check(variants('والأبلة')==['3045','3045f','','3045a','3045d','3045a','3045'],'Place, food and variant readings')
    check(variants('وخفية')==['3055g','3055','3055','3055i','3055','','3055'],'Place and verbal nouns')
    check(variants('واستحار')==['3056d']+['3056']*6,'Two lexical roots')
    check(variants('وطرفة')==['3070','3070','3070p','3070h','3070p','3070p','3070h'],'Plant, person and horse')
    check(variants('والغميصاء')==['3076']*4+['3076g','3076g','3076p'],'Star, place and woman')
    check(variants('شيئان')==['3093']*5+['','3093'],'Dual noun and unresolved adjective')
    check(variants('صلصال')==['3097','3097s','3097','3097','3097s','3097h','3097'],'Clay, sound and adjective')
    check({n for n,r in by_id.items() if r['parent_reason'] and r['variant']}=={470078,969308,1833086,1998207},'Earlier holds')
    split=by_id[648716]
    check(not split['variant'] and not split['left'] and not split['right'] and split['previous_if_initial'].endswith(' آ')
          and split['next_if_final'].startswith('نت '),'Broken verse')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==651 and len(seen-selected)==590,'Decision totals')
    check(len(summary)==461 and len(report)==len(VOCAB)==154,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:361],(361,541,4,537)),('new',summary[361:],(100,700,647,53))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-1115-1087-1011-990-972-883-866-865-827-784-792-790-801-711-690-695-684-len(selected)==stats['remaining_blanks']==103830,'Blank coverage')
    check(stats['cumulative_added']==82876+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==13,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'short':7,'fragment':2,'reading':5,'excluded':15,'gloss':5,'L03.1':4},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==2,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Open':2,'Same':5,'Different':6},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==36,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1165 and stats['internal_links']==sum(map(len,full['support'].values()))==2607,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    check(all(r['comparison']==('Different' if int(r['ordinal']) in (807370,933214,1051291,1311797,1964872,2104831) else 'Same') if r['variant'] else r['comparison']=='Open' for r in rows if r['parallel']),'Preserve unanswered comparisons')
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
    examples={285562: '',
 300018: '',
 312729: '',
 383166: '',
 470078: '2925r',
 497159: '',
 551653: '',
 551654: '',
 551655: '',
 621226: '',
 621227: '',
 621228: '',
 621497: '',
 624542: '',
 640589: '',
 640612: '',
 640690: '',
 652712: '3001p',
 653075: '3002',
 655898: '3003',
 661339: '3004',
 661340: '3004',
 661935: '3005',
 663760: '3006',
 663800: '3006',
 663802: '3006',
 663804: '3006',
 663914: '3006s',
 663972: '3006',
 664254: '3007',
 664287: '3008',
 664331: '3007',
 664395: '3007',
 664402: '3007',
 664533: '3007m',
 664730: '3007',
 664760: '3007',
 664771: '3009',
 664780: '3009',
 664820: '3009',
 664826: '3009',
 665128: '3010',
 665129: '3011',
 665133: '3012',
 665144: '3009h',
 665276: '3009',
 665333: '3009h',
 665580: '3010',
 665581: '3011',
 665585: '3012',
 666341: '',
 667257: '3014',
 667262: '',
 667334: '3014',
 667372: '3014',
 667427: '3014d',
 667432: '3014d',
 667443: '3014d',
 667536: '',
 667733: '3010',
 667734: '3011',
 667738: '3012',
 668549: '3015',
 668559: '3015d',
 668669: '3010',
 668670: '3011',
 668674: '3012',
 668704: '',
 668751: '',
 668752: '',
 668753: '',
 668754: '',
 668771: '',
 668772: '',
 668773: '',
 668783: '',
 668841: '',
 668871: '',
 668872: '',
 668873: '',
 668880: '',
 668892: '',
 668902: '',
 668910: '',
 668921: '',
 669054: '3010',
 669055: '3011',
 669059: '3012',
 669791: '3010',
 669792: '3011',
 669796: '3012',
 673693: '',
 678313: '3019',
 679551: '3020',
 682218: '3021',
 685015: '3022',
 686172: '3023',
 687584: '3024',
 687641: '3024',
 687687: '3024',
 687741: '3024',
 687760: '3024',
 687790: '3024',
 687792: '3024',
 689866: '',
 689874: '',
 689883: '',
 690560: '3026',
 690593: '3027',
 690609: '3027',
 690612: '3027',
 690749: '',
 691499: '3029',
 701446: '3030',
 704205: '3031',
 706432: '3032',
 709324: '3033',
 709346: '3033',
 709569: '3033b',
 709605: '3033b',
 709618: '3033f',
 710324: '3034',
 711419: '3035',
 711459: '3036',
 712374: '3037',
 713257: '3025',
 713278: '3025',
 713419: '3025',
 713561: '3025',
 716022: '3038',
 716048: '3038',
 716066: '3038',
 716079: '3038',
 716119: '',
 716134: '3038n',
 716144: '',
 716766: '3039',
 716812: '3039b',
 716825: '3039b',
 716856: '3039',
 716878: '3039b',
 717631: '3040',
 720164: '3041',
 721528: '3042',
 724752: '3043',
 724831: '3044',
 728545: '3045',
 731406: '3046',
 733364: '3047',
 733642: '3048',
 739101: '3049',
 739118: '3049',
 739124: '3049',
 739137: '3049',
 739158: '3049j',
 739181: '3049c',
 744064: '3051',
 744387: '3052',
 745536: '',
 754433: '3054',
 754894: '',
 759528: '3055g',
 761164: '3056d',
 761755: '3057',
 762595: '3056',
 762900: '3056',
 762959: '3056',
 762984: '3056',
 762992: '3056',
 763048: '3058',
 763293: '3056',
 780650: '3059',
 781124: '3060',
 783268: '3048d',
 783270: '3048d',
 783274: '3048d',
 783308: '3048',
 783331: '3048d',
 789089: '3061',
 791138: '3062',
 794016: '3063',
 794019: '3063',
 794095: '3063',
 794339: '3063d',
 794362: '',
 794364: '',
 796792: '3064',
 804276: '3065',
 806959: '3066',
 807370: '3061',
 813357: '3067',
 819472: '',
 819488: '3068s',
 819516: '3068',
 822782: '',
 826414: '3070',
 829770: '3015',
 831194: '3071',
 831365: '3072',
 831922: '3073',
 832735: '3074',
 834400: '3075',
 834492: '3076',
 836180: '3077',
 836454: '3063',
 836652: '3078',
 838011: '3079',
 840553: '3080',
 846896: '3081',
 848913: '3082',
 848959: '3082',
 848969: '3082',
 853205: '3083',
 861126: '3084',
 862155: '3085',
 864315: '3086',
 864325: '3086',
 864351: '3086',
 864407: '3086n',
 864413: '3086n',
 864434: '3086n',
 864447: '3086n',
 869375: '3087',
 873027: '',
 876942: '3088',
 881026: '3078',
 881928: '3089k',
 882136: '3089',
 882156: '3089',
 882164: '3089',
 882180: '3089',
 882188: '3089',
 882232: '3089',
 884137: '3078n',
 884166: '3078n',
 884190: '3078',
 884231: '3078',
 887006: '3090',
 888838: '3091',
 895153: '3092',
 907909: '3093',
 915929: '',
 916600: '3094',
 920118: '3095',
 921216: '3096',
 921434: '3096',
 933214: '3097',
 933436: '3098',
 935341: '3099',
 935693: '3030',
 938646: '3100',
 941484: '3022',
 945228: '3099',
 947622: '3039b',
 949537: '3028',
 949541: '3028',
 949568: '3028',
 969308: '1974r',
 980408: '3068',
 980949: '',
 982332: '',
 982342: '',
 982352: '',
 982377: '3082r',
 982910: '',
 993631: '',
 994732: '3018',
 1001444: '3030',
 1001450: '3030',
 1001473: '3030n',
 1001479: '3030n',
 1001500: '3030',
 1001595: '',
 1003467: '3095d',
 1003483: '3095',
 1051291: '3061',
 1051947: '3085f',
 1052105: '3085',
 1052167: '3085',
 1052207: '3085',
 1052250: '3085',
 1052292: '3085b',
 1072628: '3002',
 1077272: '3028',
 1082543: '3095',
 1082960: '',
 1083914: '3022',
 1083932: '3022b',
 1083953: '',
 1083995: '3022',
 1084078: '3022',
 1088356: '3095p',
 1089423: '3053',
 1089431: '3053',
 1090038: '3053',
 1113141: '3002',
 1123072: '',
 1123074: '',
 1123076: '',
 1123104: '',
 1123109: '',
 1123123: '',
 1143121: '3029',
 1150223: '3076',
 1162633: '3001',
 1222055: '3076',
 1222139: '3076',
 1222178: '3076g',
 1222201: '3076g',
 1222289: '3076p',
 1252024: '3050',
 1274586: '3013',
 1283086: '3004',
 1283093: '3004',
 1283094: '3004',
 1301561: '3032',
 1311797: '3061',
 1328562: '3093',
 1345499: '3008',
 1345519: '3008',
 1369210: '3093',
 1370583: '',
 1401197: '',
 1411927: '',
 1411945: '3071',
 1438902: '',
 1440623: '3055',
 1460408: '3029',
 1470514: '',
 1473136: '3099',
 1483367: '',
 1542046: '3070',
 1544627: '3001',
 1561201: '3029d',
 1561227: '3029',
 1586550: '3070p',
 1596155: '3070h',
 1598609: '3070p',
 1598636: '3070p',
 1600777: '3033b',
 1603349: '',
 1621750: '3001p',
 1623397: '',
 1632406: '3002',
 1675641: '3095',
 1699375: '3061',
 1717888: '3097s',
 1724298: '3008',
 1730331: '3006',
 1732740: '3096',
 1738501: '3099',
 1738533: '3099',
 1738581: '3099h',
 1769145: '3096',
 1792943: '',
 1800621: '',
 1804048: '3008',
 1804109: '3008',
 1804140: '3008',
 1805109: '',
 1805146: '3068',
 1817656: '3023',
 1832602: '',
 1832972: '3045f',
 1832978: '',
 1832988: '',
 1833033: '',
 1833086: '1970r',
 1833174: '3045a',
 1833195: '3045d',
 1833232: '3045a',
 1833244: '3045',
 1847063: '3069',
 1847069: '3033',
 1847101: '3069',
 1847145: '3069',
 1884163: '3052',
 1884240: '3052h',
 1884304: '3052h',
 1884344: '3052i',
 1884345: '3052u',
 1884376: '3052h',
 1886415: '',
 1886425: '',
 1888635: '',
 1888638: '3013',
 1888660: '3013',
 1900718: '3013',
 1910593: '3096',
 1917636: '3070h',
 1918975: '3078',
 1923040: '3064',
 1923043: '3064',
 1926885: '3071',
 1939012: '3077s',
 1956461: '',
 1961902: '',
 1962216: '3062',
 1962222: '3062',
 1962355: '3062l',
 1962384: '3062',
 1964872: '3097',
 1964876: '3097',
 1964896: '3097s',
 1971150: '3097h',
 1981582: '3087',
 1987352: '3062',
 1998207: '2925r',
 2008406: '3055',
 2011250: '3059',
 2011252: '3059v',
 2016975: '3099',
 2024108: '3093',
 2040641: '3023',
 2061590: '3010',
 2061591: '3011',
 2061595: '3012',
 2104648: '3002',
 2104831: '3097',
 2106789: '3059n',
 2111024: '3023',
 2121341: '',
 2122311: '3071t',
 2122316: '3071t',
 2128142: '3087',
 2135866: '3100',
 2135878: '3100',
 2136135: '3096',
 2140079: '3087v',
 2140774: '3087v',
 2163113: '3018',
 2172182: '3062',
 2181249: '3100q',
 2181963: '3100',
 2181982: '3100',
 2181984: '3100a',
 2182740: '3063',
 2201921: '3027',
 2201951: '',
 2201955: '3027',
 2201966: '3027',
 2203349: '3023',
 2212462: '3064',
 2212474: '3064',
 2212524: '3064m',
 2234937: '3087',
 2245204: '3048',
 2253300: '3001',
 2254889: '',
 2254925: '3053',
 2254927: '3053',
 2262379: '3039',
 2271902: '3013',
 2271943: '3013',
 2322577: '3093',
 2352888: '3061',
 2366414: '3001',
 2371301: '',
 2374705: '',
 2408872: '',
 2413016: '3069',
 2425123: '',
 2449057: '',
 2452000: '3096',
 2452836: '',
 2452837: '',
 2452862: '3038n',
 2470620: '',
 2471408: '',
 2473772: '',
 2476761: '3021',
 2507995: '3032',
 2508019: '3032k',
 2508041: '3032',
 2508052: '3032',
 2508064: '3032',
 2512751: '',
 2523472: '3023',
 2538653: '3021',
 2561310: '3059n',
 2561351: '3064',
 2588647: '3018',
 2606488: '',
 2620974: '',
 2621199: '',
 2624025: '3055i',
 2624037: '3055',
 2624074: '',
 2628642: '3004',
 2628643: '3004',
 2630672: '',
 2650747: '',
 2664324: '3071',
 2680692: '3055',
 2691014: '3095d',
 2694354: '',
 2698155: '3061',
 2706554: '3001p',
 2717967: '',
 2729451: '',
 2737333: '3021',
 2748254: '3071',
 2757006: '3023',
 2764502: '3002',
 2767582: '3049',
 2777235: '3074',
 2777245: '3074',
 2777254: '3074',
 2777522: '3074',
 2777530: '3074e',
 2790079: '3002',
 2803774: '',
 2819153: '',
 2840655: '3069',
 2843718: '3087',
 2850833: '',
 2873379: '3021',
 2873402: '3021',
 2873445: '3021',
 2905599: '3093'}
    unrestricted=[r['surface'] for r in read(HERE/'remaining-top-100.csv')]
    fresh=[r['surface'] for r in read(HERE/'next-100.csv')]
    check(unrestricted[0]=='صفر' and unrestricted[1:3]==['والشقذان','والشقذ'] and fresh==unrestricted[3:]+['والقشعة','والمصع','ماصع'],'Avoid counting older holds twice')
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
    prev=HERE.parent/'L03.31'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.31 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.31')
        for s,q in zip(summary[361:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
    thirtieth=HERE.parent/'L03.30'
    if (thirtieth/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((thirtieth/'reader.json.gz').read_bytes()))
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.30')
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
        page=(site/'lisan-332.html').read_text('utf8')
        js=(site/'pages-lisan-332.js').read_text('utf8')
        tag='<script src="./pages-lisan-332.js?v=l03-32"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline332="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.32/citation-contexts.csv'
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
 4480: 'f0136f879bf018699cd6a539e6e6cf7d14c699d6',
 4896: 'a48ce7102ada6f981395768eb0123031e0bca74a',
 5632: '9ce83f381f41e3ef25464a83bf36fa7057d1d7af',
 5952: 'ea9de83d747442fbac764d6f2b18caf11c074aa9',
 6368: 'ba9ac3208ae73c2e75a8ebe7d2429b87bad26d2e',
 7136: 'edd7e54efd78f0b2db27b9b0d1901c1b0809f158',
 7168: 'c333441fbe4f66fc1845f91864d3368b7700be74',
 9344: 'f1413a20ebe123132f4fb60b93540b84c89f4cb9',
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
 21312: 'cbfff6396dde887c2f372629f8f5c4fd32240503',
 23232: 'aadfbea0de061a898cb3809ffd3a434af85be77f',
 23264: '8ff9001c88120ff818f2783c5f3c84f516a83b81',
 23424: 'f856718cd833709a6e46ac4e2fa0d0d92e5f173c',
 23456: '89df82c6094e9e187be9041db685b240e29b9a78',
 24352: '2287d86e2088e50a066a3e48b510e3618cc3ca92',
 24704: '25654dd33a8c84d8544f70fa91a09fc1b4322cc3',
 24832: '5adb941d7474128826783e478342420bdfd7a35c',
 25024: 'ae34a699d1c914a62cac06bb13f4e88123ad6178',
 25184: '6acf62c85897fbb6e2429b184e723bb759871778',
 25376: '0081e33400ab37a34a21d2055bd55889d3dcaa86',
 26528: '1b568faccf5bffdf9ad39702e1da2847b0b18b97',
 26784: 'ab389b54dccde43ce3011a4e5bb98ef944d18a4b',
 26848: '6e46019a8197a9411b69696ab8f42eaa78cdaa1d',
 29664: 'b5f00560add45c2e82160d07372ae56c9b74a6bf',
 32704: '2ee58da37ea12bd3ba1744cd9c1ea0bba143f2a9',
 34464: 'f8a10f276c9d4f0402f397bda9891169fd0c06b5',
 35488: 'd9558782f018b2f07217400d164cc52ad06738a3',
 36256: 'bb20cafc3a81f02795398456f1de7682c4cc0816',
 38464: '88b5e7d3342236856fc8ab8ae8457f0a23c8e7b9',
 41728: '5d7148c021690102dc1776933906e54ee57dd00d',
 42304: 'e3a1b34e3b804c767b842550c2a7840befc55051',
 45376: 'f959d5aa57f1eb1de56292f6fa91e7282c1cb200',
 45920: '6abaf75e2c31c357958ae04baa43714c0269d290',
 47360: '38d6ac734bdcb7f89274a221a364ef6ccc37a006',
 48704: '7aeaac407c6bf3156babdcca1ee2253d795a955e',
 48768: 'fb601b25d052f4cccaf8015a1c9db080be97b95f',
 48864: '6a714dddd71761772241d7445f9ed6ada347a576',
 48896: 'de2f71b69cddc0aebc749e4cc090c157cd7f32d5',
 49024: '938d912e49654252bb587306a1c75e83c2dba2e2',
 49472: 'c4cb0b77b37c18b358587d80b0b9438d29078121',
 49792: '33ba349ad94df8bb58e97d41abe2b0740d7461e4',
 50112: 'cfa3db4ddc8e418e2ed5c7596566c89c072b16a6',
 51296: 'f5f5e9e608c0d92b8e6e07e318f254cbb9d24890',
 51392: 'c226cd63ac243f8445a3399f6e1c2a4df6314681',
 52800: '8008035a3bd63dccae280aaae9ac73f8bbe16157',
 53312: '5efb977fda27146a6ae5392904c72df79a63c904',
 55232: '558e2c93d1b8e48c42d9f007c7aee0875fd709ca',
 57152: '8fffb158117f89c4c706c740c67de83a569e01e3',
 57664: '3d1af5bddd198ba993c3e776d5855c1ea9cd7056',
 58208: 'a8c44d59c4023ad2975c7662ce09e304a0014c3d',
 58848: '62f636cd448e9f7d9b27508a2b105876758889b7',
 59424: '13b071c2cf373debcaff287356e91e0355687a71',
 59520: 'a553ff7874044584b2b5a06f572439a9371cdddc',
 61088: 'c831e25e104f0ad834ce497fa27182671d15c73e',
 61760: '43ab8449142ca2f01fb1e534f60d6e3ae63207b8',
 61824: '81a0c7293617cd124f00f6c310584bd3325b8b9e',
 62368: '672cd730146725f52b42c196f601e383d55334f6',
 65600: 'ffc60976c6542c4ff860386c48a246ad4ede307b',
 69056: '7b32dfb4f47ee56e168bfbbe2ad9ea6eb6e4a1b0',
 69344: '1d405fd48ef003188af619fb70c13db4ed484818',
 69536: '426317ee0722e3515298713ab560acb1de2a210c',
 70240: '9daf6c2d9c914baddcdb0e1091f2b3b70a622fc8',
 70272: '9beaa5cb95bc284add29b56a1d4959de34f96087',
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
 83072: '3551ac6027debab5a3be5722c810c40588040452',
 86176: '62b438323c367dfa0e9915dc5662f5e873153d10',
 86944: 'b6d188112824da1ed6c5539b198be64ce0a38852',
 88736: '09a4b4a3178fa01d202f30fc5e1ca3bffc0a2bae',
 89216: '1fffbefc434ac13574438468dcd6c864c5cca3cb',
 89568: '6815957b6e8156aadb15a3bf96f3458b6ec2533f',
 89600: 'a30561ac616fb79d33c81bd3a28d0a2a13980559',
 90528: '8c2aa78591de12551bc5747932845a2effbaaf6b',
 90816: 'a78f089f1ed7841d1bc2d55022dfeab32393e954',
 92928: '5792364f5940ecfb340d0dc4db59c0be9d8fa19c',
 93024: '63e8d4f45677baa82fc65bc75e1adbe2e9d47614',
 93344: 'c342ab341da6622c7c47ad965088867f830cf050',
 93728: '61159262c80930753a7b2eea78ab6866b4933b6f',
 93856: '8bf44177bae6a032c83a9b966843938c8616f252',
 94784: '1b26f8efe06db1a1091ab28cc8e7f267455a9659',
 95008: '723562be4b79a2c6c55230f9214ff2053d4a336b',
 96032: 'e0e709d36441016554bf570ee3da656621b24d8e',
 97024: '61251a7079144a8d87dd90f658bc707962ab6687',
 97152: '4bab39409170cab15f4b7751e168dfa435bd3f3c',
 98464: 'ba718755acdc6532ac7054b471555411f980de1f',
 98880: 'fe30c4d525575e7cd3cf539577ea5869cbfb7949',
 99040: '2327fe021494e7459ca71f08f3f542abe2937588',
 99072: 'bff367b18a39a2e5a28a1d3af2cfc58688cc199a',
 99616: '96d50e4af360585a6bfe2d8d4636007d0b03cb89',
 99648: '1f745f40093f610ce81824c986691b0569e36304',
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
 107808: '66133c9f6dd5f4cf500e2a22eee5163e0b069f38',
 108896: 'eadc36ec1ffba74a878d6c106f79a1b897468769',
 110656: '04e29f3d565a206cea9a1c461936638bddd7f4b3',
 111840: '9445d2e1c62a67c8d4d6d41ec2c6b7bd78955d1a',
 111936: 'c96ca10f6a666140c7d6aad3577b2970834834ff',
 113056: '58ab674f685f84c09bdf3ea886e943a8270f27b1',
 114080: '65655c47f807d729162f613da04ac96a94474763',
 114240: 'bdd115b82c2956777c26e4615a534e29137dfe37',
 114432: '1dc60863eba651c2c9c52640cf1887f4e925b0c4',
 114656: '121c9caf867f40a8d5f89edfba9e2c855074d6a7',
 115008: '9b956a1189523a85e5421b1f5790208a838080b0',
 115680: '9675c0af02db469e0f6b44e3b2258f1a3beae2db',
 116256: 'c4bf0261dbec84ba513d85438a7051f4e4f4b1a9',
 117216: 'eaf4c074d7e708b44d310305eb6f39c5303d4e73',
 119424: '74450ff83ce507875a22ff49e373405f21117ac1',
 121376: '9c912f45b94653fed21964b5d492615dbc85bffb',
 121408: '319fa4678ce4dd8974d34e77facb35a48d099423',
 121504: '66aa186973e5d0e44f5fe68a62d5f436fd02c94a',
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
    check(set(requests)==set(pins) and len(pins)==919,'Reader pack coverage')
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
    check((passages,tokens)==(29408,667693),'Reader pack totals')
    print(f"Checked {len(controls)} targets and {len(links)} linked phrases in {len(pins)} reader packs.")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.32 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    p.add_argument('--packs',type=Path,help='Local reader directory containing the numbered .json.gz files')
    args=vars(p.parse_args())
    packs=args.pop('packs')
    verify(**args)
    if packs:
        verify_packs(packs)
