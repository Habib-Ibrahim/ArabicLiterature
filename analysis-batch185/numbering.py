"""Index the successive titled sections of ten works, including the numbered note in the Tabari response. Keep each word exactly once."""
from bisect import bisect_right
from collections import Counter
import re
forms=set('سألت وسألت وسالت وسالته سألني تسأل السؤال والسوال المسألة الجواب والجواب جوابه فقلت قلت قيل يقال فاعلم اعلم واعلم فافهم ندين وندين الدين الإيمان التوحيد العدل الله القرآن النبوة نبوة الإمام الإمامة الطاعة العقل العقول عقله الحجة حجة الدليل النظر العلم المعرفة القدرة الاسم والمسمى المسمى الخشية الحكمة الورع أصل وأصل وفرع وفرعه العمل الأعمال الصور والصور صور صورة وصورة وصورتان وصور صورا النفخ النفخة الروح الأرواح القيامة الجنة النار الثواب الوعيد الوعد الذمي والذمي ذمي الذمة الزكاة الأموال الأغنياء الفقراء الحق الحكم الحدود الجهاد الجزية الصدقة الصدقات الصلاة'.split())
def make(i,s,starts,lines,rawlines):
    secs={};notes={};words=[];entries=[]
    for j,u in enumerate(rawlines,1):
        if not u.startswith('### '):continue
        lo=bisect_right(lines,j)+1
        if lo>len(s):continue
        label=re.sub(r'^### \|+\s*(?:AUTO )?','',u).strip().strip('[]').strip()
        secs[lo]=(j,label,u,'heading')
    if i==7:
        j=next(j for j,u in enumerate(rawlines,1) if u.startswith('# (1) في (ب)'))
        k=next(k for k in range(j+1,len(rawlines)+1)if rawlines[k-1].startswith('# '))
        a,b=bisect_right(lines,j-1)+1,bisect_right(lines,k-1)+1
        assert (a,b)==(161,208)
        secs[a]=(j,'حاشية في اسم الطبري ونسبة الطبريين',rawlines[j-1],'note')
        secs[b]=(k,'تتمة الجواب بعد الحاشية',rawlines[k-1],'resume')
        notes[a]=b-1
    keys=sorted(secs);assert keys[0]==1
    for j,a in enumerate(keys):
        ln,label,mark,mode=secs[a];b=(keys[j+1]-1 if j+1<len(keys)else len(s))
        p=bisect_right(starts,a)-1
        entries.append([i,j+1,label,ln,a,b,p,mark,' '.join(s[a-1:b]),mode,a])
    for n,u in enumerate(s,1):
        if u not in forms or any(a<=n<=b for a,b in notes.items()):continue
        p=bisect_right(starts,n)-1
        lo=max(starts[p],n-6);hi=min(n+6,starts[p+1]-1 if p+1<len(starts) else len(s))
        words.append([i,n,u,lines[n-1],p,' '.join(s[lo-1:n-1]),' '.join(s[n:hi])])
    return entries,words
if __name__=='__main__':
    from shared import get,load,raws,write
    all_entries=[];all_words=[]
    for i in range(1,11):
        d=get(i)
        e,u=make(i,d['s'],[z[0]for z in d['b']],load(f'cache/raw{i}.gz')['lines'],raws(i))
        all_entries+=e;all_words+=u
        print(i,len(e),len(u))
    print(len(all_entries),len(all_words),Counter(x[8].split()[0]for x in all_entries if x[0]==6))
    write('numbers.json',dict(entries=all_entries,words=all_words))
