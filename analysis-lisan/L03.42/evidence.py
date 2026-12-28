"""Gather comparison passages independently of all new analyses."""
from collections import defaultdict
from passages import ranked_pairs
from concordance import open_matches
from collect import check, load, xz, pack, Path, sys

def compare(rows,full,articles):
    base='https://habib-ibrahim.github.io/ArabicLiterature/'
    work='openiti_360f74a2cb9aafbf822916ff'
    def url(work,p,n):return f'{base}?work={work}&passage={p}&token={work}.w{n:08}'
    by=defaultdict(list)
    for t in rows:by[t['rank']].append(dict(t,variant=''))
    openings=open_matches(by,articles,base)
    pairs=ranked_pairs(rows,full,base,work)
    bound=defaultdict(list); parallel=defaultdict(list)
    # Search for a second rendering with the same flanks. Omit the
    # centre, tolerate one changed word or a pair with a different boundary.
    heads=defaultdict(list); tails=defaultdict(list)
    for t in rows:
        l=t['left'].split();r=t['right'].split()
        if len(l)>=3:heads[tuple(l[-3:])].append(t)
        if len(r)>=3:tails[tuple(r[:3])].append(t)
    def match(t,p,words,j,k,typ):
        n=t['ordinal']
        if t['passage']==p:return
        l=t['left'].split();r=t['right'].split()
        a=b=0
        while a<min(j,len(l)) and l[-a-1]==words[j-1-a]:a+=1
        while b<min(len(words)-k,len(r))and r[b]==words[k+b]:b+=1
        if typ=='boundary':
            if a+b==0:return
        elif a+b<5 or min(a,b)>=2:return
        text=' '.join(words[j:k])
        entry=full[p]
        m=entry[3]+j
        if typ=='boundary':dest=bound
        else:dest=parallel
        score=(a+b,min(a,b),entry[2]!=t['article'],-m)
        if dest[n] and score<=dest[n][0]:return
        dest[n]=[score,dict(ordinal=n,surface=t['surface'],matched=text,other_ordinal=m,passage=p,line=entry[0],
                   article=entry[2],left=a,right=b,context=' '.join(words[max(0,j-10):j]+['‹'+text+'›']+words[k:k+10]),reader=url(work,p,m))]
    wanted=defaultdict(list)
    for t in rows:
        if len(t['surface'])>=4:wanted[t['surface']].append(t)
    for p,(_,_,article,start,body) in enumerate(full):
        z=body.split()
        for j,w in enumerate(z):
            if j+1<len(z):
                for t in wanted.get(w+z[j+1],()):match(t,p,z,j,j+2,'boundary')
            if j>=3:
                for t in heads.get(tuple(z[j-3:j]),()):match(t,p,z,j,j+1,'edge')
            if j+3<len(z):
                for t in tails.get(tuple(z[j+1:j+4]),()):match(t,p,z,j,j+1,'edge')
    return dict(pairs=pairs,openings=openings,edges={str(n):t for n,(_,t) in parallel.items()},
                boundaries={str(n):t for n,(_,t) in bound.items()})
if __name__=='__main__':
    history,scratch=map(Path,sys.argv[1:])
    data=compare(load(scratch/'targets.gz'),load(scratch/'text.gz'),xz(history/'L03.1/articles.csv.xz'))
    pack(scratch/'evidence.gz',data)
    print({k:len(v)for k,v in data.items()})

