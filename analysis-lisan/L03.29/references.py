"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={754894: ('54:31:8', 2),
 1370583: ('14:21:11|40:47:12', 4),
 2175636: ('4:100:9', 4),
 2300702: ('18:78:10', 2),
 2300706: ('18:78:10', 2),
 2300717: ('18:78:10', 2)}
INHERITED={1010876: '4:100:9', 2175175: '4:100:9'}
NEARBY={168011: ('27:7:11', 4),
 176022: ('2:207:1', 8),
 270553: ('52:21:9', 6),
 298296: ('52:21:11', 4),
 298298: ('52:21:11', 4),
 300018: ('25:49:1', 4),
 826617: ('9:34:17', 6),
 853865: ('4:51:5', 16),
 875958: ('30:7:2', 4),
 1247122: ('89:18:1', 5),
 1318084: ('1:6:1', 3),
 1664821: ('28:63:1', 5),
 2080454: ('63:10:13', 5),
 2127213: ('89:20:1', 4),
 2621199: ('2:114:22|5:41:59', 4),
 2906459: ('12:15:1', 9)}
CANDIDATES={168011: ('', 'excluded', '27:7:11', 'الأعمش من القراء في خبر التنوين عقب الاستشهاد.'),
 176022: ('', 'excluded', '2:207:1', 'صفيف الشواء في حاشية بعد خبر صهيب وقبل آية الصيب.'),
 270553: ('', 'excluded', '52:21:9', 'تصريف ألاته في الصرف بعد الآية.'),
 298296: ('', 'excluded', '52:21:11', 'مضارع لاته في تصريف الزجاج قبل الاستشهاد.'),
 298298: ('', 'excluded', '52:21:11', 'مضارع ألاته في التصريف نفسه.'),
 300018: ('', 'excluded', '25:49:1', 'في شرح الجمع، يليه «لنحيي به بلدة ميتا». لفظ الآية ميتا.'),
 754894: ('54:31:8',
          'fragment',
          '',
          'اقتصر بعد «وقرئ» على آخر كلمتين من الآية، ثم ذكر الكسر للفاعل والفتح للمفعول. تبقى قراءة هذا الموضع '
          'مفتوحة.'),
 826617: ('', 'excluded', '9:34:17', 'القطعة من الذهب في التعليل لتأنيثه قبل الآية.'),
 853865: ('', 'excluded', '4:51:5', 'تفسير الصنبور بالسعفة بعد انتهاء الاستشهاد.'),
 875958: ('', 'excluded', '30:7:2', 'من كلام ابن شميل في الصرع بعد الآية.'),
 1010876: ('4:100:9', 'L03.1', '', 'بعد ذكر المهاجر في هجر أو ذكر المراغم في رغم. يقع اللفظ بين الأرض وكثيرا.'),
 1247122: ('', 'excluded', '89:18:1', 'الأعمش أحد القارئين بالألف وفتح التاء.'),
 1318084: ('', 'excluded', '1:6:1', 'من نسب شيطان بن الحكم قبل آية الصراط.'),
 1370583: ('14:21:11|40:47:12',
           'short',
           '',
           'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1664821: ('', 'excluded', '28:63:1', 'مصدر وجب في شرح الأزهري قبل آية القصص.'),
 2080454: ('', 'excluded', '63:10:13', 'في نسبة الشاهد إلى ابنة الحمارس بعد تفسير لولا.'),
 2127213: ('', 'excluded', '89:20:1', 'حكاية اسم الرجل عن سيبويه قبل الاستشهاد بحب المال.'),
 2175175: ('4:100:9', 'L03.1', '', 'بعد ذكر المهاجر في هجر أو ذكر المراغم في رغم. يقع اللفظ بين الأرض وكثيرا.'),
 2175636: ('4:100:9', 'short', '', 'انتهى استشهاد أبي إسحاق عند مراغما، ثم استأنف بقوله «معنى مراغما».'),
 2175638: ('', 'gloss', '4:100:9', 'أعاد أبو إسحاق اللفظ ليشرحه بمهاجرا.'),
 2175671: ('', 'gloss', '4:100:9', 'وجه ثان في الشرح بعد «وقيل» وهو مضطربا.'),
 2300702: ('',
           'excluded',
           '18:78:10',
           'من حديث الصلاة قاعدا أو على جنب. الاشتراك في «لم تستطع» لا يثبت اقتباسا من سورة الكهف.'),
 2300706: ('',
           'excluded',
           '18:78:10',
           'من حديث الصلاة قاعدا أو على جنب. الاشتراك في «لم تستطع» لا يثبت اقتباسا من سورة الكهف.'),
 2300717: ('',
           'excluded',
           '18:78:10',
           'من حديث الصلاة قاعدا أو على جنب. الاشتراك في «لم تستطع» لا يثبت اقتباسا من سورة الكهف.'),
 2512751: ('', 'excluded', '20:1:1', 'خبر موسى وتفسير طه باطمئن، لا نقل مباشر لأول سورة طه.'),
 2621199: ('',
           'excluded',
           '2:114:22|5:41:59',
           'تكرار معقوف في خبر الشعبي قبل «لهم في الدنيا خزي». توافق العبارة موضعين.'),
 2729451: ('',
           'reading',
           '19:8:14',
           '«وقرئ» يلي الشاهد من مريم. لا يبيّن الرسم الحركة المخالفة ولا يحدّد القارئ.'),
 2906459: ('', 'excluded', '12:15:1', 'ابتداء كلام التهذيب على معاني الواوات بعد آية يوسف.')}
LEXICAL={'14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '4:100:9': ('مراغما', 'مُرَاغَم', 'رغم', 'noun'),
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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|set(NEARBY)|set(INHERITED)|{2729451,2512751,2175638,2175671}:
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
        elif n in (2300702,2300706,2300717):
            after={2300702:'فقاعدا',2300706:'فنائما',2300717:'فعلى جنب'}[n]
            if direct or basis!='excluded' or EXACT[n]!=(other,2) or not row['left'].endswith('فإن لم') or not row['right'].startswith(after):
                raise ValueError(('Prayer tradition',n))
        elif n in (2175638,2175671):
            before,after=('معنى','مهاجرا') if n==2175638 else ('وقيل','مضطربا')
            if direct or basis!='gloss' or other!='4:100:9' or row['surface']!=by[other]['Surface'] or not row['left'].endswith(before) or not row['right'].startswith(after):
                raise ValueError(('Gloss on مراغما',n))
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
