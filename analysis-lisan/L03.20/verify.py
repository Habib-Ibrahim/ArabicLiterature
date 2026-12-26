"""Verify the L03.20 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1237,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=1800),'Context '+token)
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
    for r in rows:
        if r['comparison']!='Different':
            continue
        check(r['root_or_key']==r['ledger_root'] and r['lemma']==r['ledger_lemma'],'Unexpected lexical difference')
        check((r['pos'],r['ledger_pos'])==('adjfaiil','adjsplmsinplu'),'POS difference')
    by_id={int(r['ordinal']):r for r in rows}
    check([n for n,r in by_id.items() if r['parallel']=='38:32:10']==[21618,99928,2444696],'Quotation vs report')
    check([n for n,r in by_id.items() if r['parallel']=='13:29:8']==[186152,186168,186175,186193],'Fragments of al-Raʿd')
    check(by_id[58625]['reference_basis']=='gloss' and by_id[58625]['excluded_reference']=='18:96:16','Explanation of ātūnī')
    check(Counter(r['pos'] for r in rows if r['surface']=='البلقاء')==
          {'ismreg':5,'ismhayw':3,'ART@adjaf3alfa3la2':1},'Region, mare and adjective')
    check([n for n,r in by_id.items() if r['variant']=='1848s']==[2342651,2850926],'Date stones')
    check(by_id[74416]['variant']=='1855g' and not by_id[74416]['parallel'],'Place name')
    check([by_id[n]['variant']for n in (1417692,1774745)]==['1211r']*2,'Hare parallels')
    check([by_id[n]['variant']for n in (113341,714772,1022986)]==['1883','1883v','1883v'],'Two verb forms')
    split=by_id[648716]
    check(not split['variant'] and not split['left'] and not split['right'] and split['previous_if_initial'].endswith(' آ')
          and split['next_if_final'].startswith('نت '),'Broken verse')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==883 and len(seen-selected)==354,'Decision totals')
    check(len(summary)==311 and len(report)==len(VOCAB)==185,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:211],(211,325,7,318)),('new',summary[211:],(100,912,876,36))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-1115-1087-1011-990-972-len(selected)==stats['remaining_blanks']==112986,'Blank coverage')
    check(stats['cumulative_added']==73488+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==14,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'L03.1':4,'short':8,'fragment':2,'gloss':1,'excluded':7},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==1,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Same':11,'Different':2,'Open':1},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==20,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1040 and stats['internal_links']==sum(map(len,full['support'].values()))==1622,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    check(Counter(r['surface'] for r in rows if r['comparison']=='Different')=={'يتيما':2},'Ledger differences')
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
    examples={2953: '1814',
 3472: '1813',
 6444: '1815',
 8361: '1816',
 10194: '1817',
 12758: '1818',
 14313: '1820',
 15194: '1821',
 15224: '1821n',
 16912: '1822',
 16948: '1823',
 18229: '1824',
 19189: '1825',
 21497: '1826',
 21618: '1827',
 23980: '1828',
 24090: '1829',
 26622: '1830',
 29809: '1832',
 30389: '1833',
 33063: '1835',
 33865: '1835w',
 33924: '1835p',
 36825: '1836',
 37534: '1837',
 37625: '1838',
 44086: '1841',
 44271: '1842',
 58075: '1845',
 58750: '1847',
 59961: '1849',
 61042: '1850',
 63228: '1851g',
 70408: '1853',
 71300: '',
 72210: '1854',
 73353: '1855',
 74234: '1856',
 74408: '1857',
 74416: '1855g',
 75196: '1858',
 77753: '1859',
 79567: '1860',
 81667: '1861',
 82523: '1862',
 85976: '1864',
 87394: '1865',
 88637: '1866',
 90305: '1867',
 94449: '1868',
 96995: '1869',
 97377: '1870',
 98210: '1863',
 98657: '1871',
 99911: '1827',
 99928: '1827',
 103279: '1872',
 103304: '1873',
 105723: '1875',
 109465: '1877',
 110216: '1878',
 110587: '1879w',
 111116: '1880',
 111123: '1879',
 111541: '1881h',
 112609: '1882',
 113341: '1883',
 113355: '1884',
 114050: '1885',
 114067: '',
 114357: '1885t',
 116929: '1889',
 117788: '1889n',
 120056: '1890a',
 120149: '1890',
 121158: '1891',
 121363: '1892',
 123683: '1893',
 124442: '1894',
 124495: '1894p',
 124540: '1894h',
 129833: '1880m',
 132402: '1896',
 134031: '1898',
 136048: '1899',
 151898: '',
 186152: '1855',
 186168: '1855',
 186175: '1855',
 186193: '1855',
 221680: '1876',
 223321: '1823r',
 223775: '',
 251430: '1874',
 280498: '1830m',
 280508: '1830v',
 312729: '',
 318972: '1840',
 319798: '',
 355172: '1881',
 406080: '1887',
 417903: '1842c',
 464891: '1831',
 515586: '1884m',
 551653: '',
 551654: '',
 551655: '',
 601069: '',
 621497: '',
 624542: '',
 633166: '1851',
 640399: '1817w',
 640443: '1817b',
 648716: '',
 714772: '1883v',
 716144: '',
 842691: '1843',
 857794: '1857h',
 857799: '1857h',
 870887: '1897',
 871401: '1897z',
 873027: '',
 908190: '',
 908198: '',
 908300: '1898s',
 908347: '',
 909487: '1877e',
 911498: '1877g',
 926009: '1846',
 939949: '1834',
 949085: '1749r2',
 968317: '1829b',
 968383: '1829m',
 980949: '',
 996145: '',
 1006195: '1894d',
 1006507: '1819',
 1022986: '1883v',
 1038240: '',
 1038350: '1871a',
 1046387: '1839d',
 1046490: '1839p',
 1046504: '1839',
 1101175: '1827',
 1101702: '1827',
 1112725: '',
 1123072: '',
 1123076: '',
 1123104: '',
 1123109: '',
 1123123: '',
 1177612: '1851n',
 1177648: '1851l',
 1180194: '1852',
 1227842: '1855',
 1294683: '1895',
 1300593: '',
 1370583: '',
 1417692: '1211r',
 1432659: '1823r',
 1434707: '1863z',
 1495149: '1848',
 1518589: '1900',
 1577719: '',
 1578288: '',
 1585415: '',
 1604082: '1801',
 1605829: '1801a',
 1614808: '1886e',
 1614891: '1886v',
 1614972: '1217r',
 1637336: '',
 1656949: '1857a',
 1657064: '1802',
 1659361: '1819c',
 1694132: '1771r',
 1774745: '1211r',
 1796755: '1803',
 1802948: '1830d',
 1814273: '1844a',
 1820912: '1804',
 1831890: '1805c',
 1832988: '',
 1832992: '1805i',
 1833013: '1805f',
 1833041: '1805',
 1833217: '1805d',
 1833265: '1805g',
 1852821: '1806',
 1861116: '1860t',
 1864072: '1900p',
 1874159: '1807',
 1888260: '1806d',
 1888698: '',
 1888708: '1806w',
 1915706: '1873v',
 1915865: '1873a',
 1915884: '1873d',
 1918406: '1895a',
 1948551: '1804g',
 1958892: '1842d',
 1972246: '1807p',
 1987789: '1808',
 1987858: '1808a',
 1988013: '1808u',
 1988091: '1808p',
 1988112: '1808v',
 1988306: '1808g',
 1992479: '1859s',
 2028529: '1886',
 2030118: '1831',
 2035995: '1888',
 2046654: '',
 2047965: '',
 2085881: '',
 2088012: '1893m',
 2093993: '1827',
 2097955: '1827',
 2171401: '1802w',
 2172560: '1888m',
 2172680: '1888a',
 2202658: '1856g',
 2226640: '1869g',
 2255461: '',
 2289868: '',
 2319076: '',
 2342651: '1848s',
 2353933: '1809',
 2374196: '1810s',
 2374437: '1810n',
 2387331: '',
 2401369: '1876',
 2408872: '',
 2425845: '1736r',
 2426600: '',
 2428213: '',
 2428220: '',
 2444696: '1827',
 2449057: '',
 2452836: '',
 2471346: '1810',
 2500430: '1875w',
 2500457: '1875d',
 2500522: '1875a',
 2555397: '1884m',
 2581046: '773r',
 2596364: '',
 2606488: '',
 2628972: '',
 2630672: '',
 2659433: '',
 2663823: '',
 2695174: '1816m',
 2718142: '1818p',
 2756333: '1812',
 2757208: '',
 2757226: '1812r',
 2757348: '',
 2803774: '',
 2815221: '1844',
 2850926: '1848s',
 2889156: '1811'}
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
    prev=HERE.parent/'L03.19'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.19 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.19')
        for s,q in zip(summary[211:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-320.html').read_text('utf8')
        js=(site/'pages-lisan-320.js').read_text('utf8')
        tag='<script src="./pages-lisan-320.js?v=l03-20"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline320="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.20/citation-contexts.csv'
        check(page.count(csv_link)==1,'Expected the citation table link')
        page=page.replace(csv_link,'data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'citation-contexts.csv').read_bytes()).decode())
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds, {len(examples)} fixed examples and {len(controls):,} witness records.')





# These packs contain supporting passages but no targets in this release.
EVIDENCE_PACKS={1664: '1509441d5eef33a34bd3f59ca0e1331a32a74f7f',
 2176: '488a7491cb0961f9e5eeea4670f11d3166d8ede4',
 2368: '545a8c9afc721d504ee21b91385dc1885fe287be',
 2688: 'c91c8d1f5aea64c87274f1c8da2b2d06dba76625',
 5952: 'ea9de83d747442fbac764d6f2b18caf11c074aa9',
 6368: 'ba9ac3208ae73c2e75a8ebe7d2429b87bad26d2e',
 13088: 'bfc76ce7d1857c84311ccd01f1dcdeb23f98a3f2',
 16544: 'd7a8f223d52c9c7d60228343007475766f3cab1b',
 17920: '3a92b6471a86aae68486fb4f3907b3d4a01b5a8c',
 19840: '5feebcd90b1cf98e8fda6e4976bdb80a4fa6cc2b',
 20832: 'a7cf6b2d5496362ac7d5bedcf969ef04b4638d95',
 21088: 'd7732a77cb770a324cd069eebd78174bce9baeaf',
 23456: '89df82c6094e9e187be9041db685b240e29b9a78',
 24064: '12d5babb95b1f20b4e6e09c3331373e445187e61',
 24640: '85ddc579f0e36ade889f9c5d58ecd0d08f317c1a',
 24672: 'd53504a912e137c6a9a52519aee4253b125b1263',
 24704: '25654dd33a8c84d8544f70fa91a09fc1b4322cc3',
 25024: 'ae34a699d1c914a62cac06bb13f4e88123ad6178',
 25376: '0081e33400ab37a34a21d2055bd55889d3dcaa86',
 28672: '336ff4f9fc541f17aa5b7969cc04d96908e6d49a',
 29280: '00127b02d176216288e33fcbd97d140a2e4a53de',
 32704: '2ee58da37ea12bd3ba1744cd9c1ea0bba143f2a9',
 34464: 'f8a10f276c9d4f0402f397bda9891169fd0c06b5',
 34752: 'd1a42c5568f10226284beccb0cf65a87f7c0f71a',
 36256: 'bb20cafc3a81f02795398456f1de7682c4cc0816',
 38464: '88b5e7d3342236856fc8ab8ae8457f0a23c8e7b9',
 41728: '5d7148c021690102dc1776933906e54ee57dd00d',
 47360: '38d6ac734bdcb7f89274a221a364ef6ccc37a006',
 48704: '7aeaac407c6bf3156babdcca1ee2253d795a955e',
 48768: 'fb601b25d052f4cccaf8015a1c9db080be97b95f',
 48864: '6a714dddd71761772241d7445f9ed6ada347a576',
 49024: '938d912e49654252bb587306a1c75e83c2dba2e2',
 51296: 'f5f5e9e608c0d92b8e6e07e318f254cbb9d24890',
 52288: 'e9cd589de824fb7493135c2d6df776451772f113',
 53312: '5efb977fda27146a6ae5392904c72df79a63c904',
 55424: '75893a9d08a87d820a4e4fdda37ea60445b000f9',
 57152: '8fffb158117f89c4c706c740c67de83a569e01e3',
 58176: '11e7c00a2d93af8fc69b4dbb1257d2dac7857f0e',
 58208: 'a8c44d59c4023ad2975c7662ce09e304a0014c3d',
 58848: '62f636cd448e9f7d9b27508a2b105876758889b7',
 59424: '13b071c2cf373debcaff287356e91e0355687a71',
 59520: 'a553ff7874044584b2b5a06f572439a9371cdddc',
 63520: '1c3b0886767472d2ce536789c1698add0109d44d',
 69344: '1d405fd48ef003188af619fb70c13db4ed484818',
 72256: 'e40026f073a01e7c84cd173ae481119238821da1',
 76224: '4f440810f7fc4f81cbc7381e7bc1dc3bea23eda0',
 76512: '8fe0f2dc9721a2ee98c46ede8a039218eef8e598',
 80224: '1373ff350722dd5a689fa5eaccdfbc83639d7276',
 80288: 'f0c89e99e6d88cb176d35c6898ac091be8c4ecf6',
 83072: '3551ac6027debab5a3be5722c810c40588040452',
 89216: '1fffbefc434ac13574438468dcd6c864c5cca3cb',
 89248: '2f16ff614fa998e14ef4b2312cb708174facddf7',
 90528: '8c2aa78591de12551bc5747932845a2effbaaf6b',
 92928: '5792364f5940ecfb340d0dc4db59c0be9d8fa19c',
 93024: '63e8d4f45677baa82fc65bc75e1adbe2e9d47614',
 93856: '8bf44177bae6a032c83a9b966843938c8616f252',
 96736: 'ae927db67ffe98de4b73d01cf5d18963502e572e',
 96832: 'd5663e544b4dbc3ec15833673c696a3699a98954',
 96896: '431fd81c3549256136556d549cde58247382476a',
 98880: 'fe30c4d525575e7cd3cf539577ea5869cbfb7949',
 99040: '2327fe021494e7459ca71f08f3f542abe2937588',
 99616: '96d50e4af360585a6bfe2d8d4636007d0b03cb89',
 99648: '1f745f40093f610ce81824c986691b0569e36304',
 100480: 'fe0f52461dedffdc7b777bdd8a79d7d87a90f055',
 102080: '1ec8d9d406662635921ba6ee7b8f6e4c788945c7',
 102112: 'ceb838988d5f4c167dcc0e73a4d7bf392423fa9c',
 102656: '8f76f79669d1afbf67e5043eb5f547c590ed3265',
 102688: '6ddb32612a48836d2cc7ecfd518c5dc363c9eb54',
 102976: '45fc4a5db928b3dddd76f129649cb85fcb06fc81',
 103616: 'e5e345787e7506c9b6cf73bf43452f2f080fadbf',
 105280: 'e37cee7817e2f4ffb935ea94490b64523223026a',
 105952: 'b5a2c7b5e940f0c681b21459f3c18801ac34ff3f',
 107136: '11436de972f9f2e0c87b8b71998e78cc6fcc5e06',
 107808: '66133c9f6dd5f4cf500e2a22eee5163e0b069f38',
 112096: '291dce0878c5cfd5c626eab30878304cb7b8ace8',
 114432: '1dc60863eba651c2c9c52640cf1887f4e925b0c4',
 114656: '121c9caf867f40a8d5f89edfba9e2c855074d6a7',
 115008: '9b956a1189523a85e5421b1f5790208a838080b0',
 116256: 'c4bf0261dbec84ba513d85438a7051f4e4f4b1a9',
 117216: 'eaf4c074d7e708b44d310305eb6f39c5303d4e73',
 121376: '9c912f45b94653fed21964b5d492615dbc85bffb',
 121408: '319fa4678ce4dd8974d34e77facb35a48d099423',
 121600: '3ae6f309304e581a84c030cbfdf7fe58df32bbd9',
 123360: '12ea506013a158f23e2d36f2c68489ed15b40e13',
 127264: '410aef63b8e9e42be9a3c458563028051dec165c',
 127904: 'f19aa4c2263790bffd0c024e1348572333257a3d',
 128896: '7c7f675d7b0838669e35981945e9d1cf7dae2c57'}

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
    check(set(requests)==set(pins) and len(pins)==909,'Reader pack coverage')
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
    check((passages,tokens)==(29088,665010),'Reader pack totals')
    print(f"Checked {len(controls)} targets and {len(links)} linked phrases in {len(pins)} reader packs.")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.20 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    p.add_argument('--packs',type=Path,help='Local reader directory containing the numbered .json.gz files')
    args=vars(p.parse_args())
    packs=args.pop('packs')
    verify(**args)
    if packs:
        verify_packs(packs)
