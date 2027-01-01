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
assert ords('lam')==D['lam'] and len(D['lam'])==16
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
assert source['parent']=='59d70d537e8304cbec6bdaa9c1019c7ba5a6ce89'
assert D['work']=='openiti_c0c977529fad6e70f1cb7668' and D['release']=='L21.1'
assert len(W)==1754 and len(D['passages'])==60 and D['w']['passage_count']==61
assert source['evidence']['unindexed_passages'][0]['text']=='ms6'
assert len(ords('older-gaps'))==77 and len(gaps.intersection(ords('older-gaps')))==20
assert len(source['overlay_positions'])==14 and all(R[int(n)]['s']=='keep' for n in source['overlay_positions'])
assert stats['priority']==[80,700,1611] and stats['bracketed']==[147,323,429,436,973]
assert stats['states']==dict(keep=1137,revise=594,supply=23)
assert stats['candidate_matches']==Counter(v['candidate'] for v in R.values()if v.get('candidate'))
assert all(R[n]['candidate']=='empty' for n in gaps)
assert [n for s,t in source['evidence']['sections']for n in range(s,t+1)]==list(R)
assert [(d['start'],d['end'])for d in D['sections']]==[(1,551),(552,592),(593,1147),(1148,1417),(1418,1657),(1658,1754)]
assert Counter(e['revision'] for e in R.values()if e['s']=='revise')==stats['revision_types']
assert len(D['line_map'])==stats['documented_line_positions']==1754
L=rows('print-lines.csv')
assert len(L)==stats['print_lines']==source['evidence']['print_lines']==192
printed=[int(v)for t in L for v in t['reader_ordinals'].split()]
assert printed==[i for i in R if i not in stats['digital_only']]
assert len(printed)==stats['documented_line_positions']
assert sum(int(t['print_words'])for t in L)==stats['witness_word_count']
assert [int(t['line'])for t in L if t['page']=='158'][1]==2 and D['line_map']['429']==2
for page in source['evidence']['checked_pages']:
 lines=[t for t in L if int(t['page'])==page]
 assert [int(t['line'])for t in lines]==list(range(1,len(lines)+1))
 for row in lines:
  ids=list(map(int,row['reader_ordinals'].split()))
  assert ids[0]==int(row['start']) and ids[-1]==int(row['end']) and len(ids)==int(row['reader_words'])
  assert all(D['line_map'][str(i)]==int(row['line']) and W[i-1][2]==page for i in ids)
  assert len(row['normalized_line'].split())==int(row['print_words'])
  tokens=[]
  for i in ids:
   v=D['collation'].get(str(i),{})
   token=W[i-1][0]
   if i in stats['bracketed']:token='['+token+']'
   if v.get('action')=='insert':token+=' '+v['printed']
   elif v:token=v['printed']
   tokens.append(token)
  assert row['normalized_line']==' '.join(tokens)
for n,e in R.items():
 z=e['z']
 assert len(z)==3 and len(set(t.count('@') for t in z))==1 and set(z[2].split('@'))<=D['labels'].keys()
 t=A[n-1]
 assert int(t['ordinal'])==n and int(t['page'])==W[n-1][2] and int(t['passage'])==W[n-1][1]
 assert int(t['openiti_line'])==W[n-1][5] and t['revision_type']==e.get('revision','')
 assert t['witness_line']==str(D['line_map'].get(str(n),''))
 assert t['print_action']==D['collation'].get(str(n),{}).get('action','')
 for label,link in e.get('links',[]):
  if 'openiti_' in link:
   assert link==e['quran']['q_link']
  else:
   k=int(link.split('=')[-1])
   assert W[k-1][0] in label and k!=n and link.endswith(D['file']+'?token='+str(k))
   assert any(q.endswith('?token='+str(n)) for s,q in R[k]['links'])
pages=rows('print-pages.csv')
assert [int(t['page'])for t in pages]==list(range(155,167))
assert sum(int(t['print_words'])for t in pages)==stats['witness_word_count']==1757
assert [n for t in pages for n in range(int(t['start']),int(t['end'])+1)]==list(R)
for t in pages:
 ns=range(int(t['start']),int(t['end'])+1)
 assert len(ns)==int(t['reader_words']) and all(W[n-1][2]==int(t['page']) for n in ns)
 assert int(t['positions_with_line'])==sum(str(n)in D['line_map'] for n in ns)
assert [int(t['ordinal'])for t in rows('witness.csv')]==stats['print_differences']==[432,565,615,1495,1527,1684,1740]
assert [int(t['start'])for t in rows('editorial.csv')]==stats['bracketed']
for key,count in [('apparatus',30),('contrasts',10),('editorial',5),('parallels',4),('differences',7)]:
 entries=rows(key+'.csv')
 assert len(entries)==len(D[key])==count
 assert entries==[{k:str(v)for k,v in x.items()}for x in D[key]]
