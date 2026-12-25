"""Verify the L03.12 package offline and regenerate the CSV exports."""
from publish import *
from references import verify_ledger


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
    check(full['fields']==META and len(full['rows'])==1556,'Rows')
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
            parallel='' if n in CANDIDATES else vals['parallel'],reader=SITE+f'?work={WORK}&passage='+str(vals['passage'])+'&token='+token,
            excerpt=vals['excerpt'],parent_reason=vals['parent_reason'],
            prior_passage_end=vals['prior_passage_end'],following_passage_start=vals['following_passage_start'],
            headings_before=vals['headings_before'],headings_after=vals['headings_after']))
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=1000),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==133,'Heading totals')
    check(any(r['ordinal']=='2412347' and '253712 ### $ صدن:' in r['headings_before'] for r in original),'Heading boundary')
    import io
    buf=io.StringIO(newline='')
    writer=csv.DictWriter(buf,fieldnames=list(original[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(original)
    check(digest(buf.getvalue().encode('utf-8-sig'))==CONTEXT,'Source contexts differ')
    items=read(HERE/'alim-review.csv')
    check_alim(items)
    if ledger:
        verify_ledger(original,ledger)
        check([list(r.values()) for r in items]==alim_review(ledger),'Muṣḥaf review replay')
    rows=assess(original)
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==1330 and len(seen-selected)==226,'Decision totals')
    check(len(summary)==229 and len(report)==len(VOCAB)==243,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:129],(129,202,8,194)),('new',summary[129:],(100,1354,1322,32))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-len(selected)==stats['remaining_blanks']==121505,'Blank coverage')
    check(stats['cumulative_added']==64522+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==30,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'L03.1':17,'short':11,'fragment':1,'boundary':1,'gloss':8,'excluded':6},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==2,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Same':14,'Different':14,'Open':2},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==12,'Brackets')
    check(stats['supported_positions']==len(full['support'])==926 and stats['internal_links']==sum(map(len,full['support'].values()))==1202,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    check(Counter(r['surface'] for r in rows if r['comparison']=='Different')=={'سجين':4,'عليم':7,'بصيرا':3},'Ledger differences')
    check(all(r['root_or_key']==r['ledger_root'] for r in rows if r['comparison']=='Different'),'Root mismatch')
    check(sum('|' in r['parallel'] for r in rows)==3,'Multiple references')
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
    examples={2782: '1055',
 3226: '1056m',
 20293: '1062',
 36828: '1066',
 37355: '1067',
 41852: '1068',
 41963: '1069',
 42294: '1059b',
 61541: '1075',
 68060: '1079',
 81078: '1088n',
 83421: '1089',
 89092: '1091',
 92507: '1094',
 102217: '',
 144276: '1093',
 150750: '1095',
 151465: '1095r',
 170459: '747s',
 269909: '1082i',
 269927: '1082i',
 269968: '1082',
 272024: '1009t',
 273112: '1010',
 273316: '1010',
 273914: '1086',
 281583: '1010',
 300128: '118h',
 300129: '581s',
 306971: '1063',
 312719: '1098',
 312729: '',
 312762: '1098a',
 313741: '1058',
 322611: '1012s',
 323421: '1017b',
 323434: '1017b',
 323595: '1018',
 326605: '1003m',
 355083: '1020p',
 360688: '1081p',
 370531: '1021m',
 397178: '1063k',
 403734: '1078',
 417110: '1072b',
 417195: '1022b',
 424587: '1074w',
 428427: '',
 434801: '1056s',
 493674: '1004',
 517220: '1083p',
 536382: '',
 551653: '',
 551654: '',
 551655: '',
 555970: '1009i',
 566433: '1007g',
 566761: '1007o',
 566970: '1007',
 579467: '',
 614921: '777p',
 615644: '1037',
 618572: '1032r',
 624542: '',
 713469: '912v',
 716169: '1038',
 748087: '1031',
 749008: '1036',
 759058: '1088n',
 781847: '1063p',
 840732: '1078s',
 861038: '1076',
 873027: '',
 891160: '',
 901140: '1030',
 913124: '1035',
 961744: '1005',
 1017893: '',
 1019134: '1088',
 1025813: '',
 1030248: '1028s',
 1035602: '1099t',
 1052907: '1072q',
 1080220: '1078',
 1086764: '1070',
 1110448: '1060w',
 1123072: '',
 1123076: '',
 1123109: '',
 1123123: '',
 1141746: '',
 1160708: '1087',
 1160714: '1087s',
 1251590: '455p',
 1279529: '1029',
 1279625: '',
 1279628: '1029f',
 1279662: '1029r',
 1279674: '1029',
 1288825: '1048p',
 1290699: '1068p',
 1296624: '1013p',
 1299209: '',
 1320044: '1050m',
 1370583: '',
 1420215: '1081',
 1424878: '1078',
 1425500: '1010',
 1425509: '1010',
 1444496: '1015n',
 1444718: '1015a',
 1481638: '1034s',
 1500486: '1068',
 1500498: '1068',
 1512799: '1051w',
 1573022: '1043',
 1573059: '1043l',
 1573257: '1043a',
 1573268: '1043a',
 1573495: '1043s',
 1617075: '1096',
 1641671: '581s',
 1642432: '1008a',
 1652346: '1016',
 1656868: '1046',
 1669345: '1078',
 1711356: '1100l',
 1738851: '1100s',
 1800704: '',
 1800907: '1052k',
 1817598: '1010',
 1817622: '1010',
 1822069: '1033a',
 1827119: '234g',
 1827220: '1065',
 1864069: '1080g',
 1864132: '',
 1864185: '1080',
 1896683: '1090p',
 1933711: '1019',
 1935418: '1024s',
 1947065: '1053',
 1947069: '1053',
 1947075: '',
 1961470: '',
 1965031: '',
 1965039: '',
 1965044: '1098a',
 1965057: '1098',
 1966351: '1052',
 2018950: '1041',
 2029762: '1013j',
 2059630: '1023',
 2080011: '1090',
 2114920: '1040q',
 2139885: '',
 2172206: '1025q',
 2172294: '1025n',
 2195605: '1010',
 2199224: '1084v',
 2199292: '',
 2227325: '1068',
 2233535: '1068',
 2233542: '1068',
 2235571: '1068p',
 2235663: '1054f',
 2235743: '1054',
 2235755: '1054z',
 2238172: '1057p',
 2238374: '1047w',
 2255352: '',
 2270195: '1044j',
 2285712: '1024t',
 2308444: '1026',
 2314619: '1085q',
 2323157: '',
 2323175: '1080r',
 2324118: '1078k',
 2324483: '1078s',
 2325946: '1073t',
 2326107: '',
 2327569: '1056',
 2391934: '1027j',
 2396145: '1053m',
 2396157: '1053m',
 2396221: '1053',
 2396236: '1053',
 2396244: '1053h',
 2396265: '1053',
 2396270: '1053',
 2396319: '1053f',
 2396330: '1053a',
 2396375: '1053n',
 2404701: '1010',
 2408872: '',
 2412347: '1052f',
 2412471: '1052k',
 2412525: '',
 2425884: '1092a',
 2434465: '1010',
 2452836: '',
 2458049: '1097',
 2458122: '1081',
 2479893: '',
 2506471: '1045',
 2507276: '1064',
 2509450: '1071',
 2509771: '1041',
 2509813: '1068',
 2547071: '1014v',
 2550424: '1006h',
 2559151: '1021',
 2583789: '1040q',
 2619815: '1090p',
 2624097: '',
 2624788: '',
 2659103: '1048',
 2668395: '1001',
 2723204: '1011',
 2756996: '1081',
 2757003: '1081',
 2768122: '1010',
 2851784: '1009',
 2864959: '1077a',
 2864977: '1077b',
 2894614: '1068',
 2896295: '1077k',
 2907652: '1014'}
    found={int(r['ordinal']):r['variant']for r in rows if int(r['ordinal'])in examples}
    check(examples==found,'Regression '+str(set(examples.items())-set(found.items())))
    controls=read(HERE/'controls.csv')
    check(len(controls)==len(examples) and {int(r['ordinal']):r['variant'] for r in controls}==examples,'Controls')
    actual={int(r['ordinal']):r for r in rows}
    for r in controls:
        at=actual[int(r['ordinal'])]
        check(all(r[k]==at[k] for k in ('surface','passage','variant','rule','decision','audit'))
              and int(r['text_pack'])==int(r['passage'])//32*32 and len(r['text_blob'])==40,'Witness '+r['ordinal'])
    prev=HERE.parent/'L03.11'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.11 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.11')
        for s,q in zip(summary[129:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-312.html').read_text('utf8')
        js=(site/'pages-lisan-312.js').read_text('utf8')
        tag='<script src="./pages-lisan-312.js?v=l03-12"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline312="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.12/alim-review.csv'
        check(page.count(csv_link)==1,'Expected the vocalization review link')
        page=page.replace(csv_link,'data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'alim-review.csv').read_bytes()).decode())
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds and {len(examples)} controls.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.12 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    verify(**vars(p.parse_args()))
