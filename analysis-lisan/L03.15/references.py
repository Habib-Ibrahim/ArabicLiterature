"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={62384: ('4:4:14', 3),
 62432: ('4:4:14', 2),
 62471: ('4:4:14', 2),
 771987: ('4:4:14', 2),
 817966: ('54:48:9', 2),
 818038: ('74:42:4', 4),
 853262: ('74:42:4', 2),
 1370583: ('14:21:11|40:47:12', 4),
 1725228: ('20:63:13', 3),
 1725300: ('20:63:13', 2),
 2047508: ('20:63:13', 3),
 2499239: ('2:111:14|21:24:7|27:64:15', 3),
 2852307: ('2:111:14|21:24:7|27:64:15', 3)}
# No automatic matches are overridden in this batch.
INHERITED={}
# Direct parallel, basis, other location and reason.
CANDIDATES={42088: ('', 'gloss', '59:6:13', 'تفسير الفيء بقولهم «خيلا ولا ركابا» بالنصب بعد نقل «من خيل ولا ركاب».'),
 62384: ('4:4:14', 'short', '', 'نقل «فكلوه هنيئا مريئا» في الآية.'),
 62432: ('', 'excluded', '4:4:14', '«وكلوه هنيئا مريئا» بالواو بعد كلام على المال، ولا قرينة تكفي لإثبات نقل جديد.'),
 62471: ('', 'excluded', '4:4:14', 'تمثيل سيبويه بقولهم هنيئا مريئا.'),
 66024: ('20:1:1', 'opening', '', 'بعد «وقرأ بعضهم» وردت الآية الأولى كاملة ثم «ما أنزلنا عليك القرآن لتشقى» مع بيان القراءة.'),
 771987: ('', 'excluded', '4:4:14', 'تفسير صيغة دعاء بقولهم هنيئا مريئا.'),
 817966: ('54:48:9',
          'fragment',
          '',
          'شاهد قصير «مس سقر» في بيان إبدال السين زايا في «مس زقر». موافقة لفظية محتملة، لم يصرح هنا بالعزو.'),
 818038: ('74:42:4', 'short', '', 'نص «ما سلككم في سقر» بعد «وهكذا قرئ».'),
 853262: ('', 'excluded', '74:42:4', 'في عبارة «لغة في سقر» للتعريف بزقر، فلا تكفي موافقة آخر كلمتين.'),
 1370583: ('14:21:11|40:47:12', 'short', '', 'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1644870: ('', 'gloss', '59:6:13', 'تفسير الفيء بقولهم «خيلا ولا ركابا» بالنصب بعد نقل «من خيل ولا ركاب».'),
 1725228: ('20:63:13', 'short', '', 'نقل «ويذهبا بطريقتكم المثلى» في تفسير الطريقة أو تأنيث المثلى.'),
 1725282: ('', 'gloss', '20:63:13', 'تقدير المضاف المحذوف بإدخال «أهل» في التفسير.'),
 1725300: ('20:63:13', 'fragment', '', 'يستشهد الأخفش بقوله «بطريقتكم المثلى» ثم يفسره بالسنة والدين.'),
 1926582: ('', 'gloss', '2:239:5', 'تفسير «فرجالا أو ركبانا» بعبارة «فصلوا ركبانا».'),
 1926604: ('', 'gloss', '2:239:5', 'تفسير «فرجالا أو ركبانا» بعبارة «فصلوا ركبانا».'),
 2047508: ('20:63:13', 'short', '', 'نقل «ويذهبا بطريقتكم المثلى» في تفسير الطريقة أو تأنيث المثلى.'),
 2047511: ('', 'gloss', '20:63:13', 'تعليق على صيغة المثلى وتأنيثها في الآية.'),
 2047533: ('', 'gloss', '20:63:13', 'تعليق على صيغة المثلى وتأنيثها في الآية.'),
 2047547: ('', 'gloss', '20:63:13', 'تعليق على صيغة المثلى وتأنيثها في الآية.'),
 2290615: ('', 'gloss', '53:1:1', 'شرح القسم في «والنجم إذا هوى» بالباء في «أقسم الله تعالى بالنجم».'),
 2308963: ('', 'gloss', '6:150:2', 'تفسير «هلم شهداءكم» بهاتوا وقربوا. اللفظ القرآني هلم.'),
 2499239: ('2:111:14|21:24:7|27:64:15', 'short', '', 'اقتباس «قل هاتوا برهانكم» من غير تتمة تعيّن أحد المواضع الثلاثة.'),
 2512718: ('', 'gloss', '20:1:1', 'تفسير اللفظ بيا رجل أو يا إنسان على ما حكاه المعجم، من غير ترجيح أصل لغوي.'),
 2512727: ('20:1:1', 'opening', '', 'نقل قراءة طه في «ومن قرأ طه» ووجهها على حرفين.'),
 2512751: ('', 'excluded', '20:1:1', 'في خبر موسى «طه أي اطمئن». احتمال حكاية خطاب في الخبر، فلا نجزم بالنقل عن الآية.'),
 2512755: ('20:1:1', 'opening', '', 'ينقل الفراء لفظ الافتتاح ثم يقول «حرف هجاء».'),
 2512762: ('', 'gloss', '20:1:1', 'تفسير اللفظ بيا رجل أو يا إنسان على ما حكاه المعجم، من غير ترجيح أصل لغوي.'),
 2512780: ('20:1:1', 'opening', '', 'لفظ القراءة وجواب ابن مسعود في الخبر الواحد. موضعان في المعجم وشاهد قرآني واحد.'),
 2512785: ('20:1:1', 'opening', '', 'لفظ القراءة وجواب ابن مسعود في الخبر الواحد. موضعان في المعجم وشاهد قرآني واحد.'),
 2512819: ('20:1:1', 'opening', '', 'نص اللفظ ثم قال «افتتاح سورة» وفصله عما يليه من الخطاب.'),
 2512839: ('', 'gloss', '20:1:1', 'تفسير اللفظ بيا رجل أو يا إنسان على ما حكاه المعجم، من غير ترجيح أصل لغوي.'),
 2725668: ('', 'excluded', '20:1:1', '«رب طه السورة» في شرح البيت. اسم السورة هنا.'),
 2852307: ('2:111:14|21:24:7|27:64:15', 'short', '', 'اقتباس «قل هاتوا برهانكم» من غير تتمة تعيّن أحد المواضع الثلاثة.')}

# Surface, lemma, root and POS as recorded in L02.24.
LEXICAL={'14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '17:50:5': ('حديدا', 'حَدِيد', 'حدد', 'adjkabir'),
 '20:1:1': ('طه', 'طه', '', 'INL'),
 '20:63:13': ('المثلى', 'ال@مُثْلَى', 'ال@مثل', 'ART@adjcmpsup'),
 '21:24:7': ('هاتوا', 'هَاتِ', 'هات', 'f3lirr'),
 '27:64:15': ('هاتوا', 'هَاتِ', 'هات', 'f3lirr'),
 '2:111:14': ('هاتوا', 'هَاتِ', 'هات', 'f3lirr'),
 '2:239:5': ('ركبانا', 'رَاكِب', 'ركب', 'adj1act'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '4:4:14': ('مريئا', 'مَرِيء', 'مرأ', 'adjfaiil'),
 '54:48:9': ('سقر', 'سَقَر', 'سقر', 'ismprs'),
 '74:42:4': ('سقر', 'سَقَر', 'سقر', 'ismprs')}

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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|{2512780, 2512785, 2047511, 2725668, 2047533, 2512819, 1926582, 2290615, 2047547, 1644870, 2512839, 1926604, 2512718, 2512727, 1725282, 2308963, 42088, 66024, 2512751, 2512755, 2512762}:
        raise ValueError('Reference coverage')
    by={item['QAC']:item for item in q}
    indexed={int(r['ordinal']):r for r in rows}
    def words(verse,first,last):
        return [by[f'{verse}:{j}']['Surface']for j in range(first,last+1)]
    for n,(direct,basis,other,_) in CANDIDATES.items():
        row=indexed[n]
        if basis=='opening':
            anchors={66024:('وقرأ بعضهم','ما أنزلنا عليك القرآن لتشقى'),
                     2512727:('ومن قرأ','فحرفان'),2512755:('الفراء','حرف هجاء'),
                     2512780:('على ابن مسعود','فقال له عبد الله طه'),
                     2512785:('فقال له عبد الله','فقال الرجل أليس'),
                     2512819:('أبي حاتم قال','افتتاح سورة')}
            left=row['left'] or row['preceding_source_line_end']
            right=row['right'] or row['next_if_final']
            if (n not in anchors or direct!='20:1:1' or row['surface']!=by[direct]['Surface']
                or '20:1:2' in by or not left.endswith(anchors[n][0]) or not right.startswith(anchors[n][1])
                or (n==66024 and right.split()[:5]!=words('20:2',1,5))):
                raise ValueError(('Opening of Ta Ha',n))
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
