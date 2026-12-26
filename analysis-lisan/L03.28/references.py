"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={25072: ('2:61:24', 3),
 25126: ('2:61:24', 4),
 589630: ('104:2:4', 3),
 754894: ('54:31:8', 2),
 1370583: ('14:21:11|40:47:12', 4),
 1381758: ('104:2:4', 4),
 1382372: ('104:2:4', 2),
 2639141: ('2:61:24', 4),
 2639166: ('2:61:24', 4),
 2639192: ('2:61:24', 4),
 2639220: ('2:61:24', 4)}
INHERITED={25045: '2:61:24', 1486544: '52:23:1'}
NEARBY={81975: ('2:103:5', 5),
 300018: ('25:49:1', 4),
 364464: ('8:47:4', 4),
 426161: ('11:56:7', 4),
 1208288: ('4:142:3', 4),
 1337493: ('11:20:7|40:21:24|42:46:1', 4),
 1355921: ('67:8:1', 4),
 2389506: ('11:80:2', 10),
 2621199: ('2:114:22|5:41:59', 4),
 2745706: ('15:90:1', 4),
 2807061: ('96:6:1', 4)}
CANDIDATES={25045: ('2:61:24', 'L03.1', '', 'بعد «وقال الله تعالى»، إلى «هو خير».'),
 25072: ('', 'reading', '2:61:24', 'نقل الهمز عن زهير الفروي في «أدنأ». يتفق مطلع العبارة مع السجل دون آخرها.'),
 25126: ('2:61:24', 'short', '', 'من شرح الزجاج لمعنى قوله «أتستبدلون الذي هو أدنى».'),
 81975: ('', 'excluded', '2:103:5', 'قول الكلابيين في المثابة والمثوبة بعد حكاية القراءة.'),
 300018: ('', 'excluded', '25:49:1', 'في شرح الجمع، يليه «لنحيي به بلدة ميتا». لفظ الآية ميتا.'),
 364464: ('', 'excluded', '8:47:4', 'عدده معطوف على ماله في الشرح، يتلوه خبر قتادة في أهل بدر.'),
 426161: ('', 'excluded', '11:56:7', 'وصف للخالق في تفسير التسبيح. يوافق «ما من دابة إلا» صدر عبارة من هود.'),
 589630: ('104:2:4', 'short', '', 'استشهاد الأخفش بعد «ومنه قوله تعالى» في العدد والعدّة.'),
 754894: ('54:31:8',
          'fragment',
          '',
          'اقتصر بعد «وقرئ» على آخر كلمتين من الآية، ثم ذكر الكسر للفاعل والفتح للمفعول. تبقى قراءة هذا الموضع '
          'مفتوحة.'),
 1208288: ('', 'excluded', '4:142:3', 'اسم الصيغة قبل الاستشهاد بآية المخادعة.'),
 1337493: ('',
           'excluded',
           '11:20:7|40:21:24|42:46:1',
           'من كتاب ثقيف في اللياط. توافق «وما كان لهم من» ثلاثة مواضع من غير اقتباس.'),
 1355921: ('', 'excluded', '67:8:1', 'من شعر الأخطل قبل «تكاد تميز من الغيظ».'),
 1370583: ('14:21:11|40:47:12',
           'short',
           '',
           'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1381758: ('104:2:4', 'short', '', 'موضع الهمزة بعد «كقوله تعالى». لا يعود إلى الشاهد في يوم الجمع المجاور.'),
 1382372: ('',
           'gloss',
           '104:2:4',
           'مثال المعجمي «وجمع فلان مالا وعدده». مجرّد توافق الكلمتين الأخيرتين مع الآية.'),
 1486544: ('52:23:1', 'L03.1', '', 'آية الطور عقب تفسير منازعة الكأس بمعاطاتها.'),
 2389506: ('', 'excluded', '11:80:2', 'عدده في شرح ركن الرجل قبل النقل من قصة لوط.'),
 2512751: ('', 'excluded', '20:1:1', 'خبر موسى وتفسير طه باطمئن، لا نقل مباشر لأول سورة طه.'),
 2621199: ('',
           'excluded',
           '2:114:22|5:41:59',
           'تكرار معقوف في خبر الشعبي قبل «لهم في الدنيا خزي». توافق العبارة موضعين.'),
 2639141: ('2:61:24', 'short', '', 'بعد «ومنه قوله سبحانه» في شرح الدنيّ.'),
 2639166: ('2:61:24', 'short', '', 'قول الأزهري في آية الاستبدال.'),
 2639192: ('', 'reading', '2:61:24', 'حكاية الهمز عن زهير الفرقبي وإن رسم هنا «أدنى». قارن «أدنأ» في دنأ.'),
 2639220: ('2:61:24', 'short', '', 'من شرح الزجاج لمعنى قوله «أتستبدلون الذي هو أدنى».'),
 2729451: ('',
           'reading',
           '19:8:14',
           '«وقرئ» يلي الشاهد من مريم. لا يبيّن الرسم الحركة المخالفة ولا يحدّد القارئ.'),
 2745706: ('', 'excluded', '15:90:1', 'أصل عضة قبل قول ابن عباس في المقتسمين.'),
 2807061: ('', 'excluded', '96:6:1', 'نسبة صاحب القول قبل الاحتجاج بآية العلق.')}
LEXICAL={'104:2:4': ('وعدده', 'و@عَدَّدَ@ه', 'و@عدد@ه', 'WAW@f3l02@DMT'),
 '14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '2:61:24': ('أتستبدلون', 'أَ@اِسْتَبْدَلَ', 'أ@بدل', 'hrfstf@f3l10'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '52:23:1': ('يتنازعون', 'تَنَازَعَ', 'نزع', 'f3l06'),
 '54:31:8': ('المحتظر', 'ال@مُحْتَظِر', 'ال@حظر', 'ART@adj8act')}


def reference(n,original):
    if n not in CANDIDATES:
        return (original,'L03.1' if original else '','','')
    if original!=INHERITED.get(n,""):
        raise ValueError('Existing reference '+str(n))
    return CANDIDATES[n]

def verify_ledger(rows,path,support=None):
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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|set(NEARBY)|set(INHERITED)|{2729451,2512751}:
        raise ValueError('Reference coverage')
    by={item['QAC']:item for item in q}
    indexed={int(r['ordinal']):r for r in rows}
    # A QAC address can cover two orthographic words, as in يا أيها at 49:1:1.
    def phrases_at(loc,length):
        verse=loc.rsplit(':',1)[0]
        for i,item in enumerate(q):
            if item['QAC']!=loc:
                continue
            span=q[i:i+length]
            if len(span)==length and all(t['QAC'].rsplit(':',1)[0]==verse for t in span):
                yield ' '.join(t['Surface'] for t in span)
    from pathlib import Path
    phrases=defaultdict(set)
    with (support or Path(__file__).with_name('support.csv')).open(encoding='utf-8-sig',newline='') as f:
        for a in csv.DictReader(f):
            phrases[int(a['target'])].add(a['phrase'])
    for n,(direct,basis,other,_) in CANDIDATES.items():
        row=indexed[n]
        if n in NEARBY:
            refs,length=NEARBY[n]
            if direct or basis!='excluded':
                raise ValueError(('Quotation boundary',n))
            for loc in refs.split('|'):
                if not phrases[n].intersection(phrases_at(loc,length)):
                    raise ValueError(('Missing surrounding phrase',n,loc))
            if other!=refs:
                raise ValueError(('Unexpected adjacent reference',n))
        elif n in INHERITED:
            if direct!=INHERITED[n] or basis!='L03.1' or row['parallel']!=direct:
                raise ValueError('Long quotation')
        elif basis=='fragment':
            if n!=754894 or EXACT[n]!=(direct,2) or not row['left'].endswith('وقرئ كهشيم'):
                raise ValueError('Inherited ambiguity from حظر')
        elif n in (25072,2639192,1382372):
            expected={
                25072:('reading','وكان زهير الفروي يهمز','الذي هو أدنأ',3),
                2639192:('reading','وكان زهير الفرقبي يهمز','الذي هو أدنى',4),
                1382372:('gloss','وجمع فلان مالا','واستأجر الأجير',2)
            }
            role,before,after,length=expected[n]
            if direct or basis!=role or EXACT[n]!=(other,length) or not row['left'].endswith(before) or not row['right'].startswith(after):
                raise ValueError(('Reading report or lexical example',n))
        elif basis=='reading':
            if (n!=2729451 or direct or other!='19:8:14' or row['surface']!=by[other]['Surface']
                     or row['left']!='وقرئ' or not row['right'].startswith('وقول أبي إسحاق')):
                raise ValueError('Reading report in عتا')
        elif direct:
            if basis!='short' or direct!=EXACT[n][0] or EXACT[n][1]<3:
                raise ValueError(('Invalid direct match',n))
        elif basis!='excluded' or n!=2512751 or other!='20:1:1' or not row['right'].startswith('أي اطمئن'):
            raise ValueError(('Missing context',n))
    if {int(r['ordinal']):r['parallel'] for r in rows if r['parallel']}!=INHERITED:
        raise ValueError('Long parallels')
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
