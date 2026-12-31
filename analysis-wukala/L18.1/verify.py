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
assert D['key']=='wukala' and D['release']=='L18.1' and len(W)==1151 and D['work']=='openiti_52a3f1a5fdf0720c48bc0e40'
assert source['pdf']==D['pdf']=='https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf'
assert source['pdf_sha256']=='0f92c740da772e0a9cc6f4d9abd70b519944b31c2627746a272868ae0499c029' and source['evidence']['title_page']==93
assert source['parent']=='cd11acf2c5a4511b30382ef5b7035e11a8e9714e'
assert gaps=={69,148,276,344,404,559,582,940,947,985,1004,1010,1016,1019,1026,1039,1050,1089,1137}
assert stats['gaps_disposition']==dict(supply=18,split=1)
assert len(ords('older-gaps'))==37 and len(gaps.intersection(ords('older-gaps')))==17
assert set(map(int,source['overlay_positions']))=={356,468,718,725,905,969,281}
assert all(R[int(n)]['s']=='keep' for n in source['overlay_positions'])
assert len(D['passages'])==48 and stats['passages']==49 and source['evidence']['unindexed_passages'][0]['text']=='ms4'
assert stats['priority']==[449,1013,1114] and stats['bracketed']==list(range(477,495))+[828]
assert ords('lam')==[i for i,w in enumerate(W,1) if w[0]in('لم','فلم','ولم')]
assert len(D['lam'])==9 and stats['lam']=={'negation':9}
assert all(R[n]['z'][2].endswith('hrfjzm') for n in D['lam'])
assert [n for n in R if W[n-1][0] in ('لما','ولما')]==[48,56,63,469]
assert all(R[n]['z'][2]=='particle@hrfnaf' for n in (48,56,63))
assert R[469]['z'][2]=='WAW@hrfgrr@ismwsl'
assert [n for s,t in source['evidence']['sections']for n in range(s,t+1)]==list(R)
assert len(lines)==130 and stats['contexts']==121 and len(rows('editorial.csv'))==len(D['editorial'])==2
assert not anchors and not stats['segment_heads'] and not stats['joined_positions']
assert stats['witness_word_count']==sum(bool(e['z'])+len(e.get('parts',[]))for e in R.values())==1152
assert R[1137]['parts']==panel['rows'][1136][9]==[['لَا','لا','hrfnaf'],['اِحْتَشَمَ','حشم','f3l08']]
assert [r['bracket_extent'] for r in D['editorial']]==['[حين قال لرجل خاصم عنده رجلا فقال في بعض كلامه حسبي الله فقال النبي صلى الله عليه وسلم]','[وهذا]']
assert [(v['page'],v['line'],v['end_line']) for v in D['editorial']]==[(98,10,12),(102,10,10)]
for arow,brow in zip(rows('editorial.csv'),D['editorial']):
 assert arow=={k:str(t)for k,t in brow.items()}
 lo,hi=brow['start'],brow['end']
 assert brow['bracket_extent']=='['+' '.join(q[0]for q in W[lo-1:hi])+']'
 assert (brow['page'],brow['line'],brow['end_line'])==(W[lo-1][2],D['line_map'][str(lo)],D['line_map'][str(hi)])
assert [n for v in D['editorial'] for n in range(v['start'],v['end']+1)]==stats['bracketed']
assert [(int(t['ordinal']),t['reader'],t['printed'])for t in rows('witness.csv')]==[(148,'رشدأ','رشدا'),(345,'خطرك','خواطرك'),(404,'وتهزة','ونهزة'),(1137,'لايحتشم','لا يحتشم')]
assert len(D['differences'])==len(rows('differences.csv'))==4
assert stats['substitutions']==[148,345,404] and stats['split_positions']==[1137]
assert all((r['witness_status']=='variant')==(int(r['ordinal'])in stats['print_differences'])for r in A)
assert W[0][0]=='وفقك' and W[-1][0]=='غرفة'
assert all(A[n-1]['span']=='' and (r['z'] or r['parts']) for n,r in R.items())
assert [R[i]['z'][1] for i in [479,835,970,1069,1124]]==['ل@رجل','ال@ذنب','أمم','ال@رأس','ال@رجل']
assert all((r['witness_status']=='bracket')==(int(r['ordinal'])in stats['bracketed']) for r in A)
assert Counter(e['revision'] for e in R.values()if e['s']=='revise')==stats['revision_types']
for n,e in R.items():
 assert A[n-1]['revision_type']==e.get('revision','')
 if e['s']=='revise':
  b=W[n-1][4];z=e['z']
  assert e['revision']==('tags' if b[2]!=z[2] else 'wasl' if b[0]!=z[0] and b[0].replace('إِ','اِ')==z[0] else 'lexical')
