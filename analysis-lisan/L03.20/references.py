"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={21618: ('38:32:10', 3),
 99911: ('38:32:10', 2),
 99928: ('38:32:10', 3),
 186152: ('13:29:8', 4),
 186168: ('13:29:8|38:25:9|38:40:6', 2),
 186175: ('13:29:8', 4),
 186193: ('13:29:8|38:25:9|38:40:6', 2),
 221680: ('90:15:1', 3),
 926009: ('12:50:3|12:54:3', 2),
 1101175: ('38:32:10', 2),
 1101702: ('38:32:10', 2),
 1370583: ('14:21:11|40:47:12', 4),
 2093993: ('38:32:10', 2),
 2097955: ('38:32:10', 2),
 2401369: ('90:15:1', 3),
 2444696: ('38:32:10', 3)}
# No automatic matches are overridden in this batch.
INHERITED={}
# Direct parallel, basis, other location and reason.
CANDIDATES={21618: ('38:32:10', 'short', '', 'نصّ «حتى توارت بالحجاب» في المواضع المصرّحة بالاستشهاد بالآية.'),
 58625: ('', 'gloss', '18:96:16', 'بعد «آتوني أفرغ عليه قطرا» فسر حذف الباء بقوله «ائتوني بقطر».'),
 99911: ('', 'excluded', '38:32:10', 'ورد «حين توارت بالحجاب» في خبر الصلاة قبل إيراد الآية بلفظ «حتى».'),
 99928: ('38:32:10', 'short', '', 'نصّ «حتى توارت بالحجاب» في المواضع المصرّحة بالاستشهاد بالآية.'),
 186152: ('13:29:8', 'short', '', 'نصّ «طوبى لهم وحسن مآب» في بيان الإعراب والقراءة.'),
 186168: ('13:29:8', 'fragment', '', 'إعادة «وحسن مآب» في احتجاج الرفع والنصب بعد التصريح بالآية في الكلام على طوبى.'),
 186175: ('13:29:8', 'short', '', 'نصّ «طوبى لهم وحسن مآب» في بيان الإعراب والقراءة.'),
 186193: ('13:29:8', 'fragment', '', 'إعادة «وحسن مآب» في احتجاج الرفع والنصب بعد التصريح بالآية في الكلام على طوبى.'),
 221680: ('90:15:1', 'short', '', 'شاهد «يتيما ذا مقربة» المصرح بنقله من التنزيل.'),
 926009: ('', 'excluded', '12:50:3|12:54:3', 'شرح «أطلقوا لي غمري» بائتوني به، لا حكاية قول الملك في يوسف.'),
 1101175: ('', 'excluded', '38:32:10', 'السياق في اليد إلى الإبط، واتفاق «حتى توارت» وحده لا يدل على نقل الآية.'),
 1101702: ('', 'excluded', '38:32:10', 'السياق في اليد إلى الإبط، واتفاق «حتى توارت» وحده لا يدل على نقل الآية.'),
 1370583: ('14:21:11|40:47:12', 'short', '', 'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 2093993: ('', 'excluded', '38:32:10', 'ينتهي الخبر بآجام المدينة أو آطامها، لا بالحجاب.'),
 2097955: ('', 'excluded', '38:32:10', 'ينتهي الخبر بآجام المدينة أو آطامها، لا بالحجاب.'),
 2401369: ('90:15:1', 'short', '', 'شاهد «يتيما ذا مقربة» المصرح بنقله من التنزيل.'),
 2444696: ('38:32:10', 'short', '', 'نصّ «حتى توارت بالحجاب» في المواضع المصرّحة بالاستشهاد بالآية.'),
 2512751: ('', 'excluded', '20:1:1', 'خبر موسى وتفسير طه باطمئن، بقي خارج النقل المباشر كما في المراجعة السابقة.')}

# Surface, lemma, root and POS as recorded in L02.24.
LEXICAL={'13:29:8': ('مآب', 'مَآب', 'أوب', 'ismtak'),
 '14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '38:25:9': ('مآب', 'مَآب', 'أوب', 'ismtak'),
 '38:32:10': ('توارت', 'تَوَارَى', 'وري', 'f3l06'),
 '38:40:6': ('مآب', 'مَآب', 'أوب', 'ismtak'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '7:57:13': ('ثقالا', 'ثَقِيل', 'ثقل', 'adjfaiil'),
 '90:15:1': ('يتيما', 'يَتِيم', 'يتم', 'adjsplmsinplu')}

def reference(n,original):
    if n not in CANDIDATES:
        return (original,'L03.1' if original else '','','')
    if original!=INHERITED.get(n,""):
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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|{58625, 2512751}:
        raise ValueError('Reference coverage')
    by={item['QAC']:item for item in q}
    indexed={int(r['ordinal']):r for r in rows}
    def words(verse,first,last):
        return [by[f'{verse}:{j}']['Surface']for j in range(first,last+1)]
    for n,(direct,basis,other,_) in CANDIDATES.items():
        row=indexed[n]
        if n in (186168,186193):
            anchor=indexed[{186168:186152,186193:186175}[n]]
            if (basis!='fragment' or direct!='13:29:8' or EXACT[n]!=('13:29:8|38:25:9|38:40:6',2)
                or anchor['article']!=row['article'] or row['article']!='طيب'
                or anchor['left'].split()[-3:]+[anchor['surface']]!=words('13:29',5,8)
                or int(row['passage'])-int(anchor['passage']) not in (0,1)
                or row['left'].split()[-2:]!=[('رفع' if n==186168 else 'بقوله'),'وحسن']):
                raise ValueError('Context of the two fragments in the article ṭyb')
        elif direct:
            if basis not in {'short','fragment'} or direct!=EXACT[n][0] or (basis=='fragment')!=(EXACT[n][1]==2):
                raise ValueError(('Invalid direct match',n))
        elif basis not in {'gloss','excluded'} or not set(other.split('|'))<=set(by):
            raise ValueError(('Missing context',n))
    locs={l for r in rows for l in reference(int(r['ordinal']),r['parallel'])[0].split('|') if l}
    if LEXICAL!={loc:tuple(by[loc][k] for k in ('Surface','Lemma','Root','POS')) for loc in locs}:
        raise ValueError('Ledger values')
    print('Replayed',len(CANDIDATES),'contextual reference decisions and',len(locs),'ledger entries')

def comparison(row):
    if not row['parallel']:
        return ('','','','')
    readings={LEXICAL[loc] for loc in row['parallel'].split('|')}
    if len(readings)!=1:
        raise ValueError(('Distinct ledger analyses',row['ordinal']))
    surface,*values=readings.pop()
    if surface!=row['surface']:
        raise ValueError(('Ledger spelling',row['ordinal']))
    local=[row[k] for k in ('lemma','root_or_key','pos')]
    state='Open'
    if row['variant']:
        if values==local:
            state='Same'
        elif all(unicodedata.normalize('NFC',a)==unicodedata.normalize('NFC',b) for a,b in zip(values,local)):
            state='Canonical'
        else:
            state='Different'
    return (*values,state)
