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
 assert t['state']==s and t['note_ar']==e['note'] and t['base']==' | '.join(b)
 assert t['scan']==D['pdf']+'#page='+str(page+D['offset'])
 assert (z or ['','',''])==[t['lemma'],t['root'],t['pos']]
 assert r[:6]==[n,w,b,z,s,e['c']] and e['note'] in r[6] and r[7:]==[page,D['line_map'].get(str(n),0) if n!=1222 else 0] and str(r[8] or '')==t['print_line']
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
assert D['key']=='jahiz' and D['release']=='L05.6'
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
assert prev['release']=='L05.5' and prev['commit']==source['parent']=='e4afb8161cf23bd20f9537df52340eb42d080212'
assert len(W)==len(A)==stats['line_end']==stats['prefix_end']==6596 and stats['remaining']==0
assert len(D['passages'])==stats['reader_passages']==238 and stats['passages']==D['w']['passage_count']==239
assert [int(t['ordinal'])for t in A]==list(range(1,6597))
assert Counter(t['batch']for t in A)=={'L05.1':453,'L05.2':1062,'L05.3':1000,'L05.4':1000,'L05.5':2000,'L05.6':1081}
assert len(delta)==stats['scan_checked']==source['evidence']['checked_new']==1081
assert delta[0]['ordinal']=='5193' and delta[-1]['ordinal']=='6596'
assert all(97<=int(t['page'])<=109 and t['older'] and t['base'] and t['note_ar'] for t in delta)
assert Counter(t['state']for t in delta)==stats['batch_states']=={'revise':273,'keep':808}
assert Counter(t['focus']for t in delta)==stats['batch_focus']
assert Counter(t['role']for t in delta if t['role'])==stats['roles']
for subset,key in [(A,'candidate_matches'),(delta,'batch_candidate_matches')]:
 assert Counter(t['candidate_match']for t in subset if t['candidate_match'])==stats[key]
assert stats['new_token_analyses']==stats['states']['revise']+stats['states']['supply']==2231
assert stats['open']==[n for n,e in R.items() if e['s']=='hold']==[1222,6325]
assert stats['qualified']==[n for n,e in R.items()if e.get('mode')in('tentative','conjecture')]
assert stats['priority']==sorted(stats['open']+stats['qualified']) and len(stats['priority'])==49
def subset(file,ns):assert rows(file+'.csv')==[A[n-1] for n in ns],file
subset('priority',stats['priority'])
subset('scan-checked',D['checked'])
assert len(set(D['checked']))==len(D['checked'])==stats['carryover_checked']==1600
assert D['checked']==[n for n,e in R.items()if e['batch']=='L05.5'and W[n-1][2]>=80]
assert stats['scan_pending']==0 and 'pending'not in {t['witness_status'] for t in A}
assert all(t['witness_line']==str(D['line_map'][t['ordinal']])for t in A)
assert [int(t['ordinal'])for t in A if not t['print_line']]==stats['anchor_only']==[1222] and A[1221]['witness_status']=='anchor'
assert sum(bool(t['print_line'])for t in A)==stats['print_references']==6595
assert [int(t['ordinal'])for t in A if t['witness_status']=='bracket']==stats['bracketed']
for t in A:
 n=int(t['ordinal']);e=R[n]
 assert all(t[x]==e.get(y,'')for x,y in [('focus','c'),('batch','batch'),('role','role'),('mode','mode'),('reading','read'),('candidate_match','candidate')])
 assert int(t['passage'])==W[n-1][1]and int(t['openiti_line'])==W[n-1][5]
 if e['z']:assert all(tag in D['labels'] for tag in e['z'][2].split('@'))
L=rows('print-lines.csv')
assert len(L)==stats['print_lines']==725
seq=[];anchors=[];lastpage,lastline=54,0
for t in L:
 p,l=int(t['page']),int(t['line'])
 assert (p,l) in [(lastpage,lastline+1),(lastpage+1,1)] and 55<=p<=109
 ns=list(map(int,t['reader_ordinals'].split()))
 extra=list(map(int,t['anchor_ordinals'].split()))
 assert min(ns+extra)==int(t['start'])and max(ns+extra)==int(t['end'])
 assert t['reader_first']==W[ns[0]-1][0]and t['reader_last']==W[ns[-1]-1][0]
 assert t['scan']==D['pdf']+'#page='+str(p) and t['partial_end']=='0'
 for n in ns+extra:assert W[n-1][2]==p and D['line_map'][str(n)]==l
 seq.extend(ns);anchors+=extra;lastpage,lastline=p,l
