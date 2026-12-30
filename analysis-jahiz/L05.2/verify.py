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
assert D['key']=='jahiz' and D['release']=='L05.2'
assert len(W)==6596 and len(gaps)==43
assert len(rows('older-gaps.csv'))==155
assert len(gaps&{int(t['ordinal'])for t in rows('older-gaps.csv')})==39
assert {int(t['ordinal'])for t in rows('lam.csv')}=={i for i,t in enumerate(W,1) if t[0]in ('لم','ولم','فلم')}
assert stats['lam']=={'question':11,'negation':48}
assert W[157][0]=='النصنف' and R[158]['read']=='النصف' and R[498]['read']=='القضافة'
assert R[1387]['s']=='split' and R[4713]['z'][2]=='f3l02@DMT'
assert R[352]['z'][0]=='عَرْض@ك' and R[2121]['z'][2]=='ismprs'
delta=rows('new.csv')
assert delta==[q for q in A if q['batch']==D['release']]
prev=source['preceding_release']
assert [q for q in A if q['batch']==prev['release']]==[q for q in A if q not in delta]
assert len(A)==1515 and len(delta)==1062 and len(A)-len(delta)==453
assert len(W)-len(A)==stats['remaining']
assert Counter(t['state']for t in delta)==stats['batch_states']=={'revise':587,'keep':474,'hold':1}
assert Counter(t['focus']for t in delta)==stats['batch_focus']
assert Counter(t['role'] for t in delta if t['role'])==stats['roles']
assert stats['batch_qualified']==[int(t['ordinal']) for t in delta if t['mode'] in ['tentative','conjecture']]
assert all(t['focus']==R[int(t['ordinal'])]['c'] and t['batch']==R[int(t['ordinal'])]['batch'] and t['role']==R[int(t['ordinal'])].get('role','') for t in A)
for focus in ['man','ma']:
 assert rows(focus+'.csv')==[t for t in delta if t['focus']==focus]
assert set(n for n,v in R.items() if v['s']=='hold')=={6325}
assert R[3056]['z']==['و@مَنَّ','و@منن','WAW@f3l01']
assert R[1236]['mode']=='conjecture' and R[1236]['read']=='وفيما' and W[1235][0]=='وفما'
assert R[4737]['z'][1]=='و@جدد' and R[5112]['z'][1]=='جدد'
assert R[5071]['z'][0]=='مُزَاح' and R[5074]['z'][0]=='مَزَّاح'
assert R[5135]['z'][2]=='hrfnaf' and R[5160]['z'][2]=='f3l02'
assert R[2088]['z']==R[6310]['z']==['ف@لَمَّا','ف@لمّا','FA@zrfzam']
assert R[6296]['z'][2]=='adjcmpsup' and R[6291]['z'][2]=='f3l01'
assert {n for n,t in enumerate(W,1) if re.fullmatch('[وف]?من|لمن|ممن|كمن',t[0])} <= R.keys()
assert [(n,k) for n,e in R.items() if e['z'] for k in e['z'][2].split('@') if k not in D['labels']]==[(4358,'adjsplmsinplu'),(4430,'zrfusl')]
oldfile=root.parent/prev['release']/'audit.json.gz'
if oldfile.exists():
 orig=gzip.decompress(oldfile.read_bytes())
 assert sha(orig)==prev['audit_uncompressed']
 old=json.loads(orig)
 assert old['words']==W and old['passages']==D['passages'] and old['work']==D['work']
 assert old['rows']=={k:{f:v for f,v in t.items() if f!='batch'} for k,t in D['rows'].items() if t['batch']==prev['release']}
 print('Earlier baseline and 453 review records identical')
print('L05.2 verified',len(W),'positions,',len(R),'reviews,',len(delta),'additional records')
