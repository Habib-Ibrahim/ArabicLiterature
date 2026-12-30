"""Verify the frozen audit with Python 3.9+ using only the standard library."""
from pathlib import Path
import json,re,hashlib,gzip,csv,sys
from fractions import Fraction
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
 assert t['state']==s and t['note_ar']==e['note'] and t['base']==' | '.join(b)
 assert t['scan']==D['pdf']+'#page='+str(page+D['offset'])
 assert (z or ['','',''])==[t['lemma'],t['root'],t['pos']]
 assert r[:6]==[n,w,b,z,s,e['c']] and e['note'] in r[6] and r[7:]==[page,line]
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
if D['key']=='galen':
 lines=rows('print-lines.csv');assert len(lines)==215
 nxt=1
 for i,t in enumerate(lines,1):
  assert int(t['start'])==nxt
  assert all(x[2]==int(t['page'])and x[3]==i for x in W[nxt-1:int(t['end'])])
  nxt=int(t['end'])+1
 assert nxt==2875
 assert len(rows('variants.csv'))==len(D['variants'])==72 and len(rows('calculations.csv'))==15
 for i,v in enumerate(D['variants'],1):
  assert v['number']==i and W[v['token']-1][2:4]==[v['page'],v['line']]
  assert (' '.join(x[0]for x in W[v['start']-1:v['end']])or '∅')==v['reader']
 assert len(rows('outside-v4.csv'))==160 and len(rows('previous-open.csv'))==27
 assert stats['open']==[548,635,1375,1377,1445,1726]
 assert R[1777]['s']=='keep' and W[1776][0]=='الكتاب' and R[1778]['z'][2]=='f3l02'
 assert W[2795][0]=='وسبعين' and R[2796]['s']=='keep'
 assert Fraction(1461,8)-(15+Fraction(295,2))==Fraction(161,8)
 assert Fraction(1461,8)-Fraction(345,2)==Fraction(81,8)
 prev=root.parent/'L04.1'/'review.csv'
 if prev.exists():
  orig=rows('../L04.1/review.csv')
  assert {int(t['ordinal'])for t in orig if t['candidate_match']=='outside'}=={n for n,e in R.items() if e.get('check')}
  assert {int(t['ordinal'])for t in orig if t['state']=='open'}=={n for n,e in R.items() if e.get('oldopen')}
else:
 assert len(W)==6596 and len(gaps)==43
 assert len(rows('older-gaps.csv'))==155
 assert len(gaps&{int(t['ordinal'])for t in rows('older-gaps.csv')})==39
 assert {int(t['ordinal'])for t in rows('lam.csv')}=={i for i,t in enumerate(W,1) if t[0]in ('لم','ولم','فلم')}
 assert stats['lam']=={'question':11,'negation':48}
 assert W[157][0]=='النصنف' and R[158]['read']=='النصف' and R[498]['read']=='القضافة'
 assert R[1387]['s']=='split' and R[4713]['z'][2]=='f3l02@DMT'
 assert R[352]['z'][0]=='عَرْض@ك' and R[2121]['z'][2]=='ismprs'
print(D['release'],len(W),'positions,',len(R),'review records checked')
