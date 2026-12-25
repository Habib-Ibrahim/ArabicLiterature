"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={421366: ('55:12:4', 4),
 960469: ('3:83:12|13:15:8', 2),
 1025813: ('33:33:1', 3),
 1303184: ('34:16:11', 2),
 1303248: ('34:16:11', 3),
 1370583: ('14:21:11|40:47:12', 4),
 1607791: ('55:12:4', 4),
 1838159: ('34:16:11', 3),
 2257157: ('9:91:3', 2),
 2267099: ('2:255:7|3:2:7', 2),
 2588705: ('10:27:6', 3),
 2588867: ('10:27:6', 3),
 2773189: ('26:224:1', 3)}
# Original automatic matches narrowed using the preceding verse.
INHERITED={2165: '2:255:7|3:2:7', 1526791: '2:255:7|3:2:7'}
# Direct parallel, basis, other location and reason.
CANDIDATES={2165: ('3:2:7',
        'boundary',
        '2:255:7',
        'سبق «الله لا إله إلا هو الحي القيوم» لفظ «الم» في سياق الحروف المقطعة. يرجّح هذا آل عمران على البقرة مع اتفاق الآيتين '
        'في الكلمات السبع.'),
 421366: ('55:12:4', 'short', '', 'نصّ الآية «والحب ذو العصف والريحان» في سياق التفسير.'),
 421380: ('', 'gloss', '55:12:4', 'تفسير الريحان بالورق أو بما يؤكل بعد الاستشهاد بالآية.'),
 960469: ('', 'excluded', '3:83:12|13:15:8', 'وصف القهر بلفظ «طوعا وكرها» من غير سياق يعيّن اقتباسا من آل عمران أو الرعد.'),
 1025813: ('33:33:1', 'short', '', 'صرّح بالآية واختلف في الاشتقاق. لا يقتضي تحديد المرجع اختيار الجذر.'),
 1091574: ('', 'gloss', '19:98:7', 'المنقول قبل هذا «هل تحس منهم من أحد». ثم مثّل بأحسست مكان تحس في شرح الوجدان.'),
 1303184: ('34:16:11',
           'heading',
           '',
           'العنوان قبل الفقرة ينتهي بلفظ «وبدلناهم بجنتيهم جنتين ذواتي أكل» والفقرة تبدأ بخمط وأثل. يتصل النص بلفظ سبأ.'),
 1303188: ('', 'gloss', '34:16:11', 'شرح الخمط بالألف واللام في سياق تفسير سبأ وأوجه الإضافة والتنوين. لفظ المصحف بلا أل.'),
 1303209: ('', 'gloss', '34:16:11', 'تفسير للنبات أو الجنى عقب النقل من سبأ.'),
 1303212: ('', 'gloss', '34:16:11', 'شرح الخمط بالألف واللام في سياق تفسير سبأ وأوجه الإضافة والتنوين. لفظ المصحف بلا أل.'),
 1303224: ('', 'gloss', '34:16:11', 'شرح الخمط بالألف واللام في سياق تفسير سبأ وأوجه الإضافة والتنوين. لفظ المصحف بلا أل.'),
 1303233: ('', 'gloss', '34:16:11', 'شرح الخمط بالألف واللام في سياق تفسير سبأ وأوجه الإضافة والتنوين. لفظ المصحف بلا أل.'),
 1303248: ('34:16:11', 'short', '', '«ذواتي أكل خمط» نص في قراءة الإضافة أو بيان معنى الأكل.'),
 1303255: ('', 'gloss', '34:16:11', 'شرح الخمط بالألف واللام في سياق تفسير سبأ وأوجه الإضافة والتنوين. لفظ المصحف بلا أل.'),
 1303265: ('', 'gloss', '34:16:11', 'شرح الخمط بالألف واللام في سياق تفسير سبأ وأوجه الإضافة والتنوين. لفظ المصحف بلا أل.'),
 1303268: ('', 'gloss', '34:16:11', 'شرح الخمط بالألف واللام في سياق تفسير سبأ وأوجه الإضافة والتنوين. لفظ المصحف بلا أل.'),
 1303277: ('', 'gloss', '34:16:11', 'شرح الخمط بالألف واللام في سياق تفسير سبأ وأوجه الإضافة والتنوين. لفظ المصحف بلا أل.'),
 1303286: ('', 'gloss', '34:16:11', 'شرح الخمط بالألف واللام في سياق تفسير سبأ وأوجه الإضافة والتنوين. لفظ المصحف بلا أل.'),
 1370583: ('14:21:11|40:47:12', 'short', '', 'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1526791: ('3:2:7',
           'boundary',
           '2:255:7',
           'سبق «الله لا إله إلا هو الحي القيوم» لفظ «الم» في سياق الحروف المقطعة. يرجّح هذا آل عمران على البقرة مع اتفاق '
           'الآيتين في الكلمات السبع.'),
 1607791: ('55:12:4', 'short', '', 'نصّ الآية «والحب ذو العصف والريحان» في سياق التفسير.'),
 1607855: ('', 'gloss', '55:12:4', 'تفسير الريحان بالورق أو بما يؤكل بعد الاستشهاد بالآية.'),
 1838159: ('34:16:11', 'short', '', '«ذواتي أكل خمط» نص في قراءة الإضافة أو بيان معنى الأكل.'),
 1838162: ('', 'gloss', '34:16:11', 'تفسير للنبات أو الجنى عقب النقل من سبأ.'),
 1947075: ('', 'gloss', '83:7:6', 'موازنة بين سجيل وسجين في عقب الشاهد من المطففين.'),
 2104812: ('55:12:4',
           'boundary',
           '',
           'نقل آخر كلمة من آية العصف ثم «فبأي آلاء ربكما تكذبان». يتعيّن الموضع من اجتماع آخر الآية وأول التالية.'),
 2214365: ('', 'gloss', '26:1:1|28:1:1', 'في «ذوات طسم» يسمّي السور بالفواتح ويبحث في الجمع، ولم يقتبس مطلع سورة بعينها.'),
 2257157: ('', 'excluded', '9:91:3', 'القَسامة هي الصدقة تقسم «على الضعفاء». اشتراك كلمتين لا يثبت النقل من التوبة.'),
 2267099: ('', 'excluded', '2:255:7|3:2:7', 'ورد «بين يدي الحي القيوم» في تعريف القيامة، من غير سياق يعيّن الاقتباس.'),
 2588705: ('10:27:6', 'short', '', 'صدّر الشاهد بقوله تعالى وأورد «جزاء سيئة بمثلها».'),
 2588764: ('',
           'gloss',
           '10:27:6',
           'توجيه ابن جني لتعلق الباء وتقدير الخبر في الآية. حتى إعادة الكلمات الثلاث بعد «كأنه» جزء من الإعراب.'),
 2588854: ('',
           'gloss',
           '10:27:6',
           'توجيه ابن جني لتعلق الباء وتقدير الخبر في الآية. حتى إعادة الكلمات الثلاث بعد «كأنه» جزء من الإعراب.'),
 2588867: ('',
           'gloss',
           '10:27:6',
           'توجيه ابن جني لتعلق الباء وتقدير الخبر في الآية. حتى إعادة الكلمات الثلاث بعد «كأنه» جزء من الإعراب.'),
 2773189: ('26:224:1', 'short', '', 'صدّر الآية بقوله تعالى «والشعراء يتبعهم الغاوون».')}

