"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={106886: ('105:4:4', 3),
 143002: ('20:71:20', 3),
 174534: ('20:71:20', 4),
 174538: ('20:71:20', 2),
 307811: ('9:41:2', 3),
 606396: ('17:37:5|31:18:9', 2),
 769315: ('20:71:20', 4),
 769319: ('20:71:20', 2),
 895585: ('78:14:3', 2),
 895618: ('78:14:3', 2),
 929286: ('1:7:3', 2),
 1248639: ('105:4:4', 3),
 1370583: ('14:21:11|40:47:12', 4),
 1532349: ('20:71:20', 2),
 1549891: ('9:41:2', 3),
 1745664: ('105:3:4', 2),
 1832508: ('105:3:4', 4),
 1946876: ('105:4:4', 4),
 1946977: ('11:82:11|15:74:8|105:4:4', 2),
 1947035: ('11:82:11|15:74:8|105:4:4', 2),
 1947099: ('11:82:11|15:74:8', 3),
 2142725: ('20:71:20', 2),
 2381777: ('28:23:14', 4),
 2782461: ('20:71:20', 3),
 2782465: ('20:71:20', 2)}
# No automatic matches are overridden in this batch.
INHERITED={}
# Direct parallel, basis, other location and reason.
CANDIDATES={106886: ('',
          'excluded',
          '105:4:4',
          'من تفسير حاصبا في «إنا أرسلنا عليهم حاصبا». ولفظ الشرح «يرميهم» بالياء، فلا نعده نقلا من الفيل.'),
 143002: ('', 'excluded', '20:71:20', 'ذكر جذوع النخل خارج سياق الاستشهاد بآية طه.'),
 174534: ('20:71:20', 'short', '', 'الوعيد بالصلب في جذوع النخل في الاستشهاد بطه.'),
 174538: ('', 'gloss', '20:71:20', 'أعاد الجذوع مع «على» لشرح «في» في الشاهد السابق.'),
 307811: ('9:41:2', 'short', '', 'شاهد «انفروا خفافا وثقالا» من التوبة.'),
 606396: ('', 'excluded', '17:37:5|31:18:9', 'تفسير الوطء فوق الأرض بالنشاط، لا نقل للنهي عن المشي مرحا.'),
 769315: ('20:71:20', 'short', '', 'الوعيد بالصلب في جذوع النخل في الاستشهاد بطه.'),
 769319: ('', 'gloss', '20:71:20', 'أعاد الجذوع مع «على» لشرح «في» في الشاهد السابق.'),
 895552: ('', 'gloss', '78:14:3', 'أقوال في تفسير المعصرات في النبأ بالرياح أو السحائب.'),
 895576: ('', 'gloss', '78:14:3', 'أقوال في تفسير المعصرات في النبأ بالرياح أو السحائب.'),
 895585: ('78:14:3', 'fragment', '', 'صرح بالنقل في «من قوله من المعصرات» ثم وجّه معنى من.'),
 895597: ('', 'gloss', '78:14:3', 'أقوال في تفسير المعصرات في النبأ بالرياح أو السحائب.'),
 895618: ('', 'excluded', '78:14:3', 'تفسير العصر بالمطر في بيت ذي الرمة.'),
 895629: ('', 'gloss', '78:14:3', 'أقوال في تفسير المعصرات في النبأ بالرياح أو السحائب.'),
 895657: ('', 'gloss', '78:14:3', 'أقوال في تفسير المعصرات في النبأ بالرياح أو السحائب.'),
 929286: ('1:7:3', 'fragment', '', 'نصّ على «قوله أنعمت عليهم» في تفسير غير، وهو من الفاتحة.'),
 1248639: ('', 'excluded', '105:4:4', 'المذكور فعل قوم لوط وهلاكهم. اتفاق الكلمات الثلاث مع الفيل لا يعيّنها مصدرا.'),
 1370583: ('14:21:11|40:47:12', 'short', '', 'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1532349: ('', 'excluded', '20:71:20', 'ذكر جذوع النخل خارج سياق الاستشهاد بآية طه.'),
 1549891: ('9:41:2', 'short', '', 'شاهد «انفروا خفافا وثقالا» من التوبة.'),
 1745664: ('105:3:4', 'fragment', '', 'نقل «طيرا أبابيل» بعد «في قوله تعالى».'),
 1832508: ('105:3:4', 'short', '', 'نص الآية في مادة أبل.'),
 1832554: ('', 'gloss', '105:3:4', 'شرح معنى الجماعات بلفظ «طير أبابيل» من غير ألف النصب.'),
 1832563: ('', 'gloss', '105:3:4', 'شرح معنى الجماعات بلفظ «طير أبابيل» من غير ألف النصب.'),
 1946876: ('105:4:4', 'short', '', 'استشهاد صريح بترميهم بحجارة من سجيل في مادة سجل.'),
 1946977: ('',
           'gloss',
           '11:82:11|15:74:8|105:4:4',
           'حكاية عبارة «من سجيل» عقب الشاهد في تفسيرها. لا نخصصها هنا بأحد مواضعها الثلاثة.'),
 1947005: ('', 'gloss', '105:4:4', 'تخريج سجيل على معنى الإرسال أو العطاء عقب نقل الآية.'),
 1947018: ('', 'gloss', '105:4:4', 'تخريج سجيل على معنى الإرسال أو العطاء عقب نقل الآية.'),
 1947035: ('',
           'gloss',
           '11:82:11|15:74:8|105:4:4',
           'حكاية عبارة «من سجيل» عقب الشاهد في تفسيرها. لا نخصصها هنا بأحد مواضعها الثلاثة.'),
 1947075: ('', 'gloss', '83:7:6', 'موازنة بين سجيل وسجين في عقب الشاهد من المطففين.'),
 1947099: ('11:82:11|15:74:8', 'short', '', 'نقل الجوهري «حجارة من سجيل» مشترك بين هود والحجر.'),
 2142725: ('', 'excluded', '20:71:20', 'ذكر جذوع النخل خارج سياق الاستشهاد بآية طه.'),
 2381777: ('28:23:14', 'short', '', 'شاهد «ووجد من دونهم امرأتين» من القصص.'),
 2465125: ('', 'gloss', '46:12:10', 'إعادة اللفظ لتوجيه النصب في شاهد الأحقاف على التوكيد أو المفعولية.'),
 2465136: ('', 'gloss', '46:12:10', 'إعادة اللفظ لتوجيه النصب في شاهد الأحقاف على التوكيد أو المفعولية.'),
 2782461: ('20:71:20', 'short', '', 'الوعيد بالصلب في جذوع النخل في الاستشهاد بطه.'),
 2782465: ('', 'gloss', '20:71:20', 'أعاد الجذوع مع «على» لشرح «في» في الشاهد السابق.')}

# Surface, lemma, root and POS as recorded in L02.24.
LEXICAL={'105:3:4': ('أبابيل', 'أَبَابِيل', 'أبل', 'noun'),
 '105:4:4': ('سجيل', 'سِجِّيل', 'سجل', 'ismshkk'),
 '11:82:11': ('سجيل', 'سِجِّيل', 'سجل', 'ismshkk'),
 '14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '15:74:8': ('سجيل', 'سِجِّيل', 'سجل', 'ismshkk'),
 '17:37:5': ('مرحا', 'مَرَح', 'مرح', 'ismmas1'),
 '1:7:3': ('أنعمت', 'أَنْعَمَ', 'نعم', 'f3l04'),
 '20:71:20': ('جذوع', 'جِذْع', 'جذع', 'ismtak'),
 '27:19:12': ('أنعمت', 'أَنْعَمَ', 'نعم', 'f3l04'),
 '28:23:14': ('امرأتين', 'اِمْرَأَة', 'مرأ', 'ismfemplutak'),
 '31:18:9': ('مرحا', 'مَرَح', 'مرح', 'ismmas1'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '46:12:10': ('لسانا', 'لِسَان', 'لسن', 'ismtak'),
 '46:15:28': ('أنعمت', 'أَنْعَمَ', 'نعم', 'f3l04'),
 '50:18:7': ('رقيب', 'رَقِيب', 'رقب', 'adjkabir'),
 '78:14:3': ('المعصرات', 'ال@مُعْصِر', 'ال@عصر', 'ART@adj4act'),
 '9:41:2': ('خفافا', 'خَفِيف', 'خفف', 'adjfaiil')}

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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|{895552, 1947075, 2465125, 895657, 1947018, 1832554, 895629, 895597, 2465136, 1832563, 895576, 1947005}:
        raise ValueError('Reference coverage')
    by={item['QAC']:item for item in q}
    indexed={int(r['ordinal']):r for r in rows}
    def words(verse,first,last):
        return [by[f'{verse}:{j}']['Surface']for j in range(first,last+1)]
    for n,(direct,basis,other,_) in CANDIDATES.items():
        row=indexed[n]
        if direct:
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
