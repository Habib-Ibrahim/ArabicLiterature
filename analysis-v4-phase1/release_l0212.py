"""Build the portable selection and audit using only the verified public repository."""
from pathlib import Path
import csv, io, json, zipfile, hashlib, collections, gzip
import l02, l0212
a=Path('..')
folder=Path('.')
archive=Path('/tmp/ArabicLiterature-v4-phase1-L02.12.zip')
delta=json.loads(Path('l02-v12.json').read_bytes())
prior=json.loads(Path('l02-v11.json').read_bytes())
cfg=json.loads(Path('manifest.json').read_bytes())
workmap={w['id']:w for w in json.loads((a/'catalogue.json').read_bytes())['works']}
paired=json.loads((a/'candidates-v4-manifest.json').read_bytes())['works']
names=cfg['works']
meta={k:cfg[k] for k in ('work_count','token_count','engine_revision')}
meta.update(version=delta['version'],base_archive_sha256=cfg['archive_sha256'],patch_file='l02-v12.json',
            patch_sha256=cfg['selection_patch']['sha256'],patch_counts=delta['totals'],works=[])
assert meta['patch_sha256']==l02.digest(Path('l02-v12.json').read_bytes())
assert prior['version']=='4.0-phase1+L02.11' and delta['version']==l0212.VERSION
def reading(d,i):
    v=d['selected'][i]
    return None if v<0 else d['analysis_table'][v]
def apply(entry,patch):
    wid=entry['id']
    data=l02.read_gz(folder/names[wid]['file'],names[wid]['sha256'])
    l02.check_base(wid,data,entry)
    if wid in patch['works']:
        l02.apply_work(data,patch['changes'],patch['works'][wid])
    return data
