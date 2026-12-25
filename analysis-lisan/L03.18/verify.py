"""Verify the L03.18 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1287,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=1600),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==119,'Heading totals')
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
    for r in rows:
        if r['comparison']!='Different':
            continue
        check(r['root_or_key']==r['ledger_root'] and r['lemma']==r['ledger_lemma'],'Unexpected lexical difference')
        check((r['pos'],r['ledger_pos'])=={'سحيق':('adjfaiil','adjkabir'),'لباسا':('noun','ismspl')}[r['surface']],'POS difference')
    by_id={int(r['ordinal']):r for r in rows}
    check(by_id[1701776]['parallel']=='22:31:21' and not by_id[1701766]['parallel'] and
          any(link['target']=='1701776' and link['passage']=='76550' and
              link['phrase']=='وفي التنزيل أو تهوي به الريح في مكان' for link in read(HERE/'support.csv')),'Split citation')
    check(not by_id[281588]['parallel'] and by_id[1143587]['parallel']=='25:47:6','Distinct night passages')
    check([r['variant'] for r in rows if r['surface']=='الرقين'][-2:]==['1680k','1680'],'Dirham and plural')
    check([r['variant'] for r in rows if r['surface']=='الشوامت']==
          ['','1661','1661','1661','1661q','1661','1661','1661q','',''],'Syntactic alternatives')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==990 and len(seen-selected)==297,'Decision totals')
    check(len(summary)==288 and len(report)==len(VOCAB)==200,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:188],(188,287,3,284)),('new',summary[188:],(100,1000,987,13))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-1115-1087-1011-len(selected)==stats['remaining_blanks']==114841,'Blank coverage')
    check(stats['cumulative_added']==71526+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==3,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'L03.1':1,'short':1,'boundary':1,'gloss':5,'excluded':4},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==1,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Different':2,'Open':1},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==18,'Brackets')
    check(stats['supported_positions']==len(full['support'])==978 and stats['internal_links']==sum(map(len,full['support'].values()))==1345,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    check(Counter(r['surface'] for r in rows if r['comparison']=='Different')=={'لباسا':1,'سحيق':1},'Ledger differences')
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
    examples={146090: '1601',
 152187: '1602',
 155371: '1603',
 155737: '1604',
 155787: '1605',
 155880: '1605f',
 156050: '1605s',
 156090: '1605l',
 156569: '1605b',
 157315: '1607g',
 160047: '1608',
 162121: '1609',
 165836: '1610',
 167087: '1611',
 167208: '1612',
 167851: '1613',
 168912: '1614',
 169038: '1614w',
 169332: '1614l',
 173972: '1615',
 175781: '1616n',
 177539: '1617',
 179216: '1619p',
 179409: '1619h',
 180230: '1619',
 180485: '1619s',
 180754: '1619g',
 180805: '1619q',
 181458: '1619n',
 181460: '1619b',
 184197: '1621',
 184277: '',
 191494: '1624',
 192987: '1625',
 193132: '1625n',
 205975: '1626',
 210193: '1627',
 215159: '1629',
 216762: '1630',
 216898: '1631',
 216921: '1632',
 221256: '1637',
 223464: '1638',
 225906: '1639',
 229296: '1640',
 231525: '1641',
 240171: '1642',
 240216: '1643r',
 243075: '',
 246508: '1625p',
 248029: '1645d',
 250108: '1646',
 253231: '1616',
 255600: '1647',
 261407: '1643c',
 261450: '1643',
 261454: '1648',
 261457: '1649',
 262053: '1651',
 262167: '1651g',
 263658: '1631v',
 267055: '1652',
 270092: '1653',
 271522: '1654',
 276707: '1606',
 276748: '1623',
 279792: '1656',
 281588: '1657',
 284897: '1658',
 285038: '1659',
 285935: '1660',
 286198: '',
 286205: '1661',
 286297: '1661q',
 286468: '1662',
 287828: '1663',
 290969: '1666',
 291751: '1549r',
 291800: '1667',
 306742: '1669',
 307150: '1670',
 307984: '1671g',
 308630: '1672',
 311502: '1673',
 312729: '',
 321744: '1677p',
 321747: '1677k',
 322597: '1678',
 326070: '1679',
 329650: '1655',
 348963: '1682',
 349012: '1683',
 352495: '1676a',
 352562: '1676',
 353041: '1685',
 359861: '1687',
 360029: '1688',
 364310: '1689',
 367464: '1690',
 367495: '1690',
 369670: '1691',
 370478: '1692',
 372271: '1674',
 374044: '1693',
 377308: '1694',
 379406: '1695',
 380982: '1696',
 381251: '1684',
 381426: '1681',
 384276: '1697',
 388983: '1698s',
 389591: '1699',
 389724: '1699v',
 394607: '1700',
 410854: '1679l',
 458332: '1636',
 472029: '1613k',
 472282: '1613b',
 473029: '1635',
 474909: '1642n',
 483615: '1654d',
 509116: '1612v',
 534849: '',
 539388: '1636n',
 543733: '1602g',
 551653: '',
 551654: '',
 551655: '',
 561744: '1622',
 576737: '1628',
 590662: '1618s',
 591022: '1618m',
 591116: '1618',
 591183: '1618v',
 597698: '1667h',
 599086: '1650t',
 604954: '1668',
 611246: '1677a',
 624542: '',
 635455: '1679s',
 672935: '1638p',
 673150: '1576r',
 685675: '1665',
 706258: '1694q',
 768778: '1633',
 785657: '1622n',
 794959: '1664',
 807856: '1682g',
 836835: '1628g',
 844690: '',
 873027: '',
 873855: '1645',
 876794: '1693t',
 876830: '1645g',
 888995: '1642p',
 889110: '1642a',
 890432: '1673a',
 902775: '1639a',
 908361: '1675',
 924200: '1686',
 925263: '1603n',
 926215: '1603a',
 926414: '1603v',
 926721: '1603p',
 940040: '1669s',
 940252: '1669b',
 950436: '1698',
 966561: '1672i',
 980949: '',
 1014770: '1626b',
 1047998: '1607',
 1075856: '1659a',
 1115988: '1620',
 1116015: '1620a',
 1123072: '',
 1123076: '',
 1123104: '',
 1123109: '',
 1123123: '',
 1143587: '1657',
 1195671: '1605n',
 1215251: '1671',
 1245247: '1517r',
 1248545: '1698a',
 1248863: '1698p',
 1261549: '1692d',
 1262515: '1692m',
 1331383: '1634n',
 1340368: '1634',
 1340427: '1634m',
 1370158: '1647g',
 1370583: '',
 1388496: '1657',
 1388499: '1657',
 1447500: '',
 1447529: '',
 1492251: '1627a',
 1511664: '1618n',
 1525390: '1628a',
 1536877: '1664r',
 1606201: '1677',
 1651479: '1650k',
 1677479: '',
 1681750: '1691m',
 1701766: '1644',
 1701776: '1644',
 1784407: '1650',
 1858304: '1666p',
 1860951: '',
 1866757: '1665a',
 1869871: '1644m',
 1869989: '1674h',
 1922647: '',
 2012830: '1694v',
 2012857: '1694p',
 2061321: '',
 2111511: '1663m',
 2193862: '1639b',
 2245707: '1649b',
 2283460: '',
 2306144: '1673p',
 2347487: '1672a',
 2381503: '',
 2389340: '1680k',
 2389349: '1680',
 2396075: '1636a',
 2398281: '1638b',
 2406646: '1653t',
 2408872: '',
 2448331: '',
 2449057: '',
 2452836: '',
 2463279: '1692v',
 2606488: '',
 2630672: '',
 2677381: '1696m',
 2717128: '1700g',
 2801721: '1694q',
 2803774: ''}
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
    prev=HERE.parent/'L03.17'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.17 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.17')
        for s,q in zip(summary[188:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-318.html').read_text('utf8')
        js=(site/'pages-lisan-318.js').read_text('utf8')
        tag='<script src="./pages-lisan-318.js?v=l03-18"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline318="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.18/citation-contexts.csv'
        check(page.count(csv_link)==1,'Expected the citation table link')
        page=page.replace(csv_link,'data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'citation-contexts.csv').read_bytes()).decode())
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds, {len(examples)} fixed examples and {len(controls):,} witness records.')



# These packs contain supporting passages but no targets in this release.
EVIDENCE_PACKS={1472: '15cc3e32ac3a4b278a1899a63db7227bb100b469',
 2176: '488a7491cb0961f9e5eeea4670f11d3166d8ede4',
 2272: '4f2d44f8384965a3a2c6e33af7f37640fbe55bff',
 2336: '29279dab16c4a5b7c9cbeab5e02318d6a1fe7b27',
 2368: '545a8c9afc721d504ee21b91385dc1885fe287be',
 4448: '15d4ef161cea64f3527310c9729a848a37f483c8',
 4480: 'f0136f879bf018699cd6a539e6e6cf7d14c699d6',
 4896: 'a48ce7102ada6f981395768eb0123031e0bca74a',
 5952: 'ea9de83d747442fbac764d6f2b18caf11c074aa9',
 6368: 'ba9ac3208ae73c2e75a8ebe7d2429b87bad26d2e',
 17920: '3a92b6471a86aae68486fb4f3907b3d4a01b5a8c',
 19840: '5feebcd90b1cf98e8fda6e4976bdb80a4fa6cc2b',
 20832: 'a7cf6b2d5496362ac7d5bedcf969ef04b4638d95',
 24640: '85ddc579f0e36ade889f9c5d58ecd0d08f317c1a',
 24672: 'd53504a912e137c6a9a52519aee4253b125b1263',
 24704: '25654dd33a8c84d8544f70fa91a09fc1b4322cc3',
 24832: '5adb941d7474128826783e478342420bdfd7a35c',
 25376: '0081e33400ab37a34a21d2055bd55889d3dcaa86',
 26944: '8eb1296a1e4c41c31e1bfb220e1125eff1488965',
 28672: '336ff4f9fc541f17aa5b7969cc04d96908e6d49a',
 31488: '430be656bda6128470da03a57e9d906b81b81892',
 32704: '2ee58da37ea12bd3ba1744cd9c1ea0bba143f2a9',
 38464: '88b5e7d3342236856fc8ab8ae8457f0a23c8e7b9',
 47360: '38d6ac734bdcb7f89274a221a364ef6ccc37a006',
 48704: '7aeaac407c6bf3156babdcca1ee2253d795a955e',
 48768: 'fb601b25d052f4cccaf8015a1c9db080be97b95f',
 48864: '6a714dddd71761772241d7445f9ed6ada347a576',
 49024: '938d912e49654252bb587306a1c75e83c2dba2e2',
 51296: 'f5f5e9e608c0d92b8e6e07e318f254cbb9d24890',
 52448: '7bbc442417ecad3c62299f4b238561d83c3668fa',
 53312: '5efb977fda27146a6ae5392904c72df79a63c904',
 55424: '75893a9d08a87d820a4e4fdda37ea60445b000f9',
 57152: '8fffb158117f89c4c706c740c67de83a569e01e3',
 58208: 'a8c44d59c4023ad2975c7662ce09e304a0014c3d',
 59360: '6e2bab86a55d6eadfeb9419d5240ce39f15dc5cf',
 59424: '13b071c2cf373debcaff287356e91e0355687a71',
 69344: '1d405fd48ef003188af619fb70c13db4ed484818',
 75136: '13b656f26f4a859c4208c9dc8bda7b3f2be1401a',
 76224: '4f440810f7fc4f81cbc7381e7bc1dc3bea23eda0',
 80288: 'f0c89e99e6d88cb176d35c6898ac091be8c4ecf6',
 83072: '3551ac6027debab5a3be5722c810c40588040452',
 89216: '1fffbefc434ac13574438468dcd6c864c5cca3cb',
 89248: '2f16ff614fa998e14ef4b2312cb708174facddf7',
 89568: '6815957b6e8156aadb15a3bf96f3458b6ec2533f',
 90528: '8c2aa78591de12551bc5747932845a2effbaaf6b',
 92384: 'be966d48abe78406c4e7599c0817379e9ed5b79e',
 92928: '5792364f5940ecfb340d0dc4db59c0be9d8fa19c',
 98880: 'fe30c4d525575e7cd3cf539577ea5869cbfb7949',
 99616: '96d50e4af360585a6bfe2d8d4636007d0b03cb89',
 99648: '1f745f40093f610ce81824c986691b0569e36304',
 100480: 'fe0f52461dedffdc7b777bdd8a79d7d87a90f055',
 102080: '1ec8d9d406662635921ba6ee7b8f6e4c788945c7',
 102112: 'ceb838988d5f4c167dcc0e73a4d7bf392423fa9c',
 103616: 'e5e345787e7506c9b6cf73bf43452f2f080fadbf',
 105280: 'e37cee7817e2f4ffb935ea94490b64523223026a',
 107808: '66133c9f6dd5f4cf500e2a22eee5163e0b069f38',
 109344: '67ef9d7ec330fb5735944d2c372dc72053fdad43',
 112096: '291dce0878c5cfd5c626eab30878304cb7b8ace8',
 114656: '121c9caf867f40a8d5f89edfba9e2c855074d6a7',
 115008: '9b956a1189523a85e5421b1f5790208a838080b0',
 116256: 'c4bf0261dbec84ba513d85438a7051f4e4f4b1a9',
 116672: '63b1dcfd2bbdee6488b65d637fdb038f42603a0e',
 117216: 'eaf4c074d7e708b44d310305eb6f39c5303d4e73',
 119424: '74450ff83ce507875a22ff49e373405f21117ac1',
 121376: '9c912f45b94653fed21964b5d492615dbc85bffb',
 121408: '319fa4678ce4dd8974d34e77facb35a48d099423',
 121600: '3ae6f309304e581a84c030cbfdf7fe58df32bbd9',
 122976: '7ca1c0bec889ecdc19fe8da91a171d67034e98f4',
 127264: '410aef63b8e9e42be9a3c458563028051dec165c',
 127904: 'f19aa4c2263790bffd0c024e1348572333257a3d',
 127936: 'e5ce46dbc4a77529d28326bdff9b3ecc838d7406',
 127968: 'c2d21a28c9df94ceab1d48e15e217c8e12580f3c'}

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
    for r in links:
        p=int(r['passage'])
        requests[p//32*32].append((p,int(r['first_ordinal']),r['phrase'].split()))
    check(set(requests)==set(pins) and len(pins)==953,'Reader pack coverage')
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
    check((passages,tokens)==(30496,688466),'Reader pack totals')
    print(f"Checked {len(controls)} targets and {len(links)} linked phrases in {len(pins)} reader packs.")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.18 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    p.add_argument('--packs',type=Path,help='Local reader directory containing the numbered .json.gz files')
    args=vars(p.parse_args())
    packs=args.pop('packs')
    verify(**args)
    if packs:
        verify_packs(packs)
