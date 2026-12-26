"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={640601: ('40:32:6', 2),
 640617: ('40:32:6', 2),
 640690: ('40:32:6', 2),
 754894: ('54:31:8', 2),
 1370583: ('14:21:11|40:47:12', 4),
 1797892: ('52:39:5', 3),
 2421993: ('33:10:16', 3),
 2880905: ('33:10:16', 3)}
INHERITED={514311: '11:83:8', 515118: '11:83:8', 810165: '33:10:16', 1797882: '52:39:5'}
NEARBY={300018: ('25:49:1', 4),
 514930: ('11:95:8', 2),
 588168: ('72:28:10', 4),
 593983: ('5:1:1', 5),
 901292: ('2:173:9', 4),
 1061395: ('3:188:13', 5),
 1333163: ('112:1:2', 3),
 1370454: ('18:89:1|18:92:1', 3),
 1370463: ('18:89:1|18:92:1', 3),
 1411927: ('46:29:1', 8),
 1478792: ('4:24:22', 4),
 2166632: ('9:10:1', 6),
 2365966: ('4:25:35', 2),
 2621199: ('2:114:22|5:41:59', 4)}
CANDIDATES={300018: ('', 'excluded', '25:49:1', 'في شرح الجمع، يليه «لنحيي به بلدة ميتا». لفظ الآية ميتا.'),
 514311: ('11:83:8',
          'L03.1',
          '',
          'من آية هود في بعد. المدخل والجذر متفقان، وفي السجل adjkabir مع الباء وadjfaiil في بعيد المفرد. اخترنا '
          'وزن فعيل هنا.'),
 514930: ('', 'excluded', '11:95:8', 'فعل يصف قراءة السلمي بعد ذكر «كما بعدت».'),
 515118: ('11:83:8',
          'L03.1',
          '',
          'من آية هود في بعد. المدخل والجذر متفقان، وفي السجل adjkabir مع الباء وadjfaiil في بعيد المفرد. اخترنا '
          'وزن فعيل هنا.'),
 588168: ('', 'excluded', '72:28:10', 'اسم حماد في ختام عجرد، والآية في أول الكلام على عدد.'),
 593983: ('', 'excluded', '5:1:1', 'تفسير عقد الكلام قبل الشاهد على العقود.'),
 640589: ('', 'gloss', '40:32:6', 'تفسير اسم يوم القيامة قبل «وفي التنزيل».'),
 640601: ('40:32:6', 'fragment', '', 'بعد «وفي التنزيل». آخر كلمتين من الآية ٣٢ ثم أول ثلاث من الآية ٣٣ في غافر.'),
 640612: ('', 'reading', '40:32:6', 'إخبار عن تخفيف القراء للدال.'),
 640617: ('', 'reading', '40:32:6', 'نقل الأزهري تشديد الدال عن الضحاك وحده، وينص السطر التالي على التشديد.'),
 640632: ('', 'gloss', '40:32:6', 'وجه التخفيف من المضاعف عند أبي الهيثم.'),
 640675: ('', 'reading', '40:32:6', 'يحتج للتشديد بعبارة «يوم تولون مدبرين» من الآية التالية.'),
 640690: ('', 'reading', '40:32:6', 'حكاية القراءة التي يوجهها ابن سيده بوجهين.'),
 754894: ('54:31:8',
          'fragment',
          '',
          'اقتصر بعد «وقرئ» على آخر كلمتين من الآية، ثم ذكر الكسر للفاعل والفتح للمفعول. تبقى قراءة هذا الموضع '
          'مفتوحة.'),
 810165: ('33:10:16', 'L03.1', '', 'شاهد الأحزاب في سحر، ينتهي قبل «وكذلك قوله» وبدء شاهد آخر من غافر.'),
 901292: ('', 'excluded', '2:173:9', 'شرح ابن الأثير لمعاقرة الإبل. العبارة الموافقة للسجل في خبر ابن عباس قبله.'),
 1061395: ('', 'gloss', '3:188:13', 'قال الفراء معناه ببعيد من العذاب، تفسير لقوله بمفازة من العذاب.'),
 1333163: ('', 'excluded', '112:1:2', 'فعل في خبر رقية العقرب قبل ذكر سورة الإخلاص.'),
 1370454: ('', 'excluded', '18:89:1|18:92:1', 'وصف تشديد التاء عند أبي عمرو. تكرر «ثم أتبع سببا» في موضعين.'),
 1370463: ('', 'excluded', '18:89:1|18:92:1', 'قبل «ثم أتبع سببا» في حكاية قراءة الكسائي.'),
 1370583: ('14:21:11|40:47:12',
           'short',
           '',
           'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1411927: ('', 'excluded', '46:29:1', 'نقل قول المفضل في مشية الأجرد بعد آية الجن.'),
 1478792: ('', 'excluded', '4:24:22', 'من كلام ناقل القراءة المنسوبة إلى ابن عباس، قبل «فما استمتعتم به منهن».'),
 1797882: ('52:39:5',
           'L03.1',
           '',
           'الآية بأم قبل تفسير الاستفهام. نثبت المدخل كالسجل، مع مفتاح بنو ووسم الاسم كما في «بنون» بالرتبة '
           '493.'),
 1797892: ('',
           'gloss',
           '52:39:5',
           'أعاد الكلام بالهمزة في «كأنه قال أله البنات» ليشرح أم. تتفق الكلمات الثلاث الأخيرة.'),
 2166632: ('', 'excluded', '9:10:1', 'تفسير تسمية المعاهد قبل الاستشهاد على الذمة.'),
 2365966: ('', 'excluded', '4:25:35', 'فعل القول بالقراءة يسبق «فإذا أحصن» المبني للمفعول في حكاية ابن عباس.'),
 2421993: ('',
           'reading',
           '33:10:16',
           'حكاية قراءة من يقف على الألف ولا يثبتها في الوصل. يتصدر النقل «وأما قراءة من قرأ».'),
 2422034: ('', 'gloss', '33:10:16', 'مثال للألف في الفواصل بعد «نحو» مع السبيلا والرسولا.'),
 2512751: ('', 'excluded', '20:1:1', 'خبر موسى وتفسير طه باطمئن، لا نقل مباشر لأول سورة طه.'),
 2621199: ('',
           'excluded',
           '2:114:22|5:41:59',
           'تكرار معقوف في خبر الشعبي قبل «لهم في الدنيا خزي». توافق العبارة موضعين.'),
 2729451: ('',
           'reading',
           '19:8:14',
           '«وقرئ» يلي الشاهد من مريم. لا يبيّن الرسم الحركة المخالفة ولا يحدّد القارئ.'),
 2880905: ('33:10:16', 'short', '', 'بعد «ومنه قوله عز وجل» في تفسير ألف الصلة.')}
LEXICAL={'11:83:8': ('ببعيد', 'ب@بَعِيد', 'ب@بعد', 'hrfgrr@adjkabir'),
 '14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '33:10:16': ('الظنونا', 'ال@ظَنّ', 'ال@ظنن', 'ART@ismmas1'),
 '40:32:6': ('التناد', 'ال@تَنَادٍ', 'ال@ندو', 'ART@ismmas6'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '52:39:5': ('البنون', 'ال@اِبْن', 'ال@اِبْن', 'ART@ismspl'),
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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|set(NEARBY)|set(INHERITED)|{2729451,2512751,2422034,640589,640612,640632,640675}:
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
            if direct or basis!=('gloss' if n==1061395 else 'excluded'):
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
            end={754894:'وقرئ كهشيم',640601:'وفي التنزيل يوم'}.get(n)
            if not end or EXACT[n]!=(direct,2) or not row['left'].endswith(end):
                raise ValueError(('Two-word quotation',n))
            if n==640601:
                if not any(row['right'].startswith(t+' ') for t in phrases_at('40:33:1',3)):
                    raise ValueError('Continuation in Q 40:33')
        elif basis in ('gloss','reading') and n!=2729451:
            role,ref,before,after={
                2421993:('reading','33:10:16','وأما قراءة من قرأ وتظنون بالله',''),
                2422034:('gloss','33:10:16','زيادة الحروف فيها نحو','والسبيلا والرسولا'),
                1797892:('gloss','52:39:5','كأنه قال أله البنات ولكم','اللفظ لفظ الاستفهام'),
                640589:('gloss','40:32:6','ويوم','يوم القيامة'),
                640612:('reading','40:32:6','القراء على تخفيف الدال من',''),
                640617:('reading','40:32:6','وقرأ الضحاك وحده يوم',''),
                640632:('gloss','40:32:6','قال ويكون','بتخفيف الدال من ند'),
                640675:('reading','40:32:6','على صحة قراءة من قرأ','بتشديد الدال قوله'),
                640690:('reading','40:32:6','وأما قراءة من قرأ يوم','فيجوز أن يكون')
            }[n]
            if direct or basis!=role or other!=ref or row['surface']!=by[ref]['Surface']:
                raise ValueError(('Incorrect reading or gloss',n))
            if not row['left'].endswith(before) or not row['right'].startswith(after):
                raise ValueError(('Quotation boundary',n))
            if n==2421993 and not row['next_if_final'].startswith('بالوقف وترك الوصل'):
                raise ValueError('Pause and liaison')
            if n==640617 and not row['next_if_final'].startswith('بتشديد الدال'):
                raise ValueError('Reading of al-Dahhak')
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
