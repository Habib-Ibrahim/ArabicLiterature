"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={285206: ('99:6:4', 4),
 469066: ('3:49:26|5:110:41', 2),
 540134: ('10:10:3', 2),
 540560: ('10:10:3', 2),
 664778: ('11:69:15', 3),
 664789: ('11:69:15', 3),
 664859: ('11:69:15', 2),
 754894: ('54:31:8', 2),
 799336: ('99:6:4', 2),
 846463: ('99:6:4', 4),
 1057087: ('21:87:19', 2),
 1370583: ('14:21:11|40:47:12', 4),
 1842668: ('10:10:3', 2),
 2276036: ('12:47:14|23:33:21', 2),
 2632611: ('10:10:3', 4)}
INHERITED={300154: '14:17:12',
 300484: '14:17:12',
 324823: '12:44:6',
 324889: '12:44:6',
 330976: '11:69:15',
 426804: '21:87:19',
 2608680: '35:12:14',
 2869897: '14:17:12'}
NEARBY={279192: ('17:110:13', 6),
 300018: ('25:49:1', 4),
 314108: ('18:6:6', 6),
 318389: ('14:26:1', 5),
 395924: ('5:48:25', 5),
 818098: ('74:28:1', 4),
 1107291: ('10:100:9', 6),
 1944520: ('9:60:13', 4),
 1944626: ('9:60:13', 4),
 2042328: ('10:12:5', 4),
 2042338: ('10:12:5', 4),
 2282452: ('89:19:1', 4),
 2284867: ('9:43:1', 6),
 2286616: ('28:8:1', 5),
 2324008: ('2:279:5', 4),
 2396328: ('83:7:2', 5),
 2621199: ('2:114:22|5:41:59', 4),
 2685477: ('2:57:4', 4)}
CANDIDATES={279192: ('', 'excluded', '17:110:13', 'إحالة إلى حديث عائشة الآخر قبل ذكر التنزيل.'),
 285206: ('99:6:4', 'short', '', 'من آية الزلزلة في شتت وصدر. اقتصر على «يومئذ يصدر الناس أشتاتا».'),
 300018: ('', 'excluded', '25:49:1', 'في شرح الجمع، يليه «لنحيي به بلدة ميتا». لفظ الآية ميتا.'),
 300154: ('14:17:12', 'L03.1', '', 'من آية إبراهيم بين «ويأتيه الموت» ونهاية الاقتباس.'),
 300484: ('14:17:12', 'L03.1', '', 'من آية إبراهيم بين «ويأتيه الموت» ونهاية الاقتباس.'),
 314108: ('', 'excluded', '18:6:6', 'ضمير المرأة في شرح البيت قبل الاستشهاد على لفظ الحديث.'),
 318389: ('', 'excluded', '14:26:1', 'أحد الأقوال في تعيين الشجرة الخبيثة.'),
 324823: ('12:44:6', 'L03.1', '', 'استشهاد بآية يوسف في أضغاث الأحلام.'),
 324889: ('12:44:6', 'L03.1', '', 'استشهاد بآية يوسف في أضغاث الأحلام.'),
 330976: ('11:69:15', 'L03.1', '', 'بعد «فما لبث أن جاء» في لبث.'),
 395924: ('', 'excluded', '5:48:25', 'سبيل موصوف بالمنهج قبل الاستشهاد على المنهاج.'),
 426804: ('21:87:19', 'L03.1', '', 'شاهد على دعاء يونس في مادة سبح.'),
 469066: ('',
          'excluded',
          '3:49:26|5:110:41',
          'خبر عن المسيح بلفظ «يبرئ» و«يحيي». لا يتفق مع الآيتين إلا «الأكمه والأبرص».'),
 540134: ('',
          'excluded',
          '10:10:3',
          'من دعاء المصلي «سبحانك اللهم وبحمدك». اتفاق المطلع مع دعاء أهل الجنة لا يكفي لنسبة النقل إلى الآية.'),
 540560: ('',
          'excluded',
          '10:10:3',
          'من دعاء المصلي «سبحانك اللهم وبحمدك». اتفاق المطلع مع دعاء أهل الجنة لا يكفي لنسبة النقل إلى الآية.'),
 664778: ('11:69:15', 'short', '', 'اقتباس من آية هود بعد التصريح بالتنزيل أو بقوله عز وجل.'),
 664789: ('11:69:15', 'short', '', 'اقتباس من آية هود بعد التصريح بالتنزيل أو بقوله عز وجل.'),
 664859: ('11:69:15', 'fragment', '', 'أعاد ابن عرفة «بعجل حنيذ» من الشاهد السابق ليفسّر الشواء بالرضاف.'),
 754894: ('54:31:8',
          'fragment',
          '',
          'اقتصر بعد «وقرئ» على آخر كلمتين من الآية، ثم ذكر الكسر للفاعل والفتح للمفعول. تبقى قراءة هذا الموضع '
          'مفتوحة.'),
 799336: ('',
          'reading',
          '99:6:4',
          'حكى «يزدر» ثم قابلها بقراءة سائر القراء «يصدر». يتفق مع السجل آخر كلمتين فقط.'),
 818098: ('', 'excluded', '74:28:1', 'منع سقر من الصرف قبل نقل الآية.'),
 846463: ('99:6:4', 'short', '', 'من آية الزلزلة في شتت وصدر. اقتصر على «يومئذ يصدر الناس أشتاتا».'),
 1057087: ('',
           'excluded',
           '21:87:19',
           'رجز في العزى «يا عز كفرانك لا سبحانك». يبتدئ الشطر التالي بإني فيتفق لفظان مع آية الأنبياء.'),
 1107291: ('', 'excluded', '10:100:9', 'مثال لإبدال السين من الزاي قبل كلام الفراء في الرجس.'),
 1370583: ('14:21:11|40:47:12',
           'short',
           '',
           'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 1842668: ('',
           'excluded',
           '10:10:3',
           'دعاء الركوع والسجود. ينص الشرح على صلته بآية النصر ١١٠:٣. يشترك أوله في كلمتين مع آية يونس.'),
 1944520: ('', 'excluded', '9:60:13', 'من كلام ابن الأثير عن كثرة ورود التعبير في الحديث.'),
 1944626: ('', 'excluded', '9:60:13', 'وصف للسبيل بعد الاستشهاد على ابن السبيل.'),
 2042328: ('', 'excluded', '10:12:5', 'في توجيه إعراب «وكهلا» قبل نظير من يونس.'),
 2042338: ('', 'excluded', '10:12:5', 'تكرار للمصطلح في العطف قبل الشاهد النحوي.'),
 2276036: ('',
           'excluded',
           '12:47:14|23:33:21',
           'حديث أبي ذر في إطعام المماليك. يوافق آخره «مما تأكلون» في موضعين.'),
 2282452: ('', 'gloss', '89:19:1', 'شرح الزجاج بإضافة التراث إلى اليتامى، وتبدأ الآية بالواو.'),
 2284867: ('', 'excluded', '9:43:1', 'مثال لهاء الوقف بعد الشاهد الذي ورد فيه «لم» بلا هاء.'),
 2286616: ('', 'excluded', '28:8:1', 'تأويل الخفض في الكلام على اللام قبل آية القصص.'),
 2324008: ('', 'excluded', '2:279:5', 'من الرجز في أدن، وعبارة «بحرب من الله ورسوله» في الفقرة التالية.'),
 2396328: ('', 'excluded', '83:7:2', 'وصف للحديد في سجن بعد الاستشهاد على سجين.'),
 2512751: ('', 'excluded', '20:1:1', 'خبر موسى وتفسير طه باطمئن، لا نقل مباشر لأول سورة طه.'),
 2608680: ('35:12:14', 'L03.1', '', 'من آية فاطر في حلا، في وصف البحرين.'),
 2621199: ('',
           'excluded',
           '2:114:22|5:41:59',
           'تكرار معقوف في خبر الشعبي قبل «لهم في الدنيا خزي». توافق العبارة موضعين.'),
 2632611: ('10:10:3',
           'short',
           '',
           '«دعواهم فيها سبحانك اللهم» بعد «وهو قوله»، ويستأنف آخر الآية في الفقرة التالية.'),
 2685477: ('', 'gloss', '2:57:4', 'ابتداء الشرح «السلوى طائر» بعد «المن والسلوى» في آخر الفقرة السابقة.'),
 2729451: ('',
           'reading',
           '19:8:14',
           '«وقرئ» يلي الشاهد من مريم. لا يبيّن الرسم الحركة المخالفة ولا يحدّد القارئ.'),
 2869897: ('14:17:12', 'L03.1', '', 'من آية إبراهيم بين «ويأتيه الموت» ونهاية الاقتباس.')}
