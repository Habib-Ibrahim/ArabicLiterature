"""Verify the L03.19 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1297,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=1700),'Context '+token)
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
    for r in rows:
        if r['comparison']!='Different':
            continue
        check(r['root_or_key']==r['ledger_root'] and r['lemma']==r['ledger_lemma'],'Unexpected lexical difference')
        check((r['pos'],r['ledger_pos'])==('adjfaiil','adjkabir'),'POS difference')
    by_id={int(r['ordinal']):r for r in rows}
    check(by_id[1852639]['variant']=='1764p' and by_id[1913320]['parallel']=='16:8:2','Muleteer vs mules')
    check([r['parallel'] for r in rows if r['surface']=='ظهريا']==
          ['11:92:10','','','11:92:10','','','11:92:10','','11:92:10',''],'Direct parallels in Hūd')
    check([by_id[n]['reference_basis'] for n in (874087,874142,2411214)]==['excluded','gloss','excluded'],'Reports and gloss in Hūd')
    check(by_id[1586610]['variant']=='1734v' and by_id[647979]['variant']=='1739n','Reader and root consonant')
    check(by_id[2112815]['root_or_key']=='ال@تأم','Deleted hamza')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==972 and len(seen-selected)==325,'Decision totals')
    check(len(summary)==296 and len(report)==len(VOCAB)==195,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:196],(196,297,6,291)),('new',summary[196:],(100,1000,966,34))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-1115-1087-1011-990-len(selected)==stats['remaining_blanks']==113869,'Blank coverage')
    check(stats['cumulative_added']==72516+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==13,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'L03.1':5,'short':8,'gloss':2,'excluded':8},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==1,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Same':8,'Different':4,'Open':1},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==20,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1052 and stats['internal_links']==sum(map(len,full['support'].values()))==1485,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    check(Counter(r['surface'] for r in rows if r['comparison']=='Different')=={'حنيفا':4},'Ledger differences')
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
 395024: '1701',
 398675: '1702',
 401959: '1703p',
 404780: '1705',
 406959: '1706',
 412738: '1707',
 413261: '1708',
 431702: '1710',
 437136: '1711',
 439114: '1714',
 442368: '1715',
 444704: '1716',
 462479: '1718',
 467008: '1719',
 467415: '1720',
 473410: '1717',
 475175: '1721',
 481272: '1722',
 485353: '1723',
 491353: '1724',
 492361: '1725',
 495740: '1726',
 500800: '1727',
 501435: '1728',
 503572: '1729d',
 503586: '1729',
 503603: '1729s',
 503623: '1729r',
 503627: '1729a',
 503648: '1729h',
 510094: '1730',
 511016: '1730q',
 511208: '1730n',
 513443: '1731',
 513910: '1732',
 520348: '1733',
 520590: '1733g',
 524677: '1713',
 525715: '1735',
 527049: '1734',
 541111: '1738',
 543608: '1739',
 543626: '1739v',
 551653: '',
 551654: '',
 551655: '',
 563000: '1740',
 592489: '1709',
 592502: '1709',
 600732: '1742',
 612752: '1743',
 612772: '1743d',
 621496: '1744',
 621497: '',
 622197: '1745',
 624542: '',
 636411: '',
 638036: '1746',
 647979: '1739n',
 647989: '1739n',
 654755: '1725f',
 674337: '1750',
 677094: '1751',
 680890: '1752',
 686088: '1754',
 690861: '1755',
 705269: '1756v',
 705285: '1756a',
 705409: '1756',
 716045: '1757',
 716118: '1758',
 716119: '',
 716144: '',
 720207: '1732p',
 720393: '1759g',
 723349: '1760',
 723406: '1760d',
 733616: '1761s',
 734996: '1762g',
 735085: '1762p',
 735319: '1762',
 741999: '1763',
 756359: '1764',
 760456: '1706a',
 770129: '1759',
 776496: '1720g',
 776534: '1720v',
 777370: '1765',
 797000: '1731u',
 797005: '',
 807333: '1766',
 823477: '1767',
 839658: '1769',
 840386: '1768t',
 844690: '1669r',
 849486: '1770',
 869961: '1771',
 873027: '',
 874054: '1772',
 874087: '1772',
 874109: '1772',
 874142: '1772r',
 874206: '1772',
 876671: '1772',
 879784: '1736',
 883313: '1761',
 890847: '1749',
 891160: '1080r',
 912544: '1760w',
 918581: '1749a',
 921099: '1773',
 935976: '1768',
 945593: '1774',
 949085: '',
 951001: '1775',
 962236: '1776',
 968288: '1704',
 980949: '',
 981855: '1727v',
 990872: '',
 995340: '1777',
 1004153: '1730s',
 1005793: '1724l',
 1008744: '1707m',
 1009166: '1778',
 1013432: '1779',
 1017320: '1780',
 1018285: '',
 1022136: '1781',
 1027150: '1755s',
 1029480: '1782',
 1029685: '1742p',
 1035889: '1709p',
 1052325: '1784',
 1052369: '1785',
 1052694: '1785n',
 1054435: '1753',
 1112413: '1717a',
 1117108: '1737p',
 1123072: '',
 1123074: '',
 1123076: '',
 1123104: '',
 1123109: '',
 1123123: '',
 1123163: '1758h',
 1123308: '1758w',
 1123328: '1758a',
 1145164: '',
 1145222: '',
 1167053: '',
 1167117: '1737',
 1167139: '1737n',
 1167227: '',
 1167500: '1786',
 1172150: '1787',
 1172878: '1788m',
 1172881: '1788',
 1218219: '1717v',
 1239223: '1789',
 1253544: '1790',
 1256952: '1748',
 1257711: '1719w',
 1258201: '1719m',
 1261123: '1719c',
 1282141: '',
 1299918: '1792',
 1301773: '1741',
 1362062: '1793',
 1370583: '',
 1382822: '1747',
 1383405: '1794',
 1389980: '1794g',
 1394287: '1764',
 1442518: '1795',
 1458464: '1796',
 1469717: '1796p',
 1474007: '1704r',
 1483238: '',
 1483255: '',
 1483295: '',
 1483472: '',
 1483475: '',
 1483478: '1797',
 1483507: '',
 1483526: '',
 1498492: '',
 1524810: '1799',
 1529091: '1798',
 1535893: '1800',
 1542427: '1768',
 1542587: '1768',
 1556737: '1785p',
 1562228: '1739n',
 1586610: '1734v',
 1619537: '1800p',
 1624080: '1764',
 1694132: '',
 1697262: '1795f',
 1697269: '',
 1697302: '1795r',
 1706425: '1764',
 1754530: '1783',
 1760378: '1783f',
 1785609: '1708g',
 1812628: '1722a',
 1841528: '1791',
 1852639: '1764p',
 1860951: '1657r',
 1864132: '1080r',
 1891576: '1778p',
 1900495: '1768s',
 1913320: '1764',
 1992559: '1749r',
 1994135: '1750a',
 1994188: '1750p',
 2027884: '1798w',
 2033979: '',
 2051146: '1761g',
 2059009: '1764',
 2079983: '1703',
 2112815: '1790t',
 2112844: '1790t',
 2117482: '1790e',
 2125716: '1771b',
 2130789: '1726n',
 2130803: '1726g',
 2142166: '',
 2143711: '1725n',
 2144853: '',
 2192186: '1713g',
 2237791: '',
 2237808: '1791p',
 2237831: '1791p',
 2238094: '1791a',
 2239086: '1712',
 2283460: '1677r',
 2295995: '',
 2303503: '1745e',
 2312627: '1780h',
 2323157: '1080r',
 2366272: '1757b',
 2373877: '1735g',
 2408872: '',
 2411214: '1772',
 2425845: '',
 2449057: '',
 2451910: '1714m',
 2452054: '1714s',
 2452191: '1714b',
 2452836: '',
 2452837: '',
 2452867: '1757r',
 2515453: '1742m',
 2529242: '1768',
 2556386: '1761a',
 2606488: '',
 2620393: '',
 2630672: '',
 2667418: '1745h',
 2668508: '',
 2668801: '1791g',
 2668814: '1791g',
 2728873: '1738h',
 2777291: '1732h',
 2777408: '1732m',
 2803774: '',
 2813598: '1790e',
 2821487: ''}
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
    prev=HERE.parent/'L03.18'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.18 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.18')
        for s,q in zip(summary[196:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-319.html').read_text('utf8')
        js=(site/'pages-lisan-319.js').read_text('utf8')
        tag='<script src="./pages-lisan-319.js?v=l03-19"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline319="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.19/citation-contexts.csv'
        check(page.count(csv_link)==1,'Expected the citation table link')
        page=page.replace(csv_link,'data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'citation-contexts.csv').read_bytes()).decode())
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds, {len(examples)} fixed examples and {len(controls):,} witness records.')




# These packs contain supporting passages but no targets in this release.
EVIDENCE_PACKS={1472: '15cc3e32ac3a4b278a1899a63db7227bb100b469',
 2176: '488a7491cb0961f9e5eeea4670f11d3166d8ede4',
 2272: '4f2d44f8384965a3a2c6e33af7f37640fbe55bff',
 2368: '545a8c9afc721d504ee21b91385dc1885fe287be',
 4448: '15d4ef161cea64f3527310c9729a848a37f483c8',
 4480: 'f0136f879bf018699cd6a539e6e6cf7d14c699d6',
 4896: 'a48ce7102ada6f981395768eb0123031e0bca74a',
 5952: 'ea9de83d747442fbac764d6f2b18caf11c074aa9',
 6368: 'ba9ac3208ae73c2e75a8ebe7d2429b87bad26d2e',
 9632: 'a1dae079ede3f75c44d3f1b9dc95b1cceca8b9b2',
 13632: '68a8fe0aaf3d1dfb79d8b4f52f168f8d58e64f2c',
 14880: 'cfbf64930cb8d1ca04c54eca76495a030382a05a',
 17920: '3a92b6471a86aae68486fb4f3907b3d4a01b5a8c',
 19840: '5feebcd90b1cf98e8fda6e4976bdb80a4fa6cc2b',
 24640: '85ddc579f0e36ade889f9c5d58ecd0d08f317c1a',
 24672: 'd53504a912e137c6a9a52519aee4253b125b1263',
 24704: '25654dd33a8c84d8544f70fa91a09fc1b4322cc3',
 24832: '5adb941d7474128826783e478342420bdfd7a35c',
 25024: 'ae34a699d1c914a62cac06bb13f4e88123ad6178',
 25376: '0081e33400ab37a34a21d2055bd55889d3dcaa86',
 29280: '00127b02d176216288e33fcbd97d140a2e4a53de',
 32704: '2ee58da37ea12bd3ba1744cd9c1ea0bba143f2a9',
 34464: 'f8a10f276c9d4f0402f397bda9891169fd0c06b5',
 36256: 'bb20cafc3a81f02795398456f1de7682c4cc0816',
 38464: '88b5e7d3342236856fc8ab8ae8457f0a23c8e7b9',
 40512: '3292b5266959cb939cfa717cda8507ef90463859',
 41088: '5b5e349805d8cae172816b7ba85b2297ecafee52',
 44736: '30a07985c6090e312b54995b777a41a955f2eb08',
 47360: '38d6ac734bdcb7f89274a221a364ef6ccc37a006',
 48704: '7aeaac407c6bf3156babdcca1ee2253d795a955e',
 49024: '938d912e49654252bb587306a1c75e83c2dba2e2',
 51296: 'f5f5e9e608c0d92b8e6e07e318f254cbb9d24890',
 53312: '5efb977fda27146a6ae5392904c72df79a63c904',
 55424: '75893a9d08a87d820a4e4fdda37ea60445b000f9',
 58208: 'a8c44d59c4023ad2975c7662ce09e304a0014c3d',
 58848: '62f636cd448e9f7d9b27508a2b105876758889b7',
 59424: '13b071c2cf373debcaff287356e91e0355687a71',
 59520: 'a553ff7874044584b2b5a06f572439a9371cdddc',
 68704: 'f330fc7c8e84be49683eb306384de5ad3a6b4210',
 69760: '795ee432a5436b8ca55a7d62c69a11ca2b5c5a9a',
 70112: '6bf9fb62e894ce95c3b76b7c33b0575af4a783eb',
 72256: 'e40026f073a01e7c84cd173ae481119238821da1',
 75136: '13b656f26f4a859c4208c9dc8bda7b3f2be1401a',
 76224: '4f440810f7fc4f81cbc7381e7bc1dc3bea23eda0',
 76512: '8fe0f2dc9721a2ee98c46ede8a039218eef8e598',
 80224: '1373ff350722dd5a689fa5eaccdfbc83639d7276',
 80288: 'f0c89e99e6d88cb176d35c6898ac091be8c4ecf6',
 83072: '3551ac6027debab5a3be5722c810c40588040452',
 89216: '1fffbefc434ac13574438468dcd6c864c5cca3cb',
 89248: '2f16ff614fa998e14ef4b2312cb708174facddf7',
 89568: '6815957b6e8156aadb15a3bf96f3458b6ec2533f',
 90528: '8c2aa78591de12551bc5747932845a2effbaaf6b',
 96832: 'd5663e544b4dbc3ec15833673c696a3699a98954',
 99616: '96d50e4af360585a6bfe2d8d4636007d0b03cb89',
 99648: '1f745f40093f610ce81824c986691b0569e36304',
 100480: 'fe0f52461dedffdc7b777bdd8a79d7d87a90f055',
 102080: '1ec8d9d406662635921ba6ee7b8f6e4c788945c7',
 102112: 'ceb838988d5f4c167dcc0e73a4d7bf392423fa9c',
 102656: '8f76f79669d1afbf67e5043eb5f547c590ed3265',
 102688: '6ddb32612a48836d2cc7ecfd518c5dc363c9eb54',
 103616: 'e5e345787e7506c9b6cf73bf43452f2f080fadbf',
 105952: 'b5a2c7b5e940f0c681b21459f3c18801ac34ff3f',
 107808: '66133c9f6dd5f4cf500e2a22eee5163e0b069f38',
 113536: '94523d4b48667c5182cf2e9f70ba1d9d9a4778f3',
 114656: '121c9caf867f40a8d5f89edfba9e2c855074d6a7',
 115008: '9b956a1189523a85e5421b1f5790208a838080b0',
 116256: 'c4bf0261dbec84ba513d85438a7051f4e4f4b1a9',
 117216: 'eaf4c074d7e708b44d310305eb6f39c5303d4e73',
 119424: '74450ff83ce507875a22ff49e373405f21117ac1',
 121376: '9c912f45b94653fed21964b5d492615dbc85bffb',
 121600: '3ae6f309304e581a84c030cbfdf7fe58df32bbd9',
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
    for r in links:
        p=int(r['passage'])
        requests[p//32*32].append((p,int(r['first_ordinal']),r['phrase'].split()))
    check(set(requests)==set(pins) and len(pins)==868,'Reader pack coverage')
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
    check((passages,tokens)==(27776,628480),'Reader pack totals')
    print(f"Checked {len(controls)} targets and {len(links)} linked phrases in {len(pins)} reader packs.")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.19 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    p.add_argument('--packs',type=Path,help='Local reader directory containing the numbered .json.gz files')
    args=vars(p.parse_args())
    packs=args.pop('packs')
    verify(**args)
    if packs:
        verify_packs(packs)
