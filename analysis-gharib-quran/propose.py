"""Reproduce L84.1 automatic proposals in a checkout with the published earlier layers.
Manual cases, the protected overlay and source breaks are fixed inputs.
"""
from pathlib import Path
import gzip, json, re, sys, importlib.util
from verify import P, SITE, read, checked, checked_compressed

def earlier():
    directory = SITE / 'analysis-batch10'
    module = sys.modules.pop('verify',None)
    sys.path.insert(0,str(directory))
    try:
        spec = importlib.util.spec_from_file_location('earlier_ten',directory/'propose.py')
        prior = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(prior)
        return prior
    finally:
        sys.path.pop(0)
        if module is not None: sys.modules['verify'] = module

ten = earlier()
old = ten.old
parse, indexprior = old.parse, old.indexprior
authorities = old.lexicon('أَصْمَعِيّ/صمع سِجِسْتَانِيّ/سجستان زِيَادِيّ/زياد قُومَسِيّ/قومس كِسَائِيّ/كساء قَعْنَبِيّ/قعنب غَنَوِيّ/غني ضَبِّيّ/ضبة هُذَلِيّ/هذيل أَزْدِيّ/أزد جُمَحِيّ/جمح جُهَنِيّ/جهينة رِيَاشِيّ/رياش طَائِيّ/طيء مَهَلَّبِيّ/مهلب أَصْبَهَانِيّ/أصبهان مَرْوَزِيّ/مرو')
intro=set('ثنا ثناه أخبرنا أخبرني أخبرنى حدثني حدثنى حدثنيه حدثناه حدثنا رواه يرويه أنشد أنشدني حدث يروي قال يقول سألت عن ذكر سمع سمعت قول أنشدنا وأنشدني وذكر وقال وحدثني وحدثنيه وأخبرني وأنشد وسمعت ثني'.split())
names=set('أبي أبو أبى أبا محمد عبد علي أحمد حسين خالد الحسن عمرو سهل ابن جميع إسحاق إسحق اسحق يزيد يحيى حماد ورقاء أبو عيسى هشام سفيان مالك زيد وكيع عمارة أبو يعقوب إسماعيل الربيع قبيصة سعيد مؤمل زكريا مسدد جعفر يوسف إسماعيل المؤمل مسعر بشر شعبة عفان عثمان محبوب غندر معاوية'.split())
def prose(i,u,l,r,ll,rr,b,first,window,idx):
    # The shared analyser uses a lemma in the past tense even for present forms.
    def give(t,key,tag,note,kind):
        return parse(t,key,tag),note,kind,None
    if u in ('يقال','ويقال','فيقال','قيل','فقيل','وقيل') and r and (not b or 'pas' not in b[2]):
        if l not in ('بن','ابن','أبو','أبي','يا','كل','عن','كثرة') and r not in ('وقال','وقول','اليمن'):
            return give((u[0]+'@' if u.startswith(('ف','و')) else '')+'قِيلَ','قول','f3l01pas',
                        'صيغة قول مبنية للمجهول تسبق تسمية أو عبارة محكيّة. يراجع احتمال اللفظ الاسميّ.','voice')
    if u in ('سمي','وسمي','فسمي','يسمى') and r and (l in ('وبها','وبه','إنما','وإنما','وانما','ومنه','به','بها','ثم','انما','لذلك','فإنما','ومنها','لم','هكذا') or r=='بذلك' or rr in ('لأنه','لأنها','بذلك','به','بها','لأن')):
        return give((u[0]+'@' if u.startswith(('ف','و')) else '')+'سُمِّيَ','سمو','f3l02pas',
                    'تعليل الاسم أو بيان التسمية. يحتمل المبني للمجهول في السياق.','voice')
    if u in ('وأصل','وأصله','أصله','أصل','وأصلها') and r and b and 'f3l' in b[2] and (u.endswith(('ه','ها')) or r.startswith(('ال','هذا','هذه'))):
        return give(('و@' if u.startswith('و') else '')+'أَصْل'+('@ه' if u.endswith('ه') else '@ها' if u.endswith('ها') else ''),'أصل','ismtak',
                    'في بيان منشأ اللفظ تضاف «أصل» إلى الاسم التالي أو إلى ضمير اللفظ.','gloss')
    if u in ('وقول','قوله','ومعناه','معناه','ومعناها','معناها','فمعناه') and r and b:
        if u=='وقول' and (r.startswith('ال') or r in ('أبي','ابن','بعض','الله')):
            return give('و@قَوْل','قول','ismmas1','مصدر مضاف إلى صاحب القول، تتلوه العبارة المحكيّة.','gloss')
        if u=='قوله' and ('adj1act' in b[2] or 'f3l' in b[2]):
            return give('قَوْل@ه','قول','ismmas1','يفتتح شرح اللفظة بالمصدر «قول» المضاف إلى الضمير.','gloss')
        if 'معنا' in u and 'adj2pas' in b[2]:
            return give((u[0]+'@' if u[0] in 'وف' else '')+'مَعْنَى@'+('ها' if u.endswith('ها') else 'ه'),'عني','ismtak','شرح المعنى باسم مضاف إلى ضمير.','gloss')
    if u in ('قرأها','وقرأها','فقرأها','قرأه','وقرأه') and l in ('من','ومن','فمن','الذي','لمن','فيمن') and r:
        return give(('و@' if u.startswith('و') else 'ف@' if u.startswith('ف') else '')+'قَرَأَ@'+('ها' if u.endswith('ها') else 'ه'),'قرأ','f3l01','نقل وجه قراءة بعد الموصول. يراجع تعيين مرجع الضمير.','recite')
    if u in ('قرأ','وقرأ') and (l in ('ومن','فمن','من') or r in ('بعضهم','أقوام','الحسن','ابن','بعض','الناس','نافع')) and r:
        return give(('و@'if u.startswith('و')else '')+'قَرَأَ','قرأ','f3l01','فعل قراءة في حكاية أحد الأوجه.','recite')
    if u in ('قرئ','وقرئ','ويقرأ') and (l in ('وقد','قد') or r in ('بها','بهما','بهمز','بالياء','بالتاء','باللغتين')):
        return give(('و@'if u.startswith('و')else '')+'قُرِئَ','قرأ','f3l01pas','نقل قراءة بصيغة المبنيّ للمجهول.','recite')
    if u in ('وجمعه','وجمعها','جمعها','جمعه') and r and r not in ('من','في','بين','مع','أن','إلى','على','الله','النبي') and (u.startswith('و') or l in ('أن','هو','وهو','وهذا','وهي','هذا')):
        return give(('و@' if u.startswith('و') else '')+'جَمْع@'+('ها' if u.endswith('ها') else 'ه'),'جمع','ismtak',
                    'صيغة ذكر الجمع بعد المفرد. الهاء أو ها مضاف إليه، ويراجع اللفظ التالي.','plural')
    if u=='جمع' and l and r and r not in ('على','في','ما','بين','بينه','إلى','مع','يقال','وقد','السور','الماء','الله','الكف','القرآن','أكبر','الجند','حاشيته','من','هذه','ذلك') and l not in ('قد','وقد','أن','من','لأنه','مثل','في','ثم','والله','تعالى','وما','ذلك','فقد','لما','الحرمة','الرمل','أخرى'):
        if (l.startswith(('وال','ال')) or l in ('هو','وهو','وهي','كأنه','وكأنه','فيكون','فانه','وهو','والرقل','وآدمة','وأفراق','أشهاد','وأهضاب','وسفر','وشرج','وشراج','وسقف','ورهان','ولف') or r=='الجمع'):
            return give('جَمْع','جمع','ismtak','«جمع» خبر أو اسم في تفسير صيغة الجمع بمفردها. تُراجع الإضافة.','plural')
    f=u.removeprefix('و')
    pre='و@' if f!=u else ''
    if u in ('ثنا','ثناه') and r and (l in ('قال','أيضا','ثنا','أبي','أبى') or rr in ('عن','بن','ابن','الله','ثنا','قال') or r in names or r.startswith('ال')):
        return give('ثنا'+('@ه' if u=='ثناه' else ''),'حدث','talkhis','اختصار صيغة التحديث في السند، والتوسيع المحتمل «'+('حدّثنا' if u=='ثنا' else 'حدّثناه')+'». يُستبقى رسم الاختصار.','abridge')
    if f in ('حدثنيه','حدثناه','حدثني','حدثنى','حدثنا','أخبرنا','أخبرنى','أخبرني') and r and (first or r in names or r in old.heads or r.startswith('ال') or rr in ('ابن','بن','عن','قال') or l in ('قال','أبي','أبى','حديث','وقال','ثم','يقول','ذكر','عن','قالا','ثنا','أبو')):
        stem,key,tag=('حَدَّثَ','حدث','f3l02') if f.startswith('ح') else ('أَخْبَرَ','خبر','f3l04')
        suf='@نا' if f.endswith(('ناه','نا')) else '@ني'
        if f.endswith('ه'):suf+='@ه'
        return give(pre+stem+suf,key,tag,'فعل أداء يليه الراوي. '+('الهاء للخبر، ويتقدّمها ضمير المتلقّي.' if f.endswith('ه') else 'يتصل بالفعل ضمير المتلقّي.'),'chain')
    if not b:
        if f in ('غطيته','رءوس','رءوسهم','الرءوس','لأظنك','يؤوده','للمرأة','ذرأ') and (r or l):
            v,key,tag={'غطيته':('غَطَّى@ه','غطي','f3l02'),'رءوس':('رَأْس','رأس','ismtak'),'رءوسهم':('رَأْس@هم','رأس','ismtak'),'الرءوس':('ال@رَأْس','رأس','ismtak'),'لأظنك':('لَ@ظَنَّ@ك','ظنن','f3l01'),'يؤوده':('آدَ@ه','أود','f3l01'),'للمرأة':('ل@ال@اِمْرَأَة','مرأ','ismorf'),'ذرأ':('ذَرَأَ','ذرأ','f3l01')}[f]
            return give(pre+v,key,tag,'صيغة متكرّرة في الشرح. يراجع الرسم واتصال الضمائر بحسب السياق.','form')
        if f in ('الميم','الواو','الهمزة','التاء','الظاء','الألف','الذال','الزاي','الهمز') and (l in ('بفتح','فتح','ضمة','بضم','ضم','بكسر','كسر','بإسكان','إسكان','حرف','الحرف','أبدل','زيدت','حذف','فيه','وهو') or r in ('في','والتاء','وهي','بدل','زائدة','وهو')):
            return give(pre+'ال@'+f[2:],f[2:],'noun','اسم حرف في سياق وصف الرسم أو الحركة.','letter')
        if f in ('خندف','علقمة','الطرماح','معديكرب','الزبرقان','الكسائي','الأصمعي','الهذلي','الشيباني','الفراء') and (r or l):
            entry={'خندف':('خِنْدِف','خندف','ismtrb'),'علقمة':('عَلْقَمَة','علقم','ismprs'),'الطرماح':('ال@طِرِمَّاح','طرمح','ismprs'),'معديكرب':('مَعْدِيكَرِب','معديكرب','ismprs'),'الزبرقان':('ال@زِبْرِقَان','زبرقان','ismprs'),'الكسائي':('ال@كِسَائِيّ','كساء','ismnsb'),'الأصمعي':('ال@أَصْمَعِيّ','صمع','ismnsb'),'الهذلي':('ال@هُذَلِيّ','هذيل','ismnsb'),'الشيباني':('ال@شَيْبَانِيّ','شيبان','ismnsb'),'الفراء':('ال@فَرَّاء','فرو','ismprs')}[f]
            v,key,tag=entry
            return give(pre+v,key,tag,'اسم أو نسبة في سياق النقل أو الشاهد. يراجع تعيين صاحبه.','nisba' if tag=='ismnsb'else 'name')
        if u in ('أى',) and r in ('يبطله',):
            return give('أَيْ','أي','hrftfsr','إعادة المعنى بفعل آخر، والياء في النص مرسومة بلا نقط.','gloss')
        if u in ten.letters and (l or r):
            name='ميم' if 'ميم' in u else 'واو'
            return give(ten.letters[u],name,'noun','اسم الحرف في بيان النطق أو الرسم.','letter')
        if f.startswith('ال'):
            key=old.simple(f[2:]).replace('اصمعي','أصمعي')
            if key in authorities and (l in intro or r in intro or ll in ('بن','ابن','أبي','أبو') or l in ('الشاعر','حميد','حاتم','سعيد','الضبي','عبد','ثنا','اسم','عند','قول','قاله','ذكره','عن','كان','قال','قالوا','قبيلة','شعر','أنشد','يقول') or (key=='أصمعي' and r in ('في','انه','أن','ان','كان','أنه','عنه'))):
                return old.attach(authorities[key],'و' if pre else '',True,'ismnsb'),'نسبة في سياق رواية أو نقل لغوي. يلزم النظر في تعيين القائل.','nisba',None
        if u in ('البرير','العرفط','الثمام','الأراك','الأرطى','الكباث') and (l or r):
            leaf,key={'البرير':('بَرِير','برر'),'العرفط':('عُرْفُط','عرفط'),'الثمام':('ثُمَام','ثمم'),'الأراك':('أَرَاك','أرك'),'الأرطى':('أَرْطَى','أرط'),'الكباث':('كَبَاث','كبث')}[u]
            return give('ال@'+leaf,key,'ismnbt','اسم شجر أو ثمر في الشاهد. يراجع احتمال اسم المكان أو العلم.','plant')
        if u in ('الظراب','كالظراب','بالظراب') and (l or r):
            return give((u[0]+'@' if len(u)>6 else '')+'ال@ظَرِب','ظرب','ismtak','جمع ظَرِب بمعنى ما دون الجبل، يُراجع السياق في بيان الجمع.','plural')
        if u in ('الزبرقان','دريد','مجاشع','حلزة','سحيم','الهيثم') and (l in intro|ten.kin or r in ('بن','ابن','عن','يقول','قال')):
            lem,stem={'الزبرقان':('ال@زِبْرِقَان','زبرقان'),'دريد':('دُرَيْد','درد'),'مجاشع':('مُجَاشِع','جشع'),'حلزة':('حِلِّزَة','حلزة'),'سحيم':('سُحَيْم','سحم'),'الهيثم':('ال@هَيْثَم','هيثم')}[u]
            return give(lem,stem,'ismprs','الاسم في إسناد أو نسبة شاهد شعري. يراجع الضبط.','name')
    if u in ('أي','أى','قيل','جمع','أصل','العراق','النثرة','الغلط','بطاقة','العجم','حدثنا','ثنا','ثناه'):return
    return ten.propose(7,u,l,r,ll,rr,b,first,window,idx)


