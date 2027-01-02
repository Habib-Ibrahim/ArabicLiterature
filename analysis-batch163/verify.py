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
            source='empty' if not pool else 'selected' if r[4]=='keep' else 'deferred' if r[4]=='hold' else 'present' if any(r[3]==c['analysis_table'][k] for k in pool) else 'outside'
            assert source==r[11]
    assert (empty,multi,gaps)==tuple(w['candidate'][k]for k in ('empty','alternatives','gaps'))
    for lo,clip in d['clips']:
        words=clip.split(' ')
        assert s[lo-1:lo-1+len(words)]==words
    return s
def checked_compressed(p,h):
    b=Path(p).read_bytes();assert sha(b)==h,p
    return json.loads(gzip.decompress(b))
def verify(root=None,candidates=None,delta=None,earlier_dir=None):
    m=read(P/'manifest.json')
    assert sha((P/'manifest.json').read_bytes()) in (SITE/'audit163.html').read_text('utf-8')
    cfg=json.loads(re.search(r'const auditWorks = (.*);',(SITE/'pages-analysis-panel.js').read_text('utf-8'))[1])
    W=m['works'];tot=Counter();seen=set();seq={}
    assert len(W)==len({w['id'] for w in W})==1
    for f,h in m['checksums'].items():assert sha((P/f).read_bytes())==h
    book=checked(P/'studies.json.gz',m['studyHash']);cx=book['articles']
    assert len(cx)==m['cases'] and len(book['lexicon'])==m['citations']
    assert {str(n)for a in cx for n in a['refs']}==set(book['lexicon'])
    align=checked(P/'alignment.json.gz',m['alignmentHash'])
    assert len(align['spans'])==m['alignments'] and sum(x['count']>1 for x in align['spans'])==m['ambiguous']
    if root:
        from alignment import verses
        V,S,_,_,names=verses(root,m['quran'])
        assert V==align['verses'] and {str(k):v for k,v in names.items()}==align['chapterNames']
    markers=checked(P/'source-lines.json.gz',m['markerHash'])
    ix=checked(P/'numbers.json.gz',m['numberHash'])
    assert sum(r[6] is None for r in ix['entries'])==m['emptyNumbers']
    assert len(ix['entries'])==m['numbers'] and len(ix['words'])==m['formCount']
    checked(P/'lexical.json.gz',m['lexicalHash'])
    allheads=Counter()
    stops={}
    if root:patch=checked(delta or root/'analysis-v4-phase1/l02-v24.json.gz',m['patch'])
    with gzip.open(P/'register.csv.gz','rt',encoding='utf-8-sig',newline='') as f,open(P/'studies.csv',encoding='utf-8-sig',newline='') as h:
        allrows=csv.DictReader(f);studies=csv.DictReader(h)
        for i,w in enumerate(W,1):
            wid=w['id'];d=checked(P/w['file'],w['hash']);t=Counter();kinds=Counter()
            assert d['release']==w['release']==f'L{162+i}.1' and d['work']==wid and d['source']==w['source']
            assert d['version']==m['version'] and cfg[wid]['sha']==w['hash'] and cfg[wid]['file']=='audit163.html?work='+str(i)
            assert d['counts']==w['counts'] and len(d['passageStarts'])==w['parcount']
            if root:
                cs=candidates(i) if candidates else root/'analysis-candidates-v4'/(wid+'.json.gz')
                seq[i]=check_corpus(w,d,root,cs,patch)
            assert d['breaks']==sorted(set(d['breaks']))
            stops[i]=set(d['breaks'])
            assert stops[i]<={w['counts']['positions']}|{y-1 for y in d['passageStarts']}
            gh=Counter();last=0;head={}
            for ln,code,raw,k,p1,p2,n,s1,s2,kind in markers[str(i)]:
                assert ln>last and raw.startswith('### '+code) and k in stops[i]
                assert len(re.findall('[ء-يٮپگچژڤی]+',raw))==n>=0
                gh[kind]+=1;gh[kind+'Words']+=n;last=ln
                head[str(k)]=[ln,raw,kind]
                if root:
                    assert ' '.join(seq[i][max(0,k-6):k])==s1 and ' '.join(seq[i][k:k+6])==s2
                    assert (p1 is None)==(k==0) and (p2 is None)==(k==len(seq[i]))
                    if p1 is not None:assert d['passageStarts'][p1]<=k and (p1+1==w['parcount'] or k<d['passageStarts'][p1+1])
                    if p2 is not None:assert d['passageStarts'][p2]==k+1
            assert gh==Counter(w['headings'])
            allheads.update(gh)
            assert all(head[k]==v for k,v in d['lead'].items())
            nums=[x for x in ix['entries'] if x[0]==i]
            forms=[x for x in ix['words'] if x[0]==i]
            assert len(nums)==w['numbers'] and len(forms)==w['formCount']
            assert len({r[3] for r in nums})==len(nums)
            for j,(_,index,num,ln,lo,hi,p,line,text,rep,prev) in enumerate(nums,1):
                if p is None:
                    assert index==j and lo is None and hi is None and text=='' and str(num) in line
                    continue
                assert index==j and 1<=lo<=hi<=d['counts']['positions'] and len(text.split())==hi-lo+1
                assert d['passageStarts'][p]<=lo and (p+1==w['parcount'] or lo<d['passageStarts'][p+1])
                if root:assert seq[i][lo-1:hi]==text.split()
            for _,n,u,ln,p,l,r in forms:
                assert d['passageStarts'][p]<=n and (p+1==w['parcount'] or n<d['passageStarts'][p+1])
                if root:assert seq[i][n-1-len(l.split()):n+len(r.split())]==l.split()+[u]+r.split()
            old=0;ci=0;clips=[(lo,v.split()) for lo,v in d['clips']]
            for n,u,b,a,st,ty,note,pg,line,parts,ev,src,ln,p,ref in d['rows']:
                assert old<n<=w['counts']['positions'] and ln>0;old=n
                while ci+1<len(clips) and clips[ci+1][0]<=n:ci+=1
                lo,words=clips[ci];assert n>=lo and words[n-lo]==u
                assert d['passageStarts'][p]<=n and (p+1==w['parcount'] or n<d['passageStarts'][p+1])
                assert (not b)==(src=='empty') and (st=='split')==bool(parts)
                assert (st=='hold' and not a or st=='split' and not a and not b or
                    st=='supply' and not b and a or st=='revise' and b and a and b!=a or st=='keep' and a and a==b)
                assert line==0 and pg is None and ev in ('open','context','auto')
                assert (ev=='context')==(ty=='study')
                assert (ev=='auto')==note.startswith('اقتراح آليّ.')
                for z in ([a] if a else [])+(parts or []):
                    assert len(z)==3 and all(z) and len({x.count('@') for x in z})==1
                row=next(allrows)
                assert row['token_id']==wid+'.w'+str(n).zfill(8) and row['surface']==u
                assert int(row['source_line'])==ln and int(row['passage_index'])==p and row['candidate']==src
                assert (json.loads(row['prior_reference']) if row['prior_reference'] else None)==ref
                assert row['note']==note and row['decision']==st and row['evidence']==ev
                for val,suffix in [(b,'v4'),(a,'proposed')]:
                    assert [row[name+'_'+suffix] for name in ('lemma','root','pos')]==([v or '' for v in val] or ['']*3)
                assert (json.loads(row['split']) if row['split'] else None)==parts
                if ty=='study':
                    example=next(studies)
                    assert int(example['work'])==i and int(example['position'])==n and example['note']==note
                    assert example['surface']==u and example['old']==' / '.join(v or '' for v in b) and example['proposed']==' / '.join(a)
                    assert example['source']==w['origin']+'#L'+str(ln) and example['token_id']==row['token_id']
                t['gaps']+=not b;t['rows']+=1;t[st]+=1;t[ev]+=1;t['pool_'+src]+=1;kinds[ty]+=1
                t['gapHold']+=st=='hold' and not b
                t['priorHold']+=st=='hold' and bool(b)
                t['studiedGaps']+=ev=='context' and not b
                if ev=='auto':t['autoRevised' if b else 'autoSupplied']+=1
                if ty=='study':t['study'+st.capitalize()]+=1
            assert w['kinds']==kinds
            aa=[x for x in cx if x['work']==i];vv=[x for x in align['spans'] if x['work']==i]
            assert len(aa)==w['studies'] and len(vv)==w['verses'] and w['deferred']==t['gapHold']
            assert sorted(r for x in aa for r in x['readings'])==[r for r in d['rows']if r[5]=='study']
            for x in aa+vv:
                a,z=x['lo'],x['hi'];words=x['text'].split()
                assert 1<=a<=z<=w['counts']['positions'] and len(words)==z-a+1 and x['last']>=x['line']>0
                if root:assert seq[i][a-1:z]==words
                if 'readings' in x:
                    assert x['ns']==[r[0] for r in x['readings']] and x['ns']
                    for n,u,*_ in x['readings']:assert a<=n<=z and words[n-a]==u
                else:
                    assert len(words)>=6 and len(x['hits'])==x['count']>=1
                    for fr,ordinal,to in x['hits']:
                        if root:
                            assert V[fr][0]==V[to][0] and S[ordinal-1:ordinal-1+len(words)]==words
                            assert V[fr][2]<=ordinal<V[fr][2]+V[fr][4]
                            assert V[to][2]<=ordinal+len(words)-1<V[to][2]+V[to][4]
            for k,v in w['counts'].items():
                if k in ('positions','locked'):t[k]=v
                else:assert t[k]==v,(w['release'],k,t[k],v)
            t['alternatives']=w['candidate']['alternatives'];t['nativeEmpty']=w['candidate']['empty']
            tot.update(t)
        assert next(allrows,None) is None and next(studies,None) is None
    assert tot==Counter(m['total'])
    ls=checked(P/'lisan-spans.json.gz',m['lisHash'])
    assert len(ls)==m['lisRuns'] and sum(z[-1] for z in ls)==m['lisExact']
    assert len(set(z[4] for z in ls))==m['lisPars']
    trans=str.maketrans('ىإأآؤئ','ياااوي')
    for a,b,pi,ln,par,dl,pg,hd,off,x,y,same in ls:
        assert b-a+1==len(x.split())==len(y.split())>=8
        assert same==(x==y) and x.translate(trans)==y.translate(trans)
        if root:assert seq[1][a-1:b]==x.split()
    if root:
        wanted={}
        for r in ls:wanted.setdefault(r[4]//32*32,[]).append(r)
        for start,runs in wanted.items():
            f=root/'data'/m['lisan']['id']/(str(start)+'.json.gz')
            if not f.exists():continue
            chunk=json.loads(gzip.decompress(f.read_bytes()))
            for a,b,pi,ln,par,dl,pg,hd,off,x,y,same in runs:
                r=chunk[par-start];tokens=r['tokens']
                assert r['passage']['index']==par and r['passage']['source_line']==dl
                o=off-tokens[0][0]
                assert [z[1] for z in tokens[o:o+b-a+1]]==y.split()
    ex=checked(P/'examples.json.gz',m['exHash'])
    assert len(ex)==m['exampleCount'] and Counter(x[1] for x in ex)==Counter(m['examples'])
    assert Counter(x[7] for x in ex)==Counter(m['exStates'])
    assert [x[0] for x in ex]==sorted(set(x[0] for x in ex))
    reg={x[0]:x for x in checked(P/W[0]['file'],W[0]['hash'])['rows']}
    if root:assert [x[0] for x in ex]==[a for a,u in enumerate(seq[1],1) if u in m['examples']]
    for n,u,pi,ln,hd,l,r,st,old,after,ev in ex:
        assert 1<=n<=167658 and 0<hd<=ln and pi>=0
        if root:assert seq[1][n-1-len(l.split()):n+len(r.split())]==l.split()+[u]+r.split()
        if n in reg:
            z=reg[n]
            assert [u,old,after,st,ev,ln,pi]==[z[1],z[2],z[3],z[4],z[10],z[12],z[13]]
        else:assert st in ('base','locked') and not ev and after is None

    poems=checked(P/'poetry.json.gz',m['poemHash'])
    assert len(poems)==m['poems']==648
    assert Counter(row[9]for row in poems)==Counter(m['poemCounts'])
    assert len(set(row[4] for row in poems))==len(poems)
    for k,(no,x,mid,y,ln,pg,pi,l,r,typ,join,note)in enumerate(poems,1):
        assert k==no and 1<=x<=mid+1<=y+1<=167659
        assert len(l.split())==mid-x+1 and len(r.split())==y-mid
        if typ=='join':assert l.split()[-1]+r.split()[0]==join
        if root:assert seq[1][x-1:y]==l.split()+r.split()
    assert tot['gaps']==tot['supply']+tot['gapHold']+tot['split']
    assert tot['hold']==tot['gapHold']+tot['priorHold']
    assert tot['rows']==tot['context']+tot['auto']+tot.get('open',0)
    allheads['other']=sum(allheads[k] for k in ('entry','paratext'))
    allheads['otherWords']=sum(allheads[k+'Words'] for k in ('entry','paratext'))
    assert allheads==Counter(m['headings'])
    pair=checked(P/'comparisons.json.gz',m['parallelHash'])
    assert len(pair['spans'])==m['spans']
    if root:
        for k,w in m['previous'].items():
            earlier=read((earlier_dir or SITE)/w['directory']/'manifest.json')['works']
            assert all(earlier[w['i']-1][x]==v for x,v in w.items()if x!='directory')
            seq[int(k)]=[]
            for start in range(0,w['parcount'],32):
                data=json.loads(gzip.decompress((root/'data'/w['id']/(str(start)+'.json.gz')).read_bytes()))
                seq[int(k)].extend(u for row in data for ordinal,u in row['tokens'])
    pairs=set()
    for z in pair['spans']:
        i,j,x,y,n=[z[k]for k in ('left','right','start','other','length')]
        assert i<j and (i,j,x,y) not in seen and n>=12 and min(x,y)>0
        assert j<=1 or str(j) in m['previous']
        seen.add((i,j,x,y));pairs.add((i,j))
        assert not any(v in stops[i] for v in range(x,x+n-1))
        if j<=1:assert not any(v in stops[j] for v in range(y,y+n-1))
        assert len(z['text'].split())==n and z['text'].startswith(z['prefix'])
        if root:assert seq[i][x-1:x-1+n]==seq[j][y-1:y-1+n]==z['text'].split()
    assert len(pairs)==m['pairs']
    print('OK',len(W),'works',tot['positions'],'positions',tot['rows'],'register rows',len(seen),'parallels',len(pairs),'pairs', 'corpus checked' if root else 'package checked')
def check_dictionary(root,lex,passages):
    found=set()
    for k,h in lex['git'].items():
        b=(root/(k+'.json.gz')).read_bytes()
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h
        for r in json.loads(gzip.decompress(b)):
            p=r['passage'];key=str(p['index'])
            if key not in passages:continue
            v=passages[key];tokens=r['tokens']
            assert v['st']==tokens[0][0] and v['ln']==p['source_line']
            assert v['t'].split()==[u for _,u in tokens] and v['p']==p['index']
            found.add(key)
    assert found==set(passages)
    print('Checked',len(found),'dictionary passages')

def check_alignment(root,source_dir):
    from alignment import align,words
    from numbering import make
    m=read(P/'manifest.json')
    spans=checked(P/'alignment.json.gz',m['alignmentHash'])['spans']
    ix=checked(P/'numbers.json.gz',m['numberHash'])
    for w in m['works']:
        i=w['i']
        lines=(source_dir/(str(i)+'.txt')).read_text('utf-8-sig').splitlines()
        ords=[(n,u)for n,line in enumerate(lines,1) if not line.startswith(('##','# #')) and (line.startswith('# ') or not line.startswith('#')) for u in words.findall(line)]
        d=checked(P/w['file'],w['hash'])
        a,b=make(i,[u for n,u in ords],d['passageStarts'],[n for n,u in ords],lines)
        poems=checked(P/'poetry.json.gz',m['poemHash'])
        assert [x[4] for x in poems]==[ln for ln,line in enumerate(lines,1) if '%~%' in line]
        for no,x,mid,y,ln,pg,pi,l,r,typ,join,note in poems:
            left,right=lines[ln-1].rsplit('%~%',1)
            assert re.findall('[ء-يٮپگچژڤی]+',left)==l.split() and re.findall('[ء-يٮپگچژڤی]+',right)==r.split()
        assert [x for x in ix['entries']if x[0]==i]==a
        assert [x for x in ix['words']if x[0]==i]==b
        assert all(ords[r[0]-1]==(r[12],r[1]) for r in d['rows'])
        y,_=align(root,w,m['quran'],(source_dir/(str(w['i'])+'.txt')).read_bytes(),(source_dir/'mu.txt').read_bytes())
        assert [dict(x,work=w['i'])for x in y['spans']]==[x for x in spans if x['work']==w['i']]
    print('Reproduced',len(spans),'Quran matches')

if __name__=='__main__':
    verify(SITE if '--corpus' in sys.argv else None)
    if '--dictionary' in sys.argv:
        m=read(P/'manifest.json')
        check_dictionary(Path(sys.argv[sys.argv.index('--dictionary')+1]),m['lisan'],checked(P/'studies.json.gz',m['studyHash'])['lexicon'])
    if '--sources' in sys.argv:
        check_alignment(SITE,Path(sys.argv[sys.argv.index('--sources')+1]))
