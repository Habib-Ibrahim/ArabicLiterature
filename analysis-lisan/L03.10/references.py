"""Contextual review of shorter verse parallels. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest exact spans within a verse, before contextual adjudication.
EXACT={134806: ('15:2:2', 4),
 134834: ('15:2:2', 2),
 134849: ('15:2:2', 2),
 134859: ('15:2:2', 2),
 134884: ('15:2:2', 4),
 135018: ('15:2:2', 4),
 533420: ('11:44:13', 3),
 533425: ('11:44:13', 3),
 653649: ('2:96:9', 4),
 669584: ('12:79:5', 2),
 1025813: ('33:33:1', 3),
 1370583: ('14:21:11|40:47:12', 4),
 1518016: ('4:51:11', 3),
 2029538: ('15:2:2', 4),
 2248031: ('22:61:14|22:75:10|31:28:10|58:1:17', 2),
 2604369: ('22:61:14|22:75:10|31:28:10|58:1:17', 2),
 2722439: ('4:51:11', 3),
 2900442: ('15:2:2', 4)}
# Direct parallel, basis, related or rejected location, reason.
CANDIDATES={55898: ('', 'gloss', '9:37:2', 'شرح النسيء المذكور في الآية، خارج ألفاظ الشاهد.'),
 55997: ('', 'gloss', '9:37:2', 'شرح النسيء المذكور في الآية، خارج ألفاظ الشاهد.'),
 56055: ('', 'gloss', '9:37:2', 'شرح النسيء المذكور في الآية، خارج ألفاظ الشاهد.'),
 102261: ('', 'gloss', '39:17:3', 'كلام على الإفراد والجمع والاستدلال بضمير «أن يعبدوها».'),
 134806: ('15:2:2', 'short', '', 'شاهد «ربما يود الذين كفروا» في مباحث اللغة أو التفسير.'),
 134834: ('15:2:2', 'fragment', '', 'اكتفى بـ«ربما يود» في حكاية تشديد الباء وتخفيفها. ورد صدر الآية قبلها.'),
 134849: ('15:2:2', 'fragment', '', 'اكتفى بـ«ربما يود» في حكاية تشديد الباء وتخفيفها. ورد صدر الآية قبلها.'),
 134859: ('15:2:2', 'fragment', '', 'اكتفى بـ«ربما يود» في حكاية تشديد الباء وتخفيفها. ورد صدر الآية قبلها.'),
 134884: ('15:2:2', 'short', '', 'شاهد «ربما يود الذين كفروا» في مباحث اللغة أو التفسير.'),
 134935: ('', 'gloss', '15:2:2', 'كلام الزجاج في معنى الودّ في سياق الآية.'),
 135018: ('15:2:2', 'short', '', 'شاهد «ربما يود الذين كفروا» في مباحث اللغة أو التفسير.'),
 276059: ('', 'gloss', '4:51:11', 'تعيين المراد بالجبت والطاغوت في التفسير بعد الشاهد.'),
 533420: ('11:44:13', 'short', '', 'الشاهد «واستوت على الجودي» في تحديد اسم الجبل.'),
 533425: ('11:44:13', 'short', '', 'أعاد الشاهد بقراءة الأعمش بإرسال الياء. نحفظ وجه القراءة المحلي.'),
 584952: ('', 'gloss', '5:60:20', 'تفسير الطاغوت بالشيطان في الكلام على «وعبد الطاغوت».'),
 653641: ('', 'gloss', '2:96:9', 'حكاية المضارع في التصريف قبل نص الآية.'),
 653649: ('2:96:9', 'short', '', 'صدر الشاهد «يود أحدهم لو يعمر».'),
 669584: ('', 'gloss', '12:79:5', 'تفسير لما سبق من قول يوسف، بعبارة «غير الجاني بجنايته».'),
 1025813: ('33:33:1', 'short', '', 'صرّح بالآية واختلف في الاشتقاق. لا يقتضي تحديد المرجع اختيار الجذر.'),
 1136429: ('', 'gloss', '9:37:2', 'شرح النسيء المذكور في الآية، خارج ألفاظ الشاهد.'),
 1370583: ('14:21:11|40:47:12', 'short', '', 'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1518016: ('4:51:11', 'short', '', 'اقتبس «يؤمنون بالجبت والطاغوت» مصرحا بنسبته إلى الله.'),
 1518022: ('', 'gloss', '4:51:11', 'تعيين المراد بالجبت والطاغوت في التفسير بعد الشاهد.'),
 2029538: ('15:2:2', 'short', '', 'شاهد «ربما يود الذين كفروا» في مباحث اللغة أو التفسير.'),
 2248031: ('', 'excluded', '22:61:14|22:75:10|31:28:10|58:1:17', 'وصف كلب الصيد في بيت امرئ القيس. لا تكفي موافقة «سميع بصير».'),
 2604369: ('', 'excluded', '22:61:14|22:75:10|31:28:10|58:1:17', 'كلام الشارح في كفّ السمع واللسان. لا قرينة على تعيين إحدى الآيات.'),
 2722439: ('4:51:11', 'short', '', 'اقتبس «يؤمنون بالجبت والطاغوت» مصرحا بنسبته إلى الله.'),
 2722463: ('', 'gloss', '4:51:11', 'تعيين المراد بالجبت والطاغوت في التفسير بعد الشاهد.'),
 2722471: ('', 'gloss', '4:51:11', 'تعيين المراد بالجبت والطاغوت في التفسير بعد الشاهد.'),
 2722503: ('', 'gloss', '4:51:11', 'تعيين المراد بالجبت والطاغوت في التفسير بعد الشاهد.'),
 2722582: ('', 'gloss', '39:17:3', 'شرح مدلول الطاغوت في سياق كلام الأخفش على «أن يعبدوها».'),
 2722601: ('', 'gloss', '4:51:11', 'تعيين المراد بالجبت والطاغوت في التفسير بعد الشاهد.'),
 2900442: ('15:2:2', 'short', '', 'شاهد «ربما يود الذين كفروا» في مباحث اللغة أو التفسير.')}

# Surface, lemma, root and POS as recorded in L02.24. Never copied into the proposal.
LEXICAL={'11:44:13': ('الجودي', 'ال@جُودِيّ', 'ال@جودي', 'ART@ismprs'),
 '12:79:5': ('نأخذ', 'أَخَذَ', 'أخذ', 'f3l01'),
 '14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '15:2:2': ('يود', 'وَدَّ', 'ودد', 'f3l01'),
 '2:227:6': ('سميع', 'سَمِيع', 'سمع', 'adjkabir'),
 '2:96:9': ('يود', 'وَدَّ', 'ودد', 'f3l01'),
 '33:33:1': ('وقرن', 'و@قَرَّ', 'و@قرر', 'WAW@f3l01'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '4:51:11': ('والطاغوت', 'و@ال@طَاغُوت', 'و@ال@طغي', 'WAW@ART@ismtak'),
 '70:11:2': ('يود', 'وَدَّ', 'ودد', 'f3l01'),
 '79:25:4': ('الآخرة', 'ال@آخِرَة', 'ال@أخر', 'ART@ismfempluunk'),
 '79:25:5': ('والأولى', 'و@ال@أَوَّل', 'و@ال@أول', 'WAW@ART@rqmord'),
 '9:37:2': ('النسيء', 'ال@نَسِيء', 'ال@نسأ', 'ART@noun')}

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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|{1518022, 2722471, 2722503, 2722601, 653641, 56055, 1136429, 102261, 2722582, 134935, 584952, 55898, 276059, 55997, 2722463}:
        raise ValueError('Reference coverage')
    by={item['QAC']:item for item in q}
    for n,(direct,basis,other,_) in CANDIDATES.items():
        if direct:
            if basis!=('fragment' if EXACT[n][1]==2 else 'short') or direct!=EXACT[n][0]:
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
    return (*values,'Open' if not row['variant'] else 'Same' if values==local else 'Different')
