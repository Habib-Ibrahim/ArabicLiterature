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
assert not D['lam']
assert ords('older-gaps')==[n for n,e in R.items() if e.get('legacy')]
assert ords('older-gaps')==[int(r['ordinal'])for r in A if r['older_gap']=='1']
assert len(ords('older-gaps'))==stats['older_gaps']
assert len(gaps)==sum(int(r['v4_gap'])for r in A)
assert {n for n,e in R.items() if e['s']=='hold'}==set(stats['open'])
assert {n for n,e in R.items() if e.get('mode')in('conjecture','tentative')}==set(stats['qualified'])
assert sum(e['s']in('revise','supply','split')for e in R.values())==stats['new_token_analyses']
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
assert D['key']=='balagha' and D['release']=='L20.1' and len(W)==197 and D['work']=='openiti_cfcd201dbf8f845b9163efa5'
assert source['pdf']==D['pdf']=='https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf'
assert source['pdf_sha256']=='0f92c740da772e0a9cc6f4d9abd70b519944b31c2627746a272868ae0499c029' and source['evidence']['title_page']==149
assert source['parent']=='e611380183a603c25ea7593ed737d40617994519'
assert gaps=={173,175,185} and stats['gaps_disposition']==dict(supply=3)
assert ords('older-gaps')==[173,175,176,178,185]
assert [R[n]['z'][0]for n in sorted(gaps)]==['مُؤْذٍ','أَطْفَأَ','و@تَنَاهَى']
assert [R[n]['z'][2]for n in sorted(gaps)]==['adj4act','f3l04','WAW@f3l06']
assert source['overlay_positions']=={'20':'L02.3','147':'L02.3'}
assert all(R[int(n)]['s']=='keep' for n in source['overlay_positions'])
assert len(D['passages'])==12 and stats['passages']==13 and source['evidence']['unindexed_passages'][0]['text']=='ms1'
assert stats['priority']==[114,175] and stats['bracketed']==[174]
assert stats['tentative_print']==[175] and stats['tentative_syntax']==[114]
assert [n for s,t in source['evidence']['sections']for n in range(s,t+1)]==list(R)
assert [(d['start'],d['end'])for d in D['sections']]==[(1,129),(130,197)]
assert len(lines)==27 and stats['contexts']==47 and len(rows('editorial.csv'))==len(D['editorial'])==1
assert [int(r['start']) for r in lines]==[1,12,20,25,36,46,47,55,64,67,76,82,90,100,110,121,122,128,130,140,147,158,167,177,180,188,189]
assert not anchors and not stats['segment_heads'] and not stats['joined_positions']
assert stats['witness_word_count']==sum(bool(e['z'])for e in R.values())==197
ed=D['editorial'][0]
assert [ed[k] for k in ('start','end','page','line','bracket_extent','partial_first','partial_last')]==[174,174,152,12,'[و]كالثلج',1,1]
assert ed['bracket_extent'].replace('[','').replace(']','')==W[173][0]
assert R[174]['z']==['و@ك@ال@ثَلْج','و@ك@ال@ثلج','WAW@hrfgrr@ART@ismtak']
assert rows('editorial.csv')==[{k:str(t)for k,t in ed.items()}]
assert [(int(t['ordinal']),t['reader'],t['printed'],t['action'])for t in rows('witness.csv')]==[(175,'يطفىء','يطفئ','orthography_tentative')]
assert len(D['differences'])==len(rows('differences.csv'))==1
assert stats['substitutions']==[] and stats['split_positions']==[]
assert all((r['witness_status']=='variant')==(int(r['ordinal'])in stats['print_differences'])for r in A)
assert W[0][0]=='قال' and W[-1][0]=='بلاغة'
assert all(A[n-1]['span']=='' and r['z'] for n,r in R.items())
assert all((r['witness_status']=='bracket')==(int(r['ordinal'])in stats['bracketed']) for r in A)
assert [R[i]['z'][0]for i in [22,40,81,149,168,195]]==['فَضَلَ','فَضْل','حُكْم','أَفْرَطَ','أُفْرِطَ','عِيّ']
assert [R[i]['z'][2]for i in [69,114,192,187,188]]==['ismwsl','WAW@ismshrt','ismwsl','f3l10pas','WAW@f3l10pas']
assert stats['states']==dict(keep=134,revise=60,supply=3)
assert stats['candidate_matches']==Counter(v['candidate'] for v in R.values()if v.get('candidate'))
assert all(v['candidate']=='empty' for i,v in R.items() if i in gaps)
assert Counter(e['revision'] for e in R.values()if e['s']=='revise')==stats['revision_types']
for n,e in R.items():
 assert A[n-1]['revision_type']==e.get('revision','')
 if e['s']=='revise':
  b=W[n-1][4];z=e['z']
  assert e['revision']==('tags' if b[2]!=z[2] else 'wasl' if b[0]!=z[0] and b[0].replace('إِ','اِ')==z[0] else 'lexical')
assert [n for l in lines for n in map(int,l['reader_ordinals'].split())]==[n for n in R if n not in anchors]
for pg in range(151,153):
 assert sorted(k for p,k in index if p==pg)==list(range(1,1+sum(p==pg for p,k in index)))
for group,lo,hi,x in [('L20.1',1,197,3)]:
 v=stats['batches'][group]
 ns=list(range(lo,hi+1))
 assert v['words']==len(ns)==197 and (v['start'],v['end'])==(lo,hi)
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
assert Counter(v['kind']for v in D['differences'])==stats['print_kinds']==dict(orthography=1)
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
name='Balagha'+'-Audit-'+D['release']
with ZipFile(root/(name+'.zip'))as z:
 assert z.namelist()==[name+'.html']
 body=z.read(name+'.html')
 assert gzip.decompress((root/'audit.json.gz').read_bytes()) in body
for key,count in [('apparatus',10),('contrasts',8)]:
 entries=rows(key+'.csv')
 assert len(entries)==stats[key]==len(D[key])==count
 assert entries==[{k:str(v)for k,v in x.items()}for x in D[key]]
assert [(x['page'],x['footnote']) for x in D['apparatus']]==[(p,i)for p in (151,152) for i in range(1,6)]
assert [x['ordinal']for x in D['apparatus']]==[1,35,46,62,81,101,109,170,174,186]
for x in D['apparatus']:
 n=x['ordinal']
 assert x['scan']==A[n-1]['scan'] and x['page']==W[n-1][2]
 assert x['anchor']=='heading' if n==1 else x['text_ar']==R[n]['note']
for x in D['contrasts']:
 for k in ('a','b'):
  l,h,n=[x[p+'_'+k] for p in ('start','end','focus')]
  assert 1<=l<=n<=h<=len(W)
  assert re.sub('[ًٌٍَُِّْ]','',x['reading_'+k])==W[n-1][0]
  assert x['phrase_'+k]==' '.join(y[0]for y in W[l-1:h])
  assert x['link_'+k].endswith(D['file']+'?token='+str(n))
for n,e in R.items():
 for label,link in e.get('links',[]):
  k=int(link.split('=')[-1])
  assert W[k-1][0] in label and k!=n and link.endswith(D['file']+'?token='+str(k))
  assert any(q.endswith('?token='+str(n)) for s,q in R[k]['links'])
if len(sys.argv)>1:assert sha(Path(sys.argv[1]).read_bytes())==source['pdf_sha256']
print(D['release'],'OK',len(R),'positions,',len(lines),'lines,',len(gaps),'gaps,',len(ords('priority')),'for review')
