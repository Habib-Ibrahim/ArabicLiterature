"""Contextual review of shorter verse parallels. Use the exact L02.24 lexical CSV."""
from pathlib import Path
from collections import defaultdict
import hashlib,csv
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Ordinal, candidate QAC location, number of exactly shared words, and decision.
# match=0 records a spelling difference inside a five-word quotation.
CANDIDATES={
    39708:('12:85:2',0,True,'ورد «كقوله تعالى» واختلف الرسم في «تفتؤا» بعد تالله. حُفظ رسم اللسان.'),
    846041:('28:23:24',3,True,'صدّر الشاهد بقوله «وفي التنزيل العزيز».'),
    846056:('28:23:24',3,False,'بعد «كأنه قال» أعاد ابن سيده صياغة المثال بإظهار المفعول المحذوف «إبلهم».'),
    846446:('28:23:24',3,True,'ورد «وقوله تعالى» ثم فسّر الرجوع من السقي.'),
    854815:('4:23:43',4,True,'اختصر الآية بعبارة «إلى قوله» ثم ذكر الجمع بين الأختين.'),
    854896:('4:23:43',4,True,'جُمعت عبارات التحريم في سياق النسب والصهر، والإحالة تخصّ هذه العبارة فقط.'),
    868842:('6:38:9',4,False,'خبر أبي ذرّ في العلم عن الرسول، ومتابعة الكلام مختلفة.'),
    868920:('6:38:9',4,True,'ورد «وقوله عز وجل» قبل الشاهد في تفسير الطيران.'),
    868977:('6:38:9',4,True,'أعيد الاستشهاد بقوله تعالى بعد تفسير ابن جنّي.'),
    1025813:('33:33:1',3,True,'صرّح بالآية واختلف في الاشتقاق. لا يقتضي تحديد المرجع اختيار الجذر.'),
    2646621:('107:1:1',3,True,'حكاية قراءة الهمز وتركه في سياق الحديث عن قراءة الكسائي.'),
    2659319:('28:23:24',3,True,'بعد «وفي التنزيل»، وفسّر الرعاء بجمع الراعي.'),
    2860035:('6:71:18',3,True,'استشهد بالتنزيل العزيز في معنى استهوته الشياطين.'),
    2872759:('96:11:1',3,False,'سؤال منسوب إلى ابن عباس عن الأوليين الصغيرين، ومتابعة العبارة مختلفة.'),
}

def reference(n,original):
    if n not in CANDIDATES:
        return (original,'L03.1' if original else '','','')
    loc,length,take,note=CANDIDATES[n]
    if original:
        raise ValueError('Existing reference '+str(n))
    if not take:
        return ('','excluded',loc,note)
    return (loc,'spelling' if length==0 else 'short','','' if not note else note)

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
        if r['parallel'] and n not in CANDIDATES:
            continue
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
            if count>=3:
                hits.append((loc,count))
            if n==39708 and loc=='12:85:2':
                text=r['left'].split()[-1:]+[r['surface']]+r['right'].split()[:3]
                if text[2]=='تفتؤا':
                    text[2]='تفتأ'
                    if text==[a['Surface']for a in q[k-1:k+4]]:
                        hits.append((loc,0))
        if hits:
            if n not in CANDIDATES or hits!=[CANDIDATES[n][:2]]:
                raise ValueError((n,hits))
            reviewed.add(n)
    if reviewed!=set(CANDIDATES):
        raise ValueError('Reference coverage')
    print('Replayed',len(reviewed),'contextual reference decisions')
