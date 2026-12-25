"""Contextual review of shorter verse parallels. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest exact spans within a verse, before contextual adjudication.
EXACT={
    1025813:('33:33:1',3), 2756847:('35:19:3|40:58:3',4), 2756868:('35:19:3|40:58:3',3),
    429066:('33:49:22',3), 2039032:('15:30:4|38:73:4',4),
    869838:('4:11:8',4), 2181879:('4:11:8',4), 2039768:('4:11:8',4),
    2626845:('3:20:4',2), 1879988:('33:61:2',2), 1370583:('14:21:11|40:47:12',4),
    251118:('5:45:21',2), 559038:('55:6:1',3), 2290259:('55:6:1',3), 2290606:('53:1:1',3)
}
# Direct parallel, basis, related or rejected location outside the direct set, note.
CANDIDATES={
    1025813:('33:33:1','short','','صرّح بالآية واختلف في الاشتقاق. لا يقتضي تحديد المرجع اختيار الجذر.'),
    2756847:('35:19:3','short','','تتطابق «وما يستوي الأعمى والبصير» مع فاطر وغافر، وتعيّنها تتمة «ولا الظلمات ولا النور ولا الظل ولا الحرور» من فاطر.'),
    2756868:('','gloss','35:19:3','بعد التلاوة يشرح الزجاج المثل بقوله «والمعنى وما يستوي الأعمى عن الحق وهو الكافر».'),
    429066:('33:49:22','short','','في الاستشهاد على تسمية التسريح طلاقا «وسرحوهن سراحا جميلا».'),
    2039032:('15:30:4|38:73:4','short','','سئل عن التوكيد في «فسجد الملائكة كلهم أجمعون». لا تعيّن العبارة إحدى السورتين.'),
    869838:('','gloss','4:11:8','تطبيق قسمة المواريث في شرح «شفعا ووترا» من الشعر في طير، ومثله في زعم.'),
    2181879:('','gloss','4:11:8','شرح «شفعا ووترا» وقسمة الميراث في زعم، ومثله في طير. لا نعدّه نقلا مستقلا.'),
    2039768:('','gloss','4:176:41','«للذكر مثل حظ الأنثيين» تطابق آية الأولاد لفظا، لكن السياق بعد «يستفتونك» في الإخوة والكلالة. وردت «فللذكر» بالفاء في آخر النساء.'),
    2626845:('','excluded','3:20:4','حديث معاوية القشيري «أسلمت وجهي إلى الله وتخليت». وفي آل عمران «أسلمت وجهي لله».'),
    1879988:('','gloss','3:112:4–5','شرح «ضربت عليهم الذلة» بعد التلاوة. اتصلت «أينما» هنا وانفصلت في النقل السابق «أين ما». لا نحيل إلى الأحزاب لمجرد تطابق «أينما ثقفوا».'),
    1370583:('14:21:11|40:47:12','short','','في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
    251118:('','excluded','5:45:21','«فهو كفارة لخطاياه» في خبر ما يصيب المؤمن من مكروه، وفي المائدة «فمن تصدق به فهو كفارة له».'),
    559038:('55:6:1','short','','في تفسير الفراء لقوله تعالى «والنجم والشجر يسجدان» في سجد.'),
    2290259:('55:6:1','short','','«قال الله تعالى والنجم والشجر يسجدان» في نجم.'),
    2290606:('53:1:1','short','','«وفي التنزيل العزيز والنجم إذا هوى» وشرح أبو إسحاق القسم.'),
    1500488:('','gloss','2:115:4','«يقول أينما تولوا فاقصدوا وجه الله» تفسير بعد التلاوة «فأينما تولوا فثم وجه الله» بالفاء.'),
    2537132:('','excluded','11:105:2','يحكي «وقرئ يوم تأت» بالتاء عند بيان حذف الياء. في الجدول «يوم يأت» بالياء في أوله. يحتاج الرسم إلى مقابلة.')
}

def reference(n,original):
    if n not in CANDIDATES:
        return (original,'L03.1' if original else '','','')
    if original:
        raise ValueError('Existing reference '+str(n))
    return CANDIDATES[n]

def verify_ledger(rows,path):
    if hashlib.sha256(path.read_bytes()).hexdigest()!=LEDGER:
        raise ValueError('Expected the L02.24 lexical export')
    with path.open(encoding='utf-8-sig',newline='') as f:
        q=list(csv.DictReader(f))
    index=defaultdict(list)
    for k,item in enumerate(q):
        index[item['Surface']].append(k)
    reviewed=set()
    for r in rows:
        n=int(r['ordinal'])
        hits=[]
        for k in index[r['surface']]:
            loc=q[k]['QAC']
            verse=loc.rsplit(':',1)[0]
            count=1
            for d,words in ((-1,r['left'].split()[::-1]),(1,r['right'].split())):
                for j,w in enumerate(words,1):
                    i=k+d*j
                    if not 0<=i<len(q) or q[i]['Surface']!=w or q[i]['QAC'].rsplit(':',1)[0]!=verse:
                        break
                    count+=1
            if count>=2:
                hits.append((loc,count))
        if r['parallel']:
            if not set(r['parallel'].split('|')) <= {loc for loc,count in hits if count>=5}:
                raise ValueError(('Inherited parallel',n,hits))
        elif hits:
            longest=max(length for _,length in hits)
            hits=[pair for pair in hits if pair[1]==longest]
            if EXACT.get(n)!=('|'.join(loc for loc,_ in hits),longest):
                raise ValueError((n,hits))
            reviewed.add(n)
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|{1500488,2537132}:
        raise ValueError('Reference coverage')
    by={item['QAC']:item['Surface'] for item in q}
    source={int(r['ordinal']):' '.join([r['left'],r['surface'],r['right']]) for r in rows}
    for n,(direct,basis,other,_) in CANDIDATES.items():
        if direct:
            if basis!='short' or not set(direct.split('|'))<=set(EXACT[n][0].split('|')):
                raise ValueError(('Invalid direct match',n))
        elif basis not in {'gloss','excluded'} or other.split('–')[0] not in by:
            raise ValueError(('Missing context',n))
    for n,phrase,verse,first,expected in [
        (1500488,'يقول أينما تولوا فاقصدوا','2:115',4,'فأينما تولوا فثم'),
        (2537132,'وقرئ يوم تأت بحذف الياء','11:105',1,'يوم يأت'),
        (1879988,'ضربت عليهم الذلة أينما ثقفوا','3:112',1,'ضربت عليهم الذلة أين ما ثقفوا'),
        (2039768,'للذكر مثل حظ الأنثيين','4:176',38,'فللذكر مثل حظ الأنثيين'),
        (2756847,'ولا الظلمات ولا النور','35:20',1,'ولا الظلمات ولا النور')]:
        words=expected.split()
        if phrase not in source[n] or words!=[by[f'{verse}:{first+j}'] for j in range(len(words))]:
            raise ValueError(('Context check',n))
    print('Replayed',len(CANDIDATES),'contextual reference decisions')