# Surface, lemma, root and POS as recorded in L02.24.
LEXICAL={'10:27:6': ('بمثلها', 'ب@مِثْل@ها', 'ب@مثل@ها', 'hrfgrr@ismtak@DMT'),
 '13:15:8': ('وكرها', 'و@كَرْه', 'و@كره', 'WAW@ismmas1'),
 '14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '26:224:1': ('والشعراء', 'و@ال@شَاعِر', 'و@ال@شعر', 'WAW@ART@adj1act'),
 '33:33:1': ('وقرن', 'و@قَرَّ', 'و@قرر', 'WAW@f3l01'),
 '34:16:11': ('خمط', 'خَمْط', 'خمط', 'noun'),
 '3:2:7': ('القيوم', 'ال@قَيُّوم', 'ال@قوم', 'ART@ismAll'),
 '3:83:12': ('وكرها', 'و@كَرْه', 'و@كره', 'WAW@ismmas1'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '55:12:4': ('والريحان', 'و@ال@رَيْحَان', 'و@ال@روح', 'WAW@ART@ismtak')}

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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|{421380, 1526791, 1303188, 1303209, 1303212, 1607855, 2588854, 1303224, 1303233, 1947075, 1838162, 1303255, 2588764, 2214365, 1303265, 1303268, 2104812, 1303277, 2165, 1091574, 1303286}:
        raise ValueError('Reference coverage')
    by={item['QAC']:item for item in q}
    indexed={int(r['ordinal']):r for r in rows}
    def words(verse,first,last):
        return [by[f'{verse}:{j}']['Surface']for j in range(first,last+1)]
    for n,(direct,basis,other,_) in CANDIDATES.items():
        row=indexed[n]
        if n in INHERITED:
            phrase=words('3:1',1,1)+words('3:2',1,7)
            if (basis!='boundary' or direct!='3:2:7' or other!='2:255:7' or row['parallel']!=INHERITED[n]
                or words('2:255',1,7)!=phrase[1:] or row['left'].split()[-7:]+[row['surface']]!=phrase):
                raise ValueError('Opening of Al Imran')
        elif basis=='boundary':
            if (n!=2104812 or direct!='55:12:4' or [row['surface']]+row['right'].split()[:4]!=
                words('55:12',4,4)+words('55:13',1,4)):
                raise ValueError('Al-Rahman transition')
        elif basis=='heading':
            phrase=words('34:16',6,12)
            if (n!=1303184 or EXACT[n]!=(direct,2) or direct!='34:16:11' or row['left']
                or not row['headings_before'].endswith(' '.join(phrase[:5]))
                or [row['surface']]+row['right'].split()[:1]!=phrase[5:]):
                raise ValueError('Saba heading')
        elif direct:
            if basis!='short' or EXACT[n][1]<3 or direct!=EXACT[n][0]:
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
