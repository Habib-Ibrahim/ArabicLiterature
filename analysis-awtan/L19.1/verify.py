"""Verify the frozen audit with Python 3.9+ using only the standard library."""
from pathlib import Path
import json,re,hashlib,gzip,csv,sys
from zipfile import ZipFile
from collections import Counter
if not __debug__:raise SystemExit('Run without -O')
root=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def rows(name):
 if name=='review.csv':
  with gzip.open(root/'review.csv.gz','rt',encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
 with (root/name).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def read(p):return json.loads((root/p).read_bytes())
def pack(p,k):
 b=gzip.decompress((root/p).read_bytes())
 assert sha(b)==source[k],p
 return json.loads(b)
for r in (root/'SHA256SUMS').read_text('ascii').splitlines():
 h,p=r.split('  ');assert Path(p).name==p and sha((root/p).read_bytes())==h,p
source=read('sources.json')
D=pack('audit.json.gz','audit_uncompressed')
panel=pack('reader.json.gz','reader_uncompressed')
W=D['words'];R={int(n):t for n,t in D['rows'].items()};stats=read('summary.json')
assert stats==D['stats'] and D['w']==source['work'] and len(W)==D['w']['token_count']
assert D['work']==panel['work']==stats['work']==D['w']['id']
assert D['source']==panel['source']==source['work']['source_sha256']
assert D['release']==panel['release']==stats['release']
assert D['version']==panel['version']==source['layer']
nxt=1
for start,end,t in D['passages']:
 assert start==nxt and re.findall('[ء-يٮ]+',t)==[x[0]for x in W[start-1:end]]
 nxt=end+1
assert nxt==len(W)+1
A=rows('review.csv')
assert len(A)==len(R)==len(set(int(r['ordinal'])for r in A))==stats['reviewed_positions']==len(panel['rows'])
assert Counter(q['s']for q in R.values())==stats['states']
for t,r in zip(A,panel['rows']):
 n=int(t['ordinal']);w,p,page,line,b,ln=W[n-1]
 e=R[n];z=e['z'];s=e['s']
 assert t['surface']==w and t['token_id']==D['work']+'.w'+str(n).zfill(8)
 assert t['state']==s and t['note_ar']==e['note'] and t['base']==' | '.join(x or '' for x in b)
 assert t['scan']==D['pdf']+'#page='+str(page+D['offset'])
 assert (z or ['','',''])==[t['lemma'],t['root'],t['pos']]
 assert r[:6]==[n,w,b,z,s,e['c']] and e['note'] in r[6] and r[7:9]==[page,D['line_map'].get(str(n),0) if n not in stats['anchor_only'] else 0] and str(r[8] or '')==t['print_line']
 if z:assert len(z)==3 and len(set(v.count('@')for v in z))==1
 if s=='supply':assert not b and z
 if s=='revise':assert b and z and b!=z
 if s=='keep':assert b==z
 if s in ('hold','bracket','extra','part','split'):assert not z
 if s=='split':assert len(e['parts'])==2 and all(len(k)==3 for k in e['parts'])
 if s in ('span','part'):
  x,y=map(int,e['grp'].split('–'))
  assert x<=n<=y and R[x]['s']=='span' and R[x]['z']
  assert all(R[q]['grp']==e['grp'] and R[q]['s']=='part' for q in range(x+1,y+1))
gaps={i+1 for i,t in enumerate(W)if not t[4]}
assert gaps=={int(t['ordinal'])for t in rows('gaps.csv')} and gaps<=R.keys()
assert len(gaps)==stats['baseline_gaps']
assert len(R)==stats['reviewed_positions']
assert list(R)==list(range(1,len(W)+1))
def ords(f):return [int(r['ordinal'])for r in rows(f+'.csv')]
assert ords('priority')==stats['priority']
assert ords('lam')==D['lam']
assert len(gaps)==sum(int(r['baseline_gap'])for r in A)
assert {n for n,e in R.items() if e['s']=='hold'}==set(stats['open'])
assert {n for n,e in R.items() if e.get('mode')in('conjecture','tentative')}==set(stats['qualified'])
assert sum(e['s']in('revise','supply','split')for e in R.values())==stats['new_token_analyses']
assert Counter(R[n]['s']for n in gaps)==stats['gaps_disposition']
assert set(ords('witness'))==set(map(int,D['collation']))
lines=rows('print-lines.csv');assert len(lines)==stats['print_lines']
seen=set();anchors=set();index=set()
for v in lines:
 pg,l=int(v['page']),int(v['line']);assert (pg,l)not in index
 index.add((pg,l))
 assert v['scan']==D['pdf']+'#page='+str(pg+D['offset'])
 ns=list(map(int,v['reader_ordinals'].split()))
 assert v['reader_first']==W[ns[0]-1][0] and v['reader_last']==W[ns[-1]-1][0],(pg,l,ns)
 for key,dest in [('reader_ordinals',seen),('anchor_ordinals',anchors)]:
  for n in map(int,v[key].split()):
   assert n not in seen|anchors and W[n-1][2]==pg and D['line_map'][str(n)]==l,(pg,l,n)
   dest.add(n)
assert sorted(anchors)==stats['anchor_only'] and seen|anchors==set(R)
assert len(seen)==stats['print_references']
assert sum(len(k['parts']) for k in R.values()if 'parts'in k)==2*stats['states'].get('split',0)
assert ords('priority')==stats['qualified'] and stats['open']==[4601]
assert ords('textual-notes')==[n for n,e in R.items() if e.get('read') or str(n) in D['collation']]
for r in rows('witness.csv'):
 n=int(r['ordinal'])
 assert r['printed']==D['collation'][str(n)]['printed'] and int(r['line'])==D['line_map'][str(n)]
 assert r['reader']==W[n-1][0]
 assert r['comment_ar']==R[n]['note']
assert D['key']=='awtan' and D['release']=='L19.1' and len(W)==5403 and D['work']=='openiti_09106f4123176601632b9832'
assert source['pdf']==D['pdf']=='https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf'
assert source['pdf_sha256']=='0f92c740da772e0a9cc6f4d9abd70b519944b31c2627746a272868ae0499c029' and source['evidence']['title_page']==107
assert source['parent']=='a13c33bac40d67601d84c6752a20941379b2784b' and D['version']=='AAW2-legacy' and source['phase'] is None
assert D['w']['author']=='0500Anonymous' and D['source']=='4c55a8f74c22830e2724e2d0d005bb24e30969fe846d37159ad14b63f28793d9'
assert len(gaps)==147 and stats['gaps_disposition']==dict(supply=147)
assert Counter(e['baseline']for e in R.values())==stats['baseline_sources']==dict(form=3345,preference=1911,gap=147)
assert Counter(R[n]['baseline_status']for n in gaps)==dict(ambiguous=14,unresolved_candidate=133)
assert len(D['passages'])==185 and stats['passages']==186 and source['evidence']['unindexed_passages'][0]['text']=='ms19'
assert stats['priority']==[235,547,1126,1341,2027,3391,3455,3955,4161,4601,5317,5319,5367]
assert ords('lam')==[i for i,w in enumerate(W,1) if w[0]in('لم','فلم','ولم')]
assert len(D['lam'])==40 and stats['lam']=={'negation':40}
assert all(R[n]['z'][2].endswith('hrfjzm') for n in D['lam'])
assert [n for s,t in D['sections']for n in range(s,t+1)]==list(R) and D['sections']==source['evidence']['sections'] and len(D['sections'])==19
assert len(lines)==568 and stats['contexts']==314 and len(rows('editorial.csv'))==len(D['editorial'])==5
assert not anchors and not stats['segment_heads'] and not stats['joined_positions']
assert stats['witness_word_count']==5406 and stats['word_analyses']==sum(bool(e['z'])for e in R.values())==5402
assert [r['bracket_extent'] for r in D['editorial']]==['[و]لولا','[لغيرها]','[و]الشمائل','[إلا]','[وهم غير]']
assert stats['bracketed']==[238,912,1316,2114,2945,2946]
for arow,brow in zip(rows('editorial.csv'),D['editorial']):
 assert arow=={k:str(t)for k,t in brow.items()}
 lo,hi=brow['start'],brow['end']
 assert brow['bracket_extent'].replace('[','').replace(']','')==' '.join(q[0]for q in W[lo-1:hi])
assert stats['print_differences']==[76,398,657,1301,1435,2976,3100,3140,3319,3449]
assert all((r['witness_status']=='variant')==(int(r['ordinal'])in stats['print_differences'])for r in A)
assert W[0][0]=='زينك' and W[-1][0]=='لها'
assert [r['word'] for r in rows('print-only.csv')]==D['insertion']['words']==['فإنما','طيب','سابور']
assert D['insertion']['after']==3140 and D['collation']['3140']['action']=='insert'
assert all((r['witness_status']=='bracket')==(int(r['ordinal'])in stats['bracketed']) for r in A)
assert Counter(e['revision'] for e in R.values()if e['s']=='revise')==stats['revision_types']
for n,e in R.items():
 assert A[n-1]['revision_type']==e.get('revision','')
 if e['s']=='revise':
  b=W[n-1][4];z=e['z']
  assert e['revision']==('tags' if b[2]!=z[2] else 'wasl' if b[0]!=z[0] and b[0].replace('إِ','اِ')==z[0] else 'lexical')
assert [n for l in lines for n in map(int,l['reader_ordinals'].split())]==[n for n in R if n not in anchors]
for pg in range(109,148):
 assert sorted(k for p,k in index if p==pg)==list(range(1,1+sum(p==pg for p,k in index)))
for group,lo,hi,x in [('L19.1',1,5403,147)]:
 v=stats['batches'][group]
 ns=list(range(lo,hi+1))
 assert v['words']==len(ns)==5403 and (v['start'],v['end'])==(lo,hi)
 assert ords('review')==ns==[n for n,e in R.items() if e['batch']==group]
 assert Counter(R[n]['s'] for n in ns)==v['states']
 assert len(gaps.intersection(ns))==v['gaps']==x and v['priorities']==len(set(ns)&set(ords('priority')))==13
 assert v['print_events']==sum(e['batch']==group for e in D['differences'])
 for n in ns:
  r=A[n-1];t=D['collation'].get(str(n),{})
  assert r['batch']==group and r['printed']==t.get('printed','') and r['print_action']==t.get('action','')
  assert r['witness_line']==str(D['line_map'][str(n)]) and int(r['page'])==W[n-1][2]
  assert int(r['passage'])==W[n-1][1] and int(r['openiti_line'])==W[n-1][5]
covered=[]
for r,x in zip(rows('differences.csv'),D['differences']):
 assert {k:str(t)for k,t in x.items()}==r
 ns=list(range(x['start'],x['end']+1))
 assert x['reader']==' '.join(W[n-1][0] for n in ns)
 assert x['printed']==('سابور ' if x['start']==3140 else '')+D['collation'][str(x['start'])]['printed']
 assert all(W[n-1][2]==x['page'] for n in ns)
 assert x['line']==D['line_map'][str(x['start'])] and x['end_line']==D['line_map'][str(x['end'])]
 covered.extend(ns)
assert covered==stats['print_differences']
assert Counter(v['kind']for v in D['differences'])==stats['print_kinds'] and len(covered)==10
assert len(rows('contexts.csv'))==stats['contexts']
nxt=1
for v in rows('contexts.csv'):
 l,h=int(v['start']),int(v['end'])
 assert nxt==l<=h and W[l-1][2]==W[h-1][2]==int(v['page'])
 for n in range(l,h+1):
  if 'phrase'in R[n]:assert R[n]['phrase']==[l,h]and R[n]['note']==v['context_ar']
 nxt=h+1
assert nxt==len(R)+1

for n,e in R.items():
 for v in ([e['z']] if e['z']else e.get('parts',[])):
  assert len(v)==3 and len(set(t.count('@') for t in v))==1 and set(v[2].split('@'))<=D['labels'].keys()
 assert A[n-1]['parts']=='' if not e.get('parts') else json.loads(A[n-1]['parts'])==e['parts']
name='Awtan'+'-Audit-'+D['release']
with ZipFile(root/(name+'.zip'))as z:
 assert z.namelist()==[name+'.html']
 body=z.read(name+'.html')
 assert gzip.decompress((root/'audit.json.gz').read_bytes()) in body
pairs=rows('parallels.csv')
import unicodedata
assert len(pairs)==len(D['parallels'])==stats['parallel_examples']==22
q=rows('quran-words.csv')
assert len(q)==stats['quran_words']==193 and len(set(v['q_token']for v in q))==191
assert [int(r['ordinal']) for r in q]==[n for x in D['parallels']for n in range(x['start'],x['end']+1)]
assert Counter(t['comparison']for t in q)==stats['quran_matches']
assert [int(r['ordinal']) for r in q if r['surface']!=r['q_surface']]==[1384,3381,3422,3602,3647,3820]
assert len(set(e['reference'] for e in pairs))==20
qid=source['quran']['metadata']['id']
for r,p in zip(pairs,D['parallels']):
 n=p['start']
 assert r=={k:str(t)for k,t in p.items()} and R[n]['parallel']==p
 assert p['quoted']==' '.join(w[0]for w in W[n-1:p['end']])
 assert p['line']==D['line_map'][str(n)] and p['page']==W[n-1][2]
 assert p['scan']==D['pdf']+'#page='+str(p['page']) and p['q_end']-p['q_start']==p['end']-n
for t in q:
 n=int(t['ordinal']);p=D['parallels'][int(t['number'])-1];o=p['q_start']+(([1,2,3,0][n-1382])if p['start']==1382 else n-p['start'])
 assert t=={k:str(v)for k,v in R[n]['quran'].items()}
 assert t['surface']==W[n-1][0] and p['q_text'].split()[o-p['q_start']]==t['q_surface']
 assert int(t['q_ordinal'])==o and t['reference']==p['reference']
 assert t['q_token']==qid+'.w'+str(o).zfill(8)
 assert t['q_link'].endswith('?work='+qid+'&passage='+str(p['passage'])+'&token='+t['q_token'])
 assert [t['proposed_'+k] for k in ('lemma','root','pos')]==R[n]['z']
 assert (t['comparison']=='exact')==all(unicodedata.normalize('NFC',t['q_'+k])==unicodedata.normalize('NFC',t['proposed_'+k])for k in ('lemma','root','pos'))
if len(sys.argv)>1:assert sha(Path(sys.argv[1]).read_bytes())==source['pdf_sha256']
print(D['release'],'OK',len(R),'positions,',len(lines),'lines,',len(gaps),'gaps,',len(ords('priority')),'for review')
