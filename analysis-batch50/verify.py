"""Check the batch offline with Python 3.10+ and the standard library.

Run from any directory. --corpus additionally checks every published position
using the repository's data, native candidate packs and L02.24 overlay.
"""
from pathlib import Path
from collections import Counter
import csv, sys, json, gzip, hashlib, re
P=Path(__file__).resolve().parent
SITE=P.parent
if not __debug__:
    raise RuntimeError("Run with Python assertions enabled")
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(Path(p).read_bytes())
def checked(p,h):
    data=gzip.decompress(Path(p).read_bytes())
    assert sha(data)==h,p
    return json.loads(data)
def check_corpus(w,d,root,candidates,patch):
    wid=w['id']
    c=checked_compressed(candidates,w['candidate']['sha256'])
    assert c['work']['id']==wid and c['work']['source_sha256']==w['source']
    s=[];b=[];seq=[]
    for start in range(0,w['parcount'],32):
        rows=json.loads(gzip.decompress((root/'data'/wid/(str(start)+'.json.gz')).read_bytes()))
        for row in rows:
            p=row['passage']['index']
            assert p==len(b)
            b.append(len(s)+1)
            for n,u in row['tokens']:
                assert n==len(s)+1
                s.append(u);seq.append(p)
    assert b==d['passageStarts'] and len(s)==len(c['tokens'])==d['counts']['positions']
    observed={r[0]:r for r in d['rows']}
    locked={}
    for k,ns in patch['works'].get(wid,[]):
        ch=patch['changes'][k]
        for n in ns:
            assert n not in locked and n not in observed and ch['surface']==s[n-1]
            locked[n]=ch
    assert len(locked)==d['counts']['locked']
    empty=multi=gaps=0
    for n,(ix,form,sel) in enumerate(c['tokens'],1):
        pool=c['candidate_pools'][ix]
        assert (sel in pool and form in pool) or (not pool and form==sel==-1)
        empty+=not pool;multi+=len(pool)>1
        v=c['analysis_table'][sel] if sel!=-1 else []
        if n in locked:
            assert v==(locked[n]['before'] or [])
            v=locked[n]['after']
        if not v:
            gaps+=1
            assert n in observed and not pool
        if n in observed:
            r=observed[n]
            assert r[1]==s[n-1] and r[2]==v and r[13]==seq[n-1]
            source='empty' if not pool else 'selected' if r[4]=='keep' else 'present' if any(r[3]==c['analysis_table'][k] for k in pool) else 'outside'
            assert source==r[11]
    assert (empty,multi,gaps)==tuple(w['candidate'][k]for k in ('empty','alternatives','gaps'))
    for lo,clip in d['clips']:
        words=clip.split(' ')
        assert s[lo-1:lo-1+len(words)]==words
    return s
def checked_compressed(p,h):
    b=Path(p).read_bytes();assert sha(b)==h,p
    return json.loads(gzip.decompress(b))
