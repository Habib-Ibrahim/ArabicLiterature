"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={754894: ('54:31:8', 2),
 755074: ('54:31:8', 2),
 1370583: ('14:21:11|40:47:12', 4),
 2306924: ('54:31:8', 3),
 2306989: ('54:31:8', 2)}
INHERITED={755030: '54:31:8'}
CANDIDATES={754894: ('54:31:8',
          'fragment',
          '',
          'اقتصر بعد «وقرئ» على آخر كلمتين من الآية، ثم ذكر الكسر للفاعل والفتح للمفعول. تبقى قراءة هذا الموضع '
          'مفتوحة.'),
 755030: ('54:31:8',
          'verse',
          '',
          'الآية بألفاظها الثمانية بعد «قال الله تعالى» في حظر. موافقة ضبط السجلّ ترجيح لأن الشاهد غير مشكول.'),
 755032: ('',
          'reading',
          '54:31:8',
          'إعادة كلمة واحدة بعد «وقرئ» ثم شرحها بصاحب الحظيرة. لا نعدّها شاهدا مستقلا ولا ننسبها إلى قارئ معيّن.'),
 755041: ('',
          'reading',
          '54:31:8',
          'في «ومن قرأ المحتظر بالفتح» صرّح بالفتح وفسّره باسم الحظيرة. هذه حكاية وجه في القراءة.'),
 755074: ('54:31:8',
          'fragment',
          '',
          'يقتبس آخر كلمتين بعد «وقال الفراء معنى قوله». يليهما التفسير بالذي يحظر على هشيمه. قارن رواية هشم.'),
 1370583: ('14:21:11|40:47:12', 'short', '', 'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 2306924: ('54:31:8', 'short', '', 'آخر ثلاث كلمات من الآية بعد «وفي التنزيل العزيز» في هشم. يذكر الشرح صاحب الحظيرة.'),
 2306989: ('54:31:8',
           'fragment',
           '',
           'آخر كلمتين بعد «وقال العراقي معنى قوله» في هشم. يرد «الفراء» في حظر ونحفظ اختلاف النقل دون تصحيح الاسم.'),
 2512751: ('', 'excluded', '20:1:1', 'خبر موسى وتفسير طه باطمئن، لا نقل مباشر لأول سورة طه.')}
LEXICAL={'14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|{755032, 755041, 755030, 2512751}:
        raise ValueError('Reference coverage')
    by={item['QAC']:item for item in q}
    indexed={int(r['ordinal']):r for r in rows}
    def words(verse,first,last):
        return [by[f'{verse}:{j}']['Surface']for j in range(first,last+1)]
    for n,(direct,basis,other,_) in CANDIDATES.items():
        row=indexed[n]
        if basis=='verse':
            citation=row['left'].split()[-7:]+[row['surface']]
            if (n!=755030 or direct!='54:31:8' or row['parallel']!=direct or
                citation!=words('54:31',1,8) or '54:31:9' in by or row['right']):
                raise ValueError('Full verse '+str(n))
        elif basis=='fragment':
            intro={754894:'وقرئ',755074:'وقال الفراء معنى قوله',2306989:'وقال العراقي معنى قوله'}[n]
            if (EXACT[n]!=(direct,2) or direct!='54:31:8' or
                not row['left'].endswith(intro+' كهشيم')):
                raise ValueError('Final two words '+str(n))
        elif basis=='reading':
            if (other!='54:31:8' or direct or row['surface']!='المحتظر' or
                row['article']!='حظر' or int(row['passage'])!=int(indexed[755030]['passage'])+1):
                raise ValueError('Reading in the commentary')
            prefix,suffix={755032:('وقرئ','أراد كالهشيم الذي جمعه صاحب الحظيرة'),
                           755041:('ومن قرأ','بالفتح فالمحتظر اسم للحظيرة')}[n]
            if not row['left'].endswith(prefix) or not row['right'].startswith(suffix):
                raise ValueError('Missing reading marker '+str(n))
        elif direct:
            if basis!='short' or direct!=EXACT[n][0] or EXACT[n][1]<3:
                raise ValueError(('Invalid direct match',n))
        elif basis!='excluded' or not set(other.split('|'))<=set(by):
            raise ValueError(('Missing context',n))
    if not indexed[2306924]['left'].endswith('وفي التنزيل العزيز فكانوا كهشيم'):
        raise ValueError('Expected quotation in هشم')
    for n,subject in ((754918,'الشيء'),(754944,'الشجر')):
        if not indexed[n]['left'].endswith(subject) or not indexed[n]['right'].startswith('به '):
            raise ValueError('Instrumental phrase '+str(n))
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
