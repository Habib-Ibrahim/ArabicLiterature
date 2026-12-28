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
    check(len(rows)==len(keyed)==5000 and sorted(keyed)==list(keyed),'IDs')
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
        check(i>52411 and not r['parent_reason'] and not r['peer'],n)
        check((r['decision']=='Provisional')==bool(v)==bool(r['lemma']),n)
        if v:
            check(ranks[v]==i and (bool(r['parent_reason'])==(r['tier']=='recovered')) and '[‹'+r['surface']+'›]'not in r['excerpt'],n)
        if r['peer']:
            peer=keyed[r['peer']]
            check(peer['rank']==i and peer['passage']!=r['passage'] and peer['surface']==r['surface'],n)
        if r['parallel']:
            check(r['ledger_lemma'] and r['ledger_pos'] and r['comparison'] in ('Same','Different','Open','Canonical'),n)
            check((r['comparison']=='Open')==(not v),n)
            if v:check((r['comparison']=='Same')==all(r[u]==r[z] for u,z in [('ledger_lemma','lemma'),('ledger_root','root_or_key'),('ledger_pos','pos')]),n)
        else:check(not(r['comparison'] or r['ledger_lemma']),n)
        group[i].append(r)
    check(len(group)==5000,'All forms')
    for i,w,status,n,a,b in panel['summary']:
        g=group[i]
        check(len(g)==n==a+b and a==sum(bool(t['variant'])for t in g),i)
        check(all((r['surface'],r['prior_status'])==(w,status)for r in g),i)
    for line in lines('groups.txt'):
        i,*codes=line.split()
        check(codes==[t['variant']or ('?name' if t['tier']=='uncertain_name'else '?'+t['tier']) for t in group[int(i)]],i)
    check(set(group)==set(range(52412,57412)) and len({r['surface']for r in rows})==5000,'First 5000 spellings')
    check((rows[0]['ordinal'],rows[-1]['ordinal'])==(1811058,2203215),'Boundaries')
    for ordinal,piece in [(1811058,'اِلْتَطَخَ'),(1811091,'اِضْبَأَكَّ'),(1811093,'اِضْمَأَكَّ'),(1843071,'رُؤْيَا'),(2071343,'اِخْتَضَبَ'),(2126899,'اِجْلَخَمَّ'),(2173165,'مُرْزَئِمّ')]:
        check(piece in keyed[ordinal]['lemma'],ordinal)
    check(keyed[2115264]['parallel']=='6:154:9' and keyed[2115264]['excluded_reference']=='7:145:9','Alternative verse')
    candidates=read(HERE/'reference-candidates.csv')
    check(len(candidates)==8 and len({(a['ordinal'],a['ref']) for a in candidates})==8,'Reference candidates')
    check({(t['ordinal'],t['parallel'])for t in rows if t['parallel']}=={(int(c['ordinal']),c['ref'])for c in candidates if c['selected']=='1'},'Selected references')
    check([c['ref']for c in candidates if c['selected']=='0']==['7:145:9'],'Excluded verse')
    check({n for n,t in keyed.items()if t['reference_basis']in ('spelling','prefix')}==set(ALIGNED),'Alignments')
    check(set(map(int,lookup['articleForms']))==set(ART) and len(ART)==stats['article_forms'],'Article cases')
    check({r['ordinal']for r in rows if 'ام' in r['lemma'].split('@') and 'ART' in r['pos'].split('@')}==set(ART),'Mim article')
    check(table(list(lookup['articleForms'].values()))==(HERE/'article-forms.csv').read_bytes() and table(lookup['related'])==(HERE/'article-context.csv').read_bytes(),'Examples')
    check(all(t['ordinal']not in keyed for t in lookup['related']),'Context only')
    for n,t in lookup['articleForms'].items():
        check(t['target']==int(n) and keyed[int(n)]['surface']==t['surface'] and t['surface'].replace('ام','ال',1)==t['form'],n)
    for t in [*lookup['articleForms'].values(),*lookup['related']]:
        check(t['reader']==reader(panel['work'],t['passage'],t['ordinal']) and '‹'+t['form']+'›'in t['context'],t['ordinal'])
    for n,(ref,local,verse,d)in ALIGNED.items():
        t=keyed[n]
        check(t['parallel']==ref and t['surface']==local.split()[d] and t['q_length']==0 and local in t['reference_note'] and verse in t['reference_note'],n)
    for n,(basis,ref,note)in ADDITIONAL.items():
        t=keyed[n]
        check(t['reference_basis']==basis and t['excluded_reference']==ref and t['reference_note']==note and not t['parallel'],n)
    pairs=lookup['pairs']
    extras=lookup['alternatives']
    check(table(list(pairs.values()))==gzip.decompress((HERE/'passage-pairs.csv.gz').read_bytes()),'Passage pairs')
    check(len(pairs)==stats['pair_rows']==70 and sum(1-x['same'] for x in pairs.values())==stats['differing_pairs']==70,'Context count')
    check(set(extras).issubset(pairs) and len(extras)==stats['several']==26,'Alternative index')
    all_rows=[];differing=mixed=0
    for key,top in pairs.items():
        a=keyed[int(key)]
        matches=[top,*extras.get(key,[])]
        differing+=any(not x['same'] for x in matches)
        mixed+=len({x['same']for x in matches})>1
        check(len(matches)==len({t['other_ordinal'] for t in matches}),key)
        scores=[]
        for choice,x in enumerate(matches,1):
            check(all(a[f]==x[f] for f in ('surface','rank','ordinal')) and a['passage']!=x['passage'],key)
            check(x['reader']==reader(panel['work'],x['passage'],x['other_ordinal']) and x['candidates']==len(matches) and x['choice']==choice,key)
            l,r=x['shared_left'].split(),x['shared_right'].split()
            check(min(len(l),len(r))>=2 and a['left'].split()[-len(l):]==l and a['right'].split()[:len(r)]==r,key)
            check(x['same']==(a['surface']==x['matched']) and ' '.join(l+['‹'+x['matched']+'›']+r)in x['context'],key)
            scores.append((len(l)+len(r),min(len(l),len(r)),x['article']!=a['article'],-x['other_ordinal']))
        check(scores==sorted(scores,reverse=True),key)
        all_rows.extend(matches)
    check((differing,mixed)==(stats['any_different'],stats['mixed_matches'])==(70,0),'Centre comparison')
    check(len(all_rows)==stats['all_matches']==573 and stats['additional_matches']==len(all_rows)-len(pairs),'All pairs')
    check(table(all_rows)==gzip.decompress((HERE/'all-matches.csv.gz').read_bytes()),'All comparisons')
    kinds=lookup['classified']
    check(set(kinds)==set(pairs) and Counter(kinds.values())==stats['comparison_types']=={'passage':32,'analogy':19,'formula':19},'First match categories')
    check(kinds['2071343']=='passage' and pairs['2071343']['matched']=='وتقتال','Two readings')
    check(pairs['2173165']['other_ordinal']==2180916 and pairs['2180916']['other_ordinal']==2173165,'Reciprocal example')
    check(sum(v['candidates']==112 and kinds[n]=='formula' for n,v in pairs.items())==4,'Repetitive formula')
    check((HERE/'comparison-review.csv').read_bytes()==table([dict(category=kinds[n],note=keyed[int(n)]['note'],**v)for n,v in pairs.items()]),'Classification table')
    affixes={a['variant']:a for a in read(HERE/'affix-forms.csv')}
    check(len(affixes)==stats['affix_variants'] and set(affixes)=={t['variant']for t in rows if t['note'].startswith('اقتراح آلي بمقابلة')},'Affix links')
    for t in rows:
        if t['variant']in affixes:check(t['linked_reader']==affixes[t['variant']]['reader'],t['ordinal'])
    check(Counter(t['comparison']for t in rows if t['parallel'])==stats['comparisons'],'Parallel comparison')
    check(Counter(t['reference_basis']for t in rows if t['reference_basis'])==stats['roles'],'Roles')
    check(not any(t['variant'] and t['tier']=='prior' for t in rows),'Earlier holds')
    fresh=gzrows(HERE/'next-queue.csv.gz')
    check(len(fresh)==stats['next_forms'] and len({t['surface']for t in fresh})==len(fresh) and all(t['frequency']=='1'for t in fresh),'Next singletons')
    tail=gzrows(HERE/'unseen.csv.gz')
    check(fresh==tail[:5000] and len(fresh)==5000 and len(tail)==stats['unseen']==7156,'Unseen target count')
    check(len({int(t['first_ordinal']) for t in tail})==len(tail) and min(int(t['first_ordinal'])for t in tail)>max(keyed),'No overlap')
    check([r['surface']for r in read(HERE/'next-100.csv')]==[r['surface']for r in tail[:100]],'Next 100')
    check(stats['held_overall']==stats['previous_holds']+stats['held']==12280+stats['held'] and stats['remaining_blanks']==len(tail)+stats['held_overall'],'Carry forward')
    from concordance import bare
    openings=lookup['openings']
    comp=[t for matches in openings.values() for t in matches]
    check(table(comp)==gzip.decompress((HERE/'openings.csv.gz').read_bytes()),'Open comparisons')
    check(len(comp)==stats['opening_pairs']==len(set((t['rank'],t['line'])for t in comp)),'One row per rank and opening')
    check(len(openings)==stats['open_forms'],'Open spellings')
    unresolved=[t for t in rows if not t['variant'] and str(t['rank'])in openings]
    check(len(unresolved)==stats['open_rows'] and sum(bool(t['parent_reason'])for t in unresolved)==stats['open_previous'],'Open coverage')
    for key,entries in openings.items():
        check(any(not t['variant']for t in group[int(key)]),key)
        for t in entries:
            check(t['rank']==int(key) and group[int(key)][0]['surface']==t['surface'] and bare(t['surface'])==bare(t['matched']),key)
            check(t['context'].count('‹'+t['matched']+'›')==1 and t['url']==URL+'dictionary.html?line='+str(t['line']),key)
    refs=list(lookup['concordance'].values())
    check(len(refs)==stats['matched_forms'] and table(refs)==gzip.decompress((HERE/'concordance.csv.gz').read_bytes()),'Concordance table')
    for t in refs:
        g=group[t['rank']]
        check(t['surface']==g[0]['surface'] and bare(t['surface'])==bare(t['matched']) and t['ordinal']not in keyed,t['rank'])
        check(t['context'].count('‹'+t['matched']+'›')==1 and t['article'] in {r['root_or_key'].split('@')[-1-int(r['pos'].endswith('@DMT'))] for r in g if r['variant']},t['rank'])
    check(sum(len(group[t['rank']])for t in refs)==stats['matched_rows'],'Concordance count')
    check(set(t['variant']for t in read(HERE/'linked-forms.csv'))=={v['variant']for v in rows if v['tier']=='linked'},'Concordance')
    check(len(gzrows(HERE/'coverage.csv.gz'))==len(group) and len(gzrows(HERE/'readings.csv.gz'))==len(vocab),'Tables')
    check(len(lines('groups.txt'))==len(group) and Counter(r['tier']for r in rows)==stats['tiers'],'Groups')
    check(all(not keyed[n]['variant']for n in (2159476,1922600,1873716)),'Editorial holds')
    tables={'all':rows,'provisional':[r for r in rows if r['variant']],'held':[r for r in rows if not r['variant']]}
    check([len(t)for t in tables.values()]==[5000,stats['provisional'],stats['held']],'Counts')
    check(gzip.decompress((HERE/'held-new.csv.gz').read_bytes())==table(tables['held']),'Holds export')
    check(stats['original_gaps_proposed']==162786+stats['provisional'] and stats['cumulative_selected']==stats['original_gaps_proposed']+135,'Total proposals')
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
        check(all((rebuilt/f).is_file()for f in ['summary.json','reader.json.gz','held-new.csv.gz','unseen.csv.gz','article-context.csv','article-forms.csv','concordance.csv.gz','openings.csv.gz','reference-review.csv','coverage.csv.gz','readings.csv.gz','next-queue.csv.gz','next-100.csv','remaining-top-100.csv','parallels.csv','linked-forms.csv','comparison-review.csv','reference-candidates.csv','affix-forms.csv','passage-pairs.csv.gz','all-matches.csv.gz']),'Incomplete rebuild')
    if output:
        output.mkdir(exist_ok=True,parents=True)
        for key,a in tables.items():
            with (output/f'{key}-{len(a)}.csv').open('xb') as f:f.write(table(a))
    if offline:
        site=HERE.parents[1]
        html=(site/'lisan-339.html').read_text('utf8')
        js=(site/'pages-lisan-339.js').read_text('utf8')
        tag='<script src="./pages-lisan-339.js?v=l03-39"></script>'
        check(html.count(tag)==1 and stats['lookup_sha256']in js,'Browser version')
        inject='<script>window.offline339="'+base64.b64encode(raw).decode()+'";</script>\n<script>'+js+'</script>'
        html=html.replace('./analysis-lisan/L03.39/reference-review.csv','data:text/csv;charset=utf-8;base64,'+base64.b64encode((HERE/'reference-review.csv').read_bytes()).decode())
        with offline.open('xb')as f:f.write(html.replace(tag,inject).encode())
    print('Verified',len(rows),'distinct gaps,',stats['provisional'],'proposals,',stats['held'],'holds and',stats['parallels'],'parallels.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--export',type=Path,dest='output')
    p.add_argument('--offline',type=Path)
    p.add_argument('--rebuilt',type=Path)
    verify(**vars(p.parse_args()))