for t in rows('witness.csv'):
 n=int(t['ordinal'])
 assert t=={k:str(v)for k,v in D['collation'][str(n)].items()}
 assert t['reader']==W[n-1][0] and t['comment_ar']==R[n]['note']
for t in D['differences']:
 n=t['start']
 assert t['reader']==W[n-1][0] and t['page']==W[n-1][2]
 assert t['printed']==(t['reader']+' ' if n==565 else '')+D['collation'][str(n)]['printed']
ex=D['insertion'];extra=rows('print-only.csv')
assert ex['after']==565 and ex['words']==['ولا','مع','الاعترام'] and R[565]['print_after']==' '.join(ex['words'])
assert D['line_map']['565']==2 and W[564][2]==159 and W[565][0]=='فلج'
assert len(extra)==stats['print_only_analyses']==stats['print_only_words']==len(ex['analyses'])==3
for i,t in enumerate(extra):
 assert t['word']==ex['words'][i] and [t[k]for k in ('lemma','root','pos')]==ex['analyses'][i]
 assert list(map(int,[t[k]for k in ('after','page','line','sequence')]))==[565,159,2,i+1]
 assert t['scan']==A[564]['scan'] and len(set(k.count('@') for k in ex['analyses'][i]))==1 and set(t['pos'].split('@'))<=D['labels'].keys()
assert len({(x['page'],x['footnote'])for x in D['apparatus']})==source['evidence']['printed_notes']==28
for x in D['apparatus']:
 n=x['ordinal']
 assert x['scan']==A[n-1]['scan'] and x['page']==W[n-1][2] and x['text_ar']==R[n]['note']
for x in D['contrasts']:
 for k in ('a','b'):
  l,h,n=[x[p+'_'+k] for p in ('start','end','focus')]
  assert 1<=l<=n<=h<=len(W)
  assert re.sub('[ًٌٍَُِّْ]','',x['reading_'+k])==W[n-1][0]
  assert x['phrase_'+k]==' '.join(y[0]for y in W[l-1:h])
  assert x['link_'+k].endswith(D['file']+'?token='+str(n))
assert len(rows('contexts.csv'))==stats['contexts']==295
nxt=1
for v in rows('contexts.csv'):
 l,h=int(v['start']),int(v['end'])
 assert nxt==l<=h and W[l-1][2]==W[h-1][2]==int(v['page'])
 for n in range(l,h+1):
  if 'phrase'in R[n]:assert R[n]['phrase']==[l,h]and R[n]['note']==v['context_ar']
 nxt=h+1
assert nxt==len(R)+1
import unicodedata
q=rows('quran-words.csv')
assert len(q)==stats['quran_words']==33 and len(set(v['q_token']for v in q))==33
assert [int(r['ordinal']) for r in q]==[n for x in D['parallels']for n in range(x['start'],x['end']+1)]
assert Counter(t['comparison']for t in q)==stats['quran_matches']=={'exact':32,'different_tag':1}
assert [int(r['ordinal']) for r in q if r['comparison']!='exact']==[1201]
qid=source['quran']['metadata']['id']
for p in D['parallels']:
 n=p['start']
 assert R[n]['parallel']==p and p['quoted']==' '.join(w[0]for w in W[n-1:p['end']])
 assert p['page']==W[n-1][2] and p['scan']==D['pdf']+'#page='+str(p['page']) and p['q_end']-p['q_start']==p['end']-n
for t in q:
 n=int(t['ordinal']);p=D['parallels'][int(t['number'])-1];o=p['q_start']+n-p['start']
 assert t=={k:str(v)for k,v in R[n]['quran'].items()}
 assert t['surface']==W[n-1][0]==t['q_surface']
 assert int(t['q_ordinal'])==o and t['reference']==p['reference']
 assert t['q_token']==qid+'.w'+str(o).zfill(8)
 assert t['q_link'].endswith('?work='+qid+'&passage='+str(p['passage'])+'&token='+t['q_token'])
 assert [t['proposed_'+k] for k in ('lemma','root','pos')]==R[n]['z']
 assert (t['comparison']=='exact')==all(unicodedata.normalize('NFC',t['q_'+k])==unicodedata.normalize('NFC',t['proposed_'+k])for k in ('lemma','root','pos'))
name='Batn-Audit-'+D['release']
with ZipFile(root/(name+'.zip'))as z:
 assert z.namelist()==[name+'.html']
 body=z.read(name+'.html')
 assert gzip.decompress((root/'audit.json.gz').read_bytes()) in body
if len(sys.argv)>1:assert sha(Path(sys.argv[1]).read_bytes())==source['pdf_sha256']
print(D['release'],'OK',len(R),'positions,',len(pages),'pages,',len(L),'lines,',len(gaps),'gaps,',len(ords('priority')),'for review')