def verify(root=None,candidates=None,delta=None):
    m=read(P/'manifest.json')
    assert sha((P/'manifest.json').read_bytes()) in (SITE/'audit50.html').read_text('utf-8')
    cfg=json.loads(re.search(r'const auditWorks = (.*);',(SITE/'pages-analysis-panel.js').read_text('utf-8'))[1])
    W=m['works'];tot=Counter();seen=set();seq={}
    assert len(W)==len({w['id'] for w in W})==50
    if root:patch=checked(delta or root/'analysis-v4-phase1/l02-v24.json.gz',m['patch'])
    with gzip.open(P/'register.csv.gz','rt',encoding='utf-8-sig',newline='') as f,open(P/'studies.csv',encoding='utf-8-sig',newline='') as h:
        allrows=csv.DictReader(f);studies=csv.DictReader(h)
        for i,w in enumerate(W,1):
            wid=w['id'];d=checked(P/w['file'],w['hash']);t=Counter();kinds=Counter()
            assert d['release']==w['release']==f'L{22+i}.1' and d['work']==wid and d['source']==w['source']
            assert d['version']==m['version'] and cfg[wid]['sha']==w['hash'] and cfg[wid]['file']=='audit50.html?work='+str(i)
            assert d['counts']==w['counts'] and len(d['passageStarts'])==w['parcount']
            if root:
                cs=candidates(i) if candidates else root/'analysis-candidates-v4'/(wid+'.json.gz')
                seq[i]=check_corpus(w,d,root,cs,patch)
            old=0;ci=0;clips=[(lo,v.split()) for lo,v in d['clips']]
            for n,u,b,a,st,ty,note,pg,line,parts,ev,src,ln,p,ref in d['rows']:
                assert old<n<=w['counts']['positions'] and ln>0;old=n
                while ci+1<len(clips) and clips[ci+1][0]<=n:ci+=1
                lo,words=clips[ci];assert n>=lo and words[n-lo]==u
                assert d['passageStarts'][p]<=n and (p+1==w['parcount'] or n<d['passageStarts'][p+1])
                assert (not b)==(src=='empty') and (st=='split')==bool(parts)
                assert (st=='hold' and not b and not a or st=='split' and not a and not b or
                    st=='supply' and not b and a or st=='revise' and b and a and b!=a or st=='keep' and a and a==b)
                assert (ev=='print')==bool(line) and (not line or i<=9 and 191<=pg<=323)
                assert (ev in ('context','print'))==(ty=='study')
                assert (ev=='auto')==note.startswith('اقتراح آليّ.')
                for z in ([a] if a else [])+(parts or []):
                    assert len(z)==3 and all(z) and len({x.count('@') for x in z})==1
                row=next(allrows)
                assert row['token_id']==wid+'.w'+str(n).zfill(8) and row['surface']==u
                assert row['note']==note and row['decision']==st and row['evidence']==ev
                for val,suffix in [(b,'v4'),(a,'proposed')]:
                    assert [row[name+'_'+suffix] for name in ('lemma','root','pos')]==(val or ['']*3)
                assert (json.loads(row['split']) if row['split'] else None)==parts
                if ty=='study':
                    example=next(studies)
                    assert int(example['work'])==i and int(example['position'])==n and example['note']==note
                t['gaps']+=not b;t['rows']+=1;t[st]+=1;t[ev]+=1;t['pool_'+src]+=1;kinds[ty]+=1
                t['printGaps']+=ev=='print' and not b
                if ev=='auto':t['autoRevised' if b else 'autoSupplied']+=1
                if ty=='study':t['study'+st.capitalize()]+=1
            assert w['kinds']==kinds and t['printGaps']==w['printGaps']
            for k,v in w['counts'].items():
                if k in ('positions','locked'):t[k]=v
                else:assert t[k]==v,(w['release'],k,t[k],v)
            t['alternatives']=w['candidate']['alternatives'];t['nativeEmpty']=w['candidate']['empty']
            tot.update(t)
        assert next(allrows,None) is None and next(studies,None) is None
    assert tot==Counter(m['total'])
    pair=checked(P/'comparisons.json.gz',m['parallelHash'])
    for z in pair['spans']:
        i,j,x,y,n=[z[k]for k in ('left','right','start','other','length')]
        assert i<j and (i,j) not in seen and n>=12;seen.add((i,j))
        if root:assert seq[i][x-1:x-1+n]==seq[j][y-1:y-1+n]
    for z in pair['alignments']:
        i=z['left'];j=z['right']
        assert sum(v[2] for v in z['spans'])==z['matched']
        if root:
            for x,y,n in z['spans']:assert seq[i][x-1:x-1+n]==seq[j][y-1:y-1+n]
            for a,b,c,d,first,second,_,_ in z['changes']:
                assert ' '.join(seq[i][a-1:b])==first and ' '.join(seq[j][c-1:d])==second
    print('OK',len(W),'works',tot['positions'],'positions',tot['rows'],'register rows',len(seen),'work pairs', 'corpus checked' if root else 'package checked')
if __name__=='__main__':verify(SITE if '--corpus' in sys.argv else None)
