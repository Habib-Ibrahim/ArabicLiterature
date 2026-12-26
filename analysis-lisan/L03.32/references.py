"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={640690: ('40:32:6', 2),
 687641: ('17:16:7', 2),
 687687: ('17:16:7', 2),
 687741: ('17:16:7', 4),
 687760: ('17:16:7', 2),
 687790: ('17:16:7', 2),
 754894: ('54:31:8', 2),
 789089: ('34:21:11', 2),
 933214: ('55:14:4', 3),
 1311797: ('34:21:11', 4),
 1370583: ('14:21:11|40:47:12', 4),
 1440623: ('6:63:10', 3),
 1699375: ('34:21:11', 2),
 1964872: ('55:14:4', 3),
 1964896: ('15:26:5|15:28:9|15:33:8', 2),
 2352888: ('2:86:6|4:74:9', 3),
 2624037: ('7:55:4', 4)}
INHERITED={687584: '17:16:7', 807370: '17:45:10', 1051291: '39:45:10', 2104831: '55:14:4'}
NEARBY={300018: ('25:49:1', 4),
 846896: ('51:29:3', 4),
 1072628: ('104:1:1', 4),
 1083995: ('7:175:5', 4),
 1252024: ('4:143:1', 5),
 1411927: ('46:29:1', 8),
 1964876: ('55:14:3', 3),
 2040641: ('16:76:11', 4),
 2111024: ('5:1:6', 4),
 2136135: ('4:23:42', 8),
 2621199: ('2:114:22|5:41:59', 4),
 2624025: ('7:55:1', 4)}
