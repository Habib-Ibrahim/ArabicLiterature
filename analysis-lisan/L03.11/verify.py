"""Verify the L03.11 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1630,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=900),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==123,'Heading totals')
    check(any(r['ordinal']=='2463792' and '259047 ### $ لدن:' in r['headings_before'] for r in original),'Heading boundary')
    import io
    buf=io.StringIO(newline='')
    writer=csv.DictWriter(buf,fieldnames=list(original[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(original)
    check(digest(buf.getvalue().encode('utf-8-sig'))==CONTEXT,'Source contexts differ')
    if ledger:
        verify_ledger(original,ledger)
    rows=assess(original)
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==1428 and len(seen-selected)==202,'Decision totals')
    check(len(summary)==217 and len(report)==len(VOCAB)==249,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:117],(117,189,9,180)),('new',summary[117:],(100,1441,1419,22))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-len(selected)==stats['remaining_blanks']==122835,'Blank coverage')
    check(stats['cumulative_added']==63094+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==32,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'L03.1':8,'short':21,'fragment':2,'interrupted':1,'gloss':16,'excluded':2},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==2,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Same':16,'Different':14,'Open':2},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==4,'Brackets')
    check(stats['supported_positions']==len(full['support'])==758 and stats['internal_links']==sum(map(len,full['support'].values()))==868,'Internal links')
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
    examples={33381: '951',
 33398: '951',
 37146: '953b',
 40083: '956',
 55094: '958',
 57700: '960',
 69590: '963',
 74091: '',
 97614: '972',
 118220: '978i',
 118482: '978p',
 121772: '980',
 147913: '979p',
 167624: '990y',
 180843: '993q',
 180960: '993m',
 180993: '993n',
 221573: '999q',
 223941: '1000s',
 241984: '982s',
 305273: '999q',
 364121: '984s',
 365021: '906',
 387605: '912a',
 428118: '918n',
 437765: '999q',
 445120: '920',
 445240: '920l',
 445277: '920s',
 468051: '',
 552686: '925',
 570268: '927',
 589832: '984',
 598681: '912',
 606929: '',
 607212: '902b',
 671014: '999q',
 671125: '905q',
 690102: '919',
 691514: '951m',
 691542: '951',
 691560: '951',
 691576: '951',
 691635: '951',
 691659: '951',
 691868: '951p',
 713469: '',
 722790: '990',
 722848: '990y',
 723800: '',
 728000: '961',
 731932: '932b',
 732221: '932',
 763509: '1000j',
 819717: '921w',
 819761: '921',
 851200: '919n',
 852045: '',
 853791: '951',
 853841: '951',
 914300: '946p',
 950145: '996l',
 950204: '996h',
 950208: '996',
 952104: '961',
 980989: '',
 987740: '937',
 988011: '937s',
 988224: '937d',
 991541: '999q',
 992862: '918n',
 1025813: '',
 1107080: '911d',
 1125038: '957p',
 1147211: '905s',
 1182346: '960',
 1185835: '950',
 1185842: '950',
 1228918: '915h',
 1256102: '927a',
 1270781: '924q',
 1282325: '835r',
 1285785: '999',
 1316693: '965c',
 1370583: '',
 1381614: '943t',
 1381959: '943j',
 1394476: '',
 1411338: '',
 1421953: '973l',
 1457766: '950a',
 1513002: '923a',
 1522879: '967n',
 1549048: '987',
 1561433: '914d',
 1569184: '935a',
 1588912: '979',
 1634707: '813p',
 1635690: '991',
 1664296: '975g',
 1667378: '719l',
 1667452: '719l',
 1701670: '939r',
 1701901: '939p',
 1707956: '938w',
 1708322: '913s',
 1763833: '907v',
 1763890: '907s',
 1777576: '903n',
 1845259: '928p',
 1890864: '924q',
 1951718: '371',
 1974633: '912a',
 1988562: '950',
 2023589: '953a',
 2026336: '998p',
 2055523: '',
 2066582: '902n',
 2074321: '921p',
 2074664: '941r',
 2074752: '941n',
 2078468: '1000h',
 2092507: '989n',
 2092608: '989n',
 2109194: '',
 2122672: '918d',
 2122746: '918',
 2135786: '924q',
 2174242: '999q',
 2176387: '971',
 2176391: '971s',
 2193194: '935',
 2231004: '',
 2247576: '940b',
 2260546: '914',
 2282454: '961',
 2319324: '948',
 2319381: '961',
 2319391: '948',
 2319513: '948w',
 2324146: '956t',
 2325113: '939t',
 2325431: '956t',
 2325434: '956t',
 2325437: '956t',
 2334218: '258',
 2368807: '912',
 2368811: '912',
 2368974: '912',
 2369019: '912',
 2403675: '719l',
 2403874: '719l',
 2434131: '727w',
 2452222: '933b',
 2463792: '940a',
 2464350: '912',
 2464442: '940s',
 2464451: '940u',
 2464457: '940f',
 2623968: '917t',
 2647055: '925',
 2647077: '925r',
 2668507: '',
 2671420: '912',
 2671563: '912',
 2722942: '951s',
 2727303: '995',
 2727528: '926',
 2728170: '995v',
 2739296: '952t',
 2739402: '952y',
 2760692: '928',
 2817829: '912',
 2817886: '912',
 2892554: '950'}
    found={int(r['ordinal']):r['variant']for r in rows if int(r['ordinal'])in examples}
    check(examples==found,'Regression '+str(set(examples.items())-set(found.items())))
    controls=read(HERE/'controls.csv')
    check(len(controls)==len(examples) and {int(r['ordinal']):r['variant'] for r in controls}==examples,'Controls')
    actual={int(r['ordinal']):r for r in rows}
    for r in controls:
        at=actual[int(r['ordinal'])]
        check(all(r[k]==at[k] for k in ('surface','passage','variant','rule','decision','audit'))
              and int(r['text_pack'])==int(r['passage'])//32*32 and len(r['text_blob'])==40,'Witness '+r['ordinal'])
    prev=HERE.parent/'L03.10'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.10 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.10')
        for s,q in zip(summary[117:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-311.html').read_text('utf8')
        js=(site/'pages-lisan-311.js').read_text('utf8')
        tag='<script src="./pages-lisan-311.js?v=l03-11"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline311="'+data+'";</script>\n<script>'+js+'</script>'
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds and {len(examples)} controls.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.11 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    verify(**vars(p.parse_args()))