LEXICAL={'10:10:3': ('سبحانك', 'سُبْحَان@ك', 'سبح@ك', 'ismmas1@DMT'),
 '11:69:15': ('حنيذ', 'حَنِيذ', 'حنذ', 'adjfaiil'),
 '12:44:6': ('بتأويل', 'ب@تَأْوِيل', 'ب@أول', 'hrfgrr@ismmas2'),
 '14:17:12': ('بميت', 'ب@مَيِّت', 'ب@موت', 'hrfgrr@adjective'),
 '14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '21:87:19': ('سبحانك', 'سُبْحَان@ك', 'سبح@ك', 'ismmas1@DMT'),
 '35:12:14': ('تأكلون', 'أَكَلَ', 'أكل', 'f3l01'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '54:31:8': ('المحتظر', 'ال@مُحْتَظِر', 'ال@حظر', 'ART@adj8act'),
 '99:6:4': ('أشتاتا', 'شَتّ', 'شتت', 'noun')}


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
            if direct or basis!=('gloss' if n in (2282452,2685477) else 'excluded'):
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
            end={754894:'وقرئ كهشيم',664859:'وقال ابن عرفة بعجل'}.get(n)
            if not end or EXACT[n]!=(direct,2) or not row['left'].endswith(end):
                raise ValueError(('Two-word quotation',n))
            if n==664859 and 'جاء بعجل حنيذ' not in phrases[n]:
                raise ValueError('Missing context for حنيذ')
        elif n in (799336,2276036,469066,540134,540560,1057087,1842668):
            before,after={
                799336:('وقرأ بعضهم يومئذ يزدر الناس','وسائر القراء قرأوا يصدر'),
                2276036:('فأطعموه مما',''),
                469066:('يبرئ الأكمه','ويحيي الموتى'),
                540134:('','اللهم وبحمدك'),
                540560:('وقول المصلي','اللهم وبحمدك'),
                1057087:('يا عز كفرانك لا','إني رأيت الله'),
                1842668:('في ركوعه وسجوده','اللهم وبحمدك يتأول القرآن')
            }[n]
            if direct or basis!=('reading' if n==799336 else 'excluded') or EXACT[n]!=(other,2):
                raise ValueError(('Short overlap',n))
            if not row['left'].endswith(before) or not row['right'].startswith(after):
                raise ValueError(('Role in context',n))
            if n==540134 and 'وفي حديث الدعاء' not in phrases[n]:
                raise ValueError('Prayer context')
            if n==1842668 and not phrases[n].intersection(phrases_at('110:3:1',4)):
                raise ValueError('Reported interpretation of Q 110:3')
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
