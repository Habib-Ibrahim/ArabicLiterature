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
 assert r[:6]==[n,w,b,z,s,e['c']] and e['note'] in r[6] and r[7:]==[page,D['line_map'][str(n)] if e['batch'] in ('L05.3','L05.4') and n!=1222 else line] and str(r[8] or '')==t['print_line']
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
assert D['key']=='jahiz' and D['release']=='L05.4'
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
assert prev['release']=='L05.3' and prev['commit']==source['parent']=='ab3442e050ae328cee9e3baf81b72e4ad9f52a87'
assert Counter(t['batch']for t in A)=={'L05.1':453,'L05.2':1062,'L05.3':1000,'L05.4':1000}
assert len(A)==3515 and len(delta)==1000 and len(W)-len(A)==stats['remaining']==3081
prior={int(t['ordinal']) for t in A if t['batch']!='L05.4'}
added=[int(t['ordinal'])for t in delta]
assert added==[n for n in range(1,len(W)+1)if n not in prior][:1000]
assert added[0]==1358 and added[-1]==stats['prefix_end']==2612 and 2613 not in R
assert len(set(range(1358,2613))&prior)==255 and W[2611][0]=='خوفي' and W[2612][0]=='لك'
assert Counter(int(t['page'])for t in delta)==dict(zip(range(66,77),[28,69,114,93,137,105,102,123,102,91,36]))
assert all(n in R for n in range(1,2613))
assert Counter(t['state']for t in delta)==stats['batch_states']=={'revise':251,'keep':749}
assert Counter(t['focus']for t in delta)==stats['batch_focus']
assert Counter(t['role'] for t in delta if t['role'])==stats['roles']
assert stats['batch_candidate_matches']==Counter(t['candidate_match'] for t in delta if t['candidate_match'])
assert stats['batch_qualified']==[int(t['ordinal']) for t in delta if t['mode'] in ['tentative','conjecture']]
assert stats['batch_qualified']==[1371,1613,1900,2033,2439]
assert all(t['state']=='revise' for t in delta if t['mode'] in ['print','tentative'])
C={int(k):v for k,v in D['collation'].items()}
assert rows('witness.csv')==[{k:str(v)for k,v in t.items()}for t in C.values()]
assert {n:t['printed']for n,t in C.items()}=={1362:'حين',1621:'الخطّ',1758:'الحيوان',1928:'فداك',2061:'خصومته',2168:'فداك',2332:'المتكلّف',2358:'فداك',2425:'يضحك',2474:'إلى'}
assert Counter(t['action']for t in C.values())=={'addendum':2,'print':7,'digital':1}
assert stats['priority']==sorted(set(stats['batch_qualified'])|set(C)) and len(stats['priority'])==15
for n,t in C.items():
 assert (t['ordinal'],t['reader'],t['page'],t['line'],t['batch'])==(n,W[n-1][0],W[n-1][2],D['line_map'][str(n)],R[n]['batch'])
 assert t['reader']!=t['printed'] and t['scan']==D['pdf']+'#page='+str(t['page']+D['offset'])
 assert (n in prior)==(t['action']=='addendum')==(n in {1362,2425})
 assert t['comment_ar'] and (n in prior or (t['comment_ar']==R[n]['note'] and R[n]['mode']==t['action']))
 if t['action']=='print':assert R[n]['read']==t['printed'] and t['possible_print_analysis']==' | '.join(R[n]['z'])
assert W[2424][0]=='يضحكك' and R[2425]['z'][2]=='f3l04@DMT' and C[2425]['possible_print_analysis']=='ضَحِكَ | ضحك | f3l01'
assert W[2473][0]=='إلا' and R[2474]['s']=='keep' and R[2474]['mode']=='digital'
assert all(t['focus']==R[int(t['ordinal'])]['c'] and t['batch']==R[int(t['ordinal'])]['batch'] and t['role']==R[int(t['ordinal'])].get('role','') for t in A)
assert set(n for n,v in R.items() if v['s']=='hold')=={1222,6325}
assert {t['ordinal']:t['witness_status'] for t in A if t['witness_status']}=={'1222':'anchor','1249':'variant',**dict.fromkeys(map(str,C),'variant'),**dict.fromkeys(map(str,stats['bracketed']),'bracket')} and stats['bracketed']==[*range(504,513),664,665,684,2222,2277,2355]
L=rows('print-lines.csv')
assert len(L)==stats['print_lines']==281
i=1; lastpage=54; lastline=0
for t in L:
 page,l,start,end=map(int,(t['page'],t['line'],t['start'],t['end']))
 assert (page,l) in [(lastpage,lastline+1),(lastpage+1,1)] and 55<=page<=76
 assert start==i and start<=end and t['reader_first']==W[start-1][0] and t['reader_last']==W[end-1][0]
 assert int(t['partial_end'])==(end==2612) and t['scan']==D['pdf']+'#page='+str(page+D['offset'])
 for n in range(start,end+1):
  assert W[n-1][2]==page and D['line_map'][str(n)]==l
 i=end+1;lastpage=page;lastline=l
