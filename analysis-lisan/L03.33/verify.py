"""Verify the frozen batch offline and optionally rebuild the reader and exports."""
from publish import *
import base64

def verify(rebuilt=None,output=None,offline=None):
    for name,sha in json.loads((HERE/'checksums.json').read_bytes()).items():
        check(digest((HERE/name).read_bytes())==sha,name)
    stats=json.loads((HERE/'summary.json').read_bytes())
    raw=b''.join((HERE/f'lookup.json.gz.part{i:02}').read_bytes() for i in range(1,stats['parts']+1))
    data=gzip.decompress(raw)
    check(digest(data)==stats['lookup_sha256'],'lookup')
    reader_raw=gzip.decompress((HERE/'reader.json.gz').read_bytes())
    check(digest(reader_raw)==stats['reader_sha256'],'panel')
    lookup=json.loads(data);panel=json.loads(reader_raw)
    for k in ('summary','readings','notes','release','work','source'):check(lookup[k]==panel[k],k)
    check(lookup['fields']==FIELDS,'Column order')
    rows=list(export(lookup))
    keyed={r['ordinal']:r for r in rows}
    check(len(rows)==len(keyed)==20000 and sorted(keyed)==list(keyed),'IDs')
    check(panel['ids']==[[t['ordinal'],t['rank'],t['variant'],t['rule']]for t in rows],'Panel assignments')
    vocab={};ranks={}
    for line in lines('vocabulary.txt'):
        code,i,w,l,k,t,tier,note=line.split('\t')
        vocab[code]=[w,l,k,t];ranks[code]=int(i)
        check(all(all(z.split('@'))for z in (l,k,t)) and len({z.count('@')for z in (l,k,t)})==1,code)
    check(vocab==panel['readings'] and set(vocab)=={r['variant']for r in rows if r['variant']},'Vocabulary')
    group=defaultdict(list)
    for r in rows:
        n,i,v=r['ordinal'],r['rank'],r['variant']
        check(r['note'] and r['excerpt'].count('‹'+r['surface']+'›')==1,n)
        check((i<=3100)==bool(r['parent_reason']),n)
        check((r['decision']=='Provisional')==bool(v)==bool(r['lemma']),n)
        if v:
            check(ranks[v]==i and not r['parent_reason'] and '[‹'+r['surface']+'›]'not in r['excerpt'],n)
        if r['peer']:
            peer=keyed[r['peer']]
            check(peer['rank']==i and peer['passage']!=r['passage'] and peer['surface']==r['surface'],n)
        if r['parallel']:
            check(r['ledger_lemma'] and r['ledger_pos'] and r['comparison'] in ('Same','Different','Open'),n)
            check((r['comparison']=='Open')==(not v),n)
            if v:check((r['comparison']=='Same')==all(r[u]==r[z] for u,z in [('ledger_lemma','lemma'),('ledger_root','root_or_key'),('ledger_pos','pos')]),n)
        else:check(not(r['comparison'] or r['ledger_lemma']),n)
        group[i].append(r)
    check(len(group)==4208,'All forms')
    for i,w,status,n,a,b in panel['summary']:
        g=group[i]
        check(len(g)==n==a+b and a==sum(bool(t['variant'])for t in g),i)
        check(all((r['surface'],r['prior_status'])==(w,status)for r in g),i)
    for line in lines('groups.txt'):
        i,*codes=line.split()
        check(codes==[t['variant']or t['rule'] if t['tier']!='context' else '?context' for t in group[int(i)]],i)
    for ordinal,piece in [(969617,'كُفُور'),(2550006,'كَفُور'),(313683,'هَدَمَ'),(2711621,'هُدِّمَ'),(566774,'سَوَاد'),(566796,'أَسْوَد'),(134419,'رُبِّيّ'),(134425,'رَبِّيّ')]:
        check(piece in keyed[ordinal]['lemma'],ordinal)
    check(keyed[2233463]['parallel']=='36:81:14' and keyed[2233463]['excluded_reference']=='15:86:5','Heading')
    check(all(not keyed[n]['variant']for n in (754894,1370583,184253,2374705)),'Holds')
    tables={'all':rows,'provisional':[r for r in rows if r['variant']],'held':[r for r in rows if not r['variant']],
            'revisited':[r for r in rows if r['parent_reason']],'new':[r for r in rows if not r['parent_reason']],
            'new-holds':[r for r in rows if not r['parent_reason']and not r['variant']]}
    check([len(t)for t in tables.values()]==[20000,17871,2129,590,19410,1539],'Counts')
    check(gzip.decompress((HERE/'held.csv.gz').read_bytes())==table(tables['held']),'Holds export')
    for name,key in [('reference-review','reference_basis'),('parallels','parallel')]:
        check((HERE/(name+'.csv')).read_bytes()==table([t for t in rows if t[key]]),key)
    check(stats['original_gaps_proposed']+stats['remaining_blanks']==187222,'Census')
    check(len(read(HERE/'text-packs.csv'))==4128,'Reader pack count')
    if rebuilt:
        for path in rebuilt.iterdir():
            if not path.is_file():continue
            if path.name.startswith('lookup.json.gz.part'):continue
            a,b=path.read_bytes(),(HERE/path.name).read_bytes()
            if path.name.endswith('.gz'):a,b=map(gzip.decompress,(a,b))
            check(a==b,path.name)
        more=sorted(rebuilt.glob('lookup.json.gz.part*'))
        check(gzip.decompress(b''.join(p.read_bytes()for p in more))==data,'Rebuilt lookup')
        check(all((rebuilt/f).is_file()for f in ['summary.json','reader.json.gz','held.csv.gz','reference-review.csv','coverage.csv','readings.csv','next-queue.csv.gz','next-100.csv','remaining-top-100.csv','parallels.csv']),'Incomplete rebuild')
    if output:
        output.mkdir(exist_ok=True,parents=True)
        for key,a in tables.items():
            with (output/f'{key}-{len(a)}.csv').open('xb') as f:f.write(table(a))
    if offline:
        site=HERE.parents[1]
        html=(site/'lisan-333.html').read_text('utf8')
        js=(site/'pages-lisan-333.js').read_text('utf8')
        tag='<script src="./pages-lisan-333.js?v=l03-33"></script>'
        check(html.count(tag)==1 and stats['lookup_sha256']in js,'Browser version')
        inject='<script>window.offline333="'+base64.b64encode(raw).decode()+'";</script>\n<script>'+js+'</script>'
        html=html.replace('./analysis-lisan/L03.33/reference-review.csv','data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'reference-review.csv').read_bytes()).decode())
        with offline.open('xb')as f:f.write(html.replace(tag,inject).encode())
    print('Verified 20,000 distinct gaps, 17,871 proposals, 2,129 holds and 146 parallels.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path)
    p.add_argument('--rebuilt',type=Path)
    verify(**vars(p.parse_args()))
