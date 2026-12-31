"""Verify the frozen audit with Python 3.9+ using only the standard library."""
from pathlib import Path
import json,re,hashlib,gzip,csv,sys
from zipfile import ZipFile
from collections import Counter
if not __debug__:raise SystemExit('Run without -O')
root=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def rows(name):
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
assert len(gaps)==stats['phase_gaps']
assert len(R)==stats['reviewed_positions']
assert list(R)==list(range(1,len(W)+1))
def ords(f):return [int(r['ordinal'])for r in rows(f+'.csv')]
assert ords('priority')==stats['priority']
assert ords('lam')==D['lam']
assert ords('older-gaps')==[n for n,e in R.items() if e.get('legacy')]
assert ords('older-gaps')==[int(r['ordinal'])for r in A if r['older_gap']=='1']
assert len(ords('older-gaps'))==stats['older_gaps']
assert len(gaps)==sum(int(r['v4_gap'])for r in A)
assert {n for n,e in R.items() if e['s']=='hold'}==set(stats['open'])
assert {n for n,e in R.items() if e.get('mode')in('conjecture','tentative')}==set(stats['qualified'])
assert sum(e['s']in('revise','supply')for e in R.values())==stats['new_token_analyses']
assert Counter(R[n]['s']for n in gaps)==stats['gaps_disposition']
assert set(ords('witness'))==set(map(int,D['collation']))
assert sorted(n for n,v in R.items()if v.get('candidate'))==[n for n,e in R.items()if e['s'] in ('supply','revise')]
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
assert ords('priority')==stats['qualified'] and stats['open']==[]
assert ords('textual-notes')==[n for n,e in R.items() if e.get('read') or str(n) in D['collation']]
for r in rows('witness.csv'):
 n=int(r['ordinal'])
 assert r['printed']==D['collation'][str(n)]['printed'] and int(r['line'])==D['line_map'][str(n)]
 assert r['reader']==W[n-1][0]
 assert r['comment_ar']==R[n]['note']
assert D['key']=='jadd' and D['release']=='L17.1' and len(W)==960 and D['work']=='openiti_ac441288a6297ccd543af87e'
assert source['pdf']==D['pdf']=='https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf'
assert source['pdf_sha256']=='0f92c740da772e0a9cc6f4d9abd70b519944b31c2627746a272868ae0499c029' and source['evidence']['title_page']==81
assert source['parent']=='eee9ba9f80d70091b002c67f2f56e5bba2ee5082'
assert gaps=={9,22,60,321,327,354,594,603,626,703} and stats['gaps_disposition']==dict(supply=10)
assert len(ords('older-gaps'))==26 and gaps<=set(ords('older-gaps')) and set(source['overlay_positions'])=={'466','496'}
assert all(R[n]['s']=='keep' for n in (466,496))
assert len(D['passages'])==30 and stats['passages']==31 and source['evidence']['unindexed_passages'][0]['text']=='ms4'
assert stats['priority']==[600,788] and stats['bracketed']==[289,335,866,958]
assert ords('lam')==[i for i,w in enumerate(W,1) if w[0]in('لم','فلم','ولم')]
assert len(D['lam'])==19 and stats['lam']=={'question':2,'negation':17}
assert [n for n in D['lam'] if R[n]['z'][2].endswith('hrfgrr@ismstfh')]==[28,40]
assert all(R[n]['z'][2].endswith('hrfjzm') for n in D['lam'] if n not in (28,40))
assert [n for s,t in source['evidence']['sections']for n in range(s,t+1)]==list(R)
assert len(lines)==107 and stats['contexts']==81 and len(rows('editorial.csv'))==len(D['editorial'])==4
assert not anchors and not stats['segment_heads'] and not stats['joined_positions']
assert stats['witness_word_count']==sum(bool(e['z'])for e in R.values())==960
assert [r['bracket_extent'] for r in D['editorial']]==['[إلى]','[إهمال]','[جلد]','[نعمة]']
assert [(v['page'],v['line'])for v in D['editorial']]==[(85,6),(85,11),(90,10),(91,9)]
for arow,brow in zip(rows('editorial.csv'),D['editorial']):
 assert arow=={k:str(t)for k,t in brow.items()}
 lo,hi=brow['start'],brow['end']
 assert brow['bracket_extent']=='['+' '.join(q[0]for q in W[lo-1:hi])+']'
 assert (brow['page'],brow['line'],brow['end_line'])==(W[lo-1][2],D['line_map'][str(lo)],D['line_map'][str(hi)])
