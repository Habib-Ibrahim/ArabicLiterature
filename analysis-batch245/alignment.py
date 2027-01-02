"""Recreate the comparison of unmarked verbal parallels with the numbered Mushaf.
Inputs are the digital passages in this repository and the pinned OpenITI text.
"""
import gzip,json,sys,re,hashlib
from collections import Counter,defaultdict
from pathlib import Path
from bisect import bisect_right
words=re.compile('[ء-يٮڡپگچژڤیک]+')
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
def align(root,w,mu,source=None,mu_raw=None):
    V,S,order,by,chap=verses(root,mu,mu_raw)
    heads=[];section={};names={};pp=[];u=[];lines=[];bounds=[]
    assert source and digest(source)==w['source']
    for i,line in enumerate(source.decode('utf-8-sig').splitlines(),1):
        if line.startswith("### "):
            c=len(heads)+1
            heads.append([i,line,len(u),None,c,[]])
            names[c]=re.sub(r'\bms\d+\b *','',line.lstrip('#| '))
            continue
        if line.startswith(('#META','##','# #')) or (line.startswith('#') and not line.startswith('# ')):continue
        ww=words.findall(line)
        u.extend(ww);lines.extend([i]*len(ww));section[i]=len(heads)
    for i,row in enumerate(reader(root,w)):
        assert i==row['passage']['index']
        vals=[z for _,z in row['tokens']]
        assert vals==u[len(pp):len(pp)+len(vals)]
        bounds.append((len(pp),len(pp)+len(vals)))
        pp.extend([i]*len(vals))
    assert len(u)==len(pp)
    for h in heads:
        if h[2]<len(u):h[3]=pp[h[2]]
    # Longest exact phrase starting at the first qualifying token in a passage.
    # Short paraphrases, distant omissions and cross-paragraph runs are outside this index.
    K=6
    qidx=defaultdict(list)
    for j in range(len(S)-K+1):
        if V[order[j]][0]==V[order[j+K-1]][0]:qidx[tuple(S[j:j+K])].append(j)
    excerpts=[]
    for f,t in bounds:
        k=f
        while k+K<=t:
            best=0;hits=[]
            for j in qidx.get(tuple(u[k:k+K]),()):
                m=K
                while k+m<t and j+m<len(S) and u[k+m]==S[j+m] and V[order[j+m]][0]==V[order[j]][0]:m+=1
                if m>best:best=m;hits=[]
                if m==best:hits.append([order[j],j+1,order[j+m-1]])
            if not best:k+=1;continue
            c=section[lines[k]];excerpts.append(dict(no=len(excerpts)+1,lo=k+1,hi=k+best,p=pp[k],q=pp[k],line=lines[k],last=lines[k+best-1],s=c,nums=[],h=heads[c-1][0] if c else None,text=' '.join(u[k:k+best]),pre=' '.join(u[max(f,k-8):k]),post=' '.join(u[k+best:min(t,k+best+8)]),hits=hits,count=len(hits),mode='exact',scope='global' if len(hits)==1 else 'ambiguous'))
            k+=best
    return dict(verses=V,names=names,chapterNames=chap,spans=excerpts,heads=heads),S
compute=align