def borrow(align,mu,patch):
    # Only prefer the exact local verse when its position in that verse is unambiguous.
    previous={n:patch['changes'][ix] for ix,ns in patch['works'][mu['id']] for n in ns}
    index={};quoted=set();cuts=set()
    V=align['verses']
    for x in align['spans']:
        lo,hi=x['lo'],x['hi']
        cuts.update((lo-1,hi));quoted.update(range(lo,hi+1))
        if x['scope']!='local' or x['mode']!='exact' or x['count']!=1:continue
        i,j,last=x['hits'][0]
        if i!=last and V[last][1] not in x['nums']:continue
        for n in range(lo,hi+1):
            o=j+n-lo
            if o not in previous:continue
            ch=previous[o];z=ch['after']
            assert x['text'].split()[n-lo]==ch['surface']
            if z and all(z) and len({u.count('@')for u in z})==1:
                index[n]=z,'توافق الكلمات مع موضع المصحف في السورة '+str(V[i][0])+'، الآية '+str(V[i][1])+'. يقارَن اختيار الطبقة السابقة بوجه القراءة في التفسير.','mushaf',['Mushaf',o,i]
    return index,quoted,cuts
def replay(root=SITE, candidates=None, delta=None):
    m = read(P / 'manifest.json')
    patch = checked(delta or root / 'analysis-v4-phase1/l02-v24.json.gz', m['patch'])
    idx, _ = indexprior()
    related,quoted,limits=borrow(checked(P/'alignment.json.gz',m['alignmentHash']),m['mushaf'],patch)
    total = 0
    for i, w in enumerate(m['works'], 1):
        wid = w['id']
        src = candidates(i) if candidates else root / 'analysis-candidates-v4' / (wid + '.json.gz')
        native = checked_compressed(src, w['candidate']['sha256'])
        a = [entry[2] for entry in native['tokens']]
        t = native['analysis_table']
        pack = checked(P / w['file'], w['hash'])
        observed = pack['rows']
        locked = {n for _, ns in patch['works'].get(wid, []) for n in ns}
        studies = {r[0] for r in observed if r[5] == 'study'}
        expected = {r[0]: (r[3], r[5], r[6], r[14]) for r in observed if r[10] == 'auto'}
        s = []
        pars = []
        d = {'b': []}
        for first in range(0, w['parcount'], 32):
            for r in json.loads(gzip.decompress((root / 'data' / wid / (str(first) + '.json.gz')).read_bytes())):
                start = len(s) + 1
                s.extend((u for n, u in r['tokens']))
                pars.append(r['passage']['text'])
                d['b'].append((start, len(s), None))
        assert len(s) == len(a) == w['counts']['positions']
        actual = {}
        cuts = set(pack['breaks'])|limits
        mismatch = 0
        for j, (lo, hi, _) in enumerate(d['b']):
            cuts.add(lo - 1)
            if lo > hi:
                continue
            matches = list(re.finditer('[ء-يٮپگچژڤی]+', pars[j]))
            if [m[0] for m in matches] != s[lo - 1:hi]:
                mismatch += 1
                cuts.update(range(lo - 1, hi))
                continue
            for x in range(1, len(matches)):
                if re.search('[.؟!؛…\\n]', pars[j][matches[x - 1].end():matches[x].start()]):
                    cuts.add(lo - 1 + x)
        cuts.add(len(s))
        a2 = ['', ''] + s + ['', '']
        for k, u in enumerate(s):
            n = k + 1
            if n in locked or any(lo<=n<=hi for lo,hi in pack['endNotes']):
                continue
            b = t[a[k]] if a[k] >= 0 else []
            if n not in studies:
                if k in cuts:
                    ll = l = ''
                else:
                    l = a2[k + 1]
                    ll = a2[k] if k - 1 not in cuts else ''
                if k + 1 in cuts:
                    rr = r = ''
                else:
                    r = a2[k + 3]
                    rr = a2[k + 4] if k + 2 not in cuts else ''
                res = related.get(n) if n in quoted else prose(i, u, l, r, ll, rr, b, k in cuts, (ll, l, u, r, rr) if ll and rr else (), idx)
                if res:
                    z, note, typ, ref = res
                    if b and (z == b or (b[2] == z[2] and b[1] == z[1]) or (typ == 'kunya' and b[2].endswith('ismtak') and b[1].endswith('أبو'))):
                        continue
                    actual[n] = (z, typ, 'اقتراح آليّ. ' + note, ref)
        assert not mismatch and actual == expected, w['release']
        total += len(actual)
    assert total == m['total']['auto']
    print('Replayed', total, 'suggestions across', len(m['works']), 'works')
if __name__ == '__main__':
    replay()
