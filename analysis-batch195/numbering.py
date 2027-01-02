"""Index the successive titled sections of ten works, based on the pinned source headings. Keep each word exactly once."""
from bisect import bisect_right
from collections import Counter
import re
forms=set('السنة سنة سنته بسنة وسنة والسنة لسنة وسنته وسنتهم سن السنن الحديث الكتاب القرآن الوحي الرسول الأنبياء آدم إبليس سليمان يونس أيوب يوسف داود موسى إبراهيم الخطيئة الخطيئات خطيئة الخطايا الذنب الذنوب التوبة النبوة المنزلة المنزلتين المؤمن المؤمنون الفاسق الفاسقين الفساق الكفر الكافر الكافرين المشركين الكافرين الإسلام الإيمان النفاق المنافقين الطاعة العقاب الثواب الكبائر الفسق الوعيد الوعد المرجئة الخوارج والمرجئة الزيدية المجبرة الشرك الصالحات الأعمال الحجة العقل العدل القضاء القدر الحسن القبيح الحكم القسط الظالمين الجهاد الجزية الحد الإحصان موالاة الاستعانة سئل سألت سالت وسالته قالوا فقلت فقلنا قلت الجواب والجواب النفس نفسك الهوى الإخلاص الدنيا أحد واحد الواحد البصير العزيز العزة الجسم الأجسام الإرادة إرادته العلم القدرة الحي نفسه وجه وجهه الوجه السميع البصر السمع'.split())
def make(i,s,starts,lines,rawlines):
    secs={};notes={};words=[];entries=[]
    for j,u in enumerate(rawlines,1):
        if not u.startswith('### '):continue
        lo=bisect_right(lines,j)+1
        if lo>len(s):continue
        label=re.sub(r'^### \|+\s*(?:AUTO )?','',u).strip()
        if label.startswith('[')and label.endswith(']'):label=label[1:-1].strip()
        label=re.sub(r'\b(?:ms\d+|PageV\d+P\d+)\s*','',label)
        secs[lo]=(j,label,u,'heading')
    if i==9:
        assert s[1510:1513]==['قال','في','الام']
        secs[1511]=(lines[1510],'خاتمة منقولة من الأصل',rawlines[lines[1510]-1],'note')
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
    print(len(all_entries),len(all_words),Counter(x[0]for x in all_entries))
    write('numbers.json',dict(entries=all_entries,words=all_words))
