"""Contextual review of verse parallels and quotation boundaries. Use the exact L02.24 lexical CSV."""
from collections import defaultdict
import hashlib,csv,unicodedata
LEDGER='fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
# Longest spans of two to four words within a verse, before contextual review.
EXACT={139679: ('21:90:15', 2),
 139683: ('21:90:15', 2),
 325713: ('23:115:4', 4),
 898736: ('27:39:2', 2),
 1370583: ('14:21:11|40:47:12', 4),
 2442727: ('55:48:1', 2),
 2893446: ('55:48:1', 2),
 2894093: ('55:48:1', 2)}
INHERITED={}
CANDIDATES={139679: ('21:90:15',
          'fragment',
          '',
          'استشهد بقوله «يدعوننا رغبا ورهبا» بعد «وفي التنزيل العزيز». وافق اللفظان الأخيران السجلّ، وفيه «ويدعوننا» '
          'بالواو.'),
 139683: ('',
          'gloss',
          '21:90:15',
          'وجه مجوَّز في الشرح عقبه «ولا نعلم أحدا قرأ بها». لا نعدّه نقلا ثانيا ولا ننسبه إلى قارئ.'),
 325713: ('23:115:4', 'short', '', 'شاهد المؤمنون «أفحسبتم أنما خلقناكم عبثا» بعد التصريح بقوله عز وجل.'),
 325717: ('', 'gloss', '23:115:4', 'إعادة «عبثا» في توجيه الأزهري نصب الكلمة على أنها مفعول له.'),
 898736: ('',
          'excluded',
          '27:39:2',
          '«ومن قال عفريت فجمعه عفاريت» في حكاية المفرد والجمع، لا في إسناد القول إلى العفريت كما في النمل.'),
 1370583: ('14:21:11|40:47:12', 'short', '', 'في «إنا كنا لكم تبعا» يستوي الموضعان، وصرّح بجواز اسم الجمع والمصدر.'),
 2442727: ('55:48:1', 'verse', '', 'نصّ الآية كلها «ذواتا أفنان» بعد التصريح بالاستشهاد، وهي آية من كلمتين.'),
 2442739: ('', 'gloss', '55:48:1', 'إعادة المثنى في «ذواتا أغصان» تفسير لأفنان.'),
 2442743: ('', 'gloss', '55:48:1', 'القول الآخر في «ذواتا ألوان» يردّ أفنان إلى جمع فنّ.'),
 2512751: ('', 'excluded', '20:1:1', 'خبر موسى وتفسير طه باطمئن، لا نقل مباشر لأول سورة طه.'),
 2893446: ('55:48:1', 'verse', '', 'نصّ الآية كلها «ذواتا أفنان» بعد التصريح بالاستشهاد، وهي آية من كلمتين.'),
 2894093: ('55:48:1', 'verse', '', 'نصّ الآية كلها «ذواتا أفنان» بعد التصريح بالاستشهاد، وهي آية من كلمتين.')}
LEXICAL={'14:21:11': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '21:90:15': ('رغبا', 'رَغَب', 'رغب', 'ismmas1'),
 '23:115:4': ('عبثا', 'عَبَث', 'عبث', 'ismmas1'),
 '27:39:2': ('عفريت', 'عِفْرِيت', 'عفرت', 'ismtak'),
 '40:47:12': ('تبعا', 'تَبَع', 'تبع', 'ismmas1'),
 '55:48:1': ('ذواتا', 'ذُو', 'ذوي', 'ismorm')}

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
    if reviewed!=set(EXACT) or set(CANDIDATES)!=reviewed|{2512751, 2442739, 325717, 2442743}:
        raise ValueError('Reference coverage')
    by={item['QAC']:item for item in q}
    indexed={int(r['ordinal']):r for r in rows}
    def words(verse,first,last):
        return [by[f'{verse}:{j}']['Surface']for j in range(first,last+1)]
    for n,(direct,basis,other,_) in CANDIDATES.items():
        row=indexed[n]
        if basis=='verse':
            if (direct!='55:48:1' or EXACT[n]!=(direct,2) or '55:48:3' in by or
                [row['surface']]+row['right'].split()!=words('55:48',1,2) or
                not row['left'].endswith(('في قوله تعالى','وفي التنزيل العزيز','قال عز وجل'))):
                raise ValueError('Full two-word verse '+str(n))
        elif n==139679:
            if (basis!='fragment' or direct!='21:90:15' or EXACT[n]!=(direct,2)
                or not row['left'].endswith('التنزيل العزيز يدعوننا')
                or ['و'+row['left'].split()[-1],row['surface']]+row['right'].split()!=words('21:90',14,16)):
                raise ValueError('Citation with initial conjunction omitted')
        elif direct:
            if basis!='short' or direct!=EXACT[n][0] or EXACT[n][1]<3:
                raise ValueError(('Invalid direct match',n))
        elif basis not in {'gloss','excluded'} or not set(other.split('|'))<=set(by):
            raise ValueError(('Missing context',n))
    for n,anchor,word in [(139683,139679,'ويجوز'),(2442739,2442727,'أغصان'),
                          (2442743,2442727,'ألوان'),(325717,325713,'نصب')]:
        item=indexed[n]
        if (CANDIDATES[n][1:3]!=('gloss',CANDIDATES[anchor][0]) or
            item['article']!=indexed[anchor]['article'] or word not in item['excerpt'] or
            int(item['passage'])!=int(indexed[anchor]['passage'])+1):
            raise ValueError(('Gloss and immediate source',n))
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