expected=list(range(1,6597))
expected[64:66]=[66,65]
expected[5641:5644]=[5643,5644,5642]
expected.remove(1222)
assert (lastpage,lastline)==(109,14) and seq==expected and anchors==[1222]
assert [D['line_map'][str(i)] for i in [5642,5643,5644]]==[5,4,4]
assert rows('witness.csv')==[{k:str(v)for k,v in t.items()}for t in D['collation'].values()]
assert len(D['collation'])==stats['witness_comparisons']==26
for n,t in D['collation'].items():
 i=int(n)
 assert t['ordinal']==i and t['reader']==W[i-1][0] and t['line']==D['line_map'][n] and t['page']==W[i-1][2]
 if t['action']=='print':assert R[i]['read']==t['printed']and t['possible_print_analysis']==' | '.join(R[i]['z'])
f=rows('findings.csv')
assert [x['ordinal']for x in f]==list(D['findings']) and len(f)==88
assert Counter(x['kind']for x in f)==stats['finding_counts']
for x in f:
 k=x['ordinal'];v=D['findings'][k];n=int(k);e=R[n]
 assert x['printed']==v['printed']and x['evidence_ar']==v['note']and x['decision_ar']==e['note']
 assert x['analysis']==' | '.join(e['z'])and x['witness_line']==str(D['line_map'][k])
 if k in D['superseded']:
  y=D['superseded'][k]
  assert x['prior_note_ar']==y['note'] and x['previous_analysis']==' | '.join(y['z'])
assert rows('priorities.csv')==[t for t in f if int(t['ordinal']) in D['previous_priority']]
assert len(rows('priorities.csv'))==stats['priorities_revisited']==40
assert sorted(set(D['previous_priority']) & set(stats['qualified']))==stats['previous_priorities_still_qualified']
assert rows('revisions.csv')==[x for x in f if x['analysis_changed']=='1']
assert [int(x['ordinal'])for x in rows('revisions.csv')]==stats['revised_positions']==sorted(int(k)for k,v in D['superseded'].items()if v['z']!=R[int(k)]['z'])
assert len(stats['revised_positions'])==12
assert R[4362]['mode']=='print'and R[4362]['read']=='يحترق'
assert R[4422]['mode']=='tentative' and R[4422]['z'][1]=='عبر' and R[4450]['z'][0]=='بَرِيء'
assert D['superseded']['4422']['read']=='يعتريه'and D['superseded']['4450']['read']=='دُرِّيُّ'
assert R[5993]['read']=='أنفع' and R[5993]['z'][2]=='adjcmpsup' and R[6596]['z'][2]=='WAW@f3l02'
with ZipFile(root/'Jahiz-Audit-L05.6.zip')as z:
 assert z.namelist()==['Jahiz-Audit-L05.6.html'] and z.testzip()is None
 doc=z.read(z.namelist()[0]).decode('utf-8')
 assert doc.count('<script>')==2 and doc.count('</script>')==2 and 'const offline=true' in doc
 payload=doc.split('async function getAudit(){return ',1)[1].split('}</script>',1)[0].encode()
 assert sha(payload)==source['audit_uncompressed']
oldfile=root.parent/prev['release']/'audit.json.gz'
if oldfile.exists():
 orig=gzip.decompress(oldfile.read_bytes())
 assert sha(orig)==prev['full']
 old=json.loads(orig)
 for k in ('words','passages','variants','math','work','source','version','pdf'):assert old[k]==D[k]
 assert old['stats']['priority']==D['previous_priority']
 assert set(old['rows'])=={n for n,e in D['rows'].items() if e['batch']!=D['release']}
 assert {n:y for n,y in old['rows'].items()if y!=D['rows'][n]}==D['superseded']
 assert all(D['line_map'][k]==l for k,l in old['line_map'].items())
 assert all(D['collation'][k]==v for k,v in old['collation'].items())
 assert sha(gzip.decompress((oldfile.parent/'reader.json.gz').read_bytes()))==prev['sha']
 assert D['checked']==[int(x['ordinal'])for x in rows('../L05.5/scan-pending.csv')]
 print('L05.5 source and analyses accounted for, including prior versions of all amended records')
print('L05.6 verified',len(W),'positions,',len(L),'lines,',len(delta),'additional records,',len(D['checked']),'previously pending checks')
