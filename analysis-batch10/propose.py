"""Replay the proposals in L73.1 to L82.1 on a checkout of the release.
Study positions, frozen selections and source breaks are fixed inputs.
"""
from pathlib import Path
import gzip, json, re, sys, importlib.util
from verify import P, SITE, read, checked, checked_compressed

# Load the versioned shared contextual rules with their own verification paths.
def core():
    folder = SITE / 'analysis-batch50'
    here = sys.modules.pop('verify', None)
    sys.path.insert(0, str(folder))
    try:
        spec = importlib.util.spec_from_file_location('earlier_rules', folder/'rules.py')
        prior = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(prior)
        return prior
    finally:
        sys.path.pop(0)
        if here is not None:
            sys.modules['verify'] = here
old = core()
parse, indexprior = old.parse, old.indexprior
profile = {1:50,2:39,3:45,4:6,5:45,6:6,7:26,8:32,9:7,10:26}
chain = set('حدثنا حدثني حدثنى وحدثني وحدثنا حدثناه وحدثناه أخبرنا وأخبرنا أخبرني ثنا نا سمع سمعت وروى روى عن وعن قال وقال فقال يقول قاله لقيت رواه ذكر وذكر أنشدني أنشد'.split())
kin = set('بن ابن وابن وبن بنت ابنة أبا أبو أبي بأبي وأبو وأبا وأبي لأبي أم وأم'.split())
people = old.lexicon('قُتَيْبَة/قتب قَعْنَب خَيْثَمَة عَلْقَمَة/علقم غَسَّان/غسن زَيْنَب خُثَيْم/خثم ضَمْرَة/ضمر ثَعْلَبَة/ثعلب جُوَيْرِيَة/جور جُعْشُم شَبُّوَيْه شُبْرُمَة/شبرم حَنْظَلَة/حنظل أُمَامَة/أمم ثُمَامَة/ثمم رُقَيَّة/رقي جُبَيْر/جبر صَعْصَعَة/صعصع حُذَيْفَة/حذف عُمَيْر/عمر عُمَيْس/عمس عَبْثَر/عبثر سُرَيْج/سرج خُنَيْس/خنس حُجَيْر/حجر أَكْثَم/كثم نَهْشَل/نهشل رَاهَوَيْه/راهويه')
nisba = old.lexicon('أَيْلِيّ/أيلة تَمِيمِيّ/تميم دَارِمِيّ/دارم جَحْدَرِيّ/جحدر حَنْظَلِيّ/حنظلة جَهْضَمِيّ/جهضم مِسْمَعِيّ/مسمع قَعْنَبِيّ/قعنب حِزَامِيّ/حزام مَخْزُومِيّ/مخزوم فَاكِهِيّ/فاكه أَزْدِيّ/أزد حُمَيْدِيّ/حميد خُزَاعِيّ/خزاعة طَائِيّ/طيء مَرْوَزِيّ/مرو مَرُّوذِيّ/مروذ أَصْمَعِيّ/صمع كِسَائِيّ/كساء هُذَلِيّ/هذيل قَطِيعِيّ/قطيعة شَيْبَانِيّ/شيبان مَدَائِنِيّ/مدائن عُتْبِيّ/عتبة زِيَادِيّ/زياد خَوْلَانِيّ/خولان لَيْثِيّ/ليث عُقَيْلِيّ/عقيل سَبِيعِيّ/سبيع قُشَيْرِيّ/قشير حِمْيَرِيّ/حمير دِينَوَرِيّ/دينور قَوَارِيرِيّ/قوارير دَوْرَقِيّ/دورق أَشْعَثِيّ/أشعث نَوْفَلِيّ/نوفل زَعْفَرَانِيّ/زعفران')
astronomy = {'الهقعة':('هَقْعَة','هقع',5),'الهنعة':('هَنْعَة','هنع',6),'النثرة':('نَثْرَة','نثر',8)}
letters = {'الواو':'ال@وَاو','والميم':'و@ال@مِيم','الميم':'ال@مِيم','بالميم':'ب@ال@مِيم','والواو':'و@ال@وَاو','بواو':'ب@وَاو','بواوين':'ب@وَاو','بالواو':'ب@ال@وَاو','للواو':'لِ@ال@وَاو'}
def propose(i,u,l,r,ll,rr,b,first,window,idx):
    if i == 5 and u in ('أبي','بأبي') and r=='قبيس' and l in ('ظهر','إلى','على','جبل','أصل','من','أسفل','فوق','رأس','ثنية','بجبل','بأصل'):
        return parse(('ب@' if u=='بأبي' else '')+'أَب','أبو','ismtak'),'جزء اسم الجبل في تركيب مكاني، والياء للإعراب.','kunya',None
    if not b:
        if i==2 and u=='لقتيبة' and l in ('اللفظ','واللفظ','لفظ','لفظه','قال','قلت','الرواية'):
            return parse('لِ@قُتَيْبَة','قتب','ismprs'),'اللام تتصل باسم الراوي، ويُعزى إليه لفظ الخبر أو يوجّه الكلام إليه.','name',None
        if i==2 and u in ('بريرة','زينب') and (l in ('أن','عن','يا','على','أهدت','وليمة','فجاءت','امرأته','طلاق','حديث','أمرت','أعتقت','قالت','وجعلت','فأمرت') or r in ('بنت','الثقفية','قالت','كانت','وهي','أهدت')):
            return (['بَرِيرَة','برر','ismprs'] if u=='بريرة' else ['زَيْنَب','زينب','ismprs']),'اسم امرأة في سياق الرواية، يراجع تعيينها من الخبر.','name',None
        if i==5 and u=='خزاعة' and l in ('موضع','زمن','حرب','ونفى','على','إلى','إن','أن','نصر','جد','بني','بنو','من','في','وعلى','وكانت','مستنصر','وكان','أمر','حلف','رجل','بطن','حليف','وهي','تسمية','حلفاء'):
            return ['خُزَاعَة','خزع','ismtrb'],'اسم الجماعة في خبر مكة أو في تعيين النسب.','name',None
        if i==5 and u=='زبيدة' and l in ('دار','ودار','بدار','لدار','قصر','زقاق','عين','أم'):
            return ['زُبَيْدَة','زبد','ismprs'],'اسم مضاف إليه، وقعت تسميات الدور والعيون بالإضافة إلى زبيدة.','name',None
        if i==5 and u in ('بالحجون','قعيقعان') and (u=='بالحجون' or l in ('جبل','سيل','ثنية','فوق','من','إلى','على','وهو','عن','أصل','بين','ناحية','أسفل','أعلى','في','شعب')):
            return (parse('ب@ال@حَجُون','حجن','ismreg') if u=='بالحجون' else ['قُعَيْقِعَان','قعيقعان','ismreg']),'موضع مكيّ، يُراجع استعمال الاسم في وصف الجبل وما حوله.','place',None
        if i==5 and u=='مأزمي' and r in ('عرفة','عرفات','منى','جمع'):
            return ['مَأْزِم','أزم','ismtak'],'مثنى مضاف حذفت نونه، والمأزم مضيق.','form',None
        if i==8 and u=='مؤرج' and l in ('قال','وقال','عن','ذكر','وذكر','أنشد','قول'):
            return ['مُؤَرِّج','أرج','ismprs'],'اسم منقول عنه في تفسير الأنواء.','name',None
        if i==8 and u in ('البوادى','البهمى'):
            return (parse('ال@بَادِيَة','بدو','ismfemplutak') if u=='البوادى' else parse('ال@بُهْمَى','بهم','ismnbt')),('جمع البادية بياء غير منقوطة.' if u=='البوادى' else 'اسم النبات في حديث الموسم أو المرعى.'),'form',None
        if i==10 and u=='الآيين' and l in ('كتاب','في','من','بكتاب'):
            return parse('ال@آيِين','آيين','ismfor'),'لفظ معرّب في الإحالة إلى كتاب أو سنّة من سنن الفرس.','term',None
        if u=='يخطىء' and l in ('لم','لن','لا','ولم','أن','ولا','حتى','قد','ربما'):
            return ['أَخْطَأَ','خطأ','f3l04'],'مضارع أخطأ مع إبقاء الهمزة المفردة في الرسم.','form',None
        if i==5 and u=='قبيس' and l in kin and (ll in ('ظهر','إلى','على','جبل','أصل','من','أسفل','فوق','رأس','ثنية','بجبل','بأصل','بين','شعب','تحت','بطن','سفح','أحد','بأعلى') or r in ('وهو','إلى','والجبل','جبل','أول','أحد','ذهبا','والأخشب')):
            return ['قُبَيْس','قبس','ismreg'],'اسم الجبل ضمن «أبي قبيس»، يراجع سياق الموضع.','place',None
        if i==5 and u in ('ثبير','الحجون','الجعرانة') and (l in ('في','وفي','من','إلى','على','بين','ذكر','يذكر','عند','أهل','جوف','أشرق','ثنية','جبل','طريق','عن','حتى','أسفل','يوم','ناحية') or r in ('غيناء','النصع','الأعرج','إلى')):
            return parse(*{'ثبير':('ثَبِير','ثبر'),'الحجون':('ال@حَجُون','حجن'),'الجعرانة':('ال@جِعْرَانَة','جعر')}[u],'ismreg'),'قرينة مكانية في أخبار مكة. قد يتعدد المسمّى في المعجم الملحق.','place',None
        if i==6 and u in ('أيش','فأيش'):
            return parse(('ف@' if u.startswith('ف') else '')+'أَيْش','أيش','ismstfh'),'استفهام بلفظ أيش في السؤال المحكيّ.','syntax',None
        if i==6 and u=='بطرسوس':
            return parse('ب@طَرَسُوس','طرسوس','ismcit'),'اسم المدينة مجرور بالباء.','place',None
        if i==7 and u in letters:
            return parse(letters[u],'ميم' if 'ميم' in u else 'واو','noun'),'اسم حرف في سياق الرسم أو النطق.'+(' الواوان في صيغة المثنى.' if u=='بواوين' else ''),'letter',None
        if i==8 and u in astronomy:
            lemma,key,number=astronomy[u]
            return parse('ال@'+lemma,key,'ismprs'),'اسم المنزلة رقم '+str(number)+' في عناوين منازل القمر، يراجع استعمال اللفظ في الشاهد.','sky',None
        if i==8 and u in ('الوسمى','الشمأل','الغميصاء'):
            return parse(*{'الوسمى':('ال@وَسْمِيّ','وسم','adjective'),'الشمأل':('ال@شَمْأَل','شمل','noun'),'الغميصاء':('ال@غُمَيْصَاء','غمص','ismprs')}[u]),{'الوسمى':'صفة استعملت اسما للمطر.','الغميصاء':'اسم للشعرى في وصف السماء.','الشمأل':'اسم الريح في وصف الهبوب.'}[u],'sky',None
        if i==10 and u=='المرفل' and l=='الكامل':
            return parse('ال@مُرَفَّل','رفل','adj2pas'),'صفة لبحر الكامل في تقديم الشاهد الشعري.','term',None
        if i==10 and u=='اخشنوار':
            return ['أَخْشَنَوَار','اخشنوار','ismprs'],'ورد الاسم مع عبارة «ملك الهياطلة» في ٢٨٣٠٨. يراجع ضبط الأعجمي.','name',None
        pref='و' if u.startswith('و') and u not in people else ''
        stem=u[len(pref):]
        if stem in people and (l in kin or (l in chain and (r in chain|kin or stem in ('قتيبة','غسان','علقمة','ضمرة','خيثمة','عبثر'))) or r in ('بن','ابن','بنت') or (i==2 and stem=='قتيبة' and (pref and r.startswith('و') or r in ('جميعا','قالوا','قالا','قال')))):
            return old.attach(people[stem],pref,False,'ismprs'),'اسم في كنية أو نسب أو إسناد. يراجع تعيين الشخص في كلّ موضع.','name',None
        if stem.startswith('ال'):
            key=old.simple(stem[2:])
            if key in nisba and (l in chain|kin or l in old.heads or l in people or ll in kin or r in chain or l in ('الله','الرحمن','الملك','كامل','الشاعر','قول','وقالوا','ذكره','عبيد','الراوي','اسمه','أنشدنا','ثني')):
                return old.attach(nisba[key],pref,True,'ismnsb'),'نسبة في سياق الإسناد أو النقل. لا يقتضي اتفاق النسبة وحدة الراوي.','nisba',None
            if key=='أحوص' and l in kin:
                return old.attach(['أَحْوَص','حوص'],pref,True,'ismprs'),'جزء من كنية أو نسب.','name',None
            if key=='أشج' and l in ('سعيد','أبي','حدثنا','عن','وحدثنا'):
                return old.attach(['أَشَجّ','شجج'],pref,True,'ismlqb'),'لقب في سلسلة التحديث.','name',None
        if u in ('للمرأة','والمرأة'):
            return parse(('لِ' if u[0]=='ل' else 'و')+'@ال@مَرْأَة','مرأ','ismfemplutak'),'فصل السابقة والتعريف عن الاسم المؤنث.','form',None
    if (u in ('حدثنا','حدثني','وحدثنا','وحدثني') and (r in people or r.removeprefix('ال') in nisba) and (first or l in chain or rr in chain|kin)):
        return parse(('و@' if u.startswith('و') else '')+'حَدَّثَ@'+('نا' if u.endswith('نا') else 'ني'),'حدث','f3l02'),'صيغة أداء تسبق اسم راو أو نسبته، يتّصل بها ضمير المفعول.','chain',None
    # Limit transfers of ambiguous readings at speech and name boundaries.
    if u in ('فيمن','وفيمن','ففيمن') and l in ('قال','سأل','فسأل','قلت','قالت','وسأل','فقال'):return
    if u in ('الخزرج','خزاعة','قريظة','هوازن') and l in ('بن','ابن'):return
    if u in ('صلى','وسلم','وسلّم') and b and b[2].split('@')[-1]=='f3l02':return
    result=old.propose(profile[i],u,l,r,ll,rr,b,first,window,idx)
    if result and result[2]=='form' and u=='امرىء':
        return ['اِمْرُؤ','مرأ','ismtak'],result[1],'form',None
    return result

def replay(root=SITE, candidates=None, delta=None):
    m = read(P / 'manifest.json')
    patch = checked(delta or root / 'analysis-v4-phase1/l02-v24.json.gz', m['patch'])
    idx, _ = indexprior()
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
        cuts = set(pack['breaks'])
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
            if n in locked:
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
                res = propose(i, u, l, r, ll, rr, b, k in cuts, (ll, l, u, r, rr) if ll and rr else (), idx)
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
