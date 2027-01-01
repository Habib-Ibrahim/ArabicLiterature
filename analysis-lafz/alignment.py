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
            chapter+=1
            names[chapter]=re.sub(r'\bms\d+\b *','',line.lstrip('#| '))
            heads.append([i,chapter,number,len(S),line])
            continue
        if line.startswith(('#META','##','# #')) or (line.startswith('#') and not line.startswith('# ')):continue
        u=words.findall(line);S.extend(u);L.extend([i]*len(u))
        cache[i]=(chapter,number,heads[-1][0] if heads else 0)
    assert len(names)==21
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
        PP.extend([i]*len(tokens))
    assert len(PP)==len(S)
    for n1,n2 in fragments:
        assert n1<=n2
        ln=L[n1-1];ch,nums,h=cache[ln]
        excerpts.append(dict(no=len(excerpts)+1,lo=n1,hi=n2,p=PP[n1-1],q=PP[n2-1],line=ln,last=L[n2-1],s=ch,nums=nums,h=h,text=' '.join(S[n1-1:n2]),pre=' '.join(S[max(0,n1-7):n1-1]),post=' '.join(S[n2:n2+8])))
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
        u=x['text'].split();n=len(u)
        hits=[]
        for j in idx[u[0]]:
            if S[j:j+n]!=u or V[order[j]][0]!=V[order[j+n-1]][0]:continue
            hits.append([order[j],j+1,order[j+n-1]])
        if hits:
            x.update(mode='exact',scope='ambiguous' if len(hits)>1 else 'global',count=len(hits),hits=hits)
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
