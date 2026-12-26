"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={312628: ('3:130:5|4:29:5', 2),
 366737: ('43:36:11', 2),
 754894: ('54:31:8', 2),
 793349: ('3:130:5|4:29:5', 2),
 901270: ('3:130:5|4:29:5|24:61:17', 2),
 1079649: ('3:130:5|4:29:5', 2),
 1244085: ('14:45:10', 2),
 1257584: ('41:51:11', 3),
 1257674: ('41:51:11', 3),
 1370583: ('14:21:11|40:47:12', 4),
 2643736: ('3:130:5|4:29:5', 2)}
INHERITED={2636464: '4:29:5'}
CANDIDATES={312628: ('', 'excluded', '3:130:5|4:29:5', 'خبر عمّار في السمك. يتوقف التشابه عند لا تأكلوا.'),
 366737: ('', 'excluded', '43:36:11', 'تعريف الزوج بالفرد الذي له قرين، لا سياق الآية في عشا.'),
 754894: ('54:31:8',
          'fragment',
          '',
          'اقتصر بعد «وقرئ» على آخر كلمتين من الآية، ثم ذكر الكسر للفاعل والفتح للمفعول. تبقى قراءة هذا الموضع '
          'مفتوحة.'),
 793349: ('', 'excluded', '3:130:5|4:29:5', 'من خبر الذرية والأرزاق، يشترك في لا تأكلوا فقط.'),
 901270: ('', 'excluded', '3:130:5|4:29:5|24:61:17', 'خبر عن تعاقر الأعراب، يختلف السياق بعد تأكلوا.'),
 1079649: ('', 'excluded', '3:130:5|4:29:5', 'نهي في خبر السوق يتعلّق بالأنكليس.'),
 1244085: ('',
           'excluded',
           '14:45:10',
           'شرح بضناهم وابتضناهم بعبارة «فعلنا بهم ذلك» في بيض. لا يكفي اتفاق كلمتين لإثبات الاقتباس.'),
 1257584: ('41:51:11',
           'short',
           '',
           'آخر ثلاث كلمات من الآية ٥١ من فصّلت. يشرح عريض بواسع في النقل الأول وبكثير في الثاني.'),
 1257674: ('41:51:11',
           'short',
           '',
           'آخر ثلاث كلمات من الآية ٥١ من فصّلت. يشرح عريض بواسع في النقل الأول وبكثير في الثاني.'),
 1370583: ('14:21:11|40:47:12', 'short', '', 'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1872161: ('',
           'reading',
           '13:17:31',
           'قراءة منسوبة إلى رؤبة باللام «جفالا» في موضع «جفاء» من سورة الرعد. لا نستبدل إحدى الصيغتين بالأخرى.'),
 2512751: ('', 'excluded', '20:1:1', 'خبر موسى وتفسير طه باطمئن، لا نقل مباشر لأول سورة طه.'),
 2636464: ('',
           'gloss',
           '2:188:2',
           'يشرح الفراء «وتدلوا بها إلى الحكام» في البقرة ١٨٨ ويكرّر لا قبل تدلوا. تشترك العبارة في خمس كلمات مع '
           'النساء ٢٩، وهو تطابق لفظي لا يثبت النقل عنها.'),
 2643736: ('', 'excluded', '3:130:5|4:29:5', 'من خبر الذرية والأرزاق، رواية موازية لما ورد في ذرر.'),
 2729451: ('', 'reading', '19:8:14', '«وقرئ» يلي الشاهد من مريم. لا يبيّن الرسم الحركة المخالفة ولا يحدّد القارئ.')}
LEXICAL={'14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '41:51:11': ('فذو', 'ف@ذُو', 'ف@ذوي', 'FA@ismorm'),
 '43:36:11': ('قرين', 'قَرِين', 'قرن', 'adjsplmsinplu'),
 '4:2:9': ('تأكلوا', 'أَكَلَ', 'أكل', 'f3l01'),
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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|{2636464, 1872161, 2729451, 2512751}:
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
            if n==1872161:
                if (direct or other!='13:17:31' or row['surface']!='جفالا' or by[other]['Surface']!='جفاء'
                        or row['left'].split()!=['رؤبة','يقرأ']+words('13:17',28,30)
                        or 'جفأت القدر' not in row['following_passage_start']):
                    raise ValueError('Reported reading in جفل')
            elif (n!=2729451 or direct or other!='19:8:14' or row['surface']!=by[other]['Surface']
                     or row['left']!='وقرئ' or not row['right'].startswith('وقول أبي إسحاق')):
                raise ValueError('Reading report in عتا')
        elif basis=='gloss':
            if (n!=2636464 or direct or other!='2:188:2' or row['parallel']!='4:29:5'
                or not row['left'].endswith('وقال الفراء معناه لا')
                or ['لا',row['surface']]+row['right'].split()!=words('4:29',4,8)+['ولا',by['2:188:6']['Surface'].removeprefix('و')]+words('2:188',7,9)
                or [row['surface']]+row['right'].split()[:3]!=words('2:188',2,5)):
                raise ValueError('Paraphrase in دلا')
        elif direct:
            if basis!='short' or direct!=EXACT[n][0] or EXACT[n][1]<3:
                raise ValueError(('Invalid direct match',n))
        elif basis=='excluded' and n in EXACT:
            if EXACT[n]!=(other,2) or n not in (312628,366737,793349,901270,1079649,1244085,2643736):
                raise ValueError(('Short overlap',n))
        elif basis!='excluded' or n!=2512751 or other!='20:1:1' or not row['right'].startswith('أي اطمئن'):
            raise ValueError(('Missing context',n))
    for n,meaning in [(1257584,'أي واسع'),(1257674,'أراد كثير')]:
        item=indexed[n]
        if (item['article']!='عرض' or not item['left'].endswith('قوله تعالى')
                or [item['surface']]+item['right'].split()!=words('41:51',11,13)
                or EXACT[n]!=('41:51:11',3) or meaning not in item['following_passage_start']):
            raise ValueError('Quotation in عرض')
    if {n:r['parallel']for n,r in indexed.items()if r['parallel']}!={**INHERITED,2883646:'4:2:9',2741464:'43:36:11'}:
        raise ValueError('Long matches')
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
