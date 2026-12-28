"""Verify the frozen audit, compare an optional rebuild and export CSV or HTML."""
from publish import *
import base64

def verify(rebuilt=None,output=None,offline=None):
    pins=json.loads((HERE/'checksums.json').read_bytes())
    for name,sha in pins.items():check(digest((HERE/name).read_bytes())==sha,name)
    s=json.loads((HERE/'summary.json').read_bytes())
    raw=b''.join((HERE/f'lookup.json.gz.part{i:02}').read_bytes() for i in range(1,s['parts']+1))
    data=gzip.decompress(raw)
    panel=gzip.decompress((HERE/'reader.json.gz').read_bytes())
    check(digest(data)==s['lookup_sha256'] and digest(panel)==s['reader_sha256'],'Digests')
    book=json.loads(data);live=json.loads(panel)
    for field in ('summary','notes','source','release','work','readings'):check(book[field]==live[field],field)
    check(book['fields']==FIELDS and live['release']=='L03.41','Release')
    rows=list(export(book))
    by={t['ordinal']:t for t in rows}
    check(len(rows)==len(by)==14807 and list(by)==sorted(by),'Positions')
    check(live['ids']==[[t['ordinal'],t['rank'],t['variant'],t['rule']]for t in rows],'Panel')
    decisions=gzrows(HERE/'decisions.csv.gz')
    held=[];proposed=[];work=book['work']
    ranks=defaultdict(list)
    for t,c in zip(rows,decisions,strict=True):
        n=t['ordinal'];i=t['rank'];v=t['variant'];w=t['surface'];flags=t['flags'].split()
        ranks[i].append(t)
        check(n==int(c['ordinal']) and t['tier']==c['method'] and all(t[k]==c[k]for k in ('surface','lemma','root_or_key','pos','focus','flags','note','linked_ordinal')),n)
        check(t['parent_reason'] and t['note'] and t['previous_note'] and t['excerpt'].count('‹'+w+'›')==1,n)
        check(t['reader']==reader(work,t['passage'],n) and t['audit']==URL+'lisan-341.html?token='+str(n),n)
        check(t['earlier_audit']in [URL+f'lisan-3{j}.html?token={n}'for j in (38,39,40)],n)
        check((t['focus']=='proposal')==bool(v)==bool(t['lemma'])==(t['decision']=='Provisional'),n)
        check(bool(t['queued'])==('beyond'not in flags),n)
        check(('bracket'in flags)==(t['focus']=='bracket'),n)
        if v:
            check(v==str(n) and not 'bracket'in flags and all(all(x.split('@'))for x in live['readings'][v][1:]),n)
            check(len(set(x.count('@')for x in live['readings'][v][1:]))==1,n)
            proposed.append(t)
        else:
            check(not t['root_or_key'] and not t['pos'] and t['focus']in s['groups'],n)
            held.append(t)
        if t['peer']:
            peer=by[t['peer']]
            check(peer['surface']==w and peer['passage']!=t['passage'] and 'bracket' not in peer['flags'],n)
        check(('boundary'in flags)==(str(n)in book['boundaries']),n)
        check(('edge'in flags)==(str(n)in book['edges']),n)
        check(('link'in flags)==(str(n)in book['lexical'])==bool(t['linked_reader']),n)
        if t['linked_reader']:
            compare=book['lexical'][str(n)]
            check(int(t['linked_ordinal'])==compare['other_ordinal'] and t['linked_reader']==compare['reader'],n)
        check(('verse'in flags)==bool(t['reference_basis']),n)
    check(len(ranks)==len(live['summary'])==12428 and len(live['notes'])==14807,'Table size')
    for i,w,status,n,a,b in live['summary']:
        g=ranks[i]
        check(len(g)==n==a+b and a==sum(bool(t['variant'])for t in g) and all(t['surface']==w and t['prior_status']==status for t in g),i)
    check(len(proposed)==s['provisional']==len(live['readings']) and len(held)==s['remaining_blanks']==s['held'],'Split')
    check(s['original_gaps_proposed']==172415+len(proposed)==187222-len(held) and s['cumulative_selected']==s['original_gaps_proposed']+135,'Total')
    check(Counter(t['tier']for t in proposed)==s['methods'] and Counter(t['focus']for t in held)==s['groups'],'Reasons')
    check(Counter(x for t in rows for x in t['flags'].split())==s['flags'],'Flags')
    active=gzrows(HERE/'active-holds.csv.gz')
    for item,t in zip(active,held,strict=True):check(all(str(t[k])==item[k]for k in item),t['ordinal'])
    check({t['focus']:int(t['positions'])for t in read(HERE/'hold-groups.csv')}==s['groups'],'Hold groups')
    queue=gzrows(HERE/'next-queue.csv.gz')
    f=Counter(t['surface']for t in held)
    start={}
    for t in held:start.setdefault(t['surface'],t['ordinal'])
    check(len(f)==s['remaining_spellings'] and len({t['surface']for t in queue})==len(queue)==s['next_forms'],'Forms')
    for item in queue:
        w=item['surface']
        check(f[w]==int(item['frequency']) and start[w]==int(item['first_ordinal']),w)
    check(sum(int(t['frequency'])for t in queue)==10000,'Queue')
    check([t['surface']for t in queue[:100]]==[t['surface']for t in read(HERE/'next-100.csv')],'First 100')
    check(f.most_common(100)==[(t['surface'],int(t['frequency']))for t in read(HERE/'remaining-top-100.csv')],'Ranking')
    def target(n,t):
        check(t['reader']==reader(work,t['passage'],t['other_ordinal']) and '‹'+t['matched']+'›'in t['context'],n)
        check(t['surface']==by[n]['surface'] and n==t['ordinal'],n)
    flat=[]
    for z,best in book['pairs'].items():
        n=int(z);t=by[n];order=[]
        for j,item in enumerate([best]+book['alternatives'].get(z,[]),1):
            target(n,item)
            l=item['shared_left'].split();r=item['shared_right'].split()
            check(min(len(l),len(r))>=2 and item['choice']==j and t['passage']!=item['passage'],n)
            check(t['left'].split()[-len(l):]==l and t['right'].split()[:len(r)]==r,n)
            check(item['same']==(item['matched']==t['surface']),n)
            order.append((len(l)+len(r),min(len(l),len(r)),t['article']!=item['article'],-item['other_ordinal']))
            flat.append(item)
        check(order==sorted(order,reverse=True),n)
    check(len(flat)==s['all_matches'] and len(book['pairs'])==s['pair_rows'],'Parallels')
    for key in ('edges','boundaries','lexical'):
        for z,item in book[key].items():
            n=int(z);target(n,item)
            if key=='lexical':
                check(item['other_ordinal']not in by,n)
                continue
            check(item['passage']!=by[n]['passage'],n)
            m=item['left']+item['right']
            if key=='edges':check(m>=5 and min(item['left'],item['right'])<2,n)
            else:check(m>=1 and len(item['matched'].split())==2 and item['matched'].replace(' ','')==item['surface'],n)
    check(set(book['boundaries'])=={t['ordinal']for t in read(HERE/'boundaries.csv')},'Boundaries')
    for n,lm in [(887859,'و@اِعْتَرَّ@ه'),(895095,'ب@سَفَوَان'),(2361781,'و@حذل@ه'),(1037525,'و@تِين'),(2888240,'و@تين'),(1372236,'ال@تَتَبَّعَ'),(1077643,'كَيِّس'),(2792182,'قَفَا@ك'),(2102416,'فَاتِحَة@ه'),(1682472,'ف@تَوَضَّأَ')]:
        check(by[n]['lemma']==lm,n)
    for n in (5209,754894,1370583,2168599,2290793,2353036,2343938,2801708):check(not by[n]['variant'],n)
    targeted=[t for t in rows if 'targeted'in t['flags'].split()]
    priority=[t for t in rows if t['tier']=='priority']
    check(len(priority)==200 and len({t['rank']for t in priority})==100 and len(targeted)==s['targeted'],'Individual notes')
    def unpack(p):return gzip.decompress(p.read_bytes())if p.name.endswith('.gz')else p.read_bytes()
    for name,records in [('recovered.csv.gz',proposed),('priority-review.csv.gz',priority),('reference-review.csv',[t for t in rows if t['reference_basis']]),
            ('all-matches.csv.gz',flat),('earlier-forms.csv.gz',list(book['lexical'].values())),('edge-matches.csv.gz',list(book['edges'].values())),
            ('openings.csv.gz',[item for group in book['openings'].values()for item in group]),('concordance.csv.gz',list(book['concordance'].values()))]:
        check(unpack(HERE/name)==table(records),name)
    if rebuilt:
        expected={k for k in pins if k.endswith(('.csv','.csv.gz')) and k not in ('decisions.csv.gz','text-packs.csv')}|{'reader.json.gz','summary.json'}
        check({p.name for p in rebuilt.iterdir()if p.is_file()and not p.name.startswith('lookup.')}==expected,'Rebuild inventory')
        for k in expected:check(unpack(rebuilt/k)==unpack(HERE/k),k)
        check(gzip.decompress(b''.join(p.read_bytes()for p in sorted(rebuilt.glob('lookup.json.gz.part*'))))==data,'Rebuilt lookup')
    if output:
        tables={'all':rows,'proposed':proposed,'held':held,'targeted':targeted,
                'queued':[t for t in rows if t['queued']],'beyond':[t for t in rows if not t['queued']],
                'targeted-proposals':[t for t in targeted if t['variant']],
                'assisted-proposals':[t for t in proposed if 'targeted'not in t['flags'].split()]}
        output.mkdir(exist_ok=True,parents=True)
        for k,t in tables.items():
            with (output/f'{k}-{len(t)}.csv').open('xb')as f:f.write(table(t))
    if offline:
        site=HERE.parents[1]
        html=(site/'lisan-341.html').read_text('utf8')
        js=(site/'pages-lisan-341.js').read_text('utf8')
        tag='<script src="./pages-lisan-341.js?v=l03-41"></script>'
        check(html.count(tag)==1 and s['lookup_sha256']in js,'Browser version')
        inject='<script>window.offline341="'+base64.b64encode(raw).decode()+'";</script>\n<script>'+js+'</script>'
        html=html.replace('./analysis-lisan/L03.41/reference-review.csv','data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'reference-review.csv').read_bytes()).decode())
        with offline.open('xb')as f:f.write(html.replace(tag,inject).encode())
    print('Verified',len(rows),'distinct holds,',len(proposed),'proposals,',len(held),'still open,',len(targeted),'targeted decisions.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('export','offline','rebuilt'):p.add_argument('--'+arg,type=Path,dest='output'if arg=='export'else arg)
    verify(**vars(p.parse_args()))

