"""Verify the L03.30 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1220,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=2800),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==142,'Heading totals')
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
    check([n for n,r in by_id.items() if r['parallel']]==[285206,300154,300484,324823,324889,330976,426804,664778,664789,664859,754894,846463,1370583,2608680,2632611,2869897],'Direct quotations')
    check([n for n,r in by_id.items() if r['reference_basis']=='reading']==[799336,2729451],'Reported readings')
    check([n for n,r in by_id.items() if r['reference_basis']=='gloss']==[2282452,2685477],'Glosses on Q 89:19 and 2:57')
    check(len(items)==125 and len([t for t in items if t['role']=='other'])==82,'Comparison table')
    def variants(word):
        return [r['variant'] for r in rows if r['surface']==word]
    check(variants('وحديثها')==['2801','2801a']+['2801']*5,'Speech or youth')
    check(variants('والجنثي')==['2823']*2+['2823s']*2+['2823i']*2+['2823s'],'Armourer, sword and iron')
    check(variants('السلوى')==['2833w','2833','2833','2833','2833h','2833','2833g'],'Model, bird, honey and general gloss')
    check(variants('حنيذ')==['2837']*5+['2837p']*2,'Roasting or water source')
    check(variants('نثا')==['2843']*4+['2843v']*3,'Verbal noun or finite verb')
    check(variants('ريطة')==['2868']*2+['2868p']+['2868']*4,'Cloth or personal name')
    check(variants('سريحة')==['2900','2900s','2900s','2900a','','','2900g'],'Parallel holds')
    check({n for n,r in by_id.items() if r['parent_reason'] and r['variant']}=={468051,989791,2139885,286198,1959609,1961896,329932,329940},'Earlier holds')
    split=by_id[648716]
    check(not split['variant'] and not split['left'] and not split['right'] and split['previous_if_initial'].endswith(' آ')
          and split['next_if_final'].startswith('نت '),'Broken verse')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==695 and len(seen-selected)==525,'Decision totals')
    check(len(summary)==442 and len(report)==len(VOCAB)==184,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:342],(342,520,8,512)),('new',summary[342:],(100,700,687,13))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-1115-1087-1011-990-972-883-866-865-827-784-792-790-801-711-690-len(selected)==stats['remaining_blanks']==105165,'Blank coverage')
    check(stats['cumulative_added']==81497+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==16,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'short':6,'fragment':2,'reading':2,'excluded':23,'gloss':2,'L03.1':8},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==2,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Open':2,'Same':14},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==32,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1143 and stats['internal_links']==sum(map(len,full['support'].values()))==2330,'Internal links')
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
    examples={102217: '',
 279192: '2801',
 280163: '2802',
 280594: '2803',
 284824: '2804',
 285146: '2805',
 285206: '2806',
 285248: '2806',
 285336: '2806',
 285556: '2807',
 285561: '2808',
 285562: '',
 286153: '2809',
 286198: '1661r',
 288655: '2810g',
 288663: '2811',
 298160: '2812',
 299930: '2813',
 300018: '',
 300154: '2813',
 300484: '2813',
 302146: '2814',
 303569: '2815',
 304879: '2816',
 306904: '2817',
 307145: '2818',
 307165: '2817l',
 308240: '2819',
 308829: '2820',
 309507: '2821',
 311100: '2822',
 312673: '2823',
 312674: '2823',
 312683: '2823s',
 312684: '2823s',
 312702: '2823i',
 312703: '2823i',
 312729: '',
 313996: '2801a',
 314108: '2801',
 314149: '2824',
 315723: '2825',
 318389: '2826',
 319226: '2827',
 319902: '2828',
 320271: '2829',
 323127: '2830',
 324823: '2831',
 324889: '2831',
 325823: '2832',
 325837: '2832p',
 325851: '2832a',
 327913: '2833w',
 328318: '2834',
 329014: '2835',
 329912: '2836',
 329913: '2836',
 329928: '2836s',
 329932: '2262r',
 329933: '2836',
 329940: '2262r',
 329942: '2836',
 329974: '2836s',
 330976: '2837',
 331638: '2838b',
 332009: '2839',
 333183: '2840',
 333193: '2841',
 333211: '',
 333329: '2840w',
 333347: '2841w',
 334783: '2843',
 334813: '2843',
 334817: '2808s',
 334848: '2842n',
 334853: '2842',
 334855: '2808s',
 334884: '2842',
 334895: '2808s',
 334897: '2843',
 334913: '2842',
 334916: '2843',
 334949: '2808',
 334976: '2842g',
 335140: '2844',
 336454: '2845',
 336541: '2845p',
 337556: '2846',
 338323: '2847',
 338882: '2848',
 339672: '2849',
 339857: '2850',
 339865: '2851',
 339920: '2852',
 339951: '2850b',
 339959: '2852b',
 339987: '2852v',
 341449: '2853',
 341458: '2853d',
 341481: '2853u',
 341578: '2853s',
 346833: '2801',
 347262: '2854',
 352208: '2855',
 352765: '2856',
 352772: '2856',
 355974: '2857',
 357399: '2859',
 357444: '',
 357446: '',
 357485: '2859',
 357495: '2859',
 360577: '2860',
 360581: '2860',
 360705: '2860p',
 360712: '2861',
 360775: '2860',
 360777: '2860',
 363566: '2862',
 364117: '2863',
 368212: '2864',
 368324: '2864g',
 369235: '2865',
 371390: '2866',
 371438: '2866',
 372221: '2867',
 373678: '2868',
 374989: '2850v',
 376704: '2869',
 378601: '2870',
 378763: '2870f',
 379134: '2871',
 379161: '2871o',
 380075: '2872',
 380781: '2873',
 381310: '2874',
 381372: '2874p',
 381406: '2874n',
 382224: '2875',
 382274: '2876',
 383166: '',
 383560: '2877',
 385969: '2878',
 386042: '2878p',
 386049: '2878',
 386096: '2878n',
 386963: '2879',
 386969: '2879a',
 388595: '2880',
 390204: '2881',
 390772: '2882',
 391077: '2883',
 391224: '2884',
 392056: '2885',
 392100: '2885d',
 392104: '2885d',
 392358: '2885h',
 392375: '2885p',
 393815: '2887',
 395924: '2888',
 402194: '2889',
 403705: '2890',
 403810: '2890j',
 406257: '2891',
 408523: '2892',
 410581: '2893',
 412281: '2859',
 412291: '2859',
 416110: '2894',
 416237: '2895',
 418951: '2896',
 419912: '2802',
 421898: '2897',
 425867: '2898',
 426804: '2898',
 427239: '2804',
 427661: '2899',
 429382: '2900',
 429417: '2900s',
 429424: '2900s',
 429786: '2900a',
 440053: '2804',
 444578: '2806',
 468051: '643r',
 469066: '2886',
 485716: '2848',
 487320: '2866',
 487576: '2866',
 497159: '',
 501449: '2856',
 520053: '2807',
 520098: '2807',
 520146: '2807z',
 520171: '2807',
 540134: '2898',
 540560: '2898',
 551653: '',
 551654: '',
 551655: '',
 554867: '2888g',
 591453: '2899',
 595205: '2847a',
 615337: '2860p',
 615344: '2861',
 621497: '',
 624542: '',
 664778: '2837',
 664789: '2837',
 664859: '2837',
 665084: '2837',
 665374: '2837p',
 665645: '2887m',
 716144: '',
 721092: '2803',
 731253: '2893h',
 737652: '2848',
 741623: '2897',
 754388: '2802',
 754894: '',
 782607: '2877',
 799336: '2806',
 807845: '2837p',
 815350: '2855w',
 818062: '2881g',
 818098: '2881g',
 827732: '2803',
 846463: '2806',
 873027: '',
 894712: '2819h',
 904558: '2878',
 915271: '2804',
 945190: '2805m',
 945201: '2805',
 945274: '2805',
 945293: '2805',
 945305: '2805',
 958491: '2818n',
 980949: '',
 989791: '643r',
 1012196: '2803',
 1057087: '2898',
 1107291: '2899',
 1112205: '2856',
 1112222: '2856',
 1123072: '',
 1123076: '',
 1123104: '',
 1123109: '',
 1123123: '',
 1130735: '2803',
 1154294: '2868',
 1184788: '2868p',
 1193614: '2852l',
 1196147: '2813',
 1206362: '2830h',
 1206429: '2830n',
 1207061: '2836s',
 1226089: '2896h',
 1240627: '2808s',
 1240628: '2842n',
 1264573: '2811p',
 1264932: '2811m',
 1271935: '2856',
 1307044: '2868',
 1307076: '2868',
 1325379: '2893h',
 1334313: '2878p',
 1356600: '2899',
 1356996: '2868',
 1359363: '2899',
 1370583: '',
 1401197: '',
 1413050: '2819n',
 1413099: '2819r',
 1416764: '2848u',
 1421054: '2802',
 1428466: '2893',
 1447500: '',
 1447529: '',
 1480963: '2833',
 1484268: '2848',
 1539297: '',
 1541634: '2877',
 1585934: '',
 1597637: '2816',
 1603349: '',
 1610949: '2804',
 1654702: '2893',
 1668309: '2805',
 1669008: '2807',
 1674317: '2885p',
 1674407: '2803',
 1715956: '2803',
 1743204: '2860p',
 1743211: '2861',
 1743212: '',
 1744805: '2877',
 1813919: '2804',
 1842668: '2898',
 1860721: '2880s',
 1864088: '2838',
 1865132: '2838t',
 1886415: '',
 1886425: '',
 1906609: '2804',
 1924230: '2893',
 1944520: '2888',
 1944626: '2888',
 1952929: '2881g',
 1959609: '2045r',
 1961896: '2045c',
 1961902: '',
 1965031: '',
 1965039: '',
 1993751: '2871g',
 2017015: '2809s',
 2017115: '2809g',
 2017346: '2809n',
 2036498: '2884',
 2042328: '2858',
 2042338: '2858',
 2047938: '2877',
 2048581: '',
 2051614: '',
 2054380: '2884',
 2054388: '2884',
 2056679: '2884',
 2056693: '2884',
 2087709: '2813n',
 2089580: '2861k',
 2089677: '2861m',
 2089699: '2861m',
 2110575: '2893',
 2121341: '',
 2127744: '2801',
 2139885: '1098r',
 2139893: '2823s',
 2145431: '2848',
 2145567: '2848',
 2154008: '2816',
 2172318: '2889m',
 2183008: '2894q',
 2183251: '2894a',
 2193796: '2812s',
 2213897: '2899',
 2230077: '',
 2230415: '2801',
 2255352: '',
 2259811: '2816',
 2276036: '2816',
 2282452: '2816',
 2284867: '2897',
 2286616: '2831',
 2288679: '2897',
 2324008: '2810',
 2371301: '',
 2374340: '2857t',
 2391631: '',
 2396328: '2817s',
 2398996: '2802',
 2400073: '2802',
 2408872: '',
 2425123: '',
 2428619: '2802',
 2449057: '',
 2452836: '',
 2473772: '',
 2512751: '',
 2570604: '2868',
 2606488: '',
 2608680: '2816',
 2620974: '',
 2621199: '',
 2630672: '',
 2632611: '2898',
 2639039: '2881g',
 2639044: '2881g',
 2639046: '2881g',
 2648925: '2878',
 2657753: '2801',
 2680390: '',
 2685477: '2833',
 2685516: '2833',
 2685587: '2833h',
 2685602: '2833',
 2685606: '2833g',
 2686032: '2885p',
 2702736: '2807',
 2712634: '2900g',
 2729451: '',
 2739868: '2806',
 2763087: '',
 2803774: '',
 2809145: '2897',
 2833383: '2877',
 2834504: '2843v',
 2834550: '2843v',
 2834681: '2843v',
 2851113: '2866',
 2851117: '2866',
 2851129: '2866',
 2857180: '2897',
 2869897: '2813',
 2903177: '2897'}
    unrestricted=[r['surface'] for r in read(HERE/'remaining-top-100.csv')]
    fresh=[r['surface'] for r in read(HERE/'next-100.csv')]
    check(unrestricted[0]=='صفر' and fresh==unrestricted[1:]+['ثبير'],'Avoid counting older holds twice')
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
    prev=HERE.parent/'L03.29'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.29 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.29')
        for s,q in zip(summary[342:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-330.html').read_text('utf8')
        js=(site/'pages-lisan-330.js').read_text('utf8')
        tag='<script src="./pages-lisan-330.js?v=l03-30"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline330="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.30/citation-contexts.csv'
        check(page.count(csv_link)==1,'Expected the citation table link')
        page=page.replace(csv_link,'data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'citation-contexts.csv').read_bytes()).decode())
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds, {len(examples)} fixed examples and {len(controls):,} witness records.')





# These packs contain supporting passages but no targets in this release.
EVIDENCE_PACKS={512: '5b1e5b67d68f5e5c2bcd7aed74570911d52c7ce8',
 1024: 'e2b342a07a9912ed27bbe1f1f6edbf73e0c053d9',
 1248: '935a4d84db28faed0d9141d6bd2aef55147df6e6',
 1472: '15cc3e32ac3a4b278a1899a63db7227bb100b469',
 2176: '488a7491cb0961f9e5eeea4670f11d3166d8ede4',
 2272: '4f2d44f8384965a3a2c6e33af7f37640fbe55bff',
 2368: '545a8c9afc721d504ee21b91385dc1885fe287be',
 2528: 'f2b632e1fa55aa0e2deb625f341bec64bf6e3cf6',
 3232: 'ec1043f38d0f4f86437a565645ec1c5e57d96222',
 4480: 'f0136f879bf018699cd6a539e6e6cf7d14c699d6',
 4896: 'a48ce7102ada6f981395768eb0123031e0bca74a',
 5632: '9ce83f381f41e3ef25464a83bf36fa7057d1d7af',
 5952: 'ea9de83d747442fbac764d6f2b18caf11c074aa9',
 6368: 'ba9ac3208ae73c2e75a8ebe7d2429b87bad26d2e',
 7136: 'edd7e54efd78f0b2db27b9b0d1901c1b0809f158',
 7168: 'c333441fbe4f66fc1845f91864d3368b7700be74',
 11520: '4675071aab61bd337184bce9dd1010f1b93a65fe',
 16416: '187800df571745ff9d675ea6e20d932d580668af',
 18688: 'c1fb2c1b92196e19864ca6f1e4297fed6ec2bc11',
 19840: '5feebcd90b1cf98e8fda6e4976bdb80a4fa6cc2b',
 20832: 'a7cf6b2d5496362ac7d5bedcf969ef04b4638d95',
 21152: '5903cd08264bad8a2fbd26c6702578f87aefcd4a',
 23264: '8ff9001c88120ff818f2783c5f3c84f516a83b81',
 23456: '89df82c6094e9e187be9041db685b240e29b9a78',
 24352: '2287d86e2088e50a066a3e48b510e3618cc3ca92',
 24640: '85ddc579f0e36ade889f9c5d58ecd0d08f317c1a',
 24672: 'd53504a912e137c6a9a52519aee4253b125b1263',
 24704: '25654dd33a8c84d8544f70fa91a09fc1b4322cc3',
 25024: 'ae34a699d1c914a62cac06bb13f4e88123ad6178',
 25184: '6acf62c85897fbb6e2429b184e723bb759871778',
 25376: '0081e33400ab37a34a21d2055bd55889d3dcaa86',
 26528: '1b568faccf5bffdf9ad39702e1da2847b0b18b97',
 28672: '336ff4f9fc541f17aa5b7969cc04d96908e6d49a',
 29280: '00127b02d176216288e33fcbd97d140a2e4a53de',
 29664: 'b5f00560add45c2e82160d07372ae56c9b74a6bf',
 30336: 'b3f8d12c46125b75df3a851a4cc3c1a5f35ae67e',
 31296: 'fafbda2782703b22bea5538deccd7c14b7c7ed96',
 32704: '2ee58da37ea12bd3ba1744cd9c1ea0bba143f2a9',
 34464: 'f8a10f276c9d4f0402f397bda9891169fd0c06b5',
 36256: 'bb20cafc3a81f02795398456f1de7682c4cc0816',
 38464: '88b5e7d3342236856fc8ab8ae8457f0a23c8e7b9',
 38496: 'c3b2592b93c362b9c16832111229f96f9c602fa1',
 38688: 'f3ebcddb9ec04332fe2138beb7e4b402d367df80',
 40896: 'a21d67ab84da8b6cae1ab34a4ba9c7d162296204',
 41728: '5d7148c021690102dc1776933906e54ee57dd00d',
 42304: 'e3a1b34e3b804c767b842550c2a7840befc55051',
 43904: '98b942c46a751df0d6838b5881b7653171b81965',
 45376: 'f959d5aa57f1eb1de56292f6fa91e7282c1cb200',
 45920: '6abaf75e2c31c357958ae04baa43714c0269d290',
 45984: 'a52d65c5df31837a29d258f67f38d64015d29c02',
 47360: '38d6ac734bdcb7f89274a221a364ef6ccc37a006',
 48704: '7aeaac407c6bf3156babdcca1ee2253d795a955e',
 48864: '6a714dddd71761772241d7445f9ed6ada347a576',
 48896: 'de2f71b69cddc0aebc749e4cc090c157cd7f32d5',
 49024: '938d912e49654252bb587306a1c75e83c2dba2e2',
 49472: 'c4cb0b77b37c18b358587d80b0b9438d29078121',
 49792: '33ba349ad94df8bb58e97d41abe2b0740d7461e4',
 50112: 'cfa3db4ddc8e418e2ed5c7596566c89c072b16a6',
 51296: 'f5f5e9e608c0d92b8e6e07e318f254cbb9d24890',
 51392: 'c226cd63ac243f8445a3399f6e1c2a4df6314681',
 55424: '75893a9d08a87d820a4e4fdda37ea60445b000f9',
 57152: '8fffb158117f89c4c706c740c67de83a569e01e3',
 57664: '3d1af5bddd198ba993c3e776d5855c1ea9cd7056',
 58208: 'a8c44d59c4023ad2975c7662ce09e304a0014c3d',
 59424: '13b071c2cf373debcaff287356e91e0355687a71',
 59520: 'a553ff7874044584b2b5a06f572439a9371cdddc',
 61088: 'c831e25e104f0ad834ce497fa27182671d15c73e',
 61760: '43ab8449142ca2f01fb1e534f60d6e3ae63207b8',
 61824: '81a0c7293617cd124f00f6c310584bd3325b8b9e',
 61984: 'e9e1e807da08e665931ef18bb8f06634aa8222ea',
 62368: '672cd730146725f52b42c196f601e383d55334f6',
 65600: 'ffc60976c6542c4ff860386c48a246ad4ede307b',
 69056: '7b32dfb4f47ee56e168bfbbe2ad9ea6eb6e4a1b0',
 69344: '1d405fd48ef003188af619fb70c13db4ed484818',
 69536: '426317ee0722e3515298713ab560acb1de2a210c',
 70240: '9daf6c2d9c914baddcdb0e1091f2b3b70a622fc8',
 70272: '9beaa5cb95bc284add29b56a1d4959de34f96087',
 71200: '319911b522f8742c93ade1308a5548e3b4f6e585',
 71488: '71630265b57a302b743349572142205ff57ea5b6',
 72256: 'e40026f073a01e7c84cd173ae481119238821da1',
 72608: '70c2d917dc573c7b991f43362e0e7f9293675078',
 76224: '4f440810f7fc4f81cbc7381e7bc1dc3bea23eda0',
 76512: '8fe0f2dc9721a2ee98c46ede8a039218eef8e598',
 77696: '44a309163db9ccbd61175ae1860c68b513ee4254',
 78048: '03069f77fd35d28d70d12074eb402b27c06c5c7e',
 79232: '2359bcf2da5e35f6d91ccb3b041e1bb5b18daeac',
 79296: 'dfc526e18ae0cb55b275b92170d4343d4db1b907',
 80224: '1373ff350722dd5a689fa5eaccdfbc83639d7276',
 80288: 'f0c89e99e6d88cb176d35c6898ac091be8c4ecf6',
 80704: '1eff50b10816b6d57fd68cc2fd12c0195ba1a1af',
 81344: '77ccea165f1fcf586a53a421b688f93180cbc744',
 83072: '3551ac6027debab5a3be5722c810c40588040452',
 84864: '06ea39d0c8b42934d5a62c3fae6e714fb1e72355',
 86176: '62b438323c367dfa0e9915dc5662f5e873153d10',
 86944: 'b6d188112824da1ed6c5539b198be64ce0a38852',
 88736: '09a4b4a3178fa01d202f30fc5e1ca3bffc0a2bae',
 89216: '1fffbefc434ac13574438468dcd6c864c5cca3cb',
 89568: '6815957b6e8156aadb15a3bf96f3458b6ec2533f',
 89600: 'a30561ac616fb79d33c81bd3a28d0a2a13980559',
 90528: '8c2aa78591de12551bc5747932845a2effbaaf6b',
 92160: 'aa3f697744b1e1424ff13367d280158e77c4c89d',
 92928: '5792364f5940ecfb340d0dc4db59c0be9d8fa19c',
 93024: '63e8d4f45677baa82fc65bc75e1adbe2e9d47614',
 93728: '61159262c80930753a7b2eea78ab6866b4933b6f',
 93856: '8bf44177bae6a032c83a9b966843938c8616f252',
 94784: '1b26f8efe06db1a1091ab28cc8e7f267455a9659',
 97024: '61251a7079144a8d87dd90f658bc707962ab6687',
 98464: 'ba718755acdc6532ac7054b471555411f980de1f',
 98784: '448599ca2fe2280dd42bd70294da419395f0bd6f',
 98880: 'fe30c4d525575e7cd3cf539577ea5869cbfb7949',
 99040: '2327fe021494e7459ca71f08f3f542abe2937588',
 99072: 'bff367b18a39a2e5a28a1d3af2cfc58688cc199a',
 99200: 'e3fa94b8afcefb1063cfd562e72f94bf09fdd86c',
 99232: '8f4c8d0ee3d3e63655c558d5f11b76f8a9e1664e',
 99616: '96d50e4af360585a6bfe2d8d4636007d0b03cb89',
 99648: '1f745f40093f610ce81824c986691b0569e36304',
 100480: 'fe0f52461dedffdc7b777bdd8a79d7d87a90f055',
 101856: '04a12e2d66d18efd19baa6ed94b490336458d68d',
 102080: '1ec8d9d406662635921ba6ee7b8f6e4c788945c7',
 102112: 'ceb838988d5f4c167dcc0e73a4d7bf392423fa9c',
 102144: 'd31f2f6253074380904ede0c627a6184879dae4d',
 102656: '8f76f79669d1afbf67e5043eb5f547c590ed3265',
 102688: '6ddb32612a48836d2cc7ecfd518c5dc363c9eb54',
 102752: '281e1a2fc76f8586dcff181075f086ed531dc429',
 103616: 'e5e345787e7506c9b6cf73bf43452f2f080fadbf',
 104352: '56e7ae371082c0366ba4e7700955cda96edfd043',
 105280: 'e37cee7817e2f4ffb935ea94490b64523223026a',
 105952: 'b5a2c7b5e940f0c681b21459f3c18801ac34ff3f',
 107136: '11436de972f9f2e0c87b8b71998e78cc6fcc5e06',
 107808: '66133c9f6dd5f4cf500e2a22eee5163e0b069f38',
 108896: 'eadc36ec1ffba74a878d6c106f79a1b897468769',
 110656: '04e29f3d565a206cea9a1c461936638bddd7f4b3',
 111840: '9445d2e1c62a67c8d4d6d41ec2c6b7bd78955d1a',
 112096: '291dce0878c5cfd5c626eab30878304cb7b8ace8',
 114080: '65655c47f807d729162f613da04ac96a94474763',
 114240: 'bdd115b82c2956777c26e4615a534e29137dfe37',
 114432: '1dc60863eba651c2c9c52640cf1887f4e925b0c4',
 114656: '121c9caf867f40a8d5f89edfba9e2c855074d6a7',
 115008: '9b956a1189523a85e5421b1f5790208a838080b0',
 115488: 'dcdb7ad1ee23430338e051038800def2742198d8',
 115680: '9675c0af02db469e0f6b44e3b2258f1a3beae2db',
 116256: 'c4bf0261dbec84ba513d85438a7051f4e4f4b1a9',
 116672: '63b1dcfd2bbdee6488b65d637fdb038f42603a0e',
 117216: 'eaf4c074d7e708b44d310305eb6f39c5303d4e73',
 119424: '74450ff83ce507875a22ff49e373405f21117ac1',
 120320: '848d8f1f12f2745c89722f972ce371bdd23f995f',
 121376: '9c912f45b94653fed21964b5d492615dbc85bffb',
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
    check(set(requests)==set(pins) and len(pins)==961,'Reader pack coverage')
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
    check((passages,tokens)==(30752,691860),'Reader pack totals')
    print(f"Checked {len(controls)} targets and {len(links)} linked phrases in {len(pins)} reader packs.")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.30 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    p.add_argument('--packs',type=Path,help='Local reader directory containing the numbered .json.gz files')
    args=vars(p.parse_args())
    packs=args.pop('packs')
    verify(**args)
    if packs:
        verify_packs(packs)
