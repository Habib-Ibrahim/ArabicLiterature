"""Verify the L03.13 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1508,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=1100),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==114,'Heading totals')
    check(any(r['ordinal']=='1303184' and '136717 ### $ خمط:' in r['headings_before'] for r in original),'Heading boundary')
    import io
    buf=io.StringIO(newline='')
    writer=csv.DictWriter(buf,fieldnames=list(original[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(original)
    check(digest(buf.getvalue().encode('utf-8-sig'))==CONTEXT,'Source contexts differ')
    if ledger:
        verify_ledger(original,ledger)
    rows=assess(original)
    segments=read(HERE/'segmentation.csv')
    check(list(segments[0])==SEG_FIELDS and [list(r.values()) for r in segments]==segmentation(rows),'Segmentation table')
    check([r['ordinal']for r in rows if r['comparison']=='Canonical']==['2165','1526791'],'Unicode order')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==1275 and len(seen-selected)==233,'Decision totals')
    check(len(summary)==240 and len(report)==len(VOCAB)==225,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:140],(140,226,5,221)),('new',summary[140:],(100,1282,1270,12))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-len(selected)==stats['remaining_blanks']==120230,'Blank coverage')
    check(stats['cumulative_added']==65852+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==14,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'L03.1':2,'short':8,'heading':1,'boundary':3,'gloss':19,'excluded':3},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==1,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Same':8,'Canonical':2,'Different':3,'Open':1},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==12,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1013 and stats['internal_links']==sum(map(len,full['support'].values()))==1341,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    check(Counter(r['surface'] for r in rows if r['comparison']=='Different')=={'والريحان':3},'Ledger differences')
    check(all(r['root_or_key']==r['ledger_root'] for r in rows if r['comparison']=='Different'),'Root mismatch')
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
    examples={2165: '1183',
 2935: '1184',
 7241: '1186',
 8249: '1186w',
 8266: '1186a',
 12630: '1187',
 12686: '1188',
 14372: '1189',
 17667: '1191',
 20286: '1192m',
 22206: '',
 24109: '1194s',
 24127: '1194',
 32564: '1187',
 33172: '1198h',
 57191: '',
 60445: '1188c',
 69616: '1192',
 80098: '1195s',
 80105: '1195',
 80248: '1195p',
 96079: '1184',
 118580: '1102',
 141847: '1104',
 141858: '1104',
 143129: '1105',
 144174: '1107j',
 144424: '1107n',
 149429: '1108',
 149441: '1108',
 149459: '1108u',
 149476: '1108',
 149485: '1108u',
 149501: '1108v',
 188196: '1115',
 188216: '892n',
 193539: '1116',
 260973: '1121',
 269565: '1124',
 300018: '',
 300108: '118q',
 300111: '',
 304508: '1127',
 312729: '',
 323241: '1129',
 342288: '1184',
 348417: '1101',
 355032: '1122p',
 355035: '1122',
 371155: '1134',
 399384: '1123',
 405229: '1139',
 407925: '1137b',
 407984: '1137c',
 408117: '1137',
 421366: '1140r',
 421380: '1140r',
 422276: '1197e',
 424424: '1140',
 424589: '1197',
 439100: '1142',
 445641: '1132',
 467675: '1147',
 468042: '1147t',
 468051: '',
 468129: '1147m',
 489257: '1149n',
 493978: '1192',
 499493: '1120',
 518816: '1150',
 519261: '1109',
 528981: '1149l',
 536370: '1111p',
 551653: '',
 551654: '',
 551655: '',
 559210: '1200',
 559222: '1199',
 563010: '1153p',
 599833: '1156',
 607100: '',
 609013: '1107',
 624025: '1142f',
 624542: '',
 664804: '1151',
 664833: '1151w',
 676696: '1187l',
 690952: '1159',
 696838: '',
 719822: '1190m',
 719896: '1190c',
 720204: '1190f',
 728401: '',
 731678: '1149',
 736827: '',
 758346: '1142f',
 759951: '1134p',
 766045: '1192',
 767693: '1135',
 771830: '1161',
 781441: '1148',
 782039: '1111',
 795206: '1162',
 796828: '1146',
 827818: '1127v',
 827924: '1127s',
 827977: '1127d',
 832409: '1159h',
 832734: '1159f',
 832908: '1159t',
 834082: '1110',
 834123: '1159i',
 834330: '1159p',
 863746: '1128l',
 863807: '1128a',
 863875: '1128',
 863919: '1128i',
 863935: '1128t',
 866335: '1146r',
 873027: '',
 874872: '1155f',
 876770: '1155',
 890715: '1166',
 921477: '1104',
 946644: '1164',
 955230: '1159',
 959588: '1141',
 960469: '1192q',
 969267: '1197p',
 974126: '',
 989791: '',
 1018777: '',
 1025422: '1104',
 1025433: '1104',
 1025813: '248q',
 1031030: '1149l',
 1054585: '1157',
 1055517: '1118',
 1055599: '1118e',
 1058137: '1103',
 1060058: '1166d',
 1062496: '1149',
 1085498: '1171',
 1091574: '1172',
 1117065: '1170v',
 1121497: '',
 1123072: '',
 1123076: '',
 1123109: '',
 1123123: '',
 1127165: '1131n',
 1128512: '',
 1128693: '1104',
 1162385: '1171m',
 1229975: '1165',
 1239247: '1149l',
 1239276: '1149l',
 1251141: '1137s',
 1297621: '1173',
 1297682: '1162n',
 1303184: '1174',
 1303188: '1175',
 1303209: '1174',
 1303212: '1175',
 1303224: '1175',
 1303233: '1175',
 1303248: '1174',
 1303255: '1175',
 1303265: '1175',
 1303268: '1175',
 1303277: '1175',
 1303286: '1175',
 1303300: '1174v',
 1303331: '1175r',
 1303439: '1174f',
 1303548: '1174s',
 1303566: '1175m',
 1303674: '1174c',
 1303745: '1190',
 1303767: '1174w',
 1306999: '1160',
 1339924: '1187p',
 1339993: '1159s',
 1347833: '1176a',
 1370493: '1170',
 1370583: '',
 1376849: '1145',
 1434475: '1133',
 1434491: '1157p',
 1449844: '',
 1491103: '1109s',
 1491117: '1109h',
 1491153: '1109n',
 1520776: '1171a',
 1526791: '1183',
 1535838: '1194g',
 1554124: '',
 1573529: '1130',
 1607791: '1140r',
 1607855: '1140r',
 1614803: '1177',
 1615193: '1177l',
 1615408: '1177s',
 1642117: '1112p',
 1659904: '1184',
 1659948: '1126',
 1668683: '1118r',
 1681944: '1179',
 1681962: '1179l',
 1681966: '1179b',
 1682005: '1179f',
 1682007: '1179d',
 1682009: '1179m',
 1682047: '1179a',
 1682057: '1179v',
 1682059: '1179t',
 1682107: '1179q',
 1682111: '1179s',
 1682851: '1178',
 1682863: '1178',
 1682870: '1178a',
 1695963: '1187p',
 1695965: '',
 1714014: '1176',
 1714080: '1176f',
 1718281: '1152t',
 1718349: '1152u',
 1718365: '1152',
 1738893: '1168s',
 1738990: '1168',
 1739012: '1114',
 1739166: '1168c',
 1739229: '1168l',
 1739780: '1168g',
 1767422: '1193',
 1767467: '1180',
 1769091: '1192',
 1785583: '1125',
 1838159: '1174',
 1838162: '1174',
 1883348: '1149l',
 1921521: '1112',
 1942845: '1149',
 1951248: '1104',
 1955428: '1110t',
 1976146: '1113p',
 1976773: '1192q',
 1980100: '1187',
 1986135: '',
 1996683: '1187p',
 2007514: '1104g',
 2029293: '1149n',
 2037315: '1159',
 2058529: '1163a',
 2071663: '1121w',
 2104812: '1140r',
 2126245: '1131',
 2126540: '1196a',
 2127258: '1136',
 2127305: '1113',
 2128932: '1136t',
 2162332: '1142a',
 2162609: '1142f',
 2163148: '1142n',
 2206801: '1185',
 2214365: '1170q',
 2231004: '',
 2253830: '1163',
 2253963: '1163p',
 2253974: '1163p',
 2253989: '',
 2254001: '1163h',
 2256422: '1196',
 2257157: '1117',
 2266007: '1183',
 2267099: '1183',
 2267940: '1148a',
 2268018: '1148r',
 2272232: '1167',
 2272237: '1167c',
 2272443: '1167u',
 2272448: '1167w',
 2272462: '1167b',
 2272484: '1167r',
 2272490: '1167a',
 2275659: '1104',
 2315480: '1192',
 2325342: '1198',
 2336790: '',
 2336795: '1158',
 2340438: '1104',
 2343768: '1187',
 2350641: '1199s',
 2350648: '1199a',
 2351223: '512a',
 2353248: '1106',
 2353387: '1106b',
 2353417: '1106h',
 2370312: '1192',
 2374843: '1158b',
 2375517: '1158m',
 2388933: '1187p',
 2394327: '1182',
 2395622: '1104',
 2408872: '',
 2410398: '1138',
 2411606: '1198h',
 2430499: '1187p',
 2431007: '1187l',
 2448797: '1153',
 2452836: '',
 2463842: '1187',
 2483301: '1104',
 2492151: '1143',
 2500736: '1184',
 2521204: '1192m',
 2521350: '1192q',
 2521409: '1192m',
 2583460: '917v',
 2588705: '1119',
 2588764: '1119',
 2588854: '1119',
 2588867: '1119',
 2653979: '1184',
 2665449: '1154',
 2668874: '1107w',
 2708430: '1149',
 2738209: '1181',
 2742268: '1173n',
 2745917: '1144',
 2773189: '1159',
 2810433: '1169',
 2817284: '1162s',
 2820196: '1149',
 2825465: '1149'}
    check(set(examples.values())==set(VOCAB)|{""},"Missing variant control")
    found={int(r['ordinal']):r['variant']for r in rows if int(r['ordinal'])in examples}
    check(examples==found,'Regression '+str(set(examples.items())-set(found.items())))
    controls=read(HERE/'controls.csv')
    check(len(controls)==len(examples) and {int(r['ordinal']):r['variant'] for r in controls}==examples,'Controls')
    actual={int(r['ordinal']):r for r in rows}
    for r in controls:
        at=actual[int(r['ordinal'])]
        check(all(r[k]==at[k] for k in ('surface','passage','variant','rule','decision','audit'))
              and int(r['text_pack'])==int(r['passage'])//32*32 and len(r['text_blob'])==40,'Witness '+r['ordinal'])
    prev=HERE.parent/'L03.12'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.12 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.12')
        for s,q in zip(summary[140:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-313.html').read_text('utf8')
        js=(site/'pages-lisan-313.js').read_text('utf8')
        tag='<script src="./pages-lisan-313.js?v=l03-13"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline313="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.13/segmentation.csv'
        check(page.count(csv_link)==1,'Expected the segmentation link')
        page=page.replace(csv_link,'data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'segmentation.csv').read_bytes()).decode())
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds and {len(examples)} controls.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.13 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    verify(**vars(p.parse_args()))
