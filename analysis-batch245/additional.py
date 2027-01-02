"""Index biography headlines, their continuation lines and Qur'anic excerpts outside or inside reader numbering.
Braced headings and explicit QB/QE spans remain separate from the numbered citation audit."""
import re
from collections import Counter,defaultdict
from citations import fold
from alignment import words
from bisect import bisect_right
def addenda(i,lines,con):
    V,S,O,_,_,_,_=con
    names=[];quotes=[];group=''
    for j,x in enumerate(lines):
        if not x.startswith('### '):continue
        if not x.startswith('### $'):
            group=' '.join(words.findall(x))[:120]
            continue
        end=j
        while end+1<len(lines) and lines[end+1].startswith('~~'):end+=1
        raw=' '.join([x]+[line[2:]for line in lines[j+1:end+1]])
        m=re.match(r'^### \$+\s*\*?\s*(?:(\d+)\s*[-.)]\s*)?(.*)',raw)
        t=re.sub(r'\b(?:PageV\d+P\d+|ms\d+)\b','',m[2] if m else raw)
        names.append([i,j+1,end+1,group,int(m[1])if m and m[1] else None,' '.join(t.split()),raw,len(names)+1])
    ix=defaultdict(list)
    for j,t in enumerate(S):ix[fold(t)].append(j)
    def record(a,b,tx,kind):
        w=words.findall(tx);n=len(w);z=list(map(fold,w));hits=[];status='unmatched'
        if kind=='broken':status='broken'
        elif n:
            for j in ix.get(z[0],[]):
                if j+n>len(S) or V[O[j]][0]!=V[O[j+n-1]][0]:continue
                if list(map(fold,S[j:j+n]))!=z:continue
                hits.append([O[j],O[j+n-1],j+1,' '.join(S[j:j+n]),int(w==S[j:j+n])])
            if n<3:status='short'
            elif hits:status='many' if len(hits)>1 else 'exact' if hits[0][-1] else 'fold'
        quotes.append([i,a+1,b+1,int(lines[a].startswith('### ')),' '.join(w),status,len(hits),hits[:5],kind])
    pending=None
    for j,line in enumerate(lines):
        if line.startswith('### '):
            if pending is not None:
                record(pending[0],pending[0],lines[pending[0]],'broken');pending=None
            if i in (5,18):
                for m in re.finditer(r'\{([^{}]+)\}',line):record(j,j,m[1],'heading')
        for m in re.finditer('@Q[BE]@',line):
            if m[0]=='@QB@':
                if pending is not None:record(pending[0],pending[0],lines[pending[0]],'broken')
                pending=(j,m.end())
            elif pending is None:record(j,j,line,'broken')
            else:
                a,k=pending
                tx=line[k:m.start()] if a==j else ' '.join([lines[a][k:]]+lines[a+1:j]+[line[:m.start()]])
                record(a,j,tx,'QB')
                pending=None
    if pending is not None:record(pending[0],pending[0],lines[pending[0]],'broken')
    assert sum(2 if x[8]=='QB' else 1 for x in quotes if x[8]!='heading')==sum(x.count('@QB@')+x.count('@QE@') for x in lines)
    return names,quotes
if __name__=='__main__':
    from shared import raws,root,write,read
    from citations import concordance
    co=concordance(root,read('mushaf.json'));nn=[];qq=[]
    for i in range(1,21):
        a,b=addenda(i,raws(i),co)
        nn+=a;qq+=b
        print(i,len(a),len(b),Counter(x[5]for x in b),flush=True)
    print(len(nn),Counter(x[0]for x in nn),sum(x[1]!=x[2]for x in nn),sum(x[4] is None for x in nn))
    print(len(qq),Counter(x[5]for x in qq),Counter(x[8]for x in qq))
    write('additional.json',dict(names=nn,quotes=qq))