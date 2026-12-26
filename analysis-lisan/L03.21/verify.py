"""Verify the L03.21 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1254,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=1900),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==105,'Heading totals')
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
    check([n for n,r in by_id.items() if r['parallel']=='55:48:1']==[2442727,2893446,2894093],'Full two-word citations')
    check([n for n,r in by_id.items() if r['reference_basis']=='gloss']==[139683,325717,2442739,2442743],'Four glosses')
    check(by_id[898677]['parallel']=='27:39:2' and by_id[898736]['reference_basis']=='excluded','Inflection example')
    check([by_id[n]['lemma'] for n in (148235,365977,607176)]==['ف@رُدَّ','ف@رَدَّ','فَرَدَ'],'Prefix and voice')
    check(Counter(r['pos'] for r in rows if r['surface']=='جمعنا')==
          {'f3l01':7,'ismtak@DMT':1,'f3l01@DMT':1},'Three functions of nā')
    check([by_id[n]['variant']for n in (2663823,2757348,2757208)]==['1812q','1812q',''],'Separate reports from lexical doublet')
    check({n for n,r in by_id.items() if r['parent_reason'] and r['variant']}==
          {1245915,2663823,2757348,1577719,2596364,2426600,908198},'New proposals for earlier holds')
    split=by_id[648716]
    check(not split['variant'] and not split['left'] and not split['right'] and split['previous_if_initial'].endswith(' آ')
          and split['next_if_final'].startswith('نت '),'Broken verse')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==866 and len(seen-selected)==388,'Decision totals')
    check(len(summary)==327 and len(report)==len(VOCAB)==206,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:227],(227,354,7,347)),('new',summary[227:],(100,900,859,41))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-1115-1087-1011-990-972-883-len(selected)==stats['remaining_blanks']==112120,'Blank coverage')
    check(stats['cumulative_added']==74371+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==7,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'L03.1':1,'short':2,'fragment':1,'verse':3,'gloss':4,'excluded':2},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==1,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Same':6,'Open':1},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==20,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1067 and stats['internal_links']==sum(map(len,full['support'].values()))==1874,'Internal links')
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
    examples={139679: '1901',
 139683: '1901s',
 139931: '',
 139985: '1901p',
 140020: '',
 140047: '',
 140568: '1902',
 141455: '1903',
 141456: '1904',
 141896: '1905',
 142476: '1906',
 142806: '1907',
 145171: '1908',
 147901: '1909',
 148235: '1910',
 149942: '1911',
 149974: '1911s',
 149992: '1911a',
 150008: '1911e',
 150125: '1911d',
 150129: '1911n',
 153636: '1912',
 165776: '1913',
 167596: '1914',
 168216: '1915',
 169778: '1916',
 171618: '1917',
 172016: '1918',
 172190: '1919',
 172538: '1920',
 175318: '1921',
 175646: '1921j',
 176273: '1922',
 184617: '1923b',
 184896: '1924',
 188789: '1925',
 188983: '1926',
 190237: '1927',
 192712: '',
 192811: '1929',
 193005: '1928',
 193080: '1928q',
 200039: '1930',
 200480: '1931',
 201629: '1932',
 203526: '1933',
 204245: '1934',
 205144: '1935',
 205426: '1936',
 206489: '1937',
 207580: '1938',
 209461: '1939',
 211300: '1940',
 211441: '1941m',
 212634: '1942',
 213859: '1943',
 215931: '1944',
 218155: '1945',
 220652: '',
 222126: '1947',
 222703: '1948',
 223010: '1949',
 226449: '1950a',
 226531: '1950',
 227376: '1951',
 229246: '1952',
 236667: '1953',
 236862: '1954',
 240208: '1955',
 242613: '1957',
 245907: '1958j',
 246040: '1958',
 246194: '',
 248873: '1959',
 251047: '1937t',
 251371: '1960i',
 252824: '1961',
 258983: '1962',
 261151: '1963',
 264184: '',
 264698: '1965',
 266156: '1923',
 267048: '1966',
 270097: '1967',
 272575: '1969',
 272589: '1969u',
 273010: '1970v',
 273361: '1928s',
 274975: '1971',
 275985: '1972a',
 276579: '1973',
 277402: '1974',
 278152: '1975',
 278248: '1976p',
 280134: '1938a',
 285061: '1977',
 285343: '1978p',
 285350: '1979',
 285897: '1980',
 286762: '1981s',
 287706: '1982',
 293457: '1983',
 294809: '1984',
 297965: '1985',
 299374: '1986',
 301575: '1987',
 307057: '1988',
 307085: '1989',
 307108: '1989l',
 307292: '1989s',
 309461: '1990b',
 311661: '1991',
 311736: '1992',
 312261: '1993',
 312439: '1957n',
 312729: '',
 312944: '',
 316434: '1990',
 319611: '1994',
 320424: '1995',
 323226: '',
 323441: '1996',
 325713: '1997',
 325717: '1997',
 325760: '1997q',
 326159: '1998',
 326752: '1999',
 328784: '2000',
 365977: '1910a',
 409264: '1910',
 417985: '1947d',
 433933: '1946',
 433941: '1965t',
 473948: '1936l',
 474144: '1936p',
 474153: '1936h',
 495921: '1960i',
 507932: '',
 524496: '1981',
 551653: '',
 551654: '',
 551655: '',
 555072: '1999s',
 555339: '',
 576938: '1960',
 592894: '1972',
 607176: '1910f',
 621497: '',
 622660: '',
 624542: '',
 648272: '1955m',
 648501: '1955z',
 667262: '',
 667291: '2000a',
 667450: '2000s',
 667458: '2000h',
 669143: '1978',
 669151: '1978',
 672998: '1960',
 683748: '',
 685809: '1927d',
 695107: '1949n',
 716144: '',
 757786: '1915j',
 767537: '1979g',
 789628: '1992k',
 792832: '1960',
 820890: '1978n',
 873027: '',
 878040: '1933a',
 898677: '1968',
 898736: '1968',
 908198: '1898r',
 919761: '1945l',
 920068: '1945y',
 921030: '1945f',
 921741: '1945e',
 922195: '1945p',
 931721: '',
 938987: '1978',
 966160: '1975b',
 969308: '',
 969400: '1974g',
 980005: '1914k',
 980949: '',
 993631: '',
 1037020: '1983f',
 1037029: '',
 1037033: '',
 1068781: '1964',
 1068955: '1964h',
 1069005: '',
 1098514: '1982a',
 1115404: '1902p',
 1117289: '1908s',
 1123072: '',
 1123076: '',
 1123104: '',
 1123109: '',
 1123123: '',
 1126664: '1935v',
 1168741: '1976',
 1175208: '1977n',
 1175343: '1993q',
 1175384: '1993b',
 1175468: '1993g',
 1206117: '',
 1245849: '1998v',
 1245860: '1998',
 1245869: '1998a',
 1245888: '1998',
 1245915: '1583r',
 1245957: '1998v',
 1246038: '1998v',
 1265483: '',
 1265484: '',
 1265499: '1918t',
 1279328: '1964a',
 1282577: '1998a',
 1335071: '1978',
 1347497: '1978',
 1360692: '1933i',
 1370583: '',
 1392011: '1943k',
 1405863: '1995s',
 1406823: '1904m',
 1427821: '1985p',
 1458413: '',
 1459902: '1988w',
 1459913: '1988p',
 1487035: '1910a',
 1532818: '1960',
 1547576: '',
 1570325: '1978',
 1574406: '1940w',
 1577719: '1842r',
 1644118: '1910a',
 1681255: '1937a',
 1681328: '',
 1695043: '1917o',
 1702590: '',
 1703253: '',
 1723579: '',
 1726779: '1947n',
 1832602: '',
 1833033: '',
 1833086: '',
 1833113: '1970',
 1837482: '1952m',
 1837759: '1952s',
 1848410: '1910',
 1849380: '1941',
 1918697: '1949j',
 1919811: '1911h',
 1969974: '1998v',
 1970748: '',
 1986088: '1948t',
 1991556: '1910',
 2084845: '1970w',
 2110121: '1927t',
 2158058: '',
 2200300: '',
 2237664: '1931j',
 2237839: '1931g',
 2238099: '1931p',
 2238133: '1931t',
 2265533: '1972d',
 2318287: '',
 2339729: '1960',
 2352402: '',
 2375492: '',
 2408872: '',
 2426600: '1891r',
 2442727: '1956',
 2442739: '1956',
 2442743: '1956',
 2449057: '',
 2452836: '',
 2499416: '',
 2512751: '',
 2584463: '1978',
 2596364: '1842r',
 2598364: '1934f',
 2606488: '',
 2619368: '1979j',
 2630672: '',
 2663823: '1812q',
 2673039: '1960',
 2724911: '',
 2734851: '1948p',
 2734887: '1948a',
 2734953: '1948s',
 2757348: '1812q',
 2766748: '1906q',
 2781249: '',
 2803774: '',
 2823824: '1996a',
 2883497: '1960m',
 2887074: '1910a',
 2893446: '1956',
 2894093: '1956'}
    unrestricted=[r['surface'] for r in read(HERE/'remaining-top-100.csv')]
    fresh=[r['surface'] for r in read(HERE/'next-100.csv')]
    check(unrestricted[85]=='صفر' and fresh==unrestricted[:85]+unrestricted[86:]+['والصفراء'],'Avoid counting older holds twice')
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
    prev=HERE.parent/'L03.20'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.20 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.20')
        for s,q in zip(summary[227:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-321.html').read_text('utf8')
        js=(site/'pages-lisan-321.js').read_text('utf8')
        tag='<script src="./pages-lisan-321.js?v=l03-21"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline321="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.21/citation-contexts.csv'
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
 5952: 'ea9de83d747442fbac764d6f2b18caf11c074aa9',
 6368: 'ba9ac3208ae73c2e75a8ebe7d2429b87bad26d2e',
 9632: 'a1dae079ede3f75c44d3f1b9dc95b1cceca8b9b2',
 17920: '3a92b6471a86aae68486fb4f3907b3d4a01b5a8c',
 19840: '5feebcd90b1cf98e8fda6e4976bdb80a4fa6cc2b',
 20832: 'a7cf6b2d5496362ac7d5bedcf969ef04b4638d95',
 21088: 'd7732a77cb770a324cd069eebd78174bce9baeaf',
 23456: '89df82c6094e9e187be9041db685b240e29b9a78',
 24640: '85ddc579f0e36ade889f9c5d58ecd0d08f317c1a',
 24672: 'd53504a912e137c6a9a52519aee4253b125b1263',
 24832: '5adb941d7474128826783e478342420bdfd7a35c',
 25376: '0081e33400ab37a34a21d2055bd55889d3dcaa86',
 29280: '00127b02d176216288e33fcbd97d140a2e4a53de',
 32704: '2ee58da37ea12bd3ba1744cd9c1ea0bba143f2a9',
 34464: 'f8a10f276c9d4f0402f397bda9891169fd0c06b5',
 35776: '9ae7a0c499ab558ddd158e055692f31431df2f75',
 36256: 'bb20cafc3a81f02795398456f1de7682c4cc0816',
 38464: '88b5e7d3342236856fc8ab8ae8457f0a23c8e7b9',
 40512: '3292b5266959cb939cfa717cda8507ef90463859',
 41728: '5d7148c021690102dc1776933906e54ee57dd00d',
 42304: 'e3a1b34e3b804c767b842550c2a7840befc55051',
 45376: 'f959d5aa57f1eb1de56292f6fa91e7282c1cb200',
 48704: '7aeaac407c6bf3156babdcca1ee2253d795a955e',
 51296: 'f5f5e9e608c0d92b8e6e07e318f254cbb9d24890',
 53312: '5efb977fda27146a6ae5392904c72df79a63c904',
 57152: '8fffb158117f89c4c706c740c67de83a569e01e3',
 57664: '3d1af5bddd198ba993c3e776d5855c1ea9cd7056',
 58208: 'a8c44d59c4023ad2975c7662ce09e304a0014c3d',
 58848: '62f636cd448e9f7d9b27508a2b105876758889b7',
 59424: '13b071c2cf373debcaff287356e91e0355687a71',
 59520: 'a553ff7874044584b2b5a06f572439a9371cdddc',
 69344: '1d405fd48ef003188af619fb70c13db4ed484818',
 69536: '426317ee0722e3515298713ab560acb1de2a210c',
 72256: 'e40026f073a01e7c84cd173ae481119238821da1',
 72608: '70c2d917dc573c7b991f43362e0e7f9293675078',
 73376: '765ce6b83fac6c880b4c37c9783415773ec9ddfd',
 73440: 'e55b54198faf2b44127ecbb404a10c452ff89d95',
 75136: '13b656f26f4a859c4208c9dc8bda7b3f2be1401a',
 76512: '8fe0f2dc9721a2ee98c46ede8a039218eef8e598',
 80288: 'f0c89e99e6d88cb176d35c6898ac091be8c4ecf6',
 88864: 'beb705c6bf78ebd4b1badce081be8ac89d5f235f',
 89216: '1fffbefc434ac13574438468dcd6c864c5cca3cb',
 89248: '2f16ff614fa998e14ef4b2312cb708174facddf7',
 89568: '6815957b6e8156aadb15a3bf96f3458b6ec2533f',
 90528: '8c2aa78591de12551bc5747932845a2effbaaf6b',
 92928: '5792364f5940ecfb340d0dc4db59c0be9d8fa19c',
 93024: '63e8d4f45677baa82fc65bc75e1adbe2e9d47614',
 93856: '8bf44177bae6a032c83a9b966843938c8616f252',
 96832: 'd5663e544b4dbc3ec15833673c696a3699a98954',
 98880: 'fe30c4d525575e7cd3cf539577ea5869cbfb7949',
 99040: '2327fe021494e7459ca71f08f3f542abe2937588',
 99616: '96d50e4af360585a6bfe2d8d4636007d0b03cb89',
 99648: '1f745f40093f610ce81824c986691b0569e36304',
 100480: 'fe0f52461dedffdc7b777bdd8a79d7d87a90f055',
 102080: '1ec8d9d406662635921ba6ee7b8f6e4c788945c7',
 102112: 'ceb838988d5f4c167dcc0e73a4d7bf392423fa9c',
 102656: '8f76f79669d1afbf67e5043eb5f547c590ed3265',
 102976: '45fc4a5db928b3dddd76f129649cb85fcb06fc81',
 103616: 'e5e345787e7506c9b6cf73bf43452f2f080fadbf',
 105280: 'e37cee7817e2f4ffb935ea94490b64523223026a',
 105952: 'b5a2c7b5e940f0c681b21459f3c18801ac34ff3f',
 107136: '11436de972f9f2e0c87b8b71998e78cc6fcc5e06',
 107808: '66133c9f6dd5f4cf500e2a22eee5163e0b069f38',
 114656: '121c9caf867f40a8d5f89edfba9e2c855074d6a7',
 115008: '9b956a1189523a85e5421b1f5790208a838080b0',
 116256: 'c4bf0261dbec84ba513d85438a7051f4e4f4b1a9',
 116672: '63b1dcfd2bbdee6488b65d637fdb038f42603a0e',
 117216: 'eaf4c074d7e708b44d310305eb6f39c5303d4e73',
 119424: '74450ff83ce507875a22ff49e373405f21117ac1',
 121376: '9c912f45b94653fed21964b5d492615dbc85bffb',
 121408: '319fa4678ce4dd8974d34e77facb35a48d099423',
 121600: '3ae6f309304e581a84c030cbfdf7fe58df32bbd9',
 127264: '410aef63b8e9e42be9a3c458563028051dec165c',
 127904: 'f19aa4c2263790bffd0c024e1348572333257a3d',
 129216: 'ee5a0650ae4fe44da93b5202393f569ede29dc96',
 129248: '393085c226a3c208c0da302f336f8f0eb18063fe'}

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
    check(set(requests)==set(pins) and len(pins)==915,'Reader pack coverage')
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
    check((passages,tokens)==(29280,658587),'Reader pack totals')
    print(f"Checked {len(controls)} targets and {len(links)} linked phrases in {len(pins)} reader packs.")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.21 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    p.add_argument('--packs',type=Path,help='Local reader directory containing the numbered .json.gz files')
    args=vars(p.parse_args())
    packs=args.pop('packs')
    verify(**args)
    if packs:
        verify_packs(packs)
