"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={579035: ('2:264:27', 2), 754894: ('54:31:8', 2), 1370583: ('14:21:11|40:47:12', 4)}
INHERITED={}
NEARBY={300018: ('25:49:1', 4),
 426974: ('73:7:1', 6),
 467713: ('40:75:2', 10),
 869822: ('4:11:5', 4),
 869831: ('4:11:5', 4),
 1606395: ('22:33:7', 5),
 1761099: ('38:15:7', 4),
 1850413: ('6:70:32', 5),
 1850567: ('6:70:12', 5),
 2040636: ('16:76:11', 4),
 2040654: ('16:76:11', 4),
 2110072: ('2:18:1|2:171:13', 3),
 2181872: ('4:11:5', 4),
 2552933: ('37:147:3', 4),
 2621199: ('2:114:22|5:41:59', 4)}
CANDIDATES={300018: ('', 'excluded', '25:49:1', 'في شرح الجمع، يليه «لنحيي به بلدة ميتا». لفظ الآية ميتا.'),
 426974: ('', 'excluded', '73:7:1', 'تفسير «سبحة الله» قبل قوله «إن لك في النهار سبحا طويلا».'),
 467713: ('', 'excluded', '40:75:2', 'انتهى النقل عند «تمرحون». مرحى جمع مرح في كلام المعجمي.'),
 579035: ('2:264:27',
          'fragment',
          '',
          'بعد «قال الله عز وجل» يقتبس «فتركه صلدا» من البقرة. يصف الصلد بالأملس اليابس. يتفق المدخل والجذر في السجلين '
          'ويختلف وسم الصفة.'),
 754894: ('54:31:8',
          'fragment',
          '',
          'اقتصر بعد «وقرئ» على آخر كلمتين من الآية، ثم ذكر الكسر للفاعل والفتح للمفعول. تبقى قراءة هذا الموضع '
          'مفتوحة.'),
 869822: ('', 'excluded', '4:11:5', 'في بيت لبيد عن الميراث. عبارة «للذكر مثل حظ الأنثيين» في شرح البيت التالي.'),
 869831: ('', 'excluded', '4:11:5', 'يكرر «شفعا ووترا» من بيت لبيد قبل شرحه بعبارة توافق آية الميراث.'),
 1370583: ('14:21:11|40:47:12', 'short', '', 'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1606395: ('', 'excluded', '22:33:7', 'تفسير المعرّف بالوقوف بعرفة بعد «ثم محلها إلى البيت العتيق».'),
 1761099: ('', 'excluded', '38:15:7', 'في ذكر قطع الليل بعد تفسير الفواق في «ما لها من فواق».'),
 1850413: ('', 'excluded', '6:70:32', 'تفسير أبسلت فلانا قبل «أولئك الذين أبسلوا بما كسبوا».'),
 1850567: ('', 'excluded', '6:70:12', 'تفسير أبي الهيثم لأبسلته بعد تفسير ابن الأعرابي «أن تبسل نفس بما كسبت».'),
 2040636: ('', 'excluded', '16:76:11', 'دعاء تعظيم في كلام المفسّر قبل إعادة «وهو كل على مولاه».'),
 2040654: ('', 'gloss', '16:76:6', 'تعيين الشخص في كلام نفطويه بعد «وهو كل على مولاه». يرد «أبكم» في الآية نكرة.'),
 2110072: ('',
           'excluded',
           '2:18:1|2:171:13',
           'في تفسير «البكيم» بعد «صم بكم عمي». تتفق العبارة في موضعين ولا تشمل لفظ الأبكم.'),
 2181872: ('', 'excluded', '4:11:5', 'إعادة ألفاظ البيت عند تفسير الزعامة. توافق عبارة قسمة الميراث لفظ الآية.'),
 2512751: ('', 'excluded', '20:1:1', 'خبر موسى وتفسير طه باطمئن، لا نقل مباشر لأول سورة طه.'),
 2552933: ('', 'excluded', '37:147:3', 'تعظيم في الكلام على معنى «أو» في «مائة ألف أو يزيدون».'),
 2621199: ('',
           'excluded',
           '2:114:22|5:41:59',
           'تكرار معقوف في خبر الشعبي قبل «لهم في الدنيا خزي». توافق العبارة موضعين.'),
 2729451: ('', 'reading', '19:8:14', '«وقرئ» يلي الشاهد من مريم. لا يبيّن الرسم الحركة المخالفة ولا يحدّد القارئ.')}
LEXICAL={'14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '2:264:27': ('صلدا', 'صَلْد', 'صلد', 'adjsplmsinplu'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|set(NEARBY)|{2729451,2512751}:
        raise ValueError('Reference coverage')
    by={item['QAC']:item for item in q}
    indexed={int(r['ordinal']):r for r in rows}
    def words(verse,first,last):
        return [by[f'{verse}:{j}']['Surface']for j in range(first,last+1)]
    from pathlib import Path
    phrases=defaultdict(set)
    with (support or Path(__file__).with_name('support.csv')).open(encoding='utf-8-sig',newline='') as f:
        for a in csv.DictReader(f):
            phrases[int(a['target'])].add(a['phrase'])
    for n,(direct,basis,other,_) in CANDIDATES.items():
        row=indexed[n]
        if n in NEARBY:
            refs,length=NEARBY[n]
            if direct or basis!=('gloss' if n==2040654 else 'excluded'):
                raise ValueError(('Quotation boundary',n))
            for loc in refs.split('|'):
                verse,idx=loc.rsplit(':',1)
                if ' '.join(words(verse,int(idx),int(idx)+length-1)) not in phrases[n]:
                    raise ValueError(('Missing surrounding phrase',n,loc))
            if n==2040654:
                if (other!='16:76:6' or row['surface']!='ال'+by[other]['Surface'] or
                    not row['prior_passage_end'].endswith('وهو كل على مولاه') or
                    not row['left'].startswith('هو أسيد بن أبي العيص')):
                    raise ValueError('Commentary in كلل')
            elif other!=refs:
                raise ValueError(('Unexpected adjacent reference',n))
        elif basis=='fragment':
            if n==579035:
                if (EXACT[n]!=('2:264:27',2) or direct!=EXACT[n][0] or row['article']!='صلد' or
                    row['left'].split()+[row['surface']]!=['قال','الله','عز','وجل']+words('2:264',26,27)):
                    raise ValueError('Quotation in صلد')
            elif n!=754894 or EXACT[n]!=(direct,2) or not row['left'].endswith('وقرئ كهشيم'):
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
    if any(r['parallel'] for r in rows):
        raise ValueError('Unexpected long match')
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
