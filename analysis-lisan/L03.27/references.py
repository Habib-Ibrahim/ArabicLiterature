"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={754894: ('54:31:8', 2),
 1160162: ('20:108:13', 4),
 1272708: ('76:16:5', 4),
 1370583: ('14:21:11|40:47:12', 4),
 1769927: ('18:31:19|44:53:3', 2),
 1769959: ('18:31:19|44:53:3', 2),
 2751974: ('76:21:3', 4),
 2752042: ('76:21:3', 3),
 2752069: ('76:21:3', 2),
 2752086: ('76:21:3', 2)}
INHERITED={1650192: '76:21:3'}
NEARBY={300018: ('25:49:1', 4),
 1065957: ('9:58:1', 5),
 1352687: ('12:64:15', 3),
 1478936: ('9:109:14', 4),
 1566326: ('53:18:1', 6),
 1716071: ('57:19:7', 4),
 1908121: ('14:31:16', 6),
 2021863: ('6:111:8', 4),
 2190165: ('39:29:8', 2),
 2252011: ('49:1:1', 10),
 2406650: ('23:20:4', 2),
 2413100: ('38:31:1', 6),
 2621199: ('2:114:22|5:41:59', 4),
 2790062: ('34:14:1', 4),
 2849699: ('20:54:4|20:128:12', 6),
 2872360: ('8:72:22', 6),
 2873175: ('47:22:1', 8)}
