"""Index literal line-initial labels and selected spellings. Never renumber the source."""
from collections import Counter
from bisect import bisect_left,bisect_right
import re
forms=set('ملك وملك فملك الملك ملكه ولد وولد سنة وسنة بويع وبويع توفي وتوفي فتوفي مات ومات الإنجيل والإنجيل إنجيل انجيل إنجيله التوراة الزبور السفر متى ومتى فمتى المتى مرقس ومرقس لوقا ولوقا يوحنا ويوحنا ايسوع فبايسوع المعمودية السليح ابقراط المجسطي'.split())
def make(i,s,starts,lines,rawlines):
    # Retain exact dates immediately following the year noun in the source.
    # ms and Page marks are transparent. A heading or another word stops the match.
    entries=[];pending=None;k=0
    toks=re.compile(r'PageV[A-Z0-9]+P\d+|ms\d+|[ء-يٮپگچژڤیک]+|\d+|[^\s~#]')
    for ln,line in enumerate(rawlines,1):
        if line.startswith(('##','# #')) or line.startswith('#') and not line.startswith('# '):
            pending=None;continue
        if line.startswith('# '):pending=None
        for match in toks.finditer(line):
            x=match[0]
            if x.startswith(('PageV','ms')):continue
            if re.fullmatch('[ء-يٮپگچژڤیک]+',x):
                k+=1
                assert lines[k-1]==ln and s[k-1]==x
                pending=(ln,k) if x in ('سنة','وسنة') else None
                continue
            if pending and x.isdigit():
                first,n=pending
                p=bisect_right(starts,n)-1
                raw=' '.join(rawlines[first-1:ln])
                entries.append([i,len(entries)+1,int(x),first,n,n,p,raw,s[n-1],n>=189694,ln])
            pending=None
    assert k==len(s)

    words=[]
    for k,u in enumerate(s):
        if u not in forms:continue
        n=k+1;p=bisect_right(starts,n)-1
        lo=max(starts[p],n-6);hi=min(n+6,starts[p+1]-1 if p+1<len(starts) else len(s))
        words.append([i,n,u,lines[k],p,' '.join(s[lo-1:k]),' '.join(s[n:hi])])
    return entries,words
if __name__=='__main__':
    from shared import get,load,raws,write
    all_entries=[];all_words=[]
    for i in range(1,2):
        d=get(i)
        e,u=make(i,d['s'],[z[0]for z in d['b']],load(f'cache/raw{i}.gz')['lines'],raws(i))
        all_entries+=e;all_words+=u
        print(i,len(e),sum(x[6] is None for x in e),sum(x[9]for x in e),sum(x[10]!=None for x in e),len(u))
    print(len(all_entries),len(all_words),Counter(r[2] for r in all_words))
    write('numbers.json',dict(entries=all_entries,words=all_words))
