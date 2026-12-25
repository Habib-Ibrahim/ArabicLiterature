"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={33015: ('5:2:29|5:8:11', 4),
 33179: ('5:2:29|5:8:11', 2),
 33194: ('5:2:29|5:8:11', 2),
 33413: ('5:2:29|5:8:11', 4),
 1055290: ('42:11:15', 3),
 1370583: ('14:21:11|40:47:12', 4),
 1608129: ('42:11:15', 3),
 1630549: ('42:11:15', 3),
 1630633: ('42:11:15', 3),
 1770905: ('42:11:15', 3),
 2046272: ('42:11:15', 3),
 2123172: ('5:2:29|5:8:11', 4),
 2123351: ('5:2:29|5:8:11', 4),
 2233576: ('42:11:15', 3),
 2333896: ('42:11:15', 3),
 2555981: ('42:11:15', 3)}
# No automatic matches are overridden in this batch.
INHERITED={}
# Direct parallel, basis, other location and reason.
CANDIDATES={33015: ('5:2:29|5:8:11', 'short', '', 'نقل «ولا يجرمنكم شنآن قوم» مشترك بين موضعي المائدة. لا تكفي العبارة وحدها للاختيار.'),
 33071: ('', 'gloss', '5:2:29|5:8:11', 'حكاية قراءة عاصم بإسكان النون متبوعة بتخريجها اسما، لم ينقل هنا إلا الكلمة.'),
 33179: ('5:2:29|5:8:11', 'fragment', '', 'نقل «شنآن قوم» بعد من قرأ، وفسّر بالبغض. لم يتعيّن أحد الموضعين.'),
 33189: ('', 'gloss', '5:2:29|5:8:11', 'شرح اللفظ المفرد ببغضائهم بين التوجيهين.'),
 33194: ('5:2:29|5:8:11',
         'fragment',
         '',
         'نقل «شنآن قوم» مع تفسير شنآن بالاسم بمعنى بغيض قوم. نحتفظ بفرق التحليل عن المصدر في السجل.'),
 33413: ('5:2:29|5:8:11', 'short', '', 'نقل «ولا يجرمنكم شنآن قوم» مشترك بين موضعي المائدة. لا تكفي العبارة وحدها للاختيار.'),
 33856: ('', 'excluded', '5:2:29|5:8:11', 'خبر كعب عن الطاعون وشنآن الشتاء، لا نقل من المائدة.'),
 33860: ('', 'excluded', '5:2:29|5:8:11', 'خبر كعب عن الطاعون وشنآن الشتاء، لا نقل من المائدة.'),
 1055290: ('42:11:15',
           'short',
           '',
           'توافق تام مع «ليس كمثله شيء» في صفة الله، من غير تصريح بالنقل هنا. نثبت الموازاة اللفظية ولا نجزم بقصد الاقتباس.'),
 1079524: ('', 'excluded', '33:30:6', 'صفة للمرأة مع متفال، لا اسم الفعلة الوارد في الآيات.'),
 1370583: ('14:21:11|40:47:12', 'short', '', 'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1467668: ('', 'excluded', '42:11:15', 'في البيت «لست كمثله» يخاطب إنسانا، ولا يرد نص الآية.'),
 1593551: ('', 'gloss', '33:30:6', 'تفسير مضاعفة العذاب لأمهات المؤمنين بصيغة المفرد «إذا أتت إحداهن» بعد نقل الآية.'),
 1608129: ('42:11:15', 'short', '', 'استشهاد صريح بعبارة «ليس كمثله شيء» من الشورى.'),
 1630549: ('42:11:15', 'short', '', 'استشهاد صريح بعبارة «ليس كمثله شيء» من الشورى.'),
 1630633: ('42:11:15',
           'short',
           '',
           'إعادة «ليس كمثله شيء» في مناقشة تخريج الكاف في الشاهد السابق، لا شاهد مستقل من حيث الرواية.'),
 1630709: ('', 'gloss', '42:11:15', 'شرح الكاف وحدها في لفظ كمثله وحكاية زيادتها بعد الشاهد.'),
 1633586: ('', 'excluded', '75:29:3', 'جملة عامة عن الكفن تلي وجوه تفسير «والتفت الساق بالساق»، ولا ترد لفظة الميت في الآية.'),
 1770905: ('42:11:15', 'short', '', 'استشهاد صريح بعبارة «ليس كمثله شيء» من الشورى.'),
 2046272: ('42:11:15', 'short', '', 'استشهاد صريح بعبارة «ليس كمثله شيء» من الشورى.'),
 2123172: ('5:2:29',
           'short',
           '',
           'رجّحنا الموضع الأول في المائدة لأن شرح الفراء بعده في الفقرة 96649 يعيد «أن تعتدوا»، بخلاف «على ألا تعدلوا» في '
           'الموضع الآخر.'),
 2123351: ('5:2:29|5:8:11', 'short', '', 'نقل «ولا يجرمنكم شنآن قوم» مشترك بين موضعي المائدة. لا تكفي العبارة وحدها للاختيار.'),
 2233576: ('42:11:15',
           'short',
           '',
           'توافق تام مع «ليس كمثله شيء» في صفة الله، من غير تصريح بالنقل هنا. نثبت الموازاة اللفظية ولا نجزم بقصد الاقتباس.'),
 2249359: ('',
           'gloss',
           '2:61:20',
           'في تفسير «وفومها» في البقرة بين الحبوب والثوم وذكر قراءة عبد الله بالثاء. الفوم بالتعريف لفظ الشرح.'),
 2249414: ('',
           'gloss',
           '2:61:20',
           'في تفسير «وفومها» في البقرة بين الحبوب والثوم وذكر قراءة عبد الله بالثاء. الفوم بالتعريف لفظ الشرح.'),
 2249473: ('',
           'gloss',
           '2:61:20',
           'في تفسير «وفومها» في البقرة بين الحبوب والثوم وذكر قراءة عبد الله بالثاء. الفوم بالتعريف لفظ الشرح.'),
 2249483: ('',
           'gloss',
           '2:61:20',
           'في تفسير «وفومها» في البقرة بين الحبوب والثوم وذكر قراءة عبد الله بالثاء. الفوم بالتعريف لفظ الشرح.'),
 2249491: ('',
           'gloss',
           '2:61:20',
           'في تفسير «وفومها» في البقرة بين الحبوب والثوم وذكر قراءة عبد الله بالثاء. الفوم بالتعريف لفظ الشرح.'),
 2249495: ('',
           'gloss',
           '2:61:20',
           'في تفسير «وفومها» في البقرة بين الحبوب والثوم وذكر قراءة عبد الله بالثاء. الفوم بالتعريف لفظ الشرح.'),
 2249532: ('',
           'gloss',
           '2:61:20',
           'في تفسير «وفومها» في البقرة بين الحبوب والثوم وذكر قراءة عبد الله بالثاء. الفوم بالتعريف لفظ الشرح.'),
 2333896: ('42:11:15', 'short', '', 'استشهاد صريح بعبارة «ليس كمثله شيء» من الشورى.'),
 2420694: ('', 'gloss', '2:260:15', 'ذُكر الاسم بعد تفسير «ولكن ليطمئن قلبي» بالسكون إلى المعاينة.'),
 2512751: ('', 'excluded', '20:1:1', 'خبر موسى وتفسير طه باطمئن، بقي خارج النقل المباشر كما في المراجعة السابقة.'),
 2555981: ('42:11:15',
           'short',
           '',
           'توافق تام مع «ليس كمثله شيء» في صفة الله، من غير تصريح بالنقل هنا. نثبت الموازاة اللفظية ولا نجزم بقصد الاقتباس.'),
 2615083: ('', 'gloss', '35:22:5', 'حمل ثعلب الميت على الكافر في تفسير الأموات بالجمع في الآية السابقة.')}

# Surface, lemma, root and POS as recorded in L02.24.
LEXICAL={'14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '33:30:6': ('بفاحشة', 'ب@فَاحِشَة', 'ب@فحش', 'hrfgrr@ismspl'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '42:11:15': ('كمثله', 'ك@مِثْل@ه', 'ك@مثل@ه', 'hrfgrr@ismtak@DMT'),
 '4:19:20': ('بفاحشة', 'ب@فَاحِشَة', 'ب@فحش', 'hrfgrr@ismspl'),
 '4:25:39': ('بفاحشة', 'ب@فَاحِشَة', 'ب@فحش', 'hrfgrr@ismspl'),
 '5:2:29': ('شنآن', 'شَنَآن', 'شنأ', 'ismmas1'),
 '5:8:11': ('شنآن', 'شَنَآن', 'شنأ', 'ismmas1'),
 '65:1:22': ('بفاحشة', 'ب@فَاحِشَة', 'ب@فحش', 'hrfgrr@ismspl')}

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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|{2249473, 2249483, 2249359, 2249491, 1467668, 2249495, 33189, 2615083, 33071, 1633586, 2249532, 33856, 33860, 2249414, 1593551, 2420694, 1079524, 2512751, 1630709}:
        raise ValueError('Reference coverage')
    by={item['QAC']:item for item in q}
    indexed={int(r['ordinal']):r for r in rows}
    def words(verse,first,last):
        return [by[f'{verse}:{j}']['Surface']for j in range(first,last+1)]
    for n,(direct,basis,other,_) in CANDIDATES.items():
        row=indexed[n]
        if n==2123172:
            if (basis!='short' or direct!='5:2:29' or EXACT[n]!=('5:2:29|5:8:11',4)
                or words('5:2',36,37)!=['أن','تعتدوا'] or words('5:8',13,15)!=['على','ألا','تعدلوا']):
                raise ValueError('Al-Maida continuation')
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