assert [n for v in D['editorial'] for n in range(v['start'],v['end']+1)]==stats['bracketed']
assert not stats['substitutions'] and not rows('differences.csv') and not D['differences'] and not rows('witness.csv')
assert len(rows('headings.csv'))==len(D['headings'])==stats['heading_differences']==1
h=D['headings'][0];assert h==source['evidence']['headings'][0]
assert rows('headings.csv')[0]=={k:str(t)for k,t in h.items()}
assert h['digital']=='فصل منه' and h['printed']=='فصل منها' and h['page']==84 and h['openiti']==D['origin']+'#L51'
assert R[668]['z'][2]=='hrfgrr@DMT' and R[884]['z'][2]=='WAW@hrfgrr@DMT'
assert [R[n]['z'][1] for n in [786,793,938,955,960]]==['ال@أمم','أمو@ي','بذل@ك','ال@ودد','ال@غني']
assert R[863]['z'][2]=='f3l04pas' and R[466]['z'][2]=='WAW@hrfgrr'
assert W[0][0]=='جعلت' and W[-1][0]=='المغني'
assert all(A[n-1]['span']=='' and r['z'] for n,r in R.items())
assert all((r['witness_status']=='bracket')==(int(r['ordinal'])in stats['bracketed']) for r in A)
assert Counter(e['revision'] for e in R.values()if e['s']=='revise')==stats['revision_types']
for n,e in R.items():
 assert A[n-1]['revision_type']==e.get('revision','')
 if e['s']=='revise':
  b=W[n-1][4];z=e['z']
  assert e['revision']==('tags' if b[2]!=z[2] else 'wasl' if b[0]!=z[0] and b[0].replace('إِ','اِ')==z[0] else 'lexical')
assert [n for l in lines for n in map(int,l['reader_ordinals'].split())]==[n for n in R if n not in anchors]
for pg in range(83,92):
 assert sorted(k for p,k in index if p==pg)==list(range(1,1+sum(p==pg for p,k in index)))
for group,lo,hi,x in [('L17.1',1,960,10)]:
 v=stats['batches'][group]
 ns=list(range(lo,hi+1))
 assert v['words']==len(ns)==960 and (v['start'],v['end'])==(lo,hi)
 assert ords('review')==ns==[n for n,e in R.items() if e['batch']==group]
 assert Counter(R[n]['s'] for n in ns)==v['states']
 assert len(gaps.intersection(ns))==v['gaps']==x and v['priorities']==len(set(ns)&set(ords('priority')))==2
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
 assert all(x['printed']==D['collation'][str(n)]['printed']for n in ns)
 assert all(W[n-1][2]==x['page'] for n in ns)
 assert x['line']==D['line_map'][str(x['start'])] and x['end_line']==D['line_map'][str(x['end'])]
 covered.extend(ns)
assert covered==stats['print_differences']
assert Counter(v['kind']for v in D['differences'])==stats['print_kinds']=={}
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
name='Jadd'+'-Audit-'+D['release']
with ZipFile(root/(name+'.zip'))as z:
 assert z.namelist()==[name+'.html']
 body=z.read(name+'.html')
 assert gzip.decompress((root/'audit.json.gz').read_bytes()) in body
pairs=rows('parallels.csv')
assert len(pairs)==len(D['parallels'])==stats['parallel_examples']==35
assert {int(v['section'])for v in pairs}==set(range(1,8))
assert [int(v['start']) for v in pairs if v['alternative_analysis']]==[109,299,448,519,600,658,928,939]
assert set(int(x['page_i']) for x in pairs)==set(source['parallel_edition']['pages'])
for r,p in zip(pairs,D['parallels']):
 n=p['start']
 assert r=={k:str(t)for k,t in p.items()} and R[n]['parallel']==p
 assert p['digital_iv']==' '.join(w[0]for w in W[n-1:p['end']])
 assert p['line_iv']==D['line_map'][str(n)] and p['page_iv']==W[n-1][2]
 assert p['scan_i']==source['parallel_edition']['pdf']+'#page='+str(p['page_i'])
 assert p['scan_iv']==D['pdf']+'#page='+str(p['page_iv'])
 assert all(p[k].startswith(source['parallel_edition']['openiti'][i]['url']+'#L') for i,k in enumerate(['bk7','bk16']))
 assert any(a<=n<=p['end']<=b and i==p['section']for i,(a,b) in enumerate(source['evidence']['sections'],1))
 if p['alternative_analysis']:
  vals=p['alternative_analysis'].split(' | ')
  assert len(vals)==3 and len(set(v.count('@')for v in vals))==1 and set(vals[-1].split('@'))<=D['labels'].keys()
if len(sys.argv)>2:assert sha(Path(sys.argv[2]).read_bytes())==source['parallel_edition']['pdf_sha256']
if len(sys.argv)>1:assert sha(Path(sys.argv[1]).read_bytes())==source['pdf_sha256']
print(D['release'],'OK',len(R),'positions,',len(lines),'lines,',len(gaps),'gaps,',len(ords('priority')),'for review')
