"""Look for a comparable written form under a heading that supplies its consonants."""
from collections import defaultdict
from contexts import variants

def eligible(stem,article):
    if not 3<=len(article)<=4 or len(stem)<len(article) or len(stem)>len(article)+4:return False
    i=0
    for ch in stem:
        if i<len(article) and ch==article[i]:i+=1
        elif ch not in 'تةانمسيوإأىءئ':return False
    return i==len(article)

def attest(rows,full,base,work):
    index=defaultdict(list)
    for t in rows:
        for stem,pre,suf in variants(t['surface']):
            if len(stem)==3 and (not pre and not suf or stem!=t['article'] and not pre):continue
            if len(stem)==3 and pre in ('و','ف','ك','ب','ل')and suf:continue
            index[stem].append((t,pre,suf))
    best={};heads=defaultdict(set);cache={}
    for p,(line,page,article,start,body)in enumerate(full):
        if not 3<=len(article)<=4:continue
        words=body.split()
        for j,z in enumerate(words):
            if z not in cache:cache[z]=[(b,pr,su)for b,pr,su in variants(z) if b in index]
            for stem,pr,su in cache[z]:
                if not eligible(stem,article):continue
                if len(stem)==3 and (pr or su) and not (pr=='ال'and not su):continue
                for t,pre,suf in index[stem]:
                    n=t['ordinal'];m=start+j
                    if p==t['passage'] or z==t['surface']:continue
                    if pre==pr and suf==su:continue
                    if len(stem)==3 and t['article']!=article and not pre.endswith(('ال','لل')):continue
                    if pre and suf and pr and su:continue
                    if len(stem)==4 and pre and suf and t['article']!=article:continue
                    heads[n].add(article)
                    local=article==t['article']
                    score=(local,len(stem),z==stem,not su,pr in ('','ال'),not suf,-abs(n-m),-m)
                    if n in best and best[n][0]>=score:continue
                    best[n]=(score,dict(ordinal=n,surface=t['surface'],matched=z,shared=stem,prefix=pre,suffix=suf,
                          other_prefix=pr,other_suffix=su,local=int(local),other_ordinal=m,passage=p,line=line,article=article,
                          context=' '.join(words[max(0,j-7):j]+['‹'+z+'›']+words[j+1:j+13]),
                          reader=f'{base}?work={work}&passage={p}&token={work}.w{m:08}'))
    return {str(k):dict(best[k][1],headings=' '.join(sorted(heads[k]))) for k in sorted(best)}

