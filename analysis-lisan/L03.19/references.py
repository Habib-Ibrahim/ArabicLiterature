"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={756359: ('16:8:2', 2),
 874054: ('11:92:10', 3),
 874087: ('11:92:10', 2),
 874109: ('11:92:10', 3),
 874142: ('11:92:10', 2),
 874206: ('11:92:10', 3),
 876671: ('11:92:10', 3),
 1370583: ('14:21:11|40:47:12', 4),
 1394287: ('16:8:2', 2),
 1542587: ('2:135:11', 4),
 1624080: ('16:8:2', 3),
 1706425: ('16:8:2', 2),
 1913320: ('16:8:2', 4),
 2059009: ('16:8:2', 2),
 2411214: ('11:92:10', 2),
 2529242: ('30:30:4', 4)}
# No automatic matches are overridden in this batch.
INHERITED={}
# Direct parallel, basis, other location and reason.
CANDIDATES={756359: ('', 'excluded', '16:8:2', 'تعداد الدواب في شرح لغوي، وليس استشهادا بآية النحل مع اتفاق بعض الألفاظ.'),
 874054: ('11:92:10', 'short', '', 'نصّ «واتخذتموه وراءكم ظهريا» في تفسير آية شعيب.'),
 874087: ('', 'excluded', '11:92:10', 'من كلام عليّ في الغارات وفيه صدى الآية. لا نعده نقلا مباشرا.'),
 874109: ('11:92:10', 'short', '', 'نصّ «واتخذتموه وراءكم ظهريا» في تفسير آية شعيب.'),
 874142: ('', 'gloss', '11:92:10', 'تفسير الضمير بالرهط في «واتخذتم الرهط وراءكم ظهريا».'),
 874206: ('11:92:10', 'short', '', 'نصّ «واتخذتموه وراءكم ظهريا» في تفسير آية شعيب.'),
 876671: ('11:92:10', 'short', '', 'نصّ «واتخذتموه وراءكم ظهريا» في تفسير آية شعيب.'),
 1370583: ('14:21:11|40:47:12', 'short', '', 'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1394287: ('', 'excluded', '16:8:2', 'تعداد الدواب في شرح لغوي، وليس استشهادا بآية النحل مع اتفاق بعض الألفاظ.'),
 1542499: ('', 'gloss', '2:135:11', 'إعراب الزجاج لحنيفا في آية الملة على الحال.'),
 1542587: ('2:135:11', 'short', '', 'نقل «بل ملة إبراهيم حنيفا» بعد قوله عز وجل.'),
 1624080: ('', 'excluded', '16:8:2', 'تعداد الدواب في شرح لغوي، وليس استشهادا بآية النحل مع اتفاق بعض الألفاظ.'),
 1706425: ('', 'excluded', '16:8:2', 'تعداد الدواب في شرح لغوي، وليس استشهادا بآية النحل مع اتفاق بعض الألفاظ.'),
 1913320: ('16:8:2', 'short', '', 'صرّح بالنقل من التنزيل، وتلاه «لتركبوها».'),
 2059009: ('', 'excluded', '16:8:2', 'تعداد الدواب في شرح لغوي، وليس استشهادا بآية النحل مع اتفاق بعض الألفاظ.'),
 2411214: ('', 'excluded', '11:92:10', 'من كلام عليّ في الغارات وفيه صدى الآية. لا نعده نقلا مباشرا.'),
 2512751: ('', 'excluded', '20:1:1', 'خبر موسى وتفسير طه باطمئن، بقي خارج النقل المباشر كما في المراجعة السابقة.'),
 2529242: ('30:30:4', 'short', '', 'نقل «فأقم وجهك للدين حنيفا» في وجه وتلاه التفسير باتباع الدين.')}

# Surface, lemma, root and POS as recorded in L02.24.
LEXICAL={'11:92:10': ('ظهريا', 'ظِهْرِيّ', 'ظهر', 'adjnis'),
 '14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '16:8:2': ('والبغال', 'و@ال@بَغْل', 'و@ال@بغل', 'WAW@ART@ismhayw'),
 '18:51:11': ('متخذ', 'مُتَّخِذ', 'أخذ', 'adj8act'),
 '28:26:4': ('استأجره', 'اِسْتَأْجَرَ@ه', 'أجر@ه', 'f3l10@DMT'),
 '2:135:11': ('حنيفا', 'حَنِيف', 'حنف', 'adjkabir'),
 '30:30:4': ('حنيفا', 'حَنِيف', 'حنف', 'adjkabir'),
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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|{1542499, 2512751}:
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
