"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={983742: ('18:70:5', 2),
 1069774: ('33:53:26', 3),
 1370583: ('14:21:11|40:47:12', 4),
 1922583: ('5:54:18', 3),
 2016069: ('18:70:5', 2),
 2596779: ('18:70:5', 2)}
# No automatic matches are overridden in this batch.
INHERITED={}
# Direct parallel, basis, other location and reason.
CANDIDATES={691530: ('',
          'gloss',
          '108:3:4',
          'الواو مع الأبتر في تفسيره بمن لا عقب له، ويعقب ذلك الاستشهاد بـ«إن شانئك هو الأبتر» دون الواو.'),
 955215: ('',
          'gloss',
          '14:50:3',
          'يفسر النحاس بعد قراءة «من قطر آن» المنسوبة في اللسان إلى ابن عباس. في سجل المصحف «قطران» كلمة واحدة.'),
 955313: ('', 'gloss', '14:50:3', 'عرّف القطر بالنحاس الذائب ثم استشهد بـ«من قطر آن» على الفصل. اللفظ المشروح سابق للشاهد.'),
 955326: ('',
          'excluded',
          '14:50:3',
          'انتهى الشاهد «من قطر آن». القطر بالكسر هنا ضرب من البرود مع القطرية، وإن وافق لفظ النحاس في الرسم والضبط.'),
 983742: ('', 'excluded', '18:70:5', 'سؤال عن السنين في الرجز، تختلف التتمة عن «فلا تسألني عن شيء».'),
 1055487: ('', 'gloss', '5:54:18', 'تفسير الأزهري للتذلل للمؤمنين والتعزز على الكافرين.'),
 1069774: ('33:53:26', 'short', '', 'بعد «كما قال» نقل «ولا مستأنسين لحديث». اللام مع اسم الحديث بمعنى الكلام.'),
 1370583: ('14:21:11|40:47:12', 'short', '', 'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1922583: ('5:54:18', 'short', '', 'قال «وقوله أعزة على الكافرين» ثم بيّن المعنى بقوله «أي جانبهم غليظ».'),
 2016069: ('', 'excluded', '18:70:5', 'سؤال عن السنين في الرجز، تختلف التتمة عن «فلا تسألني عن شيء».'),
 2512751: ('',
           'excluded',
           '20:1:1',
           'قول في خبر موسى «طه أي اطمئن». أبقينا حكم المراجعة السابقة دون إدخاله في الشواهد المباشرة.'),
 2596779: ('', 'excluded', '18:70:5', 'سؤال عن الزوج في الشعر، فلا تكفي موافقة كلمتي «تسألني عن».'),
 2697542: ('',
           'gloss',
           '2:102:67|2:102:68',
           'الآية في الفقرة السابقة «ولبئس ما شروا به أنفسهم»، ثم جاء شرح الفراء «بئسما باعوا به أنفسهم». ضُمّت ما وفسّر شروا '
           'بباعوا.')}

# Surface, lemma, root and POS as recorded in L02.24.
LEXICAL={'14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '33:53:26': ('لحديث', 'ل@حَدِيث', 'ل@حدث', 'hrfgrr@adjkabir'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '5:54:18': ('أعزة', 'عَزِيز', 'عزز', 'adjfaiil')}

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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|{2697542, 691530, 955215, 2512751, 955313, 955326, 1055487}:
        raise ValueError('Reference coverage')
    by={item['QAC']:item for item in q}
    indexed={int(r['ordinal']):r for r in rows}
    def words(verse,first,last):
        return [by[f'{verse}:{j}']['Surface']for j in range(first,last+1)]
    for n,(direct,basis,other,_) in CANDIDATES.items():
        row=indexed[n]
        if n==2697542 and (basis!='gloss' or other!='2:102:67|2:102:68'
            or not row['prior_passage_end'].endswith(' '.join(words('2:102',67,71)))
            or row['surface']!='بئسما' or not row['right'].startswith('باعوا به أنفسهم')):
            raise ValueError('Sale gloss')
        if n in {955215,955313,955326}:
            source=words('14:50',1,3)
            if (source!=['سرابيلهم','من','قطران'] or other!='14:50:3'
                or row['surface']!='والقطر' or basis!=('excluded' if n==955326 else 'gloss')
                or 'من قطر آن' not in row['excerpt']):
                raise ValueError(('Qitr',n))
            if n==955215 and (not row['prior_passage_end'].endswith(' '.join(source))
                or not row['left'].endswith('من قطر آن') or not row['right'].startswith('النحاس')):
                raise ValueError('Separate reading')
            if n==955313 and not row['right'].startswith('بالكسر النحاس الذائب'):
                raise ValueError('Copper')
            if n==955326 and not row['right'].startswith('بالكسر والقطرية ضرب من البرود'):
                raise ValueError('Cloth')
        if n==691530 and (other!='108:3:4' or basis!='gloss' or
            not row['excerpt'].endswith(' '.join(words('108:3',1,4)))):
            raise ValueError('Al-Kawthar gloss')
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
