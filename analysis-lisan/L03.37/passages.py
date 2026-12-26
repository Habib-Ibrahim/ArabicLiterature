"""Find other passages with identical words on each side of the target.

The compared word is deliberately left out of the search key. Each pair is
a lead for comparison, never a correction or a claim of independent witnesses.
"""
from collections import defaultdict

def find_pairs(rows, full, url, work):
    terms = defaultdict(list)
    for t in rows:
        l, r = t['left'].split(), t['right'].split()
        if len(l)>=2 and len(r)>=2:
            terms[l[-2],l[-1],r[0],r[1]].append(t)
    best = {}
    counts = defaultdict(int)
    for p,(line,page,article,start,body) in enumerate(full):
        words=body.split()
        for j in range(2,len(words)-2):
            key=words[j-2],words[j-1],words[j+1],words[j+2]
            if key not in terms:continue
            for t in terms[key]:
                if p==t['passage']:continue
                l,r=t['left'].split(),t['right'].split()
                a=b=2
                while a<min(j,len(l)) and words[j-a-1]==l[-a-1]:a+=1
                while b<min(len(r),len(words)-j-1) and words[j+b+1]==r[b]:b+=1
                n=t['ordinal']
                counts[n]+=1
                score=(a+b,min(a,b),article!=t['article'],-start-j)
                if n in best and score<=best[n][0]:continue
                z=words[j]
                best[n]=(score,dict(ordinal=n,rank=t['rank'],surface=t['surface'],matched=z,
                   same=int(t['surface']==z),shared_left=' '.join(l[-a:]),shared_right=' '.join(r[:b]),
                   other_ordinal=start+j,passage=p,line=line,article=article,
                   context=' '.join(words[max(0,j-10):j]+['‹'+z+'›']+words[j+1:j+11]),
                   reader=f'{url}?work={work}&passage={p}&token={work}.w{start+j:08}'))
    return {str(n):dict(best[n][1],candidates=counts[n]) for n in sorted(best)}

