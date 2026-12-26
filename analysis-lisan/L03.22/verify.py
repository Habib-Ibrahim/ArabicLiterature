"""Verify the L03.22 package offline and regenerate the CSV exports."""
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=2000),'Context '+token)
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
    check([n for n,r in by_id.items() if r['parallel']=='54:31:8']==[754894,755030,755074,2306924,2306989],'Five quotations of 54:31')
    check([n for n,r in by_id.items() if r['reference_basis']=='reading']==[755032,755041],'Two reading reports')
    check([r['variant'] for r in rows if r['surface']=='المحتظر']==
          ['','2087p','2087p','2087','2087','2087n','2087','2087','2087'],'Agent, passive, place and ambiguity')
    check('الفراء' in by_id[755074]['left'] and 'العراقي' in by_id[2306989]['left'],'Attributions as transmitted')
    check(Counter(r['variant'] for r in rows if r['surface']=='فذا')==
          {'2033':4,'2033d':3,'2033s':2},'Three segmentations')
    check([by_id[n]['lemma'] for n in (590803,1367588,1454020)]==['نُجُوم','نَجْم','نَجْم'],'Infinitive and plural')
    check(by_id[1970666]['variant']=='2072h' and by_id[1970681]['variant']=='2072','Headword and ordinary citation')
    check(Counter(r['variant']for r in rows if r['surface']=='والصفراء')==
          {'2100':3,'2100m':1,'2100g':1,'2100q':1,'2100h':1,'2100f':1,'2100r':1},'Seven uses of the same spelling')
    check({n for n,r in by_id.items() if r['parent_reason'] and r['variant']}==
          {851581,312944,323226,1206117,1723579,1681328,1703253,683748},'New proposals for earlier holds')
    split=by_id[648716]
    check(not split['variant'] and not split['left'] and not split['right'] and split['previous_if_initial'].endswith(' آ')
          and split['next_if_final'].startswith('نت '),'Broken verse')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==865 and len(seen-selected)==423,'Decision totals')
    check(len(summary)==348 and len(report)==len(VOCAB)==201,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:248],(248,388,8,380)),('new',summary[248:],(100,900,857,43))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-1115-1087-1011-990-972-883-866-len(selected)==stats['remaining_blanks']==111255,'Blank coverage')
    check(stats['cumulative_added']==75237+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==6,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'short':2,'fragment':3,'verse':1,'reading':2,'excluded':1},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==2,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Same':4,'Open':2},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==21,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1117 and stats['internal_links']==sum(map(len,full['support'].values()))==1937,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    check(not any(r['comparison']=='Different' for r in rows),'Unexpected lexical difference')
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
    examples={312729: '',
 312944: '1925r',
 323226: '1925r',
 331929: '2001',
 332849: '2002',
 335216: '2003',
 338227: '2004',
 342240: '2005',
 342572: '2006',
 349443: '2007c',
 349448: '',
 350593: '2008',
 354042: '2009',
 355405: '2010',
 356315: '2010n',
 356769: '2010s',
 356775: '2010m',
 356827: '2010j',
 360273: '2011',
 364800: '2012',
 371013: '2013b',
 371044: '2014',
 371081: '2013',
 371183: '2013w',
 371199: '',
 373501: '2015',
 373876: '2015h',
 377507: '2016',
 377560: '2016w',
 377577: '2016b',
 377697: '2016a',
 377946: '2016p',
 377958: '',
 379473: '2017',
 381700: '2018',
 382319: '2019',
 387918: '',
 388074: '2021b',
 388800: '2022',
 393601: '2023',
 402276: '',
 407678: '2025',
 412165: '2026',
 415339: '2027',
 415917: '2028',
 420947: '2029',
 424249: '2030p',
 427767: '2031v',
 428812: '2032',
 431618: '2033d',
 444491: '2034',
 447192: '2035',
 462475: '2036',
 463430: '2037',
 463652: '',
 463656: '',
 463682: '2038f',
 463901: '2038',
 471894: '2039a',
 472267: '2039',
 473394: '2039k',
 475197: '2040',
 480698: '2041',
 481176: '2042',
 481521: '',
 481522: '',
 481549: '2043',
 481680: '',
 481725: '',
 495420: '2044',
 496955: '2030h',
 496960: '2030b',
 496967: '2030',
 497159: '',
 505560: '2046m',
 507780: '2047',
 508103: '2048',
 508137: '2048p',
 508846: '2031',
 510817: '2049',
 511389: '2050',
 520939: '2051',
 532821: '2052',
 532984: '2053',
 536944: '2054',
 545925: '2055',
 551653: '',
 551654: '',
 551655: '',
 556811: '2056',
 563750: '2057',
 565214: '2058s',
 566227: '2059',
 566861: '2031g',
 567698: '2060',
 581564: '2061',
 581648: '2062',
 584386: '2063',
 590385: '2064',
 590803: '2065v',
 598055: '2066',
 601795: '2067',
 606502: '2056a',
 621497: '',
 624542: '',
 635599: '2064d',
 640651: '2068',
 664824: '2069p',
 665410: '2069',
 666566: '2070e',
 666684: '2070',
 666793: '2070m',
 668064: '2071',
 669406: '2072',
 669407: '2073',
 669412: '2073',
 669424: '2072',
 669425: '2073',
 672001: '2074p',
 672009: '2074',
 673120: '2075',
 676944: '2076',
 676977: '2076d',
 677939: '2077',
 679266: '2078',
 683748: '1979r',
 688770: '2079',
 689719: '2036m',
 695527: '2080a',
 695583: '2080',
 698280: '2081',
 711346: '2061c',
 713626: '2082t',
 716144: '',
 718085: '2054p',
 719353: '2083',
 724157: '2084',
 725399: '2020',
 732548: '2085',
 739889: '2021',
 739901: '2021f',
 739915: '2021v',
 748434: '2024t',
 748525: '2024',
 753482: '2086',
 754894: '',
 754918: '2087p',
 754944: '2087p',
 755030: '2087',
 755032: '2087',
 755041: '2087n',
 755074: '2087',
 758993: '2018p',
 759284: '2088',
 788444: '2068p',
 789297: '2089',
 804111: '2090',
 806525: '2091',
 808917: '2092',
 819133: '2093',
 819709: '2094',
 821424: '2090h',
 821428: '2090b',
 825677: '2095',
 827478: '2096',
 834113: '2074g',
 834395: '2074c',
 834415: '',
 840794: '2007',
 847454: '2097',
 848088: '',
 848094: '2098f',
 848172: '2098m',
 848214: '2098r',
 848242: '2098',
 849836: '',
 850506: '2100g',
 850568: '2100m',
 850658: '2100q',
 851511: '2100h',
 851581: '517r',
 852321: '2100',
 852355: '2100r',
 852364: '2100f',
 873027: '',
 876792: '2047t',
 889730: '2100',
 899357: '2081r',
 931508: '',
 953760: '2029p',
 959315: '2004s',
 980949: '',
 982910: '',
 987041: '2058',
 987637: '',
 1013679: '',
 1028506: '2057a',
 1071537: '2050d',
 1110648: '2097',
 1110739: '2097',
 1123072: '',
 1123076: '',
 1123104: '',
 1123109: '',
 1123123: '',
 1154028: '2097',
 1160818: '2057l',
 1164085: '2003a',
 1170989: '2100',
 1180954: '2033',
 1206117: '1925r',
 1240117: '',
 1245989: '2007w',
 1246003: '2007w',
 1246013: '2007w',
 1246113: '2007',
 1246118: '2007',
 1295913: '2011d',
 1367588: '2065',
 1370583: '',
 1380226: '2014n',
 1401196: '2020r',
 1401197: '',
 1411357: '2033s',
 1454020: '2065s',
 1460647: '2054',
 1463108: '2054',
 1463281: '2054',
 1472301: '2012m',
 1481691: '2082v',
 1481771: '2082',
 1481852: '',
 1481885: '2082m',
 1514427: '2066g',
 1514718: '2097s',
 1559170: '2045',
 1559172: '2045',
 1579623: '2033d',
 1602473: '2049s',
 1612387: '2075t',
 1639571: '2061q',
 1667380: '2097s',
 1681328: '1937r',
 1703253: '1937r',
 1723579: '1925r',
 1724080: '2046',
 1724150: '2046f',
 1769599: '2033',
 1792943: '',
 1797064: '2033s',
 1858930: '',
 1858931: '',
 1858932: '',
 1858933: '',
 1858934: '',
 1858997: '',
 1866889: '2093n',
 1866946: '2093g',
 1879591: '2065s',
 1924220: '2033d',
 1928400: '',
 1959609: '',
 1961896: '',
 1961902: '',
 1961914: '2045c',
 1961922: '2045c',
 1961977: '2045',
 1970666: '2072h',
 1970677: '2072',
 1970678: '2073',
 1970681: '2072',
 1970682: '2073',
 1970696: '2072',
 1970697: '2073',
 2072089: '2075w',
 2072158: '2075v',
 2112947: '2033',
 2119484: '2001b',
 2122729: '2013s',
 2149662: '2003h',
 2149818: '2054p',
 2235818: '2034c',
 2258977: '2099t',
 2258981: '',
 2258983: '',
 2258993: '2099',
 2259013: '2099c',
 2265507: '',
 2272520: '2084a',
 2291117: '2065',
 2291123: '2065',
 2291208: '2065',
 2291283: '2065',
 2291298: '2065',
 2306924: '2087',
 2306989: '2087',
 2362070: '2007',
 2403677: '2097s',
 2403876: '2097s',
 2403902: '2097s',
 2408872: '',
 2419093: '2072',
 2419094: '2073',
 2419101: '2072',
 2419102: '2073',
 2419112: '2072',
 2419113: '2073',
 2447276: '2006p',
 2449057: '',
 2452836: '',
 2462137: '2054',
 2496372: '2054p',
 2510158: '',
 2510288: '',
 2510289: '',
 2510435: '2061t',
 2512751: '',
 2565160: '',
 2578582: '',
 2606488: '',
 2630672: '',
 2694838: '2004a',
 2741287: '',
 2763185: '2054',
 2803774: '',
 2905585: '2033'}
    unrestricted=[r['surface'] for r in read(HERE/'remaining-top-100.csv')]
    fresh=[r['surface'] for r in read(HERE/'next-100.csv')]
    check(unrestricted[0]=='صفر' and fresh==unrestricted[1:]+['والبطين'],'Avoid counting older holds twice')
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
    prev=HERE.parent/'L03.21'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.21 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.21')
        for s,q in zip(summary[248:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-322.html').read_text('utf8')
        js=(site/'pages-lisan-322.js').read_text('utf8')
        tag='<script src="./pages-lisan-322.js?v=l03-22"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline322="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.22/citation-contexts.csv'
        check(page.count(csv_link)==1,'Expected the citation table link')
        page=page.replace(csv_link,'data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'citation-contexts.csv').read_bytes()).decode())
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds, {len(examples)} fixed examples and {len(controls):,} witness records.')





# These packs contain supporting passages but no targets in this release.
EVIDENCE_PACKS={512: '5b1e5b67d68f5e5c2bcd7aed74570911d52c7ce8',
 1248: '935a4d84db28faed0d9141d6bd2aef55147df6e6',
 1344: '6907900d2eb76c77bd0716b284409abf727e04c6',
 1472: '15cc3e32ac3a4b278a1899a63db7227bb100b469',
 2176: '488a7491cb0961f9e5eeea4670f11d3166d8ede4',
 2272: '4f2d44f8384965a3a2c6e33af7f37640fbe55bff',
 2368: '545a8c9afc721d504ee21b91385dc1885fe287be',
 2528: 'f2b632e1fa55aa0e2deb625f341bec64bf6e3cf6',
 4480: 'f0136f879bf018699cd6a539e6e6cf7d14c699d6',
 4896: 'a48ce7102ada6f981395768eb0123031e0bca74a',
 5952: 'ea9de83d747442fbac764d6f2b18caf11c074aa9',
 6368: 'ba9ac3208ae73c2e75a8ebe7d2429b87bad26d2e',
 11520: '4675071aab61bd337184bce9dd1010f1b93a65fe',
 12128: '76a4d781d67637eb860f6dac30db39e2ca133788',
 13056: '98a76c926b614c7c99de354db5ca1321c06b7259',
 17920: '3a92b6471a86aae68486fb4f3907b3d4a01b5a8c',
 19840: '5feebcd90b1cf98e8fda6e4976bdb80a4fa6cc2b',
 20832: 'a7cf6b2d5496362ac7d5bedcf969ef04b4638d95',
 23456: '89df82c6094e9e187be9041db685b240e29b9a78',
 24640: '85ddc579f0e36ade889f9c5d58ecd0d08f317c1a',
 24672: 'd53504a912e137c6a9a52519aee4253b125b1263',
 24704: '25654dd33a8c84d8544f70fa91a09fc1b4322cc3',
 24832: '5adb941d7474128826783e478342420bdfd7a35c',
 25024: 'ae34a699d1c914a62cac06bb13f4e88123ad6178',
 25376: '0081e33400ab37a34a21d2055bd55889d3dcaa86',
 28544: '4b2edd04f22545cee8a6818476595d5e818c12e2',
 28672: '336ff4f9fc541f17aa5b7969cc04d96908e6d49a',
 29280: '00127b02d176216288e33fcbd97d140a2e4a53de',
 29632: '24b138534ad81be750c52e44de650bfe9dff9000',
 32704: '2ee58da37ea12bd3ba1744cd9c1ea0bba143f2a9',
 34464: 'f8a10f276c9d4f0402f397bda9891169fd0c06b5',
 36256: 'bb20cafc3a81f02795398456f1de7682c4cc0816',
 39936: '567c302e51eb5552df59b5598eb8155ed4f78d1a',
 40512: '3292b5266959cb939cfa717cda8507ef90463859',
 41728: '5d7148c021690102dc1776933906e54ee57dd00d',
 42304: 'e3a1b34e3b804c767b842550c2a7840befc55051',
 44352: '629080a0f6189cad8f6ad9af8286d7cf32e9a171',
 45376: 'f959d5aa57f1eb1de56292f6fa91e7282c1cb200',
 47360: '38d6ac734bdcb7f89274a221a364ef6ccc37a006',
 48768: 'fb601b25d052f4cccaf8015a1c9db080be97b95f',
 48864: '6a714dddd71761772241d7445f9ed6ada347a576',
 49024: '938d912e49654252bb587306a1c75e83c2dba2e2',
 51296: 'f5f5e9e608c0d92b8e6e07e318f254cbb9d24890',
 53312: '5efb977fda27146a6ae5392904c72df79a63c904',
 55424: '75893a9d08a87d820a4e4fdda37ea60445b000f9',
 57152: '8fffb158117f89c4c706c740c67de83a569e01e3',
 58848: '62f636cd448e9f7d9b27508a2b105876758889b7',
 59424: '13b071c2cf373debcaff287356e91e0355687a71',
 59520: 'a553ff7874044584b2b5a06f572439a9371cdddc',
 61376: '0fe7f151a1e03ac58412b330ab4b6e37d2838e24',
 62080: '075e1f01e89d81db65bfbba92e6df5e157123947',
 62368: '672cd730146725f52b42c196f601e383d55334f6',
 65856: '142783888dead3ea7d6260247a558955c079d83f',
 69344: '1d405fd48ef003188af619fb70c13db4ed484818',
 69536: '426317ee0722e3515298713ab560acb1de2a210c',
 70240: '9daf6c2d9c914baddcdb0e1091f2b3b70a622fc8',
 72256: 'e40026f073a01e7c84cd173ae481119238821da1',
 75136: '13b656f26f4a859c4208c9dc8bda7b3f2be1401a',
 76224: '4f440810f7fc4f81cbc7381e7bc1dc3bea23eda0',
 76512: '8fe0f2dc9721a2ee98c46ede8a039218eef8e598',
 78048: '03069f77fd35d28d70d12074eb402b27c06c5c7e',
 80224: '1373ff350722dd5a689fa5eaccdfbc83639d7276',
 80288: 'f0c89e99e6d88cb176d35c6898ac091be8c4ecf6',
 83072: '3551ac6027debab5a3be5722c810c40588040452',
 86944: 'b6d188112824da1ed6c5539b198be64ce0a38852',
 89248: '2f16ff614fa998e14ef4b2312cb708174facddf7',
 89568: '6815957b6e8156aadb15a3bf96f3458b6ec2533f',
 90528: '8c2aa78591de12551bc5747932845a2effbaaf6b',
 93024: '63e8d4f45677baa82fc65bc75e1adbe2e9d47614',
 93856: '8bf44177bae6a032c83a9b966843938c8616f252',
 94784: '1b26f8efe06db1a1091ab28cc8e7f267455a9659',
 96832: 'd5663e544b4dbc3ec15833673c696a3699a98954',
 98880: 'fe30c4d525575e7cd3cf539577ea5869cbfb7949',
 99040: '2327fe021494e7459ca71f08f3f542abe2937588',
 99616: '96d50e4af360585a6bfe2d8d4636007d0b03cb89',
 99648: '1f745f40093f610ce81824c986691b0569e36304',
 100480: 'fe0f52461dedffdc7b777bdd8a79d7d87a90f055',
 102080: '1ec8d9d406662635921ba6ee7b8f6e4c788945c7',
 102656: '8f76f79669d1afbf67e5043eb5f547c590ed3265',
 102688: '6ddb32612a48836d2cc7ecfd518c5dc363c9eb54',
 102976: '45fc4a5db928b3dddd76f129649cb85fcb06fc81',
 103616: 'e5e345787e7506c9b6cf73bf43452f2f080fadbf',
 105280: 'e37cee7817e2f4ffb935ea94490b64523223026a',
 107136: '11436de972f9f2e0c87b8b71998e78cc6fcc5e06',
 107808: '66133c9f6dd5f4cf500e2a22eee5163e0b069f38',
 110240: '046a4a7758e2ac33c218cb256b0cfe750dde9149',
 112096: '291dce0878c5cfd5c626eab30878304cb7b8ace8',
 114432: '1dc60863eba651c2c9c52640cf1887f4e925b0c4',
 114656: '121c9caf867f40a8d5f89edfba9e2c855074d6a7',
 115008: '9b956a1189523a85e5421b1f5790208a838080b0',
 116256: 'c4bf0261dbec84ba513d85438a7051f4e4f4b1a9',
 116672: '63b1dcfd2bbdee6488b65d637fdb038f42603a0e',
 117216: 'eaf4c074d7e708b44d310305eb6f39c5303d4e73',
 119424: '74450ff83ce507875a22ff49e373405f21117ac1',
 120128: 'af801b33addf4c524d4ff5745cc201166205e739',
 121376: '9c912f45b94653fed21964b5d492615dbc85bffb',
 121408: '319fa4678ce4dd8974d34e77facb35a48d099423',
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
    check(set(requests)==set(pins) and len(pins)==922,'Reader pack coverage')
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
    check((passages,tokens)==(29504,673457),'Reader pack totals')
    print(f"Checked {len(controls)} targets and {len(links)} linked phrases in {len(pins)} reader packs.")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.22 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    p.add_argument('--packs',type=Path,help='Local reader directory containing the numbered .json.gz files')
    args=vars(p.parse_args())
    packs=args.pop('packs')
    verify(**args)
    if packs:
        verify_packs(packs)
