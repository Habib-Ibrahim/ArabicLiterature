"""Verify the L03.24 package offline and regenerate the CSV exports."""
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
    check(full['fields']==META and len(full['rows'])==1264,'Rows')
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
        check('‹'+w+'›' in vals['excerpt'] and bool(vals['parent_reason'])==(i<=2200),'Context '+token)
    check(stats['positions_with_headings']==sum(bool(r['headings_before'] or r['headings_after']) for r in original)==131,'Heading totals')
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
    check([n for n,r in by_id.items() if r['parallel']=='4:164:11']==[2273585],'Direct quotation')
    check([n for n,r in by_id.items() if r['reference_basis']=='reading']==[2729451] and not by_id[2729451]['variant'],'Open reading report')
    check(by_id[2273585]['comparison']=='Same' and by_id[2273585]['pos']=='WAW@f3l02','Verb in 4:164')
    def variants(word):
        return [r['variant'] for r in rows if r['surface']==word]
    check(variants('وكلم')==['2250','2250v','2250','2250','2250v','2250','2250','2250v'],'Collective and verb')
    check(variants('الخازباز')==['','','635r',''] and by_id[1905578]['pos']=='ART@ismhayw','Cat and ambiguous verse')
    check(variants('بريرة')==['2284']*3+['2284n','2284','2284','','2284'],'Fruit, name and unresolved verse')
    check(variants('بقرن')==['','2297r','2297','2297r','2297p','2297r','2297',''],'Two open cupping reports')
    check(variants('الأرنبة')==['','250r'] and variants('الأرينة')==['2268']*7+[''],'Variant spellings in parallel reports')
    check(variants('والخازباز')==['2251','2251p','2251p','2251','2251p','2251m','2251c','2251p'],'Two animal senses')
    check(all(r['pos']=='WAW@hrfgrr@ART@noun' for r in rows if r['surface']=='وبالحاء'),'Letter with clitics')
    check({n for n,r in by_id.items() if r['parent_reason'] and r['variant']}==
          {2326362,1905578,220652,1547576,481680},'New proposals for earlier holds')
    split=by_id[648716]
    check(not split['variant'] and not split['left'] and not split['right'] and split['previous_if_initial'].endswith(' آ')
          and split['next_if_final'].startswith('نت '),'Broken verse')
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==784 and len(seen-selected)==480,'Decision totals')
    check(len(summary)==379 and len(report)==len(VOCAB)==186,'Form and variant totals')
    check(sum(x[5]==0 for x in summary)==stats['complete_spellings'],'Form totals')
    for label,ss,expect in [('revisited',summary[:279],(279,464,5,459)),('new',summary[279:],(100,800,779,21))]:
        metrics=(len(ss),*(sum(x[i] for x in ss) for i in [3,4,5]))
        check(metrics==expect==tuple(stats['queues'][label].values()),'Subset '+label)
    check(187222-9466-27370-8462-4690-3170-2500-2145-1889-1721-1546-1428-1330-1275-1186-1115-1087-1011-990-972-883-866-865-827-len(selected)==stats['remaining_blanks']==109644,'Blank coverage')
    check(stats['cumulative_added']==76929+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==3,'Parallels')
    check(Counter(r['reference_basis'] for r in rows if r['reference_basis'])==stats['reference_review']==
          {'short':2,'fragment':1,'reading':1,'excluded':1},'Reference totals')
    check(sum(1 for r in rows if r['parallel'] and not r['variant'])==2,'Open parallels')
    check(Counter(r['comparison']for r in rows if r['parallel'])==stats['ledger_comparison']=={'Same':1,'Open':2},'Ledger comparison')
    check(sum('[‹'+r['surface']+'›]' in r['excerpt'] for r in rows)==stats['bracketed']==25,'Brackets')
    check(stats['supported_positions']==len(full['support'])==1152 and stats['internal_links']==sum(map(len,full['support'].values()))==2328,'Internal links')
    check(all(not r['variant'] for r in rows if '[‹'+r['surface']+'›]' in r['excerpt']),'Bracketed repeats')
    check(not any(r['comparison']=='Different' for r in rows),'Unexpected lexical difference')
    unlinked={n for n,r in by_id.items() if (not r['parent_reason'] or r['variant']) and str(n) not in full['support']}
    check(unlinked=={89227} and 'وبنو ‹جشيب›: بطن' in by_id[89227]['excerpt'],'Locally defined tribal name')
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
    examples={61174: '2201',
 62217: '2202',
 63621: '2203',
 64119: '2204',
 66980: '2205',
 68297: '2206t',
 70289: '2207',
 72075: '2208',
 76598: '2209',
 77293: '2210',
 77818: '2211',
 77843: '2211g',
 77870: '',
 77873: '',
 77968: '2212',
 78016: '2213',
 78534: '2214',
 79407: '2215',
 79420: '2216',
 79562: '2217',
 82324: '2218',
 84038: '2219',
 84626: '2220b',
 84704: '2221',
 84753: '2220',
 84834: '2220w',
 84990: '2222',
 85549: '2223',
 86237: '2224d',
 86772: '2225',
 87463: '2226',
 88989: '2227',
 89107: '2228',
 89187: '2227',
 89201: '2227',
 89203: '2227',
 89214: '2229',
 89227: '2227p',
 89515: '2206',
 90686: '2230',
 91594: '2226p',
 91671: '2231',
 91834: '2232',
 91993: '2233',
 93025: '2234',
 93623: '2235',
 94128: '2236',
 95262: '2237',
 98447: '2238',
 99148: '2239',
 99557: '2240',
 103213: '2241',
 107443: '2242',
 108057: '2243',
 110209: '2244',
 111205: '2245',
 111409: '2246',
 113665: '2247',
 114065: '2248',
 114221: '2248l',
 114295: '2248w',
 114307: '2248t',
 114868: '2249',
 115002: '2249h',
 115072: '',
 115074: '2249a',
 115147: '2249a',
 115164: '2249l',
 115371: '2250',
 116718: '2251',
 117813: '2252',
 118363: '2253',
 121343: '2254',
 121597: '2255',
 121678: '2256',
 121778: '2257',
 121780: '2258',
 123040: '2259',
 123415: '2260',
 124343: '2261',
 132122: '2262',
 133937: '2263',
 136136: '2264',
 136194: '',
 136269: '2264n',
 141817: '2265a',
 141945: '2265',
 142372: '',
 142401: '2252z',
 142546: '2265i',
 142548: '2265i',
 142768: '2265',
 143956: '2266',
 144213: '',
 144230: '2267',
 144273: '2268',
 144304: '2268',
 144338: '2268',
 147639: '2269',
 149343: '2270',
 150062: '2271',
 150737: '2272',
 150812: '2273',
 156737: '2274',
 158313: '2273k',
 159399: '2275',
 160353: '2276',
 163654: '2277',
 163851: '2278',
 164078: '2278a',
 164873: '2279',
 164986: '2280',
 165968: '2281',
 168612: '2282',
 169530: '2283',
 169784: '2284',
 170079: '2285',
 170916: '2286',
 174164: '2287',
 175325: '2288',
 175694: '2289',
 177984: '2290',
 178649: '2291',
 180389: '2292',
 180963: '2293',
 181374: '2294',
 182326: '2295',
 182843: '2296',
 182844: '',
 183531: '2298',
 184139: '2299',
 184235: '2300',
 215938: '',
 217435: '2271m',
 217534: '2271m',
 218131: '2271s',
 218139: '2271s',
 220652: '1946r',
 233046: '2284',
 233111: '2284',
 258566: '2269p',
 262193: '2300',
 262196: '2300',
 278910: '2207s',
 303064: '2201',
 312729: '',
 329932: '',
 329940: '',
 394567: '2289c',
 398559: '',
 398767: '2222l',
 415204: '2225p',
 481521: '',
 481522: '',
 481680: '2043r',
 481725: '',
 481860: '2276',
 481875: '2276',
 481886: '2276',
 482009: '2276a',
 482168: '',
 484330: '2300s',
 529081: '2292e',
 533058: '2251p',
 542150: '',
 547767: '2282g',
 548844: '2251p',
 551653: '',
 551654: '',
 551655: '',
 597727: '2255a',
 597825: '2255n',
 621497: '',
 624542: '',
 643562: '2276',
 666755: '2280b',
 666867: '2280n',
 698551: '2284n',
 712660: '2289',
 716144: '',
 718045: '2297r',
 722976: '2237v',
 754894: '',
 778586: '2284',
 816526: '2265',
 856967: '2250v',
 867649: '2218',
 873027: '',
 880537: '2271',
 887592: '2263s',
 904103: '2300n',
 939423: '2231b',
 957655: '2253b',
 968220: '2201b',
 980949: '',
 1008398: '2201',
 1010683: '2201',
 1010718: '2201',
 1014107: '2227',
 1026530: '2218',
 1035296: '2242f',
 1045699: '2297',
 1046263: '2251',
 1046286: '',
 1046342: '2251p',
 1046365: '2251m',
 1046495: '2251c',
 1050637: '2241p',
 1069129: '2294t',
 1069340: '2294w',
 1092986: '2291h',
 1093954: '2218',
 1099391: '2289c',
 1103692: '2247a',
 1123072: '',
 1123076: '',
 1123104: '',
 1123109: '',
 1123123: '',
 1124483: '2256m',
 1153300: '2297r',
 1193508: '2219e',
 1196349: '2289',
 1303303: '2293m',
 1303550: '2293r',
 1303671: '',
 1314527: '2284',
 1370583: '',
 1373789: '2228v',
 1382568: '2233t',
 1385790: '2300s',
 1401197: '',
 1437355: '',
 1463221: '2279w',
 1465634: '',
 1538668: '2291h',
 1547576: '1946p',
 1558956: '',
 1582672: '2291p',
 1599968: '2292n',
 1624772: '2291',
 1625291: '2297p',
 1739295: '2235n',
 1739512: '2235s',
 1739983: '2297r',
 1769183: '2292d',
 1772449: '2250',
 1870559: '2201',
 1885202: '2290v',
 1886415: '',
 1886425: '',
 1887687: '',
 1903266: '2249',
 1905578: '635r',
 2030857: '2224',
 2031066: '2224a',
 2107351: '2284',
 2118183: '2277a',
 2120359: '2265k',
 2121243: '2300s',
 2126906: '2249',
 2131921: '2300s',
 2141377: '2201',
 2147534: '2289',
 2162660: '2236a',
 2163133: '2236g',
 2163273: '2236p',
 2163284: '2236s',
 2186939: '2297',
 2195924: '2251p',
 2238489: '2286s',
 2262091: '2238s',
 2270947: '2271g',
 2273432: '2250',
 2273585: '2250v',
 2298945: '2250',
 2299149: '2250',
 2326347: '2268',
 2326351: '2268',
 2326362: '250r',
 2326370: '2268',
 2326411: '2268',
 2326454: '',
 2352402: '',
 2358210: '',
 2372168: '2285g',
 2408872: '',
 2425761: '',
 2448247: '',
 2449057: '',
 2452836: '',
 2512751: '',
 2606488: '',
 2620973: '2218',
 2620974: '',
 2621198: '2218',
 2621199: '',
 2630387: '2229s',
 2630672: '',
 2651847: '2271d',
 2680799: '2250v',
 2683365: '2227',
 2710945: '2289',
 2724719: '2227',
 2729451: '',
 2743858: '2289c',
 2777243: '2276',
 2803774: '',
 2819970: '2209p',
 2821532: '2246f',
 2901837: '2291p',
 2901850: '2291p',
 2901877: '2291p'}
    unrestricted=[r['surface'] for r in read(HERE/'remaining-top-100.csv')]
    fresh=[r['surface'] for r in read(HERE/'next-100.csv')]
    check(unrestricted[0]=='صفر' and fresh==unrestricted[1:]+['الرأل'],'Avoid counting older holds twice')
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
    prev=HERE.parent/'L03.23'
    if (prev/'reader.json.gz').is_file():
        data=json.loads(gzip.decompress((prev/'reader.json.gz').read_bytes()))
        check({(i,n)for n,i,k,_ in data['ids']if not k}=={(int(r['rank']),int(r['ordinal']))for r in rows if r['parent_reason']},'Missing L03.23 hold')
        check(seen.isdisjoint(n for n,_,k,_ in data['ids']if k),'Overlap with L03.23')
        for s,q in zip(summary[279:],read(prev/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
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
        page=(site/'lisan-324.html').read_text('utf8')
        js=(site/'pages-lisan-324.js').read_text('utf8')
        tag='<script src="./pages-lisan-324.js?v=l03-24"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline324="'+data+'";</script>\n<script>'+js+'</script>'
        csv_link='./analysis-lisan/L03.24/citation-contexts.csv'
        check(page.count(csv_link)==1,'Expected the citation table link')
        page=page.replace(csv_link,'data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'citation-contexts.csv').read_bytes()).decode())
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds, {len(examples)} fixed examples and {len(controls):,} witness records.')





# These packs contain supporting passages but no targets in this release.
EVIDENCE_PACKS={448: '75ba1a41713051b100bf511d4ddda2bcfd94c0d1',
 512: '5b1e5b67d68f5e5c2bcd7aed74570911d52c7ce8',
 1248: '935a4d84db28faed0d9141d6bd2aef55147df6e6',
 1472: '15cc3e32ac3a4b278a1899a63db7227bb100b469',
 2176: '488a7491cb0961f9e5eeea4670f11d3166d8ede4',
 2368: '545a8c9afc721d504ee21b91385dc1885fe287be',
 4896: 'a48ce7102ada6f981395768eb0123031e0bca74a',
 6368: 'ba9ac3208ae73c2e75a8ebe7d2429b87bad26d2e',
 11520: '4675071aab61bd337184bce9dd1010f1b93a65fe',
 17920: '3a92b6471a86aae68486fb4f3907b3d4a01b5a8c',
 18688: 'c1fb2c1b92196e19864ca6f1e4297fed6ec2bc11',
 19840: '5feebcd90b1cf98e8fda6e4976bdb80a4fa6cc2b',
 20832: 'a7cf6b2d5496362ac7d5bedcf969ef04b4638d95',
 21088: 'd7732a77cb770a324cd069eebd78174bce9baeaf',
 23456: '89df82c6094e9e187be9041db685b240e29b9a78',
 24640: '85ddc579f0e36ade889f9c5d58ecd0d08f317c1a',
 24832: '5adb941d7474128826783e478342420bdfd7a35c',
 25024: 'ae34a699d1c914a62cac06bb13f4e88123ad6178',
 25184: '6acf62c85897fbb6e2429b184e723bb759871778',
 25248: '3d187decb0ce6b25b41c0ce37bb61a2e342f225d',
 25376: '0081e33400ab37a34a21d2055bd55889d3dcaa86',
 28672: '336ff4f9fc541f17aa5b7969cc04d96908e6d49a',
 29280: '00127b02d176216288e33fcbd97d140a2e4a53de',
 32704: '2ee58da37ea12bd3ba1744cd9c1ea0bba143f2a9',
 34464: 'f8a10f276c9d4f0402f397bda9891169fd0c06b5',
 36256: 'bb20cafc3a81f02795398456f1de7682c4cc0816',
 38464: '88b5e7d3342236856fc8ab8ae8457f0a23c8e7b9',
 38496: 'c3b2592b93c362b9c16832111229f96f9c602fa1',
 40512: '3292b5266959cb939cfa717cda8507ef90463859',
 41728: '5d7148c021690102dc1776933906e54ee57dd00d',
 45376: 'f959d5aa57f1eb1de56292f6fa91e7282c1cb200',
 47360: '38d6ac734bdcb7f89274a221a364ef6ccc37a006',
 48704: '7aeaac407c6bf3156babdcca1ee2253d795a955e',
 48768: 'fb601b25d052f4cccaf8015a1c9db080be97b95f',
 48864: '6a714dddd71761772241d7445f9ed6ada347a576',
 49024: '938d912e49654252bb587306a1c75e83c2dba2e2',
 51296: 'f5f5e9e608c0d92b8e6e07e318f254cbb9d24890',
 53312: '5efb977fda27146a6ae5392904c72df79a63c904',
 55232: '558e2c93d1b8e48c42d9f007c7aee0875fd709ca',
 55424: '75893a9d08a87d820a4e4fdda37ea60445b000f9',
 57152: '8fffb158117f89c4c706c740c67de83a569e01e3',
 57664: '3d1af5bddd198ba993c3e776d5855c1ea9cd7056',
 58208: 'a8c44d59c4023ad2975c7662ce09e304a0014c3d',
 58848: '62f636cd448e9f7d9b27508a2b105876758889b7',
 59424: '13b071c2cf373debcaff287356e91e0355687a71',
 59520: 'a553ff7874044584b2b5a06f572439a9371cdddc',
 59552: 'c145823b5ed2f3ca323bdfbef79e55512378d7af',
 62368: '672cd730146725f52b42c196f601e383d55334f6',
 69536: '426317ee0722e3515298713ab560acb1de2a210c',
 70240: '9daf6c2d9c914baddcdb0e1091f2b3b70a622fc8',
 72256: 'e40026f073a01e7c84cd173ae481119238821da1',
 72320: '78f42c0487462bfdf65225b0b0d14e54f7ed5430',
 72608: '70c2d917dc573c7b991f43362e0e7f9293675078',
 75136: '13b656f26f4a859c4208c9dc8bda7b3f2be1401a',
 76224: '4f440810f7fc4f81cbc7381e7bc1dc3bea23eda0',
 76512: '8fe0f2dc9721a2ee98c46ede8a039218eef8e598',
 77696: '44a309163db9ccbd61175ae1860c68b513ee4254',
 80224: '1373ff350722dd5a689fa5eaccdfbc83639d7276',
 80288: 'f0c89e99e6d88cb176d35c6898ac091be8c4ecf6',
 83072: '3551ac6027debab5a3be5722c810c40588040452',
 86944: 'b6d188112824da1ed6c5539b198be64ce0a38852',
 89216: '1fffbefc434ac13574438468dcd6c864c5cca3cb',
 89568: '6815957b6e8156aadb15a3bf96f3458b6ec2533f',
 90528: '8c2aa78591de12551bc5747932845a2effbaaf6b',
 92928: '5792364f5940ecfb340d0dc4db59c0be9d8fa19c',
 93024: '63e8d4f45677baa82fc65bc75e1adbe2e9d47614',
 93856: '8bf44177bae6a032c83a9b966843938c8616f252',
 96032: 'e0e709d36441016554bf570ee3da656621b24d8e',
 96832: 'd5663e544b4dbc3ec15833673c696a3699a98954',
 98880: 'fe30c4d525575e7cd3cf539577ea5869cbfb7949',
 99040: '2327fe021494e7459ca71f08f3f542abe2937588',
 99616: '96d50e4af360585a6bfe2d8d4636007d0b03cb89',
 99648: '1f745f40093f610ce81824c986691b0569e36304',
 100480: 'fe0f52461dedffdc7b777bdd8a79d7d87a90f055',
 102080: '1ec8d9d406662635921ba6ee7b8f6e4c788945c7',
 102656: '8f76f79669d1afbf67e5043eb5f547c590ed3265',
 102688: '6ddb32612a48836d2cc7ecfd518c5dc363c9eb54',
 102752: '281e1a2fc76f8586dcff181075f086ed531dc429',
 103616: 'e5e345787e7506c9b6cf73bf43452f2f080fadbf',
 105280: 'e37cee7817e2f4ffb935ea94490b64523223026a',
 105952: 'b5a2c7b5e940f0c681b21459f3c18801ac34ff3f',
 107136: '11436de972f9f2e0c87b8b71998e78cc6fcc5e06',
 107808: '66133c9f6dd5f4cf500e2a22eee5163e0b069f38',
 108416: 'de838db5dca9ad3aaa4faa88a5a3d2199da37f1d',
 110656: '04e29f3d565a206cea9a1c461936638bddd7f4b3',
 112096: '291dce0878c5cfd5c626eab30878304cb7b8ace8',
 114432: '1dc60863eba651c2c9c52640cf1887f4e925b0c4',
 114656: '121c9caf867f40a8d5f89edfba9e2c855074d6a7',
 115008: '9b956a1189523a85e5421b1f5790208a838080b0',
 115680: '9675c0af02db469e0f6b44e3b2258f1a3beae2db',
 116256: 'c4bf0261dbec84ba513d85438a7051f4e4f4b1a9',
 116672: '63b1dcfd2bbdee6488b65d637fdb038f42603a0e',
 117216: 'eaf4c074d7e708b44d310305eb6f39c5303d4e73',
 119424: '74450ff83ce507875a22ff49e373405f21117ac1',
 121376: '9c912f45b94653fed21964b5d492615dbc85bffb',
 121408: '319fa4678ce4dd8974d34e77facb35a48d099423',
 121600: '3ae6f309304e581a84c030cbfdf7fe58df32bbd9',
 124384: '92bff5687a5a43c2b89165ad6f88fae3df571297',
 127264: '410aef63b8e9e42be9a3c458563028051dec165c',
 128416: '4a656846848f7b423b0f72e58fad8d702d60222e'}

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
    check(set(requests)==set(pins) and len(pins)==921,'Reader pack coverage')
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
    check((passages,tokens)==(29472,667366),'Reader pack totals')
    print(f"Checked {len(controls)} targets and {len(links)} linked phrases in {len(pins)} reader packs.")

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.24 viewer')
    p.add_argument('--ledger',type=Path,help='Optional L02.24 Lexical-77796.csv for short parallel verification')
    p.add_argument('--packs',type=Path,help='Local reader directory containing the numbered .json.gz files')
    args=vars(p.parse_args())
    packs=args.pop('packs')
    verify(**args)
    if packs:
        verify_packs(packs)
