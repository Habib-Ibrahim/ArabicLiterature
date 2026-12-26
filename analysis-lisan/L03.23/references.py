"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={21537: ('21:63:4', 3),
 754894: ('54:31:8', 2),
 972118: ('60:10:41', 4),
 1279199: ('41:25:3', 3),
 1279221: ('41:25:3', 3),
 1279245: ('41:25:3', 3),
 1370583: ('14:21:11|40:47:12', 4),
 1821537: ('60:10:41', 4),
 1821582: ('60:10:41', 4),
 2189013: ('21:63:4', 3),
 2229267: ('60:10:41', 4),
 2740060: ('19:8:14', 3)}
INHERITED={}
CANDIDATES={2180: ('42:2:1',
        'verse',
        '',
        'آية كاملة من حروف الفواتح. تطابق الآية السابقة والكلمات الثلاث التالية يثبّت السياق. مفتاح الرسم محلي والسجل '
        'بلا جذر.'),
 21537: ('21:63:4', 'short', '', 'من جواب إبراهيم في سورة الأنبياء، في خبر الكذبات، لا من قصة يوسف.'),
 754894: ('54:31:8',
          'fragment',
          '',
          'اقتصر بعد «وقرئ» على آخر كلمتين من الآية، ثم ذكر الكسر للفاعل والفتح للمفعول. تبقى قراءة هذا الموضع '
          'مفتوحة.'),
 962586: ('', 'gloss', '12:80:7', 'في رواية الكسائي يعيّن يهوذا في شرح كبير الإخوة بعد الآية.'),
 972118: ('60:10:41', 'short', '', 'أربع كلمات من الممتحنة في كفر ومسك وعصم. جمع كافرة بخلاف كوافر الطلع في بيت لبيد.'),
 972119: ('', 'gloss', '60:10:41', 'إعادة اللفظ بعد الآية لتفسيره بالنساء الكفرة.'),
 1279199: ('41:25:3',
           'short',
           '',
           'تتكرر «وقيضنا لهم قرناء» في قيض في سياق الاستدلال والتفسير. جمع قرين لا مؤنث أقرن.'),
 1279221: ('41:25:3',
           'short',
           '',
           'تتكرر «وقيضنا لهم قرناء» في قيض في سياق الاستدلال والتفسير. جمع قرين لا مؤنث أقرن.'),
 1279245: ('41:25:3',
           'short',
           '',
           'تتكرر «وقيضنا لهم قرناء» في قيض في سياق الاستدلال والتفسير. جمع قرين لا مؤنث أقرن.'),
 1370583: ('14:21:11|40:47:12', 'short', '', 'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1371668: ('', 'gloss', '17:69:22', 'تفسير تبيعا بمطالب بعد نقل الآية وأقوال المفسرين.'),
 1821537: ('60:10:41',
           'short',
           '',
           'أربع كلمات من الممتحنة في كفر ومسك وعصم. جمع كافرة بخلاف كوافر الطلع في بيت لبيد.'),
 1821582: ('60:10:41',
           'short',
           '',
           'أربع كلمات من الممتحنة في كفر ومسك وعصم. جمع كافرة بخلاف كوافر الطلع في بيت لبيد.'),
 2189013: ('21:63:4', 'short', '', 'من جواب إبراهيم في سورة الأنبياء، في خبر الكذبات، لا من قصة يوسف.'),
 2229267: ('60:10:41',
           'short',
           '',
           'أربع كلمات من الممتحنة في كفر ومسك وعصم. جمع كافرة بخلاف كوافر الطلع في بيت لبيد.'),
 2512751: ('', 'excluded', '20:1:1', 'خبر موسى وتفسير طه باطمئن، لا نقل مباشر لأول سورة طه.'),
 2729451: ('', 'reading', '19:8:14', '«وقرئ» يلي الشاهد من مريم. لا يبيّن الرسم الحركة المخالفة ولا يحدّد القارئ.'),
 2740060: ('19:8:14',
           'short',
           '',
           'نقل «من الكبر عتيا» في خبر التردد بين عتيا وعسيا. يطابق اللفظ الأول نص مريم دون تعيين القراءة المنسوبة في '
           'الخبر.')}
LEXICAL={'12:80:7': ('كبيرهم', 'كَبِير@هم', 'كبر@هم', 'adjkabir@DMT'),
 '14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '17:69:22': ('تبيعا', 'تَبِيع', 'تبع', 'adjkabir'),
 '19:69:10': ('عتيا', 'عِتِيّ', 'عتو', 'ismmas1'),
 '19:8:14': ('عتيا', 'عِتِيّ', 'عتو', 'ismmas1'),
 '21:63:4': ('كبيرهم', 'كَبِير@هم', 'كبر@هم', 'adjkabir@DMT'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '41:25:3': ('قرناء', 'قَرِين', 'قرن', 'ismtak'),
 '42:2:1': ('عسق', 'عسق', '', 'INL'),
 '54:31:8': ('المحتظر', 'ال@مُحْتَظِر', 'ال@حظر', 'ART@adj8act'),
 '60:10:41': ('الكوافر', 'ال@كَافِرَة', 'ال@كفر', 'ART@adj1act')}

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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|{2180, 2729451, 2512751, 1371668, 972119, 962586}:
        raise ValueError('Reference coverage')
    by={item['QAC']:item for item in q}
    indexed={int(r['ordinal']):r for r in rows}
    def words(verse,first,last):
        return [by[f'{verse}:{j}']['Surface']for j in range(first,last+1)]
    for n,(direct,basis,other,_) in CANDIDATES.items():
        row=indexed[n]
        if basis=='verse':
            citation=row['left'].split()[-1:]+[row['surface']]+row['right'].split()[:3]
            if (n!=2180 or direct!='42:2:1' or '42:2:2' in by or
                citation!=words('42:1',1,1)+words('42:2',1,1)+words('42:3',1,3)):
                raise ValueError('One-token verse with both neighbours')
        elif basis=='fragment':
            if n!=754894 or EXACT[n]!=(direct,2) or not row['left'].endswith('وقرئ كهشيم'):
                raise ValueError('Inherited ambiguity from حظر')
        elif basis in ('gloss','reading'):
            src,prefix,suffix={972119:(972118,'','النساء الكفرة'),1371668:(1371641,'وقيل','مطالبا'),
                               962586:(962564,'في روايته','يهوذا'),2729451:(2729449,'وقرئ','وقول أبي إسحاق')}[n]
            prev=indexed[src]
            if (direct or other!=reference(src,prev['parallel'])[0] or row['surface']!=by[other]['Surface']
                    or int(row['passage'])!=int(prev['passage'])+1 or row['article']!=prev['article']
                    or not row['left'].endswith(prefix) or not row['right'].startswith(suffix)
                    or (basis=='reading')!=(n==2729451)):
                raise ValueError('Quotation and commentary '+str(n))
        elif direct:
            if basis!='short' or direct!=EXACT[n][0] or EXACT[n][1]<3:
                raise ValueError(('Invalid direct match',n))
        elif basis!='excluded' or n!=2512751 or other!='20:1:1' or not row['right'].startswith('أي اطمئن'):
            raise ValueError(('Missing context',n))
    for n in (971835,1015997,1871162):
        if not indexed[n]['left'].endswith('جعل قصار وعيدان ينوء به من') or indexed[n]['parallel']:
            raise ValueError('Poetic contexts in Labid '+str(n))
    if not indexed[2740060]['right'].startswith('أو عسيا'):
        raise ValueError('Alternative reported in عسا')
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
