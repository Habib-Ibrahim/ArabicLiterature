"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={754894: ('54:31:8', 2), 1370583: ('14:21:11|40:47:12', 4), 2273585: ('4:164:11', 4)}
INHERITED={}
CANDIDATES={754894: ('54:31:8',
          'fragment',
          '',
          'اقتصر بعد «وقرئ» على آخر كلمتين من الآية، ثم ذكر الكسر للفاعل والفتح للمفعول. تبقى قراءة هذا الموضع '
          'مفتوحة.'),
 1370583: ('14:21:11|40:47:12', 'short', '', 'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 2273585: ('4:164:11',
           'short',
           '',
           'أربع كلمات في آخر آية النساء، يتبعها تفسير توكيد الفعل بالمصدر تكليما. لا يعم هذا الإسناد سائر مواضع '
           'وكلم.'),
 2512751: ('', 'excluded', '20:1:1', 'خبر موسى وتفسير طه باطمئن، لا نقل مباشر لأول سورة طه.'),
 2729451: ('', 'reading', '19:8:14', '«وقرئ» يلي الشاهد من مريم. لا يبيّن الرسم الحركة المخالفة ولا يحدّد القارئ.')}
LEXICAL={'14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '4:164:11': ('وكلم', 'و@كَلَّمَ', 'و@كلم', 'WAW@f3l02'),
 '54:31:8': ('المحتظر', 'ال@مُحْتَظِر', 'ال@حظر', 'ART@adj8act')}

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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|{2729451, 2512751}:
        raise ValueError('Reference coverage')
    by={item['QAC']:item for item in q}
    indexed={int(r['ordinal']):r for r in rows}
    def words(verse,first,last):
        return [by[f'{verse}:{j}']['Surface']for j in range(first,last+1)]
    for n,(direct,basis,other,_) in CANDIDATES.items():
        row=indexed[n]
        if basis=='fragment':
            if n!=754894 or EXACT[n]!=(direct,2) or not row['left'].endswith('وقرئ كهشيم'):
                raise ValueError('Inherited ambiguity from حظر')
        elif basis=='reading':
            if (n!=2729451 or direct or other!='19:8:14' or row['surface']!=by[other]['Surface']
                     or row['left']!='وقرئ' or not row['right'].startswith('وقول أبي إسحاق')):
                raise ValueError('Reading report in عتا')
        elif direct:
            if basis!='short' or direct!=EXACT[n][0] or EXACT[n][1]<3:
                raise ValueError(('Invalid direct match',n))
        elif basis!='excluded' or n!=2512751 or other!='20:1:1' or not row['right'].startswith('أي اطمئن'):
            raise ValueError(('Missing context',n))
    item=indexed[2273585]
    if (item['article']!='كلم' or not item['left'].endswith('في قوله تعالى')
            or [item['surface']]+item['right'].split()!=words('4:164',11,14)
            or EXACT[2273585]!=('4:164:11',4) or item['following_passage_start'].strip(' ؛')!='لو جاءت كلم الله موسى'):
        raise ValueError('Quotation in كلم')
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
