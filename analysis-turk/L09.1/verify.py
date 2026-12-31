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
assert D['key']=='turk' and D['release']=='L09.1' and len(W)==7150
assert len(gaps)==137 and stats['gaps_disposition']==dict(supply=136,split=1)
assert len(ords('older-gaps'))==242 and len(set(ords('older-gaps'))&gaps)==129
assert len(D['passages'])==225 and stats['passages']==226 and source['evidence']['unindexed_passages'][0]['text']=='ms24' and set(p for p,l in index)==set(range(163,221))
assert [(r[0],r[9:]) for r in panel['rows']if len(r)>9]==[(n,[R[n]['parts']])for n in [3141,5262]] and ords('segmentation')==[3141,5262,6196,6197]
assert [x[2]for x in R[3141]['parts']]==['hrfgrr','ART@ismfemplutak']
assert [x[2]for x in R[5262]['parts']]==['WAW@hrfnaf','f3l01'] and W[3140][4] and not W[5261][4]
assert R[6196]['z']==['ب@ال@حَرْب','ب@ال@حرب','hrfgrr@ART@ismfemplutak'] and not R[6197]['z']
assert len(D['lam'])==49 and [n for n in D['lam'] if 'hrfjzm' not in R[n]['z'][2]]==[6016] and R[6016]['z'][2]=='WAW@hrfgrr@ismstfh'
assert ords('priority')==[869,1249,1264,1265,1266,1268,1269,1320,1597,1697,1756,1836,2683,2725,3178,4772,6342,6355,6764]
assert stats['bracketed']==[403,404,405,406,868,1058,2064,4299,5055,5056,5102,5381,5382,5383,5384,5385,5386,6079,6080,6638,6639,6640,6641,6642,6643,6644,6645,6646,6647,6648,6649,6650,6651,7063]
assert [n for l,h in stats['bracket_spans']for n in range(l,h+1)]==stats['bracketed'] and len(stats['bracket_spans'])==11
assert stats['print_differences']==[879,915,1345,1546,2036,2054,2110,2296,2360,2703,2779,3141,3543,4053,4062,4146,5156,5262,5461,5570,5927,6196,6197,6357,6482,6660,6975]
assert ords('witness')==sorted(stats['bracketed']+stats['print_differences'])
assert R[1]['z']==['وَفَّقَ@ك','وفق@ك','f3l02@DMT']
assert R[2208]['z']==['أَخَصّ','خصص','adjcmpsup'] and R[2210]['z'][0]=='و@أَلْطَف'
assert R[4343]['z'][2]=='f3l01' and R[4356]['z'][2]=='FA@ismmas1'
assert all(W[n-1][4][1] is None and R[n]['z'][1].endswith('@خصص')for n in [710,4129])
assert len(D['differences'])==len(rows('differences.csv'))==stats['difference_events']==26
assert sum(stats['states'].values())==7150 and sum(stats['states'][k] for k in ('span','part','split'))==4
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
assert Counter(v['kind']for v in D['differences'])==stats['print_kinds']==dict(word=13,orthography=10,join=1,split=2)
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
name='Turk'+'-Audit-'+D['release']
with ZipFile(root/(name+'.zip'))as z:
 assert z.namelist()==[name+'.html']
 body=z.read(name+'.html')
 assert gzip.decompress((root/'audit.json.gz').read_bytes()) in body
if len(sys.argv)>1:assert sha(Path(sys.argv[1]).read_bytes())==source['pdf_sha256']
print(D['release'],'OK',len(R),'positions,',len(lines),'lines,',len(gaps),'gaps,',len(ords('priority')),'for review')
