"""Recreate the comparison of the source's brace spans and the numbered Mushaf.
Inputs are the digital passages in this repository and the pinned OpenITI text.
"""
import gzip,json,sys,re,hashlib
from collections import Counter,defaultdict
from pathlib import Path
from bisect import bisect_right
words=re.compile('[ء-يٮپگچژڤی]+')
def digest(b):return hashlib.sha256(b).hexdigest()
def unpack(p):return json.loads(gzip.decompress(Path(p).read_bytes()))
def reader(root,w):
    for st in range(0,w['parcount'],32):
        yield from unpack(root/'data'/w['id']/(str(st)+'.json.gz'))
def verses(root,mu,raw=None):
    if raw is not None:
        assert digest(raw)==mu['source']
        lines=raw.decode('utf-8-sig').splitlines()
    V=[];S=[];order=[];by={};chap={}
    for i,r in enumerate(reader(root,mu)):
        passage=r['passage'];tokens=r['tokens']
        assert i==passage['index']
        if not tokens:continue
        chapter,name=passage['heading'].split(' ',1);c=int(chapter)
        number=int(re.match(r'^\((\d+)\)',passage['text'])[1])
        seq=[u for n,u in tokens]
        ln=passage['source_line']
        if raw is not None:
            end=ln
            while end<len(lines) and lines[end].startswith('~~'):end+=1
            assert words.findall(' '.join(lines[ln-1:end]))==seq,(i,ln)
            assert lines[ln-1].startswith('# ('+str(number)+')')
        assert [n for n,_ in tokens]==list(range(len(S)+1,len(S)+1+len(seq)))
        by[(c,number)]=i;chap[c]=name
        V.append([c,number,len(S)+1,ln,len(seq)])
        S.extend(seq);order.extend([i]*len(seq))
    assert len(V)==6236 and len(S)==77797 and len(chap)==114
    return V,S,order,by,chap
def gather(root,w,source):
    assert digest(source)==w['source']
    lines=source.decode('utf-8-sig').splitlines()
    heads=[];S=[];L=[];chapter=0;number=[];names={};cache={}
    for i,line in enumerate(lines,1):
        if line.startswith('### '):
            if line.startswith('### | '):
                if i>=620:
                    chapter+=1
                    if chapter==109:
                        assert line=='### | سورة اللهب'
                        chapter=111
                    names[chapter]=line.split('سورة ',1)[1]
                number=[]
            elif chapter:number=list(map(int,re.findall('[0-9]+',line)))
            heads.append([i,chapter,number,len(S),line])
            continue
        if line.startswith(('#META','##','# #')) or (line.startswith('#') and not line.startswith('# ')):continue
        u=words.findall(line);S.extend(u);L.extend([i]*len(u))
        cache[i]=(chapter,number,heads[-1][0] if heads else 0)
    assert len(names)==112
    H=[];fragments=[]
    # Number each word through the raw source before locating the reader passages.
    inside=False;op=0;n=0
    for i,line in enumerate(lines,1):
        if i not in cache:continue
        for match in re.finditer(r'[{}]|[ء-يٮپگچژڤی]+',line):
            if match[0]=='{':
                assert not inside;inside=True;op=n+1
            elif match[0]=='}':
                assert inside;inside=False;fragments.append((op,n))
            else:n+=1
    assert n==len(S) and not inside
    PP=[];excerpts=[]
    for i,r in enumerate(reader(root,w)):
        passage=r['passage'];tokens=r['tokens']
        assert i==passage['index']
        u=[z for _,z in tokens]
        text=passage['text'];matches=list(words.finditer(text))
        assert u==[m[0]for m in matches] and u==S[len(PP):len(PP)+len(u)]
        for m in re.finditer(r'\{([^{}]*)\}',text):
            n1=len(PP)+1+sum(z.end()<=m.start() for z in matches)
            n2=n1-1+len(words.findall(m[1]))
            assert words.findall(m[1])==S[n1-1:n2] and n2>=n1
            ln=L[n1-1];ch,nums,h=cache[ln]
            excerpts.append(dict(no=len(excerpts)+1,lo=n1,hi=n2,p=i,line=ln,last=L[n2-1],s=ch,nums=nums,h=h,text=' '.join(S[n1-1:n2]),pre=' '.join(S[max(len(PP),n1-7):n1-1]),post=' '.join(S[n2:min(len(PP)+len(u),n2+8)])))
        PP.extend([i]*len(tokens))
    assert len(PP)==len(S) and fragments==[(x['lo'],x['hi'])for x in excerpts]
    for i,ch,nums,k,line in heads:H.append([i,line,k,PP[k] if k<len(S) else None,ch,nums])
    return H,excerpts,names
def align(V,S,order,by,excerpts,notes):
    idx=defaultdict(list)
    for k,z in enumerate(S):idx[z].append(k)
    cases={}
    for line in notes.splitlines():
        if not line.strip():continue
        pos,addresses,reason,description=line.split('|')
        cases[int(pos)]=(addresses,reason,description)
    for x in excerpts:
        u=x['text'].split();n=len(u);c=x['s'];ns=x['nums']
        loc={by[c,a]for a in range(min(ns),max(ns)+1)if (c,a) in by} if ns else set()
        hits=[]
        for j in idx[u[0]]:
            if S[j:j+n]!=u or V[order[j]][0]!=V[order[j+n-1]][0]:continue
            k=order[j];last=order[j+n-1]
            scope='local' if k in loc else 'sura' if V[k][0]==c else 'global'
            hits.append((scope,[k,j+1,last]))
        best=[];kind=''
        if hits:
            for scope in ('local','sura','global'):
                best=[v for h,v in hits if h==scope]
                if not best:continue
                if scope=='sura' and n==1 and len(hits)>1:best=[v for _,v in hits]
                kind='ambiguous' if len(best)>1 else scope
                break
            x.update(mode='exact',scope=kind,count=len(best),hits=best)
        elif x['text']=='تم الكتاب بحمد الله تعالى':
            x.update(mode='end',scope='end',count=0,hits=[])
        else:
            addr,reason,note=cases.pop(x['lo'])
            comparison=[]
            for cv in addr.split(','):
                i=by[tuple(map(int,cv.split('.')))]
                _,_,st,ln,l=V[i]
                comparison.append([i,' '.join(S[st-1:st-1+l])])
            x.update(mode='different',scope='different',count=0,hits=[],reason=reason,note=note,witnesses=comparison)
    assert not cases
    return excerpts
def compute(root,w,mu,source,mu_raw=None):
    V,S,order,by,chap=verses(root,mu,mu_raw)
    heads,ex,names=gather(root,w,source)
    align(V,S,order,by,ex,Path(__file__).with_name('differences.txt').read_text('utf-8-sig'))
    return dict(verses=V,names=names,chapterNames=chap,spans=ex,heads=heads),S
