"""Index literal line-initial labels and selected spellings. Never renumber the source."""
from collections import Counter
from bisect import bisect_left,bisect_right
import re
from metrics import extract,lookup
forms=set('الشعر الشاعر الشعراء قالوا الاستعارة التجنيس المطابقة البديع التشبيه المدح الهجاء المجاز الطباق الكلام اللفظ المعنى شعر بيت أبيات البحر نواس دلامة دلف بشار دعبل البالغ المدرك العدل التوحيد الإيمان الوعد الوعيد الهدى الضلال الإرادة المشيئة القدرة العلم الزكاة الخراج الذبائح الرعية الحجة الجور الحق الطاعة الجهاد'.split())
def make(i,s,starts,lines,rawlines):
    entries=[];info=extract(rawlines,s)if i==2 else []
    rubric=lookup(info)
    for j,(a,b,ln,last,label,mark) in enumerate(info):
        lo=b+1;hi=(info[j+1][0]-1 if j+1<len(info)else len(s))
        assert lo<=hi
        p=bisect_right(starts,lo)-1
        entries.append([i,j+1,label,ln,lo,hi,p,mark,' '.join(s[lo-1:hi]),a==b,a])
    words=[]
    for k,u in enumerate(s):
        if u not in forms or k+1 in rubric:continue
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