checks=collections.Counter()
with zipfile.ZipFile(archive,'x') as out:
    for wid,m in names.items():
        w=workmap[wid].copy()
        w.pop('passage_routes',None)
        older=apply(w,prior)
        updated=apply(w,delta)
        edits={n:delta['changes'][ix] for ix,ns in delta['works'].get(wid,[]) if delta['changes'][ix].get('layer')=='L02.12' for n in ns}
        for i in range(w['token_count']):
            b=reading(older,i)
            v=reading(updated,i)
            if b!=v:
                change=edits.pop(i+1)
                assert [b,v]==[change['before'],change['after']]
                checks['revised']+=1
        assert not edits
        payload=gzip.compress(l02.encode(updated),compresslevel=6,mtime=0)
        w.update(annotation_file='annotations/'+m['file'],annotation_sha256=l02.digest(payload),
                 unresolved_tokens=updated['selected'].count(-1))
        w['annotated_tokens']=w['token_count']-w['unresolved_tokens']
        checks['annotated']+=w['annotated_tokens']
        checks['total']+=w['token_count']
        out.writestr(zipfile.ZipInfo(w['annotation_file']),payload)
        meta['works'].append(w)
    assert checks==dict(revised=1010,annotated=27850122,total=28346234),checks
    meta.update(annotated_tokens=checks['annotated'],unresolved_tokens=checks['total']-checks['annotated'],
                coverage_pct=100*checks['annotated']/checks['total'])
    out.writestr(zipfile.ZipInfo('manifest.json'),l02.encode(meta))
    for f in ('l02-v12.json','l0212-review.json','L02.12.md'):
        if Path(f).is_file():out.writestr(zipfile.ZipInfo(f),Path(f).read_bytes())
    out.writestr(zipfile.ZipInfo('README.md'),"""# ArabicLiterature · AAW2 v4 Phase I · L02.12

Portable export built from the frozen public annotation files listed in the repository manifest and the cumulative L02.12 selection patch. The 333 works have 28,346,234 tokens and 27,850,122 selections. The readings are editorial hypotheses. This export contains annotations and source identifiers. For the underlying texts consult the OpenITI versions and attribution in each manifest entry.

Read manifest.json, then decompress the JSON file at each annotation_file. Token ordinals are one-based. The selected array uses zero-based indexes into the work's analysis_table of lemma, root and POS. The value -1 indicates an unresolved position. The @ sign separates segments. In l02-v12.json the groups in works point to entries in changes. Filter on the layer L02.12 to isolate this revision. See ranks_review and ranks_verses for evidence, ranks_labels for Arabic labels and ranks_reasons for the explanations.

Credit ArabicLiterature and OpenITI under CC BY-NC-SA 4.0 and cite the source versions in the manifest. Base dataset https://doi.org/10.5281/zenodo.25202793
Comparison with Quranic Arabic Corpus, morphology v0.4 © 2011 Kais Dukes · https://corpus.quran.com/
Revision notes https://github.com/Habib-Ibrahim/ArabicLiterature/blob/main/analysis-v4-phase1/L02.12.md
""".encode())
print('Verified positions',checks,l02.digest(archive.read_bytes()))
cur=zipfile.ZipFile(archive)
assert cur.testzip() is None
priorities={n:int(rank)for rank,ns in {"23":[49,52,1544,1742,2419,2422,3382,6097,7369,7619,7622,9638,9641,11043,11046,13116,13119,14925,14928,15023,15068,15091,15123,15131,15384,15422,16383,19126,19141,19329,19343,21854,26781,28440,28478,32000,32136,32399,32515,32718,46565,46749,51945,52003,55394,60180,65551],"24":[675,1245,7280,11472,15259,16766,17067,17626,20386,22125,26473,26717,27050,28655,28757,29126,31951,34523,41099,41746,41959,42119,42336,44277,44400,44819,44858,44871,50821,50956,50977,53675,53956,53973,57253,57549,57593,58364,58441,63853,64824,66013,67575,76726,77469],"25":[2561,3341,4850,5109,6742,7848,8715,13179,13534,13740,14831,15597,16435,16989,18735,19103,20815,25954,27284,27475,27836,34020,35590,35766,42351,44083,44357,45803,46801,49399,49597,54325,57200,57459,58086,58242,58291,58333,58552,61357,64376,64812,65680,73701],"26":[705,1802,2178,3545,3623,3710,3850,4321,4529,4626,5890,6026,8379,8383,9144,9667,9689,13505,13597,13720,13747,13789,14896,15055,15501,15715,15975,19120,20910,23010,23768,34161,48143,48437,66777,66933,67003,70394,70795,71001,71382,72283],"27":[1482,1498,1704,6470,7972,11486,15171,16326,16940,19369,27753,27995,31961,35963,37475,37597,38606,44702,44720,48561,50426,50616,51823,56038,56868,56876,58580,60792,62253,62691,63614,63619,63799,64259,64723,65108,67126,67154,68274,68543,71537],"28":[3560,3642,3885,4308,5822,6731,7157,7462,8415,8505,8608,8637,8924,10594,12104,12866,13870,14524,15048,15493,15623,18771,19734,20230,23584,23985,24052,25969,34580,43470,51044,51070,52846,53326,63115,66925,70032,71288,71478],"29":[3689,5024,7269,7345,7354,7842,7855,9456,10318,11362,11757,14574,14605,14647,15533,18172,18356,22010,24771,25319,26919,27177,39734,41177,41499,45911,48949,49269,61579,61946,66394,66972,70236,70246,70362,71462,71493,72565,74077],"30":[6327,15178,16323,16731,16790,16884,17034,18995,19822,19925,20366,20497,20846,20853,20918,20984,21368,21593,21599,22239,22249,22316,23529,27175,27266,27709,27729,28033,31960,42427,46615,46903,46910,47398,52372,61491,67151,68785,71739],"31":[499,7289,7296,15992,18025,18133,18335,18729,18845,29032,29050,31306,31422,32846,34601,35266,36664,42857,42927,42975,43948,45365,49152,51359,52607,53112,53252,53365,53602,61104,62348,64147,66628,68409,68868,77226,77228,77536],"32":[1276,1485,1707,1805,1916,6270,6819,7507,7512,8329,8980,9023,9099,9589,9623,11397,11409,11478,14941,22715,22795,24035,24266,25784,26438,33483,38464,40128,40209,43605,46369,50645,62447,65166,68864,71951,76030]}.items()for n in ns}
rankset=set(range(23,33))
mushaf=l0212.MUSHAF
def passages(w,idx=0):
    return l0212.passages(a,w)
def load(w):
    key=w['id']
    return None,l02.read_gz(a/'analysis-candidates-v4'/names[key]['file'],paired[key]['candidate_sha256'])
refmap={n:(j,[t for _,t in p['tokens']])for p in passages(meta['works'][0])for j,(n,t) in enumerate(p['tokens'])if t in {'أنزل','أفلا','على','واتقوا','جاءهم','يحب','لم','كذبوا','علم','عند'}}
def make(o,ps):
    return [o['analysis_table'][o['selected'][n-1]]for n in ps]
def url(key,index,n):
    return f'https://habib-ibrahim.github.io/ArabicLiterature/?work={key}&passage={index}&token={key}.w{n:08d}'
def checked(t):
    return "'"+t if isinstance(t,str)and t.lstrip().startswith(('=','+','@','-'))else t
