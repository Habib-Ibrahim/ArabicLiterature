"""Contextual review of shorter verse parallels. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest exact spans within a verse, before contextual adjudication.
EXACT={273112: ('21:40:2', 4),
 273316: ('21:40:2', 4),
 1025813: ('33:33:1', 3),
 1080220: ('53:26:14', 2),
 1370583: ('14:21:11|40:47:12', 4),
 1420215: ('4:134:14', 4),
 1500498: ('2:115:12', 4),
 1669345: ('53:26:14', 2),
 1817622: ('98:1:11', 4),
 1947069: ('83:8:4', 4),
 2018950: ('23:81:6', 2),
 2114920: ('13:38:15|40:78:20', 2),
 2195605: ('6:4:2|36:46:2', 2),
 2233542: ('12:55:8', 3),
 2324118: ('42:21:10', 2),
 2396265: ('83:7:6', 2),
 2434465: ('6:158:5|12:107:3|16:33:5|18:55:13|43:66:6|47:18:6', 2),
 2458122: ('12:93:9', 2),
 2509771: ('37:17:2|56:48:2', 2),
 2550424: ('88:5:4', 4),
 2757003: ('20:125:8', 3),
 2894614: ('8:43:18|11:5:17|35:38:8|39:7:29|42:24:20|67:13:7', 4)}
# Direct parallel, basis, related or rejected location, reason.
CANDIDATES={273112: ('21:40:2', 'short', '', 'نصّ «بل تأتيهم بغتة فتبهتهم» في بهت.'),
 273316: ('21:40:2', 'short', '', 'نصّ «بل تأتيهم بغتة فتبهتهم» في بهت.'),
 1025813: ('33:33:1', 'short', '', 'صرّح بالآية واختلف في الاشتقاق. لا يقتضي تحديد المرجع اختيار الجذر.'),
 1080220: ('', 'excluded', '53:26:14', 'الإذن لأشخاص في خبر. توافق «أن يأذن» مع النجم لا يعيّن شاهدا.'),
 1370583: ('14:21:11|40:47:12', 'short', '', 'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1420215: ('4:134:14', 'short', '', 'صرّح بالنقل من التنزيل وأورد «وكان الله سميعا بصيرا».'),
 1500498: ('2:115:12', 'short', '', 'أعاد «إن الله واسع عليم» بلفظه في ختام تفسير الشاهد. يُحسَب موضعا في اللسان مع اتحاد المرجع.'),
 1669345: ('', 'excluded', '53:26:14', 'الإذن لأشخاص في خبر. توافق «أن يأذن» مع النجم لا يعيّن شاهدا.'),
 1817622: ('98:1:11', 'short', '', 'أعيد آخر الشاهد «منفكين حتى تأتيهم البينة» بعد نقله كاملا.'),
 1947069: ('83:8:4', 'short', '', 'ورد «وما أدراك ما سجين» بين الآيتين السابعة والتاسعة من المطففين.'),
 1947075: ('', 'gloss', '83:7:6', 'موازنة بين سجيل وسجين في عقب الشاهد من المطففين.'),
 2018950: ('', 'excluded', '23:81:6', '«قال الأولون» عزو قول في شرح العرق. لا يقتبس المؤمنون.'),
 2114920: ('', 'excluded', '13:38:15|40:78:20', 'الحديث يصف القراءة والدعاء عند المرور بآية. تلتقي «بآية إلا» مع الرعد وغافر عرضا.'),
 2195605: ('', 'gloss', '83:27:3', 'شرح الزجاج تسنيم في المطففين ٢٧ بقوله «عينا تأتيهم من علو». كلمة تأتيهم من الشرح.'),
 2233535: ('', 'gloss', '12:55:8', 'تمهيد للاستشهاد بقول يوسف. يذكر جواز إطلاق الوصف على الإنسان.'),
 2233542: ('12:55:8', 'short', '', '«إني حفيظ عليم» قول يوسف للملك. في النص علامة صفحة قبل عليم.'),
 2324118: ('', 'excluded', '42:21:10', 'تصريف أذن به إذا علم. اتفاق «يأذن به» لا يثبت نقل الشورى.'),
 2396236: ('',
           'gloss',
           '83:7:6',
           'من تفسير الموضع أو الحساب في المطففين. اقتصر مجاهد على «لفي سجين» قبل بيانه. لا نعدّه نقلا مستقلا.'),
 2396244: ('',
           'gloss',
           '83:7:6',
           'من تفسير الموضع أو الحساب في المطففين. اقتصر مجاهد على «لفي سجين» قبل بيانه. لا نعدّه نقلا مستقلا.'),
 2396265: ('',
           'gloss',
           '83:7:6',
           'من تفسير الموضع أو الحساب في المطففين. اقتصر مجاهد على «لفي سجين» قبل بيانه. لا نعدّه نقلا مستقلا.'),
 2396270: ('',
           'gloss',
           '83:7:6',
           'من تفسير الموضع أو الحساب في المطففين. اقتصر مجاهد على «لفي سجين» قبل بيانه. لا نعدّه نقلا مستقلا.'),
 2434465: ('',
           'excluded',
           '6:158:5|12:107:3|16:33:5|18:55:13|43:66:6|47:18:6',
           '«يريدون أن تأتيهم الأضياف» في خبر الضيافة. لا تثبت «أن تأتيهم» وحدها نقلا.'),
 2458122: ('12:93:9', 'fragment', '', 'صرّح بالنقل «يأت بصيرا» في بيان أتى بمعنى صار.'),
 2509771: ('37:17:2|56:48:2',
           'boundary',
           '',
           '«أوآباؤنا الأولون» في الصافات والواقعة. نرجّح الواقعة ٤٨ لتقدّم «وكانوا يقولون» في الآية السابقة. رسم «أإذا» في اللسان '
           'يوافق الصافات، وفي سجل الواقعة «أئذا». نحفظ الوجهين.'),
 2550424: ('88:5:4', 'short', '', '«تسقى من عين آنية» من الغاشية وفسّرها بتناهي الحر.'),
 2757003: ('', 'gloss', '20:125:8', 'شرح «بصيرا» بالحجة في تفسير آية طه بعد نقلها، وزاد الضمير في «بها».'),
 2894614: ('8:43:18|11:5:17|35:38:8|39:7:29|42:24:20|67:13:7',
           'short',
           '',
           'ذكر ابن الأنباري «إنه عليم بذات الصدور» بلا تتمة تعيّن آية. نعرض المواضع الستة المتفقة لفظا.')}

# Surface, lemma, root and POS as recorded in L02.24. Never copied into the proposal.
LEXICAL={'11:5:17': ('عليم', 'عَلْيم', 'علم', 'adjsplmsinplu'),
 '12:107:3': ('تأتيهم', 'أَتَى@هم', 'أتي@هم', 'f3l01@DMT'),
 '12:55:8': ('عليم', 'عَلْيم', 'علم', 'adjsplmsinplu'),
 '12:80:28': ('يأذن', 'أَذِنَ', 'أذن', 'f3l01'),
 '12:93:9': ('بصيرا', 'بَصِير', 'بصر', 'adjkabir'),
 '14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '18:55:13': ('تأتيهم', 'أَتَى@هم', 'أتي@هم', 'f3l01@DMT'),
 '20:125:8': ('بصيرا', 'بَصِير', 'بصر', 'adjkabir'),
 '21:40:2': ('تأتيهم', 'أَتَى@هم', 'أتي@هم', 'f3l01@DMT'),
 '2:115:12': ('عليم', 'عَلْيم', 'علم', 'adjsplmsinplu'),
 '2:227:7': ('عليم', 'عَلْيم', 'علم', 'adjsplmsinplu'),
 '33:33:1': ('وقرن', 'و@قَرَّ', 'و@قرر', 'WAW@f3l01'),
 '35:38:8': ('عليم', 'عَلْيم', 'علم', 'adjsplmsinplu'),
 '36:79:10': ('عليم', 'عَلْيم', 'علم', 'adjsplmsinplu'),
 '37:17:2': ('الأولون', 'ال@أَوَّل', 'ال@أول', 'ART@rqmord'),
 '39:7:29': ('عليم', 'عَلْيم', 'علم', 'adjsplmsinplu'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '42:21:10': ('يأذن', 'أَذِنَ', 'أذن', 'f3l01'),
 '42:24:20': ('عليم', 'عَلْيم', 'علم', 'adjsplmsinplu'),
 '4:134:14': ('بصيرا', 'بَصِير', 'بصر', 'adjkabir'),
 '56:48:2': ('الأولون', 'ال@أَوَّل', 'ال@أول', 'ART@rqmord'),
 '67:13:7': ('عليم', 'عَلْيم', 'علم', 'adjsplmsinplu'),
 '7:163:13': ('تأتيهم', 'أَتَى@هم', 'أتي@هم', 'f3l01@DMT'),
 '7:163:22': ('تأتيهم', 'أَتَى@هم', 'أتي@هم', 'f3l01@DMT'),
 '7:203:4': ('بآية', 'ب@آيَة', 'ب@أوي', 'hrfgrr@ismorf'),
 '83:7:6': ('سجين', 'سِجِّين', 'سجن', 'ismprs'),
 '83:8:4': ('سجين', 'سِجِّين', 'سجن', 'ismprs'),
 '88:5:4': ('آنية', 'آنٍ', 'أني', 'adj1act'),
 '8:43:18': ('عليم', 'عَلْيم', 'علم', 'adjsplmsinplu'),
 '98:1:11': ('تأتيهم', 'أَتَى@هم', 'أتي@هم', 'f3l01@DMT')}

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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|{1947075, 2396236, 2396270, 2396244, 2233535}:
        raise ValueError('Reference coverage')
    by={item['QAC']:item for item in q}
    for n,(direct,basis,other,_) in CANDIDATES.items():
        if basis=='boundary':
            row=next(r for r in rows if int(r['ordinal'])==n)
            witness='وكانوا يقولون أإذا متنا وكنا ترابا وعظاما أإنا لمبعوثون أوآباؤنا ‹الأولون›'
            spans=[' '.join(r['Surface'] for r in q if r['QAC'].rsplit(':',1)[0] in verses)
                   for verses in ({'37:16','37:17'},{'56:47','56:48'})]
            plain=witness.replace('‹','').replace('›','')
            if (n!=2509771 or EXACT[n]!=(direct,2) or direct!='37:17:2|56:48:2' or
                witness not in row['excerpt'] or spans!=[plain.split(' ',2)[2],plain.replace('أإذا','أئذا')]):
                raise ValueError('Two-verse context')
        elif direct:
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
