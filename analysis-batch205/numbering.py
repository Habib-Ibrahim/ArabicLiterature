"""Index the successive titled sections of twenty works, based on the pinned source headings. Keep each word exactly once."""
from bisect import bisect_right
from collections import Counter
import re
forms=set('فرسخا فرسخ فرسخين فرسخان فراسخ والفرسخ ميل ميلا اميال ميلين جيحون قحطبة مائتا مائتى اثنا اثنى الفا دجلة الشاهجان مروروذ مروالروذ الغنا القينة الكرينة الجرادتان بهلبذ زينب طويس زفر ثقة أسانيد الإمام إمام الإمامة النبوة قياس القياس العقل الدليل التشبيه المجبرة الاستطاعة الاختيار الجبر القدر المعصية العرش الكرسي كرسيه كرسي القرآن المنزلة الطاغوت المشام قحطبة الحسن إبراهيم الإمام المنصور السفاح العباس العباسيين بني الرايات الخراساني مسلم مسعود خراسان الكوفة المدينة بغداد مرو الحميمة جرجان نهاوند أصبهان اصبهان الاهواز بلخ الرساتيق كورة كور رساتيق البريد بريد فرسخ فرسخا فراسخ ميل ميلا أميال اميال دينار درهم الخراج الطريق مسيرة طريق طرق دجلة الفرات جيحون ناحية مدينة الغناء الصوت العود الدف الطرب الإيقاع وسمعت ثقة ضعيف البرديجي برديج الزهري النسائي أبو أبي بنسب السنة سنة سنته بسنة وسنة والسنة لسنة وسنته وسنتهم سن السنن الحديث الكتاب القرآن الوحي الرسول الأنبياء آدم إبليس سليمان يونس أيوب يوسف داود موسى إبراهيم الخطيئة الخطيئات خطيئة الخطايا الذنب الذنوب التوبة النبوة المنزلة المنزلتين المؤمن المؤمنون الفاسق الفاسقين الفساق الكفر الكافر الكافرين المشركين الكافرين الإسلام الإيمان النفاق المنافقين الطاعة العقاب الثواب الكبائر الفسق الوعيد الوعد المرجئة الخوارج والمرجئة الزيدية المجبرة الشرك الصالحات الأعمال الحجة العقل العدل القضاء القدر الحسن القبيح الحكم القسط الظالمين الجهاد الجزية الحد الإحصان موالاة الاستعانة سئل سألت سالت وسالته قالوا فقلت فقلنا قلت الجواب والجواب النفس نفسك الهوى الإخلاص الدنيا أحد واحد الواحد البصير العزيز العزة الجسم الأجسام الإرادة إرادته العلم القدرة الحي نفسه وجه وجهه الوجه السميع البصر السمع'.split())
def make(i,s,starts,lines,rawlines):
    secs={};notes={};words=[];entries=[]
    for j,u in enumerate(rawlines,1):
        if not u.startswith('### '):continue
        if u.startswith('### $'):continue
        lo=bisect_right(lines,j)+1
        if lo>len(s):continue
        label=re.sub(r'^### \|+\s*(?:AUTO )?','',u).strip()
        if label.startswith('[')and label.endswith(']'):label=label[1:-1].strip()
        label=re.sub(r'\b(?:ms\d+|PageV\d+P\d+)\s*','',label)
        kind='heading'
        if '|EDITOR|' in u:label='مقدمة المحقّقين';kind='editor'
        elif '|PARATEXT' in u:label='نصّ موازٍ في المصدر';kind='note'
        elif '|APPENDIX' in u:label='ملحق';kind='appendix'
        if not label:
            label={(15,1):'افتتاح الكتاب',(17,172):'الطبقة الأولى',(20,28):'السؤال عن زغبة',(20,40):'السؤال عن محمد بن عبد الله'}.get((i,lo),' '.join(s[lo-1:lo+5])+'…')
            kind='unnamed'
        secs[lo]=(j,label,u,kind)
    if 1 not in secs:secs[1]=(lines[0],'افتتاح الكتاب',rawlines[lines[0]-1],'opening')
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
    for i in range(1,21):
        d=get(i)
        e,u=make(i,d['s'],[z[0]for z in d['b']],load(f'cache/raw{i}.gz')['lines'],raws(i))
        all_entries+=e;all_words+=u
        print(i,len(e),len(u))
    print(len(all_entries),len(all_words),Counter(x[0]for x in all_entries))
    write('numbers.json',dict(entries=all_entries,words=all_words))