buf=io.StringIO(newline='')
wr=csv.writer(buf,quoting=csv.QUOTE_ALL)
wr.writerow(['Decision','Scope','Author ID','Work','OpenITI version','Surface','QAC word reference(s)','QAC tag','Editorial role','Arabic function','Review group','Alternative analysis','Explanation','Context','L02.11 lemma','L02.11 root','L02.11 POS','L02.12 lemma','L02.12 root','L02.12 POS','Origin','Native candidate (1-based)','Candidate count','L02.6 priority rank','Ordinal','Token ID','Source line','Matched verse word count(s)','Reader','QAC link','Second QAC link','Third QAC link','Fourth QAC link','Fifth QAC link','Sources'])
seen=set()
for k,w in enumerate(meta['works']):
    wid=w['id']
    edits={n:delta['changes'][ix] for ix,ords in delta['works'].get(wid,[])if delta['changes'][ix].get('layer')=='L02.12' for n in ords}
    reviewed=set(map(int,delta['ranks_review'] if wid==mushaf else delta['ranks_verses'].get(wid,{})))
    assert set(edits)<=reviewed
    if not reviewed:continue
    f=w['annotation_file']
    olda=apply(w,prior)
    newa=json.loads(gzip.decompress(cur.read(f)))
    _,cand=load(w)
    for p in passages(w,k):
        toks=p['tokens']
        for j,(n,x) in enumerate(toks):
            if n not in reviewed:continue
            reviewed.remove(n)
            rule=edits.pop(n,None)
            before,after=make(olda,[n])[0],make(newa,[n])[0]
            if rule:
                assert x==rule['surface'] and before==rule['before'] and after==rule['after'] and before!=after
                origin=rule['origin']
            else:
                assert before==after
                origin='native'
            pid=cand['tokens'][n-1][0]
            pool=[cand['analysis_table'][i] for i in cand['candidate_pools'][pid]]
            assert pool.count(after)==int(origin=='native') and (wid,n)not in seen
            seen.add((wid,n))
            words=[t for _,t in toks]
            refs=[n] if wid==mushaf else delta['ranks_verses'][wid][str(n)]
            data=[delta['ranks_review'][str(q)]for q in refs]
            assert len({tuple(row[2:])for row in data})==1
            qrefs=[row[1] for row in data]
            lengths=[]
            for q in refs:
                idx,words0=refmap[q]
                assert idx<=j and words[j-idx:j-idx+len(words0)]==words0
                if wid!=mushaf:assert len(words0)>=8
                lengths.append(str(len(words0)))
            urls=['https://corpus.quran.com/wordmorphology.jsp?location=('+q+')' for q in qrefs]
            x0,ref,comp,role,basis,alt=data[0]
            assert x0==x and len(urls)<=5
            c=' '.join(('‹'+t+'›' if v==n else t) for v,t in toks[max(0,j-6):j+7])
            prio=priorities.get(n,'') if wid==mushaf else ''
            if prio:assert prio in rankset and rule
            label=delta['ranks_labels'][role]
            scope='Matched verse' if wid!=mushaf else 'Ten priorities' if prio else 'Additional review'
            if not rule:assert after in delta['ranks_retained'][x+'|'+role]
            fields=['Changed' if rule else 'Retained','Muṣḥaf' if wid==mushaf else 'Full verse match',w['author'],w['title'],w['source_version'],x,' | '.join('Q '+q for q in qrefs),comp,role,label,scope,delta['ranks_labels'].get(alt,''),delta['ranks_reasons'][basis],c,*before,*after,origin,pool.index(after)+1 if after in pool else "",len(pool),prio,n,f'{wid}.w{n:08d}',p['passage']['source_line'],' | '.join(lengths),url(wid,p['passage']['index'],n),*(urls+['']*(5-len(urls))),'ArabicLiterature and OpenITI (CC BY-NC-SA 4.0) · Comparison with Quranic Arabic Corpus, morphology v0.4 © 2011 Kais Dukes · https://corpus.quran.com/']
            wr.writerow(map(checked,fields))
            if not reviewed:break
        if not reviewed:break
    assert not edits and not reviewed
b=buf.getvalue().encode('utf-8-sig')
rr=list(csv.DictReader(io.StringIO(b.decode("utf-8-sig"))))
assert len(rr)==len(seen)==2747 and all(None not in row and None not in row.values()for row in rr)
assert len({r['Reader']for r in rr})==len(rr)
assert sum(bool(r['L02.6 priority rank'])for r in rr)==411
assert sum(r['Review group']=='Ten priorities' for r in rr)==411
assert sum(r['Fifth QAC link']!='' for r in rr)==1
assert sum(r['Second QAC link']!='' for r in rr)==17
assert sum(r['Origin']=='supplement' for r in rr)==67
assert sum(r['Decision']=='Changed'for r in rr)==1010
assert sum(r['Decision']=='Changed'and r['Scope']=='Muṣḥaf'for r in rr)==493
assert len({r['Token ID'].split('.w')[0] for r in rr if r['Decision']=='Changed'})==74
dst=archive.parent/'ArabicLiterature-L02.12-Audit.csv'
with dst.open('xb') as f:f.write(b)
print(len(b),hashlib.sha256(b).hexdigest(),collections.Counter(v['Editorial role']for v in rr))
