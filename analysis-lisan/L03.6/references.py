"""Contextual review of shorter verse parallels. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Ordinal, QAC location, number of exactly shared words and contextual rationale.
CANDIDATES={
    62383:('4:4:13',3,'ورد «وقوله عز وجل» قبل «فكلوه هنيئا مريئا».'),
    840303:('9:5:3',4,'ورد «وقوله عز وجل» قبل ذكر انقضاء الأشهر الحرم.'),
    1025813:('33:33:1',3,'صرّح بالآية واختلف في الاشتقاق. لا يقتضي تحديد المرجع اختيار الجذر.'),
    1573712:('4:6:26',4,'في تفسير ما يأكله الفقير من مال اليتيم، بدأ الاقتباس بمن بعد «معنى».'),
    2013947:('46:15:12',4,'ورد «قال الله تعالى» في تفسير الفصال بالفطام ثم ذُكر الحمل والفصال.'),
}

def reference(n,original):
    if n not in CANDIDATES:
        return (original,'L03.1' if original else '','','')
    loc,_,note=CANDIDATES[n]
    if original:
        raise ValueError('Existing reference '+str(n))
    return (loc,'short','',note)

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
            if count>=3:
                hits.append((loc,count))
        if r['parallel']:
            if not set(r['parallel'].split('|')) <= {loc for loc,count in hits if count>=5}:
                raise ValueError(('Inherited parallel',n,hits))
        elif hits:
            if n not in CANDIDATES or hits!=[CANDIDATES[n][:2]]:
                raise ValueError((n,hits))
            reviewed.add(n)
    if reviewed!=set(CANDIDATES):
        raise ValueError('Reference coverage')
    print('Replayed',len(reviewed),'contextual reference decisions')