assert i==2613 and len(D['line_map'])==2612 and (lastpage,lastline)==(76,4)
assert L[144]['end']=='1358' and L[144]['reader_last']=='الخضرة' and L[145]['start']=='1359'
assert sum(int(t['end'])>=1358 for t in L)==137
assert all(t['witness_line']==str(D['line_map'].get(t['ordinal'],''))for t in A)
assert all(t['base'] and t['note_ar'] and t['witness_line'] for t in delta)
assert R[537]['z']==R[542]['z']==['سَمِعَ','سمع','f3l01']
assert R[703]['z'][0]=='ب@ال@حِلْم' and R[881]['z'][0]=='ب@ال@حُلْم'
assert R[792]['z']==['و@جَنَّة','و@جنن','WAW@ismorf']
assert R[845]['z'][2]=='f3l01pas' and R[1055]['z'][2]=='WAW@f3l02pas'
assert R[949]['z']==R[1039]['z']==['مُشْتَرَك','شرك','adj8pas']
assert W[1221][0]=='ومفصلا' and not R[1222]['z'] and D['line_map']['1222']==7
assert W[1248][0]=='ففي' and R[1249]['read']=='في' and D['line_map']['1249']==10
assert W[1356][0]=='استقبال' and W[1357][0]=='الخضرة'
assert R[3056]['z']==['و@مَنَّ','و@منن','WAW@f3l01']
assert R[1236]['mode']=='conjecture' and R[1236]['read']=='وفيما' and W[1235][0]=='وفما'
assert R[4737]['z'][1]=='و@جدد' and R[5112]['z'][1]=='جدد'
assert R[5071]['z'][0]=='مُزَاح' and R[5074]['z'][0]=='مَزَّاح'
assert R[5135]['z'][2]=='hrfnaf' and R[5160]['z'][2]=='f3l02'
assert R[2088]['z']==R[6310]['z']==['ف@لَمَّا','ف@لمّا','FA@zrfzam']
assert R[6296]['z'][2]=='adjcmpsup' and R[6291]['z'][2]=='f3l01'
assert {n for n,t in enumerate(W,1) if re.fullmatch('[وف]?من|لمن|ممن|كمن',t[0])} <= R.keys()
assert [(n,k) for n,e in R.items() if e['z'] for k in e['z'][2].split('@') if k not in D['labels']]==[(4358,'adjsplmsinplu'),(4430,'zrfusl')]
assert W[1620][0]=='الحظ' and R[1621]['z']==['ال@خَطّ','ال@خطط','ART@ismtak']
assert R[1813]['z']==['فَلَكِيّ','فلك','adjnis'] and R[1815]['z']==['أَرْضِيّ','أرض','adjnis']
assert R[1915]['z'][2]==R[1918]['z'][2]=='f3l01pas'
assert R[2061]['z']==['خُصُومَة@ه','خصم@ه','ismmas3@DMT']
assert R[2215]['z'][2]=='WAW@f3l02' and R[2217]['z'][2]=='adj2act'
assert R[2332]['z'][2]=='ART@adj5act' and R[2533]['z'][0]=='عُمَر'
assert R[2593]['z']==R[2600]['z']==['عِظَم','عظم','ismmas1'] and R[2597]['z'][0]=='عَظَّمَ' and R[2598]['z'][0]=='ذَنْب@ي'
oldfile=root.parent/prev['release']/'audit.json.gz'
if oldfile.exists():
 orig=gzip.decompress(oldfile.read_bytes())
 assert sha(orig)==prev['full']
 old=json.loads(orig)
 assert old['words']==W and old['passages']==D['passages'] and old['work']==D['work']
 assert old['rows']=={k:t for k,t in D['rows'].items() if t['batch']!=D['release']}
 earlier=gzip.decompress((oldfile.parent/'reader.json.gz').read_bytes())
 assert sha(earlier)==prev['sha'] and json.loads(earlier)['rows']==[r for r in panel['rows'] if r[0] in prior]
 assert all(D['line_map'][k]==l for k,l in old['line_map'].items())
 print('Earlier baseline and 2,515 review records identical')
print('L05.4 verified',len(W),'positions,',len(R),'reviews,',len(delta),'additional records')
