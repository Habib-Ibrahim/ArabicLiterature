"""Verify the L03.29 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1210,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=2700),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==120,'Heading totals')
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
    check([n for n,r in by_id.items() if r['parallel']]==[754894,1010876,1370583,2175175,2175636],'Direct quotations')
    check([n for n,r in by_id.items() if r['reference_basis']=='reading']==[2729451],'Reported reading')
    check([n for n,r in by_id.items() if r['reference_basis']=='gloss']==[2175638,2175671],'Glosses on Q 4:100')
    check(len(items)==90 and len([t for t in items if t['role']=='other'])==62,'Comparison table')
    def variants(word):
        return [r['variant'] for r in rows if r['surface']==word]
    check(variants('والديباج')==['2713']*3+['2713t']*2+['2713','2713t'],'Camel or cloth')
    check(variants('والأشعر')==['2722l','2722','2722m']+['2722h']*3+['2722'],'Name, epithet, mountain and anatomy')
    check(variants('الثعثع')==['2750']*2+['2750k']*3+['2750']*2,'Reported vocalizations')
    check(variants('مراغما')==['2776a']*2+['2776']*5,'Participle and noun')
    check(variants('الخبيت')==['2800']*3+['2800m','2800','2800',''],'Variant and repetition')
    check({n for n,r in by_id.items() if r['parent_reason'] and r['variant']}=={627229,996145,1245899,1533021,1585415,1637336,2085881,2735896},'Earlier holds')
    split=by_id[648716]
    check(not split['variant'] and not split['left'] and not split['right'] and split['previous_if_initial'].endswith(' آ')
          and split['next_if_final'].startswith('نت '),'Broken verse')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==690 and len(seen-selected)==520,'Decision totals')
    check(len(summary)==431 and len(report)==len(VOCAB)==182,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:331],(331,510,8,502)),('new',summary[331:],(100,700,682,18))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-1115-1087-1011-990-972-883-866-865-827-784-792-790-801-711-len(selected)==stats['remaining_blanks']==105860,'Blank coverage')
    check(stats['cumulative_added']==80807+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==5,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'short':2,'fragment':1,'reading':1,'excluded':20,'gloss':2,'L03.1':2},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==2,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Open':2,'Same':3},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==31,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1133 and stats['internal_links']==sum(map(len,full['support'].values()))==2302,'Internal links')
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
    examples={107195: '',
 107196: '',
 107255: '2701',
 107272: '2701',
 107367: '2701r',
 107373: '2701r',
 107776: '2702',
 107811: '2702',
 107822: '2702',
 107838: '',
 107857: '2702a',
 107860: '2702a',
 107871: '2702w',
 107968: '2703',
 108013: '2703',
 108082: '2703d',
 108087: '2703d',
 110486: '2704',
 111427: '2705',
 111956: '2706',
 112264: '2707',
 112929: '',
 114440: '2709',
 116524: '2710',
 117852: '2705',
 119357: '2703',
 121922: '2711',
 122049: '2712',
 124588: '2713',
 125233: '2714',
 125251: '2714h',
 125347: '2714s',
 125500: '2715',
 129404: '2716',
 130030: '2717',
 130588: '2718r',
 130785: '2704',
 133908: '2720',
 140683: '2721',
 141733: '2722l',
 143254: '2723',
 148487: '2724',
 148531: '2725',
 148794: '2724n',
 148873: '2725p',
 149264: '2726',
 150138: '2727',
 150390: '2728',
 155089: '2729h',
 155126: '2730',
 158438: '2731',
 159395: '2732',
 163196: '2733',
 163288: '2734',
 163291: '2734v',
 163452: '2735',
 163474: '2735a',
 163479: '2735f',
 163719: '2736',
 163905: '2738',
 167198: '2740',
 167440: '2741',
 168011: '2742',
 171132: '2743',
 173474: '',
 173554: '2729q',
 173583: '2729',
 173588: '2729',
 173857: '2744',
 174909: '2745',
 175328: '2746',
 175915: '2746p',
 176022: '2747',
 177475: '2748',
 179484: '',
 182434: '2750',
 182438: '2750',
 185002: '2751s',
 185067: '2751',
 187588: '2752',
 187670: '2753',
 188964: '2754',
 189014: '2755',
 189892: '2756',
 189911: '2756t',
 189963: '2756s',
 189974: '2756a',
 189979: '2756g',
 190842: '2757',
 192267: '2758',
 192495: '2759',
 192719: '2760',
 192964: '2760n',
 193217: '2760m',
 195460: '2761',
 196482: '2762',
 197243: '2764j',
 198017: '2765',
 198298: '2766',
 201721: '2767',
 201891: '2768',
 202097: '2769',
 205138: '2770',
 208373: '2771',
 208465: '2771l',
 209235: '2772',
 209244: '2773',
 213923: '2774',
 214810: '2775',
 215830: '2776a',
 219057: '2777',
 223802: '2778',
 225673: '2779',
 225750: '2769',
 229744: '2780',
 230088: '2781',
 231066: '2782',
 236863: '2783',
 242160: '2784',
 242346: '2701r',
 243526: '2785',
 246802: '2786',
 251980: '2787',
 255529: '2788',
 257930: '2789',
 258019: '2790',
 259272: '2791',
 259823: '2792',
 262347: '2793',
 262443: '2793m',
 265563: '2794d',
 267987: '2795',
 270553: '2796a',
 276720: '2797',
 278061: '',
 278370: '2799',
 278379: '2800',
 278384: '2800',
 278443: '2800',
 298296: '2796',
 298298: '2796a',
 300018: '',
 312729: '',
 335296: '2735n',
 340861: '2788s',
 356687: '2712n',
 357661: '2713',
 362717: '2722',
 363959: '2800m',
 376729: '2723b',
 383166: '',
 392476: '2777g',
 431456: '2711k',
 546161: '2786',
 550899: '2798',
 550903: '2798',
 551157: '2798g',
 551165: '2798g',
 551653: '',
 551654: '',
 551655: '',
 554935: '2726',
 574711: '2704',
 575016: '2770',
 576028: '',
 580281: '2704',
 588022: '2729q',
 588486: '2767r',
 607420: '2785l',
 621497: '',
 624542: '',
 627229: '35r',
 648044: '2759',
 663016: '2775p',
 709637: '2790',
 709659: '2790',
 716144: '',
 719829: '2772k',
 754615: '2731p',
 754894: '',
 803233: '2774m',
 803504: '2774q',
 826617: '2718',
 829442: '2755h',
 829923: '2765l',
 831291: '2776a',
 833019: '2722m',
 833949: '2722h',
 834009: '2722h',
 834023: '2722h',
 834603: '2722',
 840581: '2770',
 853865: '2737',
 873027: '',
 875958: '2739',
 888552: '2797w',
 919929: '2704',
 950126: '2755l',
 980949: '',
 996145: '1893r',
 1010876: '2776',
 1013929: '2786',
 1025066: '',
 1028447: '2765l',
 1051403: '2745',
 1094647: '2763k',
 1123072: '',
 1123076: '',
 1123104: '',
 1123109: '',
 1123123: '',
 1133325: '2713',
 1187508: '2713t',
 1207431: '2759',
 1245899: '1583r',
 1247122: '2742',
 1318084: '2719',
 1324756: '2715',
 1324934: '2715',
 1325041: '2715l',
 1325051: '2715l',
 1325108: '2715p',
 1325123: '2715p',
 1370583: '',
 1375408: '2750k',
 1375411: '2750k',
 1375418: '2750k',
 1375431: '2750',
 1375650: '2750',
 1401197: '',
 1411338: '',
 1432429: '',
 1432430: '',
 1463369: '2745',
 1477713: '2703',
 1477720: '2703',
 1487477: '2797',
 1496905: '2795p',
 1533021: '601r',
 1545913: '2716e',
 1546477: '2716c',
 1549875: '2775a',
 1550656: '2775n',
 1556631: '2729',
 1574803: '2737d',
 1585415: '1893r',
 1594516: '2798g',
 1603349: '',
 1610219: '2761m',
 1637336: '1893r',
 1639429: '2799p',
 1657261: '2759',
 1660227: '2759',
 1660237: '2759',
 1660416: '2759v',
 1664821: '2794',
 1715547: '',
 1718561: '2786',
 1731208: '2745',
 1736330: '2800',
 1736339: '2800',
 1736346: '',
 1769969: '2713t',
 1773423: '2782h',
 1822492: '2765',
 1827650: '',
 1841357: '2764',
 1863146: '2769',
 1864817: '2726',
 1870366: '2769',
 1886415: '',
 1886425: '',
 1903699: '2769',
 1914477: '',
 1918096: '2713',
 1924372: '2705b',
 1924391: '2705b',
 1924720: '2705b',
 1924806: '2705',
 1924877: '2705',
 1947189: '2708',
 2080454: '2763',
 2085881: '1893r',
 2108011: '2713t',
 2108188: '2745',
 2121340: '2745',
 2121341: '',
 2127213: '2719',
 2128122: '',
 2131504: '2704',
 2150027: '2768p',
 2175175: '2776',
 2175636: '2776',
 2175638: '2776',
 2175671: '2776',
 2213620: '2726v',
 2213624: '',
 2213660: '2726',
 2271192: '2749m',
 2271199: '2749',
 2271247: '2749',
 2271255: '2749',
 2271310: '2749',
 2271320: '2749',
 2282369: '2767s',
 2300702: '2770',
 2300706: '2770',
 2300717: '2770',
 2303210: '2704',
 2312132: '2786',
 2344791: '2710',
 2347118: '2786',
 2371301: '',
 2408872: '',
 2425123: '',
 2445962: '2767',
 2449057: '',
 2452836: '',
 2454752: '2798',
 2468717: '2790b',
 2473772: '',
 2492648: '2765l',
 2495239: '2767',
 2499110: '2710',
 2499126: '2710',
 2499136: '2710',
 2499186: '2710',
 2505674: '',
 2512751: '',
 2513839: '2787p',
 2545244: '2787t',
 2596411: '2726',
 2606488: '',
 2613209: '2752g',
 2613348: '2752n',
 2620974: '',
 2621199: '',
 2630672: '',
 2698562: '2797',
 2698618: '2797',
 2698625: '2797',
 2698677: '2797w',
 2726158: '2769',
 2729451: '',
 2734571: '2786',
 2735896: '2375r',
 2782602: '2790b',
 2782606: '2790b',
 2803774: '',
 2817422: '2740s',
 2836864: '2792',
 2859550: '2770',
 2867387: '2737c',
 2905306: '2792',
 2906040: '2792',
 2906113: '2792',
 2906459: '2792',
 2907035: '2792'}
    unrestricted=[r['surface'] for r in read(HERE/'remaining-top-100.csv')]
    fresh=[r['surface'] for r in read(HERE/'next-100.csv')]
    check(unrestricted[0]=='صفر' and fresh==unrestricted[1:]+['سريحة'],'Avoid counting older holds twice')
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
    prev=HERE.parent/'L03.28'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.28 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.28')
        for s,q in zip(summary[331:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-329.html').read_text('utf8')
        js=(site/'pages-lisan-329.js').read_text('utf8')
        tag='<script src="./pages-lisan-329.js?v=l03-29"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline329="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.29/citation-contexts.csv'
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
 5952: 'ea9de83d747442fbac764d6f2b18caf11c074aa9',
 6368: 'ba9ac3208ae73c2e75a8ebe7d2429b87bad26d2e',
 7072: '7ae455428cd4941be0680a4d3d944927bcc1fb85',
 8000: '1c2f0f865fbda62ba872cb3fe41ab4162ac319b1',
 9632: 'a1dae079ede3f75c44d3f1b9dc95b1cceca8b9b2',
 11296: 'ce51f516b08a171716a897b22da121ad04dcb12a',
 14048: 'fa0911d65cc393edefa6ce7042212f99b63fdba5',
 14624: 'e4853e40dec57997ade1059406eacb0945230633',
 15392: '1133f7ca70162a0500987045a03f1020daf92d10',
 16416: '187800df571745ff9d675ea6e20d932d580668af',
 16480: '0a5adab44a8365d4b827e639f7d339ec97f4c220',
 17376: '84ae195c5229d62f963ad497f9df7994b575dd84',
 17920: '3a92b6471a86aae68486fb4f3907b3d4a01b5a8c',
 18688: 'c1fb2c1b92196e19864ca6f1e4297fed6ec2bc11',
 19840: '5feebcd90b1cf98e8fda6e4976bdb80a4fa6cc2b',
 20832: 'a7cf6b2d5496362ac7d5bedcf969ef04b4638d95',
 21088: 'd7732a77cb770a324cd069eebd78174bce9baeaf',
 21152: '5903cd08264bad8a2fbd26c6702578f87aefcd4a',
 23232: 'aadfbea0de061a898cb3809ffd3a434af85be77f',
 23264: '8ff9001c88120ff818f2783c5f3c84f516a83b81',
 24352: '2287d86e2088e50a066a3e48b510e3618cc3ca92',
 24640: '85ddc579f0e36ade889f9c5d58ecd0d08f317c1a',
 24672: 'd53504a912e137c6a9a52519aee4253b125b1263',
 24832: '5adb941d7474128826783e478342420bdfd7a35c',
 25024: 'ae34a699d1c914a62cac06bb13f4e88123ad6178',
 25184: '6acf62c85897fbb6e2429b184e723bb759871778',
 25376: '0081e33400ab37a34a21d2055bd55889d3dcaa86',
 26528: '1b568faccf5bffdf9ad39702e1da2847b0b18b97',
 29280: '00127b02d176216288e33fcbd97d140a2e4a53de',
 29664: 'b5f00560add45c2e82160d07372ae56c9b74a6bf',
 32608: 'd5ba780e403f6124e360f7a779c411f4e8128408',
 32704: '2ee58da37ea12bd3ba1744cd9c1ea0bba143f2a9',
 34464: 'f8a10f276c9d4f0402f397bda9891169fd0c06b5',
 35488: 'd9558782f018b2f07217400d164cc52ad06738a3',
 36256: 'bb20cafc3a81f02795398456f1de7682c4cc0816',
 38496: 'c3b2592b93c362b9c16832111229f96f9c602fa1',
 38688: 'f3ebcddb9ec04332fe2138beb7e4b402d367df80',
 41216: '191720e73b96a13075273d08279c9db062b6f193',
 41376: '4de251ec73adcaa07f15fe8ce80f82623b38d85e',
 41728: '5d7148c021690102dc1776933906e54ee57dd00d',
 42304: 'e3a1b34e3b804c767b842550c2a7840befc55051',
 44192: '79563cb024990eda086f7b90f8daeab3d048f486',
 45376: 'f959d5aa57f1eb1de56292f6fa91e7282c1cb200',
 45920: '6abaf75e2c31c357958ae04baa43714c0269d290',
 47360: '38d6ac734bdcb7f89274a221a364ef6ccc37a006',
 48704: '7aeaac407c6bf3156babdcca1ee2253d795a955e',
 48768: 'fb601b25d052f4cccaf8015a1c9db080be97b95f',
 48864: '6a714dddd71761772241d7445f9ed6ada347a576',
 48896: 'de2f71b69cddc0aebc749e4cc090c157cd7f32d5',
 49024: '938d912e49654252bb587306a1c75e83c2dba2e2',
 49472: 'c4cb0b77b37c18b358587d80b0b9438d29078121',
 50112: 'cfa3db4ddc8e418e2ed5c7596566c89c072b16a6',
 51392: 'c226cd63ac243f8445a3399f6e1c2a4df6314681',
 52800: '8008035a3bd63dccae280aaae9ac73f8bbe16157',
 53312: '5efb977fda27146a6ae5392904c72df79a63c904',
 55232: '558e2c93d1b8e48c42d9f007c7aee0875fd709ca',
 55424: '75893a9d08a87d820a4e4fdda37ea60445b000f9',
 56832: 'ef9b111cfacb6fcb5aba322fac4dadd7b1b5e458',
 57152: '8fffb158117f89c4c706c740c67de83a569e01e3',
 57664: '3d1af5bddd198ba993c3e776d5855c1ea9cd7056',
 58208: 'a8c44d59c4023ad2975c7662ce09e304a0014c3d',
 58848: '62f636cd448e9f7d9b27508a2b105876758889b7',
 59424: '13b071c2cf373debcaff287356e91e0355687a71',
 59520: 'a553ff7874044584b2b5a06f572439a9371cdddc',
 61248: 'e2c584734ec162f2e8288cd39b0cd83e11febff7',
 61760: '43ab8449142ca2f01fb1e534f60d6e3ae63207b8',
 61824: '81a0c7293617cd124f00f6c310584bd3325b8b9e',
 62368: '672cd730146725f52b42c196f601e383d55334f6',
 65600: 'ffc60976c6542c4ff860386c48a246ad4ede307b',
 70240: '9daf6c2d9c914baddcdb0e1091f2b3b70a622fc8',
 71648: 'aed9af231e5c1153049809f155071efbe04359c0',
 72256: 'e40026f073a01e7c84cd173ae481119238821da1',
 72608: '70c2d917dc573c7b991f43362e0e7f9293675078',
 75136: '13b656f26f4a859c4208c9dc8bda7b3f2be1401a',
 75616: 'f89b02f47346d7b1af5226b909f623cdce192fc1',
 76224: '4f440810f7fc4f81cbc7381e7bc1dc3bea23eda0',
 76512: '8fe0f2dc9721a2ee98c46ede8a039218eef8e598',
 77696: '44a309163db9ccbd61175ae1860c68b513ee4254',
 79296: 'dfc526e18ae0cb55b275b92170d4343d4db1b907',
 80224: '1373ff350722dd5a689fa5eaccdfbc83639d7276',
 80288: 'f0c89e99e6d88cb176d35c6898ac091be8c4ecf6',
 80640: 'd447fe436bc0b12fb914b25b3a6ef44c13ea9c9e',
 80704: '1eff50b10816b6d57fd68cc2fd12c0195ba1a1af',
 81344: '77ccea165f1fcf586a53a421b688f93180cbc744',
 86176: '62b438323c367dfa0e9915dc5662f5e873153d10',
 86944: 'b6d188112824da1ed6c5539b198be64ce0a38852',
 88736: '09a4b4a3178fa01d202f30fc5e1ca3bffc0a2bae',
 89216: '1fffbefc434ac13574438468dcd6c864c5cca3cb',
 89568: '6815957b6e8156aadb15a3bf96f3458b6ec2533f',
 89664: '2e8c99317a49a4c333f5ba0fbf7202161f1fe1d9',
 92928: '5792364f5940ecfb340d0dc4db59c0be9d8fa19c',
 93024: '63e8d4f45677baa82fc65bc75e1adbe2e9d47614',
 93728: '61159262c80930753a7b2eea78ab6866b4933b6f',
 93856: '8bf44177bae6a032c83a9b966843938c8616f252',
 94784: '1b26f8efe06db1a1091ab28cc8e7f267455a9659',
 96032: 'e0e709d36441016554bf570ee3da656621b24d8e',
 97024: '61251a7079144a8d87dd90f658bc707962ab6687',
 97152: '4bab39409170cab15f4b7751e168dfa435bd3f3c',
 98464: 'ba718755acdc6532ac7054b471555411f980de1f',
 98784: '448599ca2fe2280dd42bd70294da419395f0bd6f',
 98880: 'fe30c4d525575e7cd3cf539577ea5869cbfb7949',
 99040: '2327fe021494e7459ca71f08f3f542abe2937588',
 99648: '1f745f40093f610ce81824c986691b0569e36304',
 102080: '1ec8d9d406662635921ba6ee7b8f6e4c788945c7',
 102112: 'ceb838988d5f4c167dcc0e73a4d7bf392423fa9c',
 102144: 'd31f2f6253074380904ede0c627a6184879dae4d',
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
 112096: '291dce0878c5cfd5c626eab30878304cb7b8ace8',
 114432: '1dc60863eba651c2c9c52640cf1887f4e925b0c4',
 114656: '121c9caf867f40a8d5f89edfba9e2c855074d6a7',
 115008: '9b956a1189523a85e5421b1f5790208a838080b0',
 115680: '9675c0af02db469e0f6b44e3b2258f1a3beae2db',
 116256: 'c4bf0261dbec84ba513d85438a7051f4e4f4b1a9',
 116672: '63b1dcfd2bbdee6488b65d637fdb038f42603a0e',
 117216: 'eaf4c074d7e708b44d310305eb6f39c5303d4e73',
 119424: '74450ff83ce507875a22ff49e373405f21117ac1',
 121024: '2a65931cd8f8d2d8397ef299c22a405c47b0ce9c',
 121376: '9c912f45b94653fed21964b5d492615dbc85bffb',
 121408: '319fa4678ce4dd8974d34e77facb35a48d099423',
 121600: '3ae6f309304e581a84c030cbfdf7fe58df32bbd9',
 123360: '12ea506013a158f23e2d36f2c68489ed15b40e13',
 124576: '08c2b8e1f7650500ed1be6c740e8b097535c0f12',
 125472: '0932b598085ed6c9ee4da39e8823e1893d751e73',
 127264: '410aef63b8e9e42be9a3c458563028051dec165c',
 128416: '4a656846848f7b423b0f72e58fad8d702d60222e',
 131200: '6df821af6b8b9030708d63cf6dd8c625df5755af'}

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
    check(set(requests)==set(pins) and len(pins)==944,'Reader pack coverage')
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
    check((passages,tokens)==(30208,682232),'Reader pack totals')
    print(f"Checked {len(controls)} targets and {len(links)} linked phrases in {len(pins)} reader packs.")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.29 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    p.add_argument('--packs',type=Path,help='Local reader directory containing the numbered .json.gz files')
    args=vars(p.parse_args())
    packs=args.pop('packs')
    verify(**args)
    if packs:
        verify_packs(packs)
