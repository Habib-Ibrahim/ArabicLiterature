"""Verify the L03.14 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1433,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=1200),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==101,'Heading totals')
    check(any(r['ordinal']=='65613' and '6627 ### $ وضأ:' in r['headings_before'] for r in original),'Heading boundary')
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
    check(all((r['lemma'],r['root_or_key'])==(r['ledger_lemma'],r['ledger_root']) and r['pos']!=r['ledger_pos']
              for r in rows if r['comparison']=='Different'),'POS-only differences')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==1186 and len(seen-selected)==247,'Decision totals')
    check(len(summary)==247 and len(report)==len(VOCAB)==181,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:147],(147,233,4,229)),('new',summary[147:],(100,1200,1182,18))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-len(selected)==stats['remaining_blanks']==119044,'Blank coverage')
    check(stats['cumulative_added']==67127+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==20,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'L03.1':7,'short':10,'fragment':3,'gloss':17,'excluded':7},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==1,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Same':15,'Different':4,'Open':1},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==14,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1169 and stats['internal_links']==sum(map(len,full['support'].values()))==1739,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    check(Counter(r['surface'] for r in rows if r['comparison']=='Different')=={'سجيل':3,'رقيب':1},'Ledger differences')
    check(all(r['root_or_key']==r['ledger_root'] for r in rows if r['comparison']=='Different'),'Root mismatch')
    check(sum('|' in r['parallel'] for r in rows)==4,'Multiple references')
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
    examples={52409: '1203',
 52487: '1203p',
 57191: '1190e',
 65613: '1205',
 84597: '1212',
 106886: '1219',
 124518: '1221',
 140558: '1227s',
 142299: '1202',
 142409: '1202s',
 143002: '1228',
 148492: '1229',
 148821: '1229s',
 151199: '1230',
 174534: '1228',
 174538: '1228',
 180930: '1237c',
 187886: '1242',
 202750: '1244',
 242716: '1252n',
 268197: '',
 273823: '1258',
 284755: '1262',
 307301: '1224',
 307811: '1254',
 312729: '',
 334175: '1207',
 343281: '1270',
 356467: '1247n',
 370947: '1256',
 398447: '1207r',
 435061: '1281',
 435098: '1281v',
 445768: '1283',
 446128: '1284',
 447876: '1285',
 467684: '1287',
 474408: '1288',
 474628: '1278d',
 474858: '1278',
 498730: '1234',
 512016: '1292t',
 536000: '1294',
 551653: '',
 551654: '',
 551655: '',
 555069: '1210v',
 557007: '1218',
 606396: '1287',
 606527: '1201',
 624542: '',
 630526: '1213n',
 645651: '',
 666560: '1249',
 667239: '1279v',
 667242: '1279',
 667276: '1279n',
 672839: '1297',
 681838: '1275',
 687809: '1298',
 692924: '1299',
 693055: '1264',
 693188: '1255',
 714222: '1259',
 714383: '1259b',
 721236: '1300',
 722350: '1260',
 741575: '1214',
 759010: '',
 769315: '1228',
 769319: '1228',
 769344: '1206',
 784084: '',
 784307: '1231',
 785170: '1231p',
 798352: '1233',
 798358: '1233a',
 798386: '1233b',
 824556: '1208',
 856357: '1243',
 873027: '',
 873355: '1292',
 876447: '1292',
 895427: '1270',
 895552: '1270w',
 895564: '1270w',
 895576: '1270w',
 895585: '1270',
 895597: '1270c',
 895618: '1270',
 895629: '1270c',
 895657: '1270c',
 895683: '1270c',
 912957: '1226',
 929286: '1215',
 930301: '1277',
 954914: '1273',
 976548: '1290',
 982075: '1263',
 982859: '1219',
 988711: '1282',
 1013958: '1216',
 1017563: '1271a',
 1017625: '1271',
 1017656: '1271r',
 1017722: '1271m',
 1017726: '1271l',
 1017771: '1271d',
 1017791: '1271t',
 1057400: '1211a',
 1057506: '1272v',
 1057511: '1272a',
 1057550: '1272',
 1057679: '1267',
 1057776: '1267p',
 1082926: '1268',
 1116359: '1215m',
 1118459: '1293',
 1123072: '',
 1123076: '',
 1123109: '',
 1123123: '',
 1137016: '1240',
 1149708: '1238',
 1149949: '1296',
 1167816: '1214a',
 1183830: '1250',
 1183943: '1211',
 1212394: '1257',
 1212396: '1257b',
 1234260: '1222',
 1248163: '1265',
 1248639: '1219',
 1267388: '1286',
 1298372: '1291',
 1303088: '1239',
 1303290: '1288p',
 1359421: '1227',
 1370583: '',
 1377094: '1209',
 1391725: '1266',
 1391760: '1266c',
 1391909: '1266p',
 1396238: '1270',
 1405855: '1223',
 1406221: '1291p',
 1413571: '1261',
 1417692: '',
 1421050: '1248a',
 1500055: '1215',
 1532349: '1228',
 1549891: '1254',
 1588639: '1252',
 1608968: '',
 1614841: '1217',
 1614843: '1217v',
 1614972: '',
 1615043: '1217n',
 1615404: '1217t',
 1615976: '1236a',
 1616339: '1236',
 1651835: '1237',
 1655571: '907v',
 1674149: '1247',
 1675063: '1247a',
 1705417: '1274',
 1705426: '1274v',
 1735386: '1251',
 1735417: '1251u',
 1745664: '1300',
 1756834: '1213',
 1774745: '',
 1832508: '1300',
 1832554: '1300',
 1832563: '1300',
 1832578: '1300',
 1835151: '1280n',
 1899558: '1201i',
 1912492: '1201a',
 1932015: '1254n',
 1937762: '1212k',
 1937798: '1220',
 1940359: '1280',
 1946466: '1219d',
 1946492: '1219d',
 1946876: '1219',
 1946977: '1219',
 1947005: '1219',
 1947018: '1219',
 1947035: '1219',
 1947075: '1053n',
 1947099: '1219',
 1993934: '1225v',
 1994145: '1225',
 1994151: '1225b',
 2008259: '1261g',
 2046144: '1208s',
 2046652: '',
 2047262: '',
 2048611: '1208p',
 2072176: '',
 2142725: '1228',
 2161016: '1276',
 2180738: '1246',
 2180768: '1246v',
 2237484: '1210',
 2245737: '1230d',
 2245866: '',
 2245926: '',
 2266085: '1295g',
 2266355: '1295',
 2266703: '1295d',
 2267151: '1295t',
 2298506: '1215y',
 2340515: '1245',
 2349585: '1269',
 2361547: '1276a',
 2361963: '1243n',
 2381777: '1235',
 2396409: '1219a',
 2398396: '1248',
 2403331: '1241',
 2408872: '',
 2428590: '1248b',
 2445669: '241s',
 2448916: '1284l',
 2449056: '1284b',
 2449057: '',
 2452836: '',
 2465112: '1253',
 2474561: '1248n',
 2474944: '1239d',
 2522242: '1289v',
 2522289: '1289w',
 2522352: '1289',
 2522513: '',
 2522518: '',
 2538555: '1238s',
 2538878: '1238t',
 2606487: '1232',
 2606488: '',
 2640743: '1254s',
 2724356: '1269a',
 2782461: '1228',
 2782465: '1228',
 2824777: '',
 2896249: '1204'}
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
    prev=HERE.parent/'L03.13'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.13 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.13')
        for s,q in zip(summary[147:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-314.html').read_text('utf8')
        js=(site/'pages-lisan-314.js').read_text('utf8')
        tag='<script src="./pages-lisan-314.js?v=l03-14"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline314="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.14/citation-contexts.csv'
        check(page.count(csv_link)==1,'Expected the citation table link')
        page=page.replace(csv_link,'data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'citation-contexts.csv').read_bytes()).decode())
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds and {len(examples)} controls.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.14 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    verify(**vars(p.parse_args()))
