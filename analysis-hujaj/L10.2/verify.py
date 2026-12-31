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
A=rows('L10.1.csv')+rows('L10.2.csv')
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
assert D['key']=='hujaj' and D['release']=='L10.2' and len(W)==9030
assert len(gaps)==70 and stats['gaps_disposition']==dict(supply=70)
assert len(ords('older-gaps'))==170 and len(set(ords('older-gaps'))&gaps)==69 and len(source['overlay_positions'])==88
assert len(D['passages'])==231 and stats['passages']==232 and source['evidence']['unindexed_passages'][0]['text']=='ms31' and set(p for p,l in index)==set(range(223,282))
assert [(r[0],r[9:]) for r in panel['rows']if len(r)>9]==[(313,[R[313]['parts']])] and ords('segmentation')==[257,258,313]
assert R[313]['parts']==[['أَو','أو','hrfwsl'],['وَهَن','وهن','ismmas1']]
assert R[257]['z']==['ال@رَسُول','ال@رسل','ART@ismtak'] and not R[258]['z']
assert [n for n in D['lam'] if 'hrfjzm' not in R[n]['z'][2]]==[83,88,145,153,175,185,190,196,1849,6209,6590,7439,8067]
assert all('ismstfh' in R[n]['z'][2] or 'hrfjzm' in R[n]['z'][2]for n in D['lam'])
assert ords('priority')==[1016,1729,1731,1920,2267,2779,4071,4336,4742,6095,6721,6754,6759,7355,8176,8786]
assert stats['bracketed']==list(range(3781,3790)) and stats['bracket_spans']==[[3781,3789]]
assert stats['print_differences']==[257,258,313,1542,2090,2277,2460,3980,3982,4379,5303,5304,5305,6656,6979,7200]
assert ords('witness')==sorted(stats['bracketed']+stats['print_differences'])
assert R[2277]['read']=='عملت' and W[2276][0]=='علمت'
assert R[3982]['print_after']=='ولا بيع أبدًا' and W[3981][0]=='أبدا'
assert D['print_supplement']==source['evidence']['print_supplement']==dict(after=3982,page=249,lines=[5,6],words=['ولا','بيع','أبدًا'])
assert anchors=={5303,5304,5305} and len(seen)==9027
assert all(R[n]['mode']=='digital' and R[n]['s']=='keep'for n in anchors)
assert [v['start']for v in lines if v['page']=='258' and v['line']=='1']==['5306']
assert len(D['differences'])==len(rows('differences.csv'))==stats['difference_events']==13
assert sum(stats['states'].values())==9030 and sum(stats['states'][k] for k in ('span','part','split'))==3
for group,lo,hi,x in [('L10.1',1,4515,34),('L10.2',4516,9030,36)]:
 v=stats['batches'][group]
 ns=list(range(lo,hi+1))
 assert v['words']==len(ns)==4515 and (v['start'],v['end'])==(lo,hi)
 assert ords(group)==ns==[n for n,e in R.items() if e['batch']==group]
 assert Counter(R[n]['s'] for n in ns)==v['states']
 assert len(gaps.intersection(ns))==v['gaps']==x and v['priorities']==len(set(ns)&set(ords('priority')))==8
 assert v['print_events']==sum(e['batch']==group for e in D['differences'])
 for n in ns:
  r=A[n-1];t=D['collation'].get(str(n),{})
  assert r['batch']==group and r['printed']==t.get('printed','') and r['print_action']==t.get('action','')
  assert r['witness_line']==str(D['line_map'][str(n)]) and int(r['page'])==W[n-1][2]
  assert int(r['passage'])==W[n-1][1] and int(r['openiti_line'])==W[n-1][5]
assert R[4515]['phrase']==R[4516]['phrase'] and [W[i-1][0]for i in [4515,4516,4517]]==['الذي','كان','يليهم']
covered=[]
for r,x in zip(rows('differences.csv'),D['differences']):
 assert {k:str(t)for k,t in x.items()}==r
 ns=list(range(x['start'],x['end']+1))
 assert x['reader']==' '.join(W[n-1][0] for n in ns)
 assert all(x['printed']==D['collation'][str(n)]['printed']for n in ns)
 assert all(W[n-1][2]==x['page'] for n in ns)
 assert x['line']==D['line_map'][str(x['start'])] and x['end_line']==(6 if x['kind']=='insert'else D['line_map'][str(x['end'])])
 covered.extend(ns)
assert covered==stats['print_differences']
assert Counter(v['kind']for v in D['differences'])==stats['print_kinds']==dict(word=8,orthography=1,join=1,split=1,insert=1,digital=1)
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
name='Hujaj'+'-Audit-'+D['release']
with ZipFile(root/(name+'.zip'))as z:
 assert z.namelist()==[name+'.html']
 body=z.read(name+'.html')
 assert gzip.decompress((root/'audit.json.gz').read_bytes()) in body
if len(sys.argv)>1:assert sha(Path(sys.argv[1]).read_bytes())==source['pdf_sha256']
print(D['release'],'OK',len(R),'positions,',len(lines),'lines,',len(gaps),'gaps,',len(ords('priority')),'for review')
