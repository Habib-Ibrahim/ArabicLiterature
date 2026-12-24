"""Verify the L03.2 package offline and regenerate the CSV exports."""
from publish import *
from rules import LETTERS

def verify(rebuilt=None,output=None,offline=None):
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
    check(full['fields']==META and len(full['rows'])==29292,'Rows')
    seen=set()
    original=[]
    prev=0
    for row in full['rows']:
        vals=dict(zip(META,row,strict=True))
        n=vals['ordinal']
        i,w,status,*_=full['summary'][vals['rank']-1]
        check(prev<n<=2908903 and 0<=vals['passage']<132076 and status in ('ambiguous','unresolved_candidate'),'Invalid row')
        prev=n
        seen.add(n)
        token=WORK+f'.w{n:08d}'
        original.append(dict(rank=str(i),ordinal=str(n),token=token,passage=str(vals['passage']),
            passage_line=str(vals['passage_line']),page=vals['page'],article=vals['article'],
            article_line=str(vals['article_line']),surface=w,prior_status=status,
            left=vals['left'],right=vals['right'],previous_if_initial=vals['previous_if_initial'],
            next_if_final=vals['next_if_final'],preceding_source_line_end=vals['preceding_source_line_end'],
            parallel=vals['parallel'],reader=SITE+f'?work={WORK}&passage='+str(vals['passage'])+'&token='+token))
    import io
    buf=io.StringIO(newline='')
    writer=csv.DictWriter(buf,fieldnames=list(original[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(original)
    check(digest(buf.getvalue().encode('utf-8-sig'))==CONTEXT,'Source contexts differ')
    rows=assess(original)
    summary,report,reader,full2=assemble(rows)
    check(encode(reader)==encode(payload['reader']) and encode(full2)==encode(full),'Replay failed')
    for path,table in [('coverage.csv',summary),('readings.csv',report)]:
        check([list(r.values())for r in read(HERE/path)]==[list(map(str,r))for r in table],path)
    selected={int(r['ordinal']) for r in rows if r['variant']}
    check(len(selected)==27370 and len(seen-selected)==1922,'Decision totals')
    check(len(summary)==100 and sum(x[5]==0 for x in summary)==49,'Form totals')
    check(len([r for r in rows if int(r['rank']) in LETTERS])==3558,'Letter forms')
    check(Counter(r['rule']for r in rows)==stats['rules'],'Rule totals')
    check(187222-9466-len(selected)==stats['remaining_blanks']==150386,'Blank coverage')
    check(stats['cumulative_added']==9601+len(selected),'Cumulative changes')
    check(sum(1 for r in rows if r['parallel'])==40,'Parallels')
    check(len(read(HERE/'source-links.csv'))==118,'Source links')
    for name,total in [('remaining-top-100',7912),('next-100',6989)]:
        queue=read(HERE/(name+'.csv'))
        check(len({q['surface']for q in queue})==100 and sum(int(q['frequency'])for q in queue)==total,'Queue '+name)
        if name=='next-100':
            check(not set(q['surface']for q in queue).intersection(x[1]for x in summary),'Repeated spelling')
    examples={1756835:'18b',1756848:'18',1756885:'18b',314025:'21a',1594758:'21',455132:'66m',
              314432:'',2402354:'',43233:'22n',224348:'21a',1288484:'94',17700:'94n',
              1288491:'',55969:'83',850420:'83c',18704:'69t',44414:'2',1542848:'2t',
              734973:'4a',2260370:'52b',2320159:'89b',2320176:'89p',2320217:'89',
              2541165:'41',217617:'65n',58754:'35',1662924:'35v',1370782:'6v',150744:'6',
              2496285:'',521184:'46a',1146257:'',563314:'',563552:'13t',1073968:'21'}
    found={int(r['ordinal']):r['variant']for r in rows if int(r['ordinal'])in examples}
    check(examples==found,'Regression '+str(set(examples.items())-set(found.items())))
    controls=read(HERE/'controls.csv')
    expected=examples|{6043:'1',8571:'2',2450:'3'}
    actual={int(r['ordinal']):r for r in rows}
    check(len(controls)==len(expected) and {int(r['ordinal']):r['variant'] for r in controls}==expected,'Controls')
    for r in controls:
        at=actual[int(r['ordinal'])]
        check(all(r[k]==at[k] for k in ('surface','passage','variant','rule','decision','audit'))
              and int(r['text_pack'])==int(r['passage'])//32*32 and len(r['text_blob'])==40,'Witness '+r['ordinal'])
    parent=HERE.parent/'L03.1'
    if (parent/'next-100.csv').is_file():
        check(digest((parent/'next-100.csv').read_bytes())==QUEUE,'Parent queue')
        for s,q in zip(summary,read(parent/'next-100.csv'),strict=True):
            check(s[1:4]==[q['surface'],q['legacy_status'],int(q['frequency'])],'Parent totals')
        old={r[0]for r in json.loads((parent/'hadith.json').read_bytes())['examples']}
        old.update(json.loads(r)['ordinal'] for r in (parent/'decisions.jsonl').read_bytes().splitlines())
        check(len(old)==9601 and seen.isdisjoint(old),'Overlap with L03.1')
    if output:
        export(rows,output)
    if offline:
        import base64
        site=HERE.parents[1]
        page=(site/'lisan-32.html').read_text('utf8')
        js=(site/'pages-lisan-32.js').read_text('utf8')
        tag='<script src="./pages-lisan-32.js?v=l03-2"></script>'
        check(page.count(tag)==1 and stats['lookup_sha256'] in js,'Different browser client')
        data=base64.b64encode((HERE/'lookup.json.gz').read_bytes()).decode()
        inline='<script>window.offline32="'+data+'";</script>\n<script>'+js+'</script>'
        with offline.open('xb') as f:
            f.write(page.replace(tag,inline).encode('utf8'))
    print(f'Verified {len(seen):,} positions, {len(selected):,} provisional readings, {len(seen-selected):,} holds and {len(controls)} controls.')

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--rebuilt',type=Path)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path,help='New HTML file for a local copy of the complete L03.2 viewer')
    verify(**vars(p.parse_args()))
