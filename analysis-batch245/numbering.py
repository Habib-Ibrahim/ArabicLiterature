"""Index the successive titled sections of twenty works, based on the pinned source headings. Keep each word exactly once."""
from bisect import bisect_right
from collections import Counter
import re
forms=set('المروءة المروة كلب الكلب الكلاب الرغيف نباح كنيته يكنى يكني كناه الكنى الذرية خديجة فاطمة كلثوم واو الواو والميم الميم بالواو الطاغوت الكسائي جويبر خصيف متقاربتا تأوله يتأول قرءوا يقرءون تأول القرأة القراء القراءتين والتأويل تأويلات التأويلات الطبري الآملي قحطبة مخنف يزدجرد رستم بلخ الأشتر قتيبة المهلب السغد خراسان الفتوح الأزارقة حليف جرجان الأزد المدائن مرو المروذي الذمي الذمة أهل الميموني المناكير مناكير بمناكير بواطيل يتابع التسوية الإخبار التحديث وأخبرنا وحدثنا البغوي الشيوخ الضعفاء دحيم المروزي تاريخ وفيات أبقراط ابقراط جالينوس جالينس روفس سرابيون دياسقوريدوس ديسقوريدوس بديغورس ماسرجويه فليغريوس أريباسيوس اريباسيوس أبيذيميا ابيذيميا الرازيانج أغلوقن اغلوقن الحاوي الرازي قاطاجانس بختيشوع حنين ماسويه ماسوية الخوز كناش كتابه الميامر الأخلاط'.split())
forms.update('بولس يوحنا وجالينوس لجالينوس أبقراط وبقراط كناشه مقالة مقالته الميامر الرازيانج مارسرجيس تياذوق أهرن حبيش بضم بكسر بفتح القراءة قراءة وقراءة القراءات قراءات قراءتان القراءتان بقراءة مصحف حرفا المصاحف الإدغام'.split())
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
            label=' '.join(s[lo-1:lo+6])+'…'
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