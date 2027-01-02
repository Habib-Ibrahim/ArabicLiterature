"""Index literal line-initial labels and selected spellings. Never renumber the source."""
from collections import Counter
from bisect import bisect_left,bisect_right
import re
pattern=re.compile(r'^(?:# |### \| )\s*(?:\*\s*)?(\d+)')
forms=set('حدثنا حدثني أخبرنا أخبرني أبنا أنبأنا حدثنى أخبرنى سمعت وحدثنا وحدثني وأخبرنا دثنا دثني قثنا ثنا وثنا نا ونا ثني وثني دنا أنا'.split())
def make(i,s,starts,lines,rawlines):
    found=[(ln,int(m[1]),line[:100]) for ln,line in enumerate(rawlines,1) if i in (3,4,6,7) and (m:=pattern.match(line))
           # Exclude verse references wrapping from a previous line.
           and not (ln>1 and line[m.end():].lstrip().startswith(']') and re.search(r'\[[^\]]*:\s*$',rawlines[ln-2]))]
    nums=Counter(v for ln,v,line in found)
    entries=[]
    for j,(ln,v,line) in enumerate(found):
        lo=bisect_left(lines,ln)+1
        hi=bisect_left(lines,found[j+1][0]) if j+1<len(found) else len(s)
        p=bisect_right(starts,lo)-1 if hi>=lo else None
        previous=found[j-1][1] if j else 0
        text=' '.join(s[lo-1:hi])
        if p is None:lo=hi=None
        entries.append([i,j+1,v,ln,lo,hi,p,line,text,nums[v]>1,previous if previous+1!=v else None])
    words=[]
    for k,u in enumerate(s):
        if u not in forms or i==5 and rawlines[lines[k]-1].startswith("|"):continue
        n=k+1;p=bisect_right(starts,n)-1
        lo=max(starts[p],n-6);hi=min(n+6,starts[p+1]-1 if p+1<len(starts) else len(s))
        words.append([i,n,u,lines[k],p,' '.join(s[lo-1:k]),' '.join(s[n:hi])])
    return entries,words
if __name__=='__main__':
    from shared import get,load,raws,write
    all_entries=[];all_words=[]
    for i in range(1,11):
        d=get(i)
        e,u=make(i,d['s'],[z[0]for z in d['b']],load(f'cache/raw{i}.gz')['lines'],raws(i))
        all_entries+=e;all_words+=u
        print(i,len(e),sum(x[6] is None for x in e),sum(x[9]for x in e),sum(x[10]!=None for x in e),len(u))
    print(len(all_entries),len(all_words),Counter(r[2] for r in all_words))
    write('numbers.json',dict(entries=all_entries,words=all_words))
