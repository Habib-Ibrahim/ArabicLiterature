"""Contextual review of shorter verse parallels. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Ordinal, QAC location, number of exactly shared words acceptance and contextual rationale.
CANDIDATES={272629: ('29:53:9', 2, True, 'صدر مادة بغت يصرح «وفي التنزيل العزيز وليأتينهم بغتة» ثم يفسرها بفجأة.'),
 272661: ('7:95:15', 2, True, '«وقوله عز وجل فأخذناهم بغتة» مع تفسيرها بفجأة.'),
 273113: ('21:40:3', 4, True, '«وفي التنزيل العزيز بل تأتيهم بغتة فتبهتهم».'),
 273317: ('21:40:3', 4, True, 'عاد إلى عبارة «بل تأتيهم بغتة فتبهتهم» بعد «في قوله».'),
 734370: ('6:47:7', 3, True, '«وقوله تعالى بغتة أو جهرة».'),
 819015: ('15:15:1', 4, True, '«وفي التنزيل العزيز لقالوا إنما سكرت أبصارنا».'),
 1009476: ('105:5:3', 2, True, '«في قوله تعالى كعصف مأكول» ثم فسر بالهبور.'),
 1009853: ('105:5:3', 3, True, '«قوله تعالى فجعلهم كعصف مأكول».'),
 1025813: ('33:33:1', 3, True, 'صرّح بالآية واختلف في الاشتقاق. لا يقتضي تحديد المرجع اختيار الجذر.'),
 1608033: ('105:5:3', 2, True, '«وقوله تعالى كعصف مأكول له معنيان».'),
 1608072: ('105:5:3', 2, True, '«في قوله تعالى كعصف مأكول» ثم فسر بالهبور.'),
 1608112: ('105:5:3', 2, False, 'شطر «فصيروا مثل كعصف مأكول» مما أنشده أبو العباس محمد بن يزيد. الشاهد المباشر شعر.'),
 1608230: ('105:5:3', 2, False, 'يعود إلى الشطر الذي فيه «مثل كعصف» في بحث زيادة الكاف.'),
 1608255: ('105:5:3', 2, False, 'تتمة الاحتجاج لمعنى الكاف في الشاهد الشعري نفسه.'),
 1870698: ('105:5:3', 3, True, '«عز وجل فجعلهم كعصف مأكول» ثم شرح الجعل بالتصيير.'),
 2222823: ('41:44:5', 4, False, 'تفسير للمعنى بلفظ «هلا بينت آياته» بعد الاقتباس بلفظ «هلا فصلت آياته».'),
 2232230: ('22:55:16', 2, False, '«ويوم القيامة يوم عقيم لأنه لا يوم بعده» شرح بلا تصريح بالنقل، ولا ننفي التلميح.')}

def reference(n,original):
    if n not in CANDIDATES:
        return (original,'L03.1' if original else '','','')
    loc,count,accepted,note=CANDIDATES[n]
    if original:
        raise ValueError('Existing reference '+str(n))
    if not accepted:
        return ('','excluded',loc,note)
    return (loc,'fragment' if count==2 else 'short','',note)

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
            if n not in CANDIDATES or hits!=[CANDIDATES[n][:2]]:
                raise ValueError((n,hits))
            reviewed.add(n)
    if reviewed!=set(CANDIDATES):
        raise ValueError('Reference coverage')
    print('Replayed',len(reviewed),'contextual reference decisions')