CANDIDATES={300018: ('', 'excluded', '25:49:1', 'في شرح الجمع، يليه «لنحيي به بلدة ميتا». لفظ الآية ميتا.'),
 640589: ('', 'gloss', '40:32:6', 'تفسير اسم يوم القيامة قبل «وفي التنزيل».'),
 640612: ('', 'reading', '40:32:6', 'إخبار عن تخفيف القراء للدال.'),
 640690: ('', 'reading', '40:32:6', 'حكاية القراءة التي يوجهها ابن سيده بوجهين.'),
 687584: ('17:16:7', 'L03.1', '', 'نص آية الإسراء قبل تفصيل قراءات أمرنا.'),
 687641: ('', 'gloss', '17:16:7', 'بعد «فسرها بعضهم»، وفيه زيادة بالطاعة بين المفعول وفعل الفسق.'),
 687687: ('', 'reading', '17:16:7', 'نقل قراءة أبي العالية قبل شرحها بتسليط الرؤساء.'),
 687741: ('17:16:7', 'short', '', 'أعاد أبو إسحاق أربع كلمات من الآية بعد «ومثله قوله».'),
 687760: ('', 'reading', '17:16:7', 'حكاية قراءة الحسن على مثال علمنا.'),
 687790: ('17:16:7',
          'fragment',
          '',
          'العبارة المفسّرة بعد «إن معنى» وقبل شرحها بكثّرنا. عين الآية مذكورة في أول الكلام.'),
 687792: ('', 'gloss', '17:16:7', 'المفعول في شرح أمرنا بكثّرنا، بعد العبارة المنقولة مباشرة.'),
 754894: ('54:31:8',
          'fragment',
          '',
          'اقتصر بعد «وقرئ» على آخر كلمتين من الآية، ثم ذكر الكسر للفاعل والفتح للمفعول. تبقى قراءة هذا الموضع '
          'مفتوحة.'),
 789089: ('',
          'excluded',
          '34:21:11',
          'اتفاق «يؤمن بالآخرة» في النفي عند تعريف الدهري أو الزنديق، والآية تثبت الإيمان في سياق آخر.'),
 807370: ('17:45:10',
          'L03.1',
          '',
          'من الإسراء في تفسير الستر. نلتزم بتصنيف الآخرة في الرتبة ٤٩، وتسمية الوسم في السجل مختلفة.'),
 846896: ('', 'excluded', '51:29:3', 'اسم المرثي بعد تفسير الصرة، لا يدخل في آية الذاريات.'),
 933214: ('55:14:4',
          'short',
          '',
          'آخر آية الرحمن في وصف الصلصال قبل الإحراق. نضع وسم الاسم العام محليا، ويخص السجل المادة بوسم ismadah.'),
 1051291: ('39:45:10',
           'L03.1',
           '',
           'شاهد الزمر في اشمأزت. المدخل والجذر متفقان ووسم الاسم محلي كما في الرتبة ٤٩.'),
 1072628: ('', 'excluded', '104:1:1', 'الأحبة من تفسير الهمزة بعد تمام الآية.'),
 1083995: ('', 'excluded', '7:175:5', 'اسم المرأة في الخبر المرويّ تفسيرا للآية.'),
 1252024: ('', 'excluded', '4:143:1', 'الربيض من البيت السابق لشاهد النساء.'),
 1311797: ('34:21:11',
           'short',
           '',
           'رجع الفراء إلى لفظ سبأ في «لنعلم من يؤمن بالآخرة» بعد شرح السلطان بالحجة. يختلف الوسم كما في شاهدي '
           'الإسراء والزمر.'),
 1370583: ('14:21:11|40:47:12',
           'short',
           '',
           'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1411927: ('', 'excluded', '46:29:1', 'نقل قول المفضل في مشية الأجرد بعد آية الجن.'),
 1440623: ('6:63:10', 'short', '', 'نص «تدعونه تضرعا وخفية» في ضرع من الأنعام، قبل تفسيره.'),
 1699375: ('',
           'excluded',
           '34:21:11',
           'اتفاق «يؤمن بالآخرة» في النفي عند تعريف الدهري أو الزنديق، والآية تثبت الإيمان في سياق آخر.'),
 1964872: ('55:14:4',
           'short',
           '',
           'آخر آية الرحمن في وصف الصلصال قبل الإحراق. نضع وسم الاسم العام محليا، ويخص السجل المادة بوسم '
           'ismadah.'),
 1964876: ('', 'gloss', '55:14:3', 'إعادة الاسم في بيان الفرق بين الصلصال والفخار، بعد نهاية الشاهد.'),
 1964896: ('',
           'excluded',
           '15:26:5|15:28:9|15:33:8',
           '«صلصال من» في تفسير الأخفش يتلوها غير الطين، وفي الحجر حمإ مسنون.'),
 2040641: ('', 'excluded', '16:76:11', 'اسم صاحب التفسير يسبق الشاهد.'),
 2104831: ('55:14:4',
           'L03.1',
           '',
           'في أنم نص الآية وتليها آية خلق الجان. الوسم هنا للاسم ومقابله في السجل للمادة.'),
 2111024: ('', 'excluded', '5:1:6', 'انتهى قول نفطويه قبل استدلال الزجاج بآية المائدة.'),
 2136135: ('', 'excluded', '4:23:42', 'الإماء من كلام الفقهاء قبل ذكر الآية المحرّمة.'),
 2352888: ('',
           'gloss',
           '2:86:6|4:74:9',
           'مثال على الباء جمع «الحياة الدنيا بالآخرة» مع «والعذاب بالمغفرة» من البقرة ١٧٥. اشتروا أقرب إلى '
           'البقرة ٨٦، والنساء ٧٤ فيها يشرون.'),
 2512751: ('', 'excluded', '20:1:1', 'خبر موسى وتفسير طه باطمئن، لا نقل مباشر لأول سورة طه.'),
 2621199: ('',
           'excluded',
           '2:114:22|5:41:59',
           'تكرار معقوف في خبر الشعبي قبل «لهم في الدنيا خزي». توافق العبارة موضعين.'),
 2624025: ('', 'excluded', '7:55:1', 'شرح لغة كسر الخاء قبل آية الأعراف المنقولة في الفقرة التالية.'),
 2624037: ('7:55:4', 'short', '', 'نص «ادعوا ربكم تضرعا وخفية» في خفا من الأعراف.'),
 2729451: ('',
           'reading',
           '19:8:14',
           '«وقرئ» يلي الشاهد من مريم. لا يبيّن الرسم الحركة المخالفة ولا يحدّد القارئ.')}
LEXICAL={'14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '17:16:7': ('مترفيها', 'مُتْرَف@ها', 'ترف@ها', 'adj4pas@DMT'),
 '17:45:10': ('بالآخرة', 'ب@ال@آخِرَة', 'ب@ال@أخر', 'hrfgrr@ART@adjsplfsinplu'),
 '34:21:11': ('بالآخرة', 'ب@ال@آخِرَة', 'ب@ال@أخر', 'hrfgrr@ART@adjsplfsinplu'),
 '39:45:10': ('بالآخرة', 'ب@ال@آخِرَة', 'ب@ال@أخر', 'hrfgrr@ART@adjsplfsinplu'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '54:31:8': ('المحتظر', 'ال@مُحْتَظِر', 'ال@حظر', 'ART@adj8act'),
 '55:14:4': ('صلصال', 'صَلْصَال', 'صلصل', 'ismadah'),
 '6:63:10': ('وخفية', 'و@خُفْيَة', 'و@خفي', 'WAW@ismmas1'),
 '7:55:4': ('وخفية', 'و@خُفْيَة', 'و@خفي', 'WAW@ismmas1')}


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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|set(NEARBY)|set(INHERITED)|{2729451,2512751,640589,640612,687792}:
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
            if direct or basis!=('gloss' if n==1964876 else 'excluded'):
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
            end={754894:'وقرئ كهشيم',687790:'إن معنى أمرنا'}.get(n)
            if not end or EXACT[n]!=(direct,2) or not row['left'].endswith(end):
                raise ValueError(('Two-word quotation',n))
            if n==687790 and not row['right'].startswith('كثرنا مترفيها'):
                raise ValueError('Missing paraphrase')
        elif n in (640589,640612,640690,687641,687687,687760,687792,789089,1699375,2352888,1964896):
            role,ref,before,after={
                640589:('gloss','40:32:6','ويوم','يوم القيامة'),
                640612:('reading','40:32:6','القراء على تخفيف الدال من',''),
                640690:('reading','40:32:6','وأما قراءة من قرأ يوم','فيجوز أن يكون'),
                687641:('gloss','17:16:7','فسرها بعضهم أمرنا','بالطاعة ففسقوا'),
                687687:('reading','17:16:7','وقرأ أبو العالية أمرنا','وهو موافق'),
                687760:('reading','17:16:7','وقرأ الحسن أمرنا','على مثال علمنا'),
                687792:('gloss','17:16:7','معنى أمرنا مترفيها كثرنا','قال والدليل'),
                789089:('excluded','34:21:11','دهري ملحد لا يؤمن','يقول ببقاء'),
                1699375:('excluded','34:21:11','وزندقته أنه لا يؤمن','ووحدانية الخالق'),
                2352888:('gloss','2:86:6|4:74:9','واشتروا الحياة الدنيا','والعذاب بالمغفرة'),
                1964896:('excluded','15:26:5|15:28:9|15:33:8','كل شيء له صوت فهو','من غير الطين')
            }[n]
            if direct or basis!=role or other!=ref or any(row['surface']!=by[x]['Surface'] for x in ref.split('|')):
                raise ValueError(('Incorrect reading or gloss',n))
            if not row['left'].endswith(before) or not row['right'].startswith(after):
                raise ValueError(('Quotation boundary',n))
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
