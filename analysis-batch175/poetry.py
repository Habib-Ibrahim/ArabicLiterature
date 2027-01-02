"""Pair passages marked as verse in the four literary texts. Use source delimiters and the reader's Arabic word order."""
import re
from collections import defaultdict, Counter
from itertools import combinations
from bisect import bisect_right
from metrics import extract,lookup
ar=re.compile('[ء-يٮپگچژڤیک]+')
def linesets(i,s,starts,lines,raw):
    ignore=lookup(extract(raw,s)) if i==2 else {}
    rec=[];end=0
    for ln,line in enumerate(raw,1):
        if not line.startswith('# '):continue
        plus=ln
        while plus<len(raw) and raw[plus].startswith('~~'):plus+=1
        z=' '.join(x.removeprefix('~~') for x in raw[ln-1:plus])
        if i==2 and not re.match(r'^#\s*%',z):continue
        if i!=2 and '...' not in z:continue
        a=bisect_right(lines,ln-1)+1;b=bisect_right(lines,plus)
        while b>=a and b in ignore:b-=1
        if b-a+1<5:continue
        assert not any(n in ignore for n in range(a,b+1))
        assert a>end;end=b
        p=bisect_right(starts,a)-1
        rec.append([i,a,b,ln,lines[b-1],p,' '.join(s[a-1:b])])
    return rec
fold=str.maketrans('إأآى','اااي')
def key(x):return ''.join(x.split()).translate(fold)
def compare(books):
    # Complete lines with or without spacing/alif/ya variation, and equal-length lines differing at one word.
    ix=defaultdict(list);similar=defaultdict(list);out=[]
    for i,lines in enumerate(books,1):
        for r in lines:
            x=r[6];k=key(x);w=x.translate(fold).split()
            for a in ix[k]:
                if a[0]!=i:out.append([a,r,'exact' if x==a[6] else 'fold',-1])
            ix[k].append(r)
            if len(w)<7:continue
            for j in range(len(w)):
                sig=tuple(w[:j]+['*']+w[j+1:])
                for a in similar[sig]:
                    if a[0]!=i and k!=key(a[6]):out.append([a,r,'word',j])
                similar[sig].append(r)
    return sorted(out,key=lambda a:(a[0][0],a[0][1],a[1][0],a[1][1]))
if __name__=='__main__':
    from shared import get,load,raws,write
    books=[]
    for i in range(1,5):
        d=get(i);books.append(linesets(i,d['s'],[z[0]for z in d['b']],load(f'cache/raw{i}.gz')['lines'],raws(i)))
    out=compare(books);print([len(z)for z in books],len(out),Counter((x[0],y[0],k)for x,y,k,j in out))
    write('poems.json',out)
