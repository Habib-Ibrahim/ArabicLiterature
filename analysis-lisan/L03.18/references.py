"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={191494: ('17:1:11', 2), 281588: ('25:47:6', 4), 1370583: ('14:21:11|40:47:12', 4)}
# No automatic matches are overridden in this batch.
INHERITED={}
# Direct parallel, basis, other location and reason.
CANDIDATES={191494: ('',
          'excluded',
          '17:1:11',
          'عتبة الوادي جانبه الأقصى. وافقت «الأقصى الذي» كلمتين من الإسراء، لكن الذي يلي الجبل وصف للجانب هنا.'),
 281588: ('',
          'excluded',
          '78:10:3|25:47:6',
          'اجتمع «وجعلنا الليل لباسا» كما في النبأ و«الليل لباسا والنوم سباتا» كما في الفرقان. يحفظ سياق سبت ولا تنسب الجملة '
          'كلها إلى آية واحدة.'),
 367464: ('', 'gloss', '37:22:4', 'مثال الخفين في شرح النظائر عقب «احشروا الذين ظلموا وأزواجهم».'),
 367495: ('', 'gloss', '42:50:2', 'شرح الاقتران بعد «أو يزوجهم ذكرانا وإناثا» في الشورى، ولا ينقل لفظ زوجان من الرحمن.'),
 1370583: ('14:21:11|40:47:12', 'short', '', 'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1388496: ('', 'gloss', '2:187:9', 'النساء لباس للرجال في الشرح قبل «هن لباس لكم».'),
 1388499: ('', 'gloss', '2:187:12', 'الرجال لباس للنساء في الشرح قبل «وأنتم لباس لهن».'),
 1701766: ('', 'excluded', '22:31:21', 'تعريف المكان قبل عبارة «وفي التنزيل» مباشرة، ثم يأتي نص الحج بعده.'),
 1701776: ('22:31:21',
           'boundary',
           '',
           'يكمل أول هذه الفقرة آخر سابقتها «وفي التنزيل أو تهوي به الريح في مكان» فتتم عبارة الحج بسحيق.'),
 2406646: ('', 'gloss', '95:2:2', 'تفسير الأخفش للسينين بالشجر بعد ذكر طور سينين، والمفرد سينينية. لا يرد التعريف في الآية.'),
 2512751: ('', 'excluded', '20:1:1', 'خبر موسى وتفسير طه باطمئن، بقي خارج النقل المباشر كما في المراجعة السابقة.')}

# Surface, lemma, root and POS as recorded in L02.24.
LEXICAL={'14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '22:31:21': ('سحيق', 'سَحِيق', 'سحق', 'adjkabir'),
 '25:47:6': ('لباسا', 'لِبَاس', 'لبس', 'ismspl'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1')}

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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|{1701766, 367495, 367464, 2512751, 1701776, 1388496, 1388499, 2406646}:
        raise ValueError('Reference coverage')
    by={item['QAC']:item for item in q}
    indexed={int(r['ordinal']):r for r in rows}
    def words(verse,first,last):
        return [by[f'{verse}:{j}']['Surface']for j in range(first,last+1)]
    for n,(direct,basis,other,_) in CANDIDATES.items():
        row=indexed[n]
        if n==1701776:
            phrase=words('22:31',15,21)
            if (basis!='boundary' or direct!='22:31:21' or row['left'] or
                row['previous_if_initial'].split()[-6:]+[row['surface']]!=phrase or
                int(indexed[1701766]['passage'])+1!=int(row['passage'])):
                raise ValueError('Split quotation in Haǧǧ')
        elif n==281588:
            span=row['left'].split()[-2:]+[row['surface']]+row['right'].split()[:2]
            if (basis!='excluded' or direct or other!='78:10:3|25:47:6' or
                span[:3]!=words('78:10',1,3) or span[1:]!=words('25:47',5,8)):
                raise ValueError('Overlapping wording under sabt')
        elif direct:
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
