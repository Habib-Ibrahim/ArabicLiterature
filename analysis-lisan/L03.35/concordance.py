"""Locate a comparable spelling under the proposed dictionary key, outside this batch."""
from collections import defaultdict
import re

def bare(w):
    if w.startswith('وال') and len(w)>5:return w[3:]
    if w.startswith('ال') and len(w)>4:return w[2:]
    return w

def concordance(by,articles,full,base,work):
    wanted=defaultdict(list)
    blocked={r['ordinal']for rs in by.values()for r in rs}
    for rank,rs in by.items():
        keys={r['reading'][1].split('@')[-1-int(r['reading'][2].endswith('@DMT'))] for r in rs if r['reading']}
        if len(keys)!=1:continue
        w=rs[0]['surface']
        if len(bare(w))<3:continue
        wanted[keys.pop(),bare(w)].append((rank,w))
    scores={};found={}
    def scan(words,article,line,p=None,start=None):
        for j,z in enumerate(words):
            if (article,bare(z)) not in wanted:continue
            n=start+j if start else 0
            if n in blocked:continue
            for i,w in wanted[article,bare(z)]:
                if n and any(t['passage']==p for t in by[i]):continue
                tail=words[j+1:j+12]
                before=words[max(0,j-4):j]
                score=(bool(tail),p is None,z==w,len(tail),-line)
                if i in scores and scores[i]>=score:continue
                excerpt=' '.join(before+['‹'+z+'›']+tail)
                url=base+(f'dictionary.html?line={line}' if p is None else f'?work={work}&passage={p}&token={work}.w{n:08}')
                scores[i]=score
                found[i]=dict(rank=i,surface=w,article=article,matched=z,kind='opening' if p is None else 'passage',
                              line=line,ordinal=n or '',context=excerpt,url=url)
    for a in articles:scan(re.findall('[ء-ي]+',a['opening']),a['headword'],int(a['line']))
    for p,(line,page,article,start,body) in enumerate(full):
        if article:scan(body.split(),article,line,p,start)
    return {str(k):found[k] for k in sorted(found)}