CANDIDATES={300018: ('', 'excluded', '25:49:1', 'في شرح الجمع، يليه «لنحيي به بلدة ميتا». لفظ الآية ميتا.'),
 754894: ('54:31:8',
          'fragment',
          '',
          'اقتصر بعد «وقرئ» على آخر كلمتين من الآية، ثم ذكر الكسر للفاعل والفتح للمفعول. تبقى قراءة هذا الموضع '
          'مفتوحة.'),
 1065957: ('', 'excluded', '9:58:1', 'حكاية الوجهين في يلمز، يليه صدر الآية.'),
 1160162: ('20:108:13',
           'short',
           '',
           'في التنزيل «فلا تسمع إلا همسا»، ثم اختلافهم في تفسيره بخفق الأقدام أو الصوت الخفي.'),
 1272708: ('76:16:5',
           'short',
           '',
           'خاتمة «قواريرا من فضة قدروها تقديرا» بعد وقال تعالى، يليها السؤال عن القوارير.'),
 1352687: ('', 'excluded', '12:64:15', 'حكاية «خير حفظا» بعد آخر الآية. يقابل حفظا في النص حافظا في السجل.'),
 1370583: ('14:21:11|40:47:12',
           'short',
           '',
           'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1478936: ('', 'excluded', '9:109:14', 'الشفى في شرح إلا شفى، ثم يستشهد بشفا جرف هار في بيان حرف الشيء.'),
 1566326: ('',
           'excluded',
           '53:18:1',
           'الكلام على جمع الرفرف بعد أثر ابن مسعود في تفسير الآية. لا يرد الرفرف في نصها.'),
 1650192: ('76:21:3', 'L03.1', '', 'ينقل الزجاج أول الآية إلى «خضر وإستبرق» ثم يفسر الإستبرق.'),
 1716071: ('', 'excluded', '57:19:7', 'انتقل من الصديقون في الآية إلى تعريف الصديق المبالغ في الصدق.'),
 1769927: ('',
           'excluded',
           '18:31:19|44:53:3',
           'هدية ملك الروم مستقة من سندس. تطابق «من سندس» موضعين ولا نقل من أي منهما.'),
 1769959: ('', 'gloss', '18:31:19|44:53:3', 'إعادة «من سندس» لشرح الفرو المكفوف بالسندس، من خبر المستقة نفسه.'),
 1908121: ('', 'excluded', '14:31:16', 'في تفسير الخل بالود والصديق بعد النقل إلى «ولا خلال».'),
 2021863: ('', 'excluded', '6:111:8', 'يتقدّم «وحشرنا عليهم كل شيء قبيلا»، وفي السجل قبلا.'),
 2190165: ('', 'excluded', '39:29:8', 'حكاية «ورجلا سلما» بعد ذكر الشركاء المتشاكسين.'),
 2252011: ('', 'excluded', '49:1:1', 'بعد صدر آية الحجرات ثم يعيد «لا تقدموا».'),
 2406650: ('', 'excluded', '23:20:4', 'يذكر فتح سين سيناء وكسرها بعد حكاية «طور سيناء».'),
 2413100: ('', 'excluded', '38:31:1', 'سنبك في وصف صفون الدابة قبل الاستشهاد بالصافنات الجياد.'),
 2512751: ('', 'excluded', '20:1:1', 'خبر موسى وتفسير طه باطمئن، لا نقل مباشر لأول سورة طه.'),
 2621199: ('',
           'excluded',
           '2:114:22|5:41:59',
           'تكرار معقوف في خبر الشعبي قبل «لهم في الدنيا خزي». توافق العبارة موضعين.'),
 2729451: ('',
           'reading',
           '19:8:14',
           '«وقرئ» يلي الشاهد من مريم. لا يبيّن الرسم الحركة المخالفة ولا يحدّد القارئ.'),
 2751974: ('76:21:3', 'short', '', 'نص الفراء على الآية واقتبس «عاليهم ثياب سندس خضر».'),
 2752042: ('76:21:3', 'short', '', 'أعاد «عاليهم ثياب سندس» بعد «ثم قال» وقبل تفسير الحال.'),
 2752069: ('', 'gloss', '76:21:3', 'يقتصر في تحليل المبتدأ والخبر على تسمية الخبر «ثياب سندس». يسجل في الشرح.'),
 2752086: ('', 'reading', '76:21:3', 'حكاية قراءة «عليهم ثياب سندس» بعد وقرئ. أولها يخالف «عاليهم» في السجل.'),
 2790062: ('', 'excluded', '34:14:1', 'قضى عبرته من كلام المعجمي بعد تفسير القضاء في خبر سليمان.'),
 2849699: ('',
           'excluded',
           '20:54:4|20:128:12',
           'عزو بيت للخنساء بعد شرح النهى، والشاهد السابق يوافق موضعين من طه.'),
 2872360: ('', 'excluded', '8:72:22', 'في نقل ابن بري قبل حكاية الفتح والكسر في ولايتهم.'),
 2873175: ('', 'excluded', '47:22:1', 'بعد صدر الآية يعود الزجاج إلى «إن توليتم».')}
LEXICAL={'14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '20:108:13': ('همسا', 'هَمْس', 'همس', 'ismmas1'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '54:31:8': ('المحتظر', 'ال@مُحْتَظِر', 'ال@حظر', 'ART@adj8act'),
 '76:16:5': ('تقديرا', 'تَقْدِير', 'قدر', 'ismmas2'),
 '76:21:3': ('سندس', 'سُنْدُس', 'سُنْدُس', 'ismadah')}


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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|set(NEARBY)|set(INHERITED)|{2729451,2512751}:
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
        elif n in (1769927,1769959,2752069,2752086):
            expected={
                1769927:('excluded','مستقة من','فلبسها'),
                1769959:('gloss','وقوله من','يشبه أنها'),
                2752069:('gloss','بالابتداء والخبر ثياب','قال وقد قرئ'),
                2752086:('reading','عليهم ثياب','')
            }
            role,before,after=expected[n]
            if direct or basis!=role or EXACT[n]!=(other,2) or not row['left'].endswith(before) or not row['right'].startswith(after):
                raise ValueError(('Silk context',n))
            if n==2752086 and not row['prior_passage_end'].rstrip(': ').endswith('وقرئ'):
                raise ValueError('Reading marker before عليهم')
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
