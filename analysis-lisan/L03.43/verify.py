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
    check(book['fields']==FIELDS and live['release']=='L03.43','Release')
    rows=list(export(book))
    by={t['ordinal']:t for t in rows}
    check(len(rows)==len(by)==10000 and list(by)==sorted(by),'Positions')
    check(live['ids']==[[t['ordinal'],t['rank'],t['variant'],t['rule']]for t in rows],'Panel')
    decisions=gzrows(HERE/'decisions.csv.gz')
    held=[];proposed=[];work=book['work']
    ranks=defaultdict(list)
    for t,c in zip(rows,decisions,strict=True):
        n=t['ordinal'];i=t['rank'];v=t['variant'];w=t['surface'];flags=t['flags'].split()
        ranks[i].append(t)
        check(n==int(c['ordinal']) and t['tier']==c['method'] and all(t[k]==c[k]for k in ('surface','lemma','root_or_key','pos','focus','flags','note','linked_ordinal')),n)
        check(t['parent_reason'] and t['note'] and t['previous_note'] and t['excerpt'].count('‹'+w+'›')==1,n)
        check(t['reader']==reader(work,t['passage'],n) and t['audit']==URL+'lisan-343.html?token='+str(n),n)
        check(t['earlier_audit']in [URL+f'lisan-3{j}.html?token={n}'for j in (41,42)],n)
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
    check(len(ranks)==len(live['summary'])==8412 and len(live['notes'])==10000,'Table size')
    for i,w,status,n,a,b in live['summary']:
        g=ranks[i]
        check(len(g)==n==a+b and a==sum(bool(t['variant'])for t in g) and all(t['surface']==w and t['prior_status']==status for t in g),i)
    check(len(proposed)==s['provisional']==len(live['readings']) and len(held)==s['remaining_blanks']-s['outside']==s['held'],'Split')
    check(s['original_gaps_proposed']==176042+len(proposed)==187222-len(held)-s["outside"] and s['cumulative_selected']==s['original_gaps_proposed']+135,'Total')
    check(Counter(t['tier']for t in proposed)==s['methods'] and Counter(t['focus']for t in held)==s['groups'],'Reasons')
    check(Counter(x for t in rows for x in t['flags'].split())==s['flags'],'Flags')
    active=gzrows(HERE/'active-holds.csv.gz')
    outside=gzrows(HERE/'outside.csv.gz')
    current={t['ordinal']:t for t in held}
    inherited={int(t['ordinal']):t for t in outside}
    check(len(outside)==len(inherited)==s['outside']==1180 and not inherited.keys()&by.keys(),'Outside records')
    check(not {t['surface']for t in outside}&{t['surface']for t in rows},'Spelling overlap')
    check(len(active)==s['remaining_blanks']==len(held)+len(outside) and [int(t['ordinal'])for t in active]==sorted(current.keys()|inherited.keys()),'Latest decisions')
    for item in active:
        n=int(item['ordinal']);t=current.get(n)or inherited[n]
        check(all(str(t[k])==item[k]for k in item),n)
        check(item['audit']==URL+'lisan-'+('343'if n in current else '342')+'.html?token='+str(n),n)
    check({t['focus']:int(t['positions'])for t in read(HERE/'hold-groups.csv')}==s['groups'],'Hold groups')
    queue=gzrows(HERE/'next-queue.csv.gz')
    f=Counter(t['surface']for t in active)
    start={}
    for t in active:start.setdefault(t['surface'],int(t['ordinal']))
    check(len(f)==s['remaining_spellings'] and len({t['surface']for t in queue})==len(queue)==s['next_forms'],'Forms')
    for item in queue:
        w=item['surface']
        check(f[w]==int(item['frequency']) and start[w]==int(item['first_ordinal']),w)
    check({t['surface']for t in outside}<={t['surface']for t in queue},'Earlier holds')
    check(sum(int(t['frequency'])for t in queue)==s['next_total']==min(len(active),10000),'Queue')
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
    for n,lm in [(16854,'خَجَأَ@ها'),(17766,'قَفَدَ@ه'),(124160,'أَشْبَى@ه'),(313726,'حَدِيث'),(1526466,'حَدِيث'),(1904675,'حَدِيث@ي'),(11179,''),(754894,''),(1370583,''),(1952884,''),(1648409,''),(2207096,''),(2207095,'صلامة')]:
        check(by[n]['lemma']==lm,n)
    check(by[313726]['pos']=='adjective' and by[1904675]['pos']=='noun@DMT','Homograph')
    check(by[2761524]['pos']=='WAW@f3l01' and not by[2905326]['lemma'],'Illustration')
    check(Counter(t['earlier_audit'].split('/')[-1].split('?')[0]for t in rows)=={'lisan-341.html':2761,'lisan-342.html':7239},'Previous notes')
    from attest import eligible
    from contexts import variants
    for z,item in book['related'].items():
        n=int(z);t=by[n]
        target(n,item)
        check(t['passage']!=item['passage'] and t['surface']!=item['matched'],n)
        check(eligible(item['shared'],item['article']) and item['article']in item['headings'].split(),n)
        check((item['shared'],item['prefix'],item['suffix'])in variants(t['surface']),n)
        check((item['shared'],item['other_prefix'],item['other_suffix'])in variants(item['matched']),n)
        check(('attlocal'in t['flags'].split())==bool(item['local'])==(item['article']==t['article']),n)
        check(('multiple'in t['flags'].split())==(' 'in item['headings']),n)
        if t['tier']=='affix':check(item['article']in t['root_or_key'].split('@'),n)
    check(set(book['related'])=={str(t['ordinal'])for t in rows if 'attested'in t['flags'].split()},'Related positions')
    check(len(book['related'])==s['related_positions']==2414 and table(list(book['related'].values()))==gzip.decompress((HERE/'related.csv.gz').read_bytes()),'Related')
    check(all(t['queued']for t in rows)and not any(t['variant']and t['parallel']for t in rows),'Selection')
    for key in ('affix','transfer','targeted'):
        check(sum(key in t['flags'].split()for t in proposed)==(s['targeted_proposed']if key=='targeted'else s['flags'][key]),key)
    for t in proposed:check(sum(key in t['flags'].split()for key in ('targeted','transfer','affix'))==1,t['ordinal'])
    spans=read(HERE/'source-spans.csv')
    check({t['ordinal']:t for t in spans}==book['spans']and len(spans)==s['span_positions']==60,'Spans')
    for r in spans:
        n=int(r['ordinal']);t=by[n];seq=r['source'].split()
        check(t['surface']==r['surface']==seq[n-int(r['start'])]and len(seq)==int(r['end'])-int(r['start'])+1,n)
        check('span'in t['flags'].split() and t['note']==r['note'] and t['reader']==r['reader'],n)
        if r['kind']in ('join','split','echo','segment'):
            plain=lambda x:re.sub('[ً-ٰٟـ +«»]','',x)
            check(plain(r['reading'])==plain(r['source']),n)
    brackets=gzrows(HERE/'brackets.csv.gz')
    check(len(brackets)==29 and Counter(r['repeat']for r in brackets)==s['brackets'],'Brackets')
    check({int(r['ordinal'])for r in brackets}=={t['ordinal']for t in held if t['focus']=='bracket'},'Bracket order')
    for r in brackets:
        t=by[int(r['ordinal'])]
        check(t['excerpt']==r['excerpt'] and 'br_'+r['repeat']in t['flags'].split(),r['ordinal'])
    for z,item in book['cues'].items():
        n=int(z);t=by[n]
        target(n,item)
        check(n!=item['other_ordinal'] and 'cue'in t['flags'].split() and bool(item['local'])==('near'in t['flags'].split()),n)
        check(item['matched'].endswith(item['shared']),n)
    check(len(book['cues'])==s['cue_positions']==2513 and sum(t['local']for t in book['cues'].values())==s['cue_local'],'Contexts')
    check(table(list(book['cues'].values()))==gzip.decompress((HERE/'contexts.csv.gz').read_bytes()),'Context table')
    targeted=[t for t in rows if 'targeted'in t['flags'].split()]
    priority=[t for t in rows if t['tier']=='priority']
    check(len(priority)==100 and len({t['rank']for t in priority})==100 and len(targeted)==s['targeted'],'Individual notes')
    def unpack(p):return gzip.decompress(p.read_bytes())if p.name.endswith('.gz')else p.read_bytes()
    for name,records in [('recovered.csv.gz',proposed),('priority-review.csv.gz',priority),('reference-review.csv',[t for t in rows if t['reference_basis']]),
            ('all-matches.csv.gz',flat),('earlier-forms.csv.gz',list(book['lexical'].values())),('edge-matches.csv.gz',list(book['edges'].values())),
            ('openings.csv.gz',[item for group in book['openings'].values()for item in group]),('concordance.csv.gz',list(book['concordance'].values()))]:
        check(unpack(HERE/name)==table(records),name)
    if rebuilt:
        expected={k for k in pins if k.endswith(('.csv','.csv.gz')) and k not in ('decisions.csv.gz','text-packs.csv','source-spans.csv')}|{'reader.json.gz','summary.json'}
        check({p.name for p in rebuilt.iterdir()if p.is_file()and not p.name.startswith('lookup.')}==expected,'Rebuild inventory')
        for k in expected:check(unpack(rebuilt/k)==unpack(HERE/k),k)
        check(gzip.decompress(b''.join(p.read_bytes()for p in sorted(rebuilt.glob('lookup.json.gz.part*'))))==data,'Rebuilt lookup')
    if output:
        tables={'all':rows,'proposed':proposed,'held':held,'targeted':targeted,
                'priority':priority,'other-targeted':[t for t in targeted if t['tier']!='priority'],
                'forms':[t for t in proposed if 'transfer'in t['flags'].split()],
                'affixes':[t for t in proposed if 'affix'in t['flags'].split()],
                'targeted-proposals':[t for t in targeted if t['variant']],
                'assisted-proposals':[t for t in proposed if 'targeted'not in t['flags'].split()]}
        output.mkdir(exist_ok=True,parents=True)
        for k,t in tables.items():
            with (output/f'{k}-{len(t)}.csv').open('xb')as f:f.write(table(t))
    if offline:
        site=HERE.parents[1]
        html=(site/'lisan-343.html').read_text('utf8')
        js=(site/'pages-lisan-343.js').read_text('utf8')
        tag='<script src="./pages-lisan-343.js?v=l03-43"></script>'
        check(html.count(tag)==1 and s['lookup_sha256']in js,'Browser version')
        inject='<script>window.offline343="'+base64.b64encode(raw).decode()+'";</script>\n<script>'+js+'</script>'
        html=html.replace('./analysis-lisan/L03.43/reference-review.csv','data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'reference-review.csv').read_bytes()).decode())
        with offline.open('xb')as f:f.write(html.replace(tag,inject).encode())
    print('Verified',len(rows),'distinct holds,',len(proposed),'proposals,',len(held),'still open,',len(targeted),'targeted decisions.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for arg in ('export','offline','rebuilt'):p.add_argument('--'+arg,type=Path,dest='output'if arg=='export'else arg)
    verify(**vars(p.parse_args()))