assert [n for l in lines for n in map(int,l['reader_ordinals'].split())]==[n for n in R if n not in anchors]
for pg in range(95,106):
 assert sorted(k for p,k in index if p==pg)==list(range(1,1+sum(p==pg for p,k in index)))
for group,lo,hi,x in [('L18.1',1,1151,19)]:
 v=stats['batches'][group]
 ns=list(range(lo,hi+1))
 assert v['words']==len(ns)==1151 and (v['start'],v['end'])==(lo,hi)
 assert ords('review')==ns==[n for n,e in R.items() if e['batch']==group]
 assert Counter(R[n]['s'] for n in ns)==v['states']
 assert len(gaps.intersection(ns))==v['gaps']==x and v['priorities']==len(set(ns)&set(ords('priority')))==3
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
assert Counter(v['kind']for v in D['differences'])==stats['print_kinds']==dict(substitution=1,dotting=1,spacing=1,orthography=1)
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
name='Wukala'+'-Audit-'+D['release']
with ZipFile(root/(name+'.zip'))as z:
 assert z.namelist()==[name+'.html']
 body=z.read(name+'.html')
 assert gzip.decompress((root/'audit.json.gz').read_bytes()) in body
pairs=rows('parallels.csv')
import unicodedata
assert len(pairs)==len(D['parallels'])==stats['parallel_examples']==5
assert [(e['start'],e['end'],e['reference'],e['q_start'],e['passage'])for e in D['parallels']]==[(632,641,'4:34',10505,526),(643,649,'4:6',9780,498),(651,659,'4:6',9793,498),(670,676,'12:55',31085,1650),(684,692,'28:26',50242,3277)]
q=rows('quran-words.csv')
assert len(q)==stats['quran_words']==42 and len(set(v['q_token']for v in q))==42
assert [int(r['ordinal']) for r in q]==[n for x in D['parallels']for n in range(x['start'],x['end']+1)]
assert Counter(t['comparison']for t in q)==stats['quran_matches']=={'exact':40,'different_tag':2}
assert [int(r['ordinal']) for r in q if r['comparison']!='exact']==[657,676]
qid=source['quran']['metadata']['id']
for r,p in zip(pairs,D['parallels']):
 n=p['start']
 assert r=={k:str(t)for k,t in p.items()} and R[n]['parallel']==p
 assert p['quoted']==' '.join(w[0]for w in W[n-1:p['end']])
 assert p['line']==D['line_map'][str(n)] and p['page']==W[n-1][2]==101
 assert p['scan']==D['pdf']+'#page=101' and p['q_end']-p['q_start']==p['end']-n
for t in q:
 n=int(t['ordinal']);p=D['parallels'][int(t['number'])-1];o=p['q_start']+n-p['start']
 assert t=={k:str(v)for k,v in R[n]['quran'].items()}
 assert t['surface']==W[n-1][0]==t['q_surface']
 assert int(t['q_ordinal'])==o and t['reference']==p['reference']
 assert t['q_token']==qid+'.w'+str(o).zfill(8)
 assert t['q_link'].endswith('?work='+qid+'&passage='+str(p['passage'])+'&token='+t['q_token'])
 assert [t['proposed_'+k] for k in ('lemma','root','pos')]==R[n]['z']
 assert (t['comparison']=='exact')==all(unicodedata.normalize('NFC',t['q_'+k])==unicodedata.normalize('NFC',t['proposed_'+k])for k in ('lemma','root','pos'))
if len(sys.argv)>1:assert sha(Path(sys.argv[1]).read_bytes())==source['pdf_sha256']
print(D['release'],'OK',len(R),'positions,',len(lines),'lines,',len(gaps),'gaps,',len(ords('priority')),'for review')
