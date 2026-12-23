"""L02.3, selecting كُلّ in the AAW2 v4 Phase I corpus.

The reusable rule accepts an exact native reading or abstains. The Muṣḥaf
decisions have a separate, fixed source and are checked against the digest
of the aligned reference. Numbers refer to one-based source positions.
"""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import gzip
import json
import l02

VERSION = "4.0-phase1+L02.3"
PRIOR = "34dc2e0cec3ed536473afe4f87a23e21b184efb7f9bb202cd7b2a0873253b23c"
MUSHAF = "openiti_7aa5668ae4b76417864ba51f"
SOURCE_SHA = "1cc5a75239875040b644a6a3be7ce9edc22ceb894cb2fa4729ef2641a337c913"
REFERENCE_SHA = "16529ab9d2acb4c2b17646f93c90d326a7135751897ddfe7286139345d7fce0d"
# Each is a token of كُلًّا with or without a preceding conjunction.
ACC = {11847,12521,17679,17707,20051,30037,30155,36450,39829,42371,42451,46928,46932,51832,69759}
AVR = {40148,40170,44980,47462,47773,55766,73772,73881,74685,74793,74874,74879,
       74937,74976,74996,75493,75496,75869,75906,76108,76180,76213,76221,76238,
       76839,76857,77233,77267,77280,77526,77530,77533,77575}
SUPPLIED = {551,11847,17707,19515,30155,39829,42371,42451,46928,46932,69759}
KULL = ("كُلّ","كلل","ismori")
KALL = ("كَلّ","كلل","ismmas1")
KALLA = ("كَلاَّ","كلا","hrfrd3")
WAKKALA = ("وَكَّلَ","وكل","f3l02")
WUKKILA = ("وُكِّلَ","وكل","f3l02pas")
EAT = ("أَكَلَ","أكل","f3l01")
PREFIX = {"و": "WAW", "ف": "FA", "ل": "hrfgrr", "ب": "hrfgrr", "ال": "ART"}
SUFFIXES = ("", "ه", "ها", "هم", "هن", "هما", "كم", "كن", "نا", "ك", "كما")
FORMS = {lead+"كل"+tail: (tuple(lead),tail)
         for lead in ("","و","ف","ب","ل","وب","ول","فب","فل") for tail in SUFFIXES}
FORMS.update({lead+"الكل": (tuple(lead)+("ال",),"") for lead in ("","و","ف","ب","وب","فب")})
FORMS.update({lead+"للكل": (tuple(lead)+("ل","ال"),"") for lead in ("","و","ف")})
FORMS.update({lead+"كلا": (tuple(lead),"") for lead in ("","و","ف")})


def triple(lead, tail, host=KULL):
    pieces = [(x,x,PREFIX[x]) for x in lead] + [host]
    if tail:
        pieces.append((tail,tail,"DMT"))
    return tuple("@".join(col) for col in zip(*pieces))


def mushaf(n, surface, left, right):
    """Use only with the pinned text. The reference checks *all* outputs."""
    lead, tail = FORMS[surface]
    if n == 35378:
        l02.require(surface == "كل" and left[-1:] == ["وهو"] and right[:2] == ["على","مولاه"], "Q 16:76")
        return "kall.burden","Q 16:76",KALL
    if n == 17747:
        l02.require(surface == "وكلنا" and left[-1:] == ["فقد"] and right[:2] == ["بها","قوما"], "Q 6:89")
        return "wakkala.verb","Q 6:89",WAKKALA
    if n == 53751:
        l02.require(surface == "وكل" and left[-1:] == ["الذي"] and right[:1] == ["بكم"], "Q 32:11")
        return "wukkila.verb","Q 32:11",WUKKILA
    if n in (551,19515):
        expected = ("وكلا","منها","Q 2:35") if n == 551 else ("فكلا","من","Q 7:19")
        l02.require(surface == expected[0] and left[-1:] == ["الجنة"] and right[:1] == [expected[1]], expected[2])
        return "akala.imperative",expected[2],triple(lead,tail,EAT)
    if n in AVR:
        l02.require(surface == "كلا", "Unexpected particle spelling")
        return "kalla.particle","Muṣḥaf particle (QAC AVR)",KALLA
    l02.require(surface.endswith("كلا") == (n in ACC), "Unexpected accusative spelling")
    basis = "Muṣḥaf accusative with tanwīn" if n in ACC else "Muṣḥaf quantifier"
    if n == 11684:
        basis = "Q 4:91, temporal كل ما"
    return "kull",basis,triple(lead,tail)


# Arabic prose is unvocalized. Use evidence from either side in this passage.
GOVERNOR = set("""من في فى على عن إلى الى مع بين عند قبل بعد دون تحت فوق خلال أثناء لدى إزاء تجاه نحو
مثل حول وراء قبيل إثر غير حسب حيال""".split())
GOVERNOR |= {tag+x for tag in ("و","ف","أ") for x in GOVERNOR}
MODIFIED = set("""دبر عقب أثر عقيب إثر أول آخر صدر رأس وسط أهل أصحاب رب خالق ملك قلوب نفس خير شر طول
قدر عدد مقدار موضع مكان نهاية ثمن قيمة فضل أجر ظل وقت نصف ثلث ربع ثلثي خمس عشر جزء
بدل أكثر جميع سائر جانب أصناف صنف أسماء اسم يد صورة""".split())
NOUN = set("""شيء شئ شىء واحد واحدة يوم ذي ذى ذات نفس شهر سنة عام إنسان انسان امرئ امرىء امرأة رجل
مسلم مؤمن قوم قبيلة فريق أمة عبد مملوك مولود دابة حال صلاة ليلة جمعة صاحب نبي مذهب
باب حرف وجه صنف منزل نوع أرض دار جانب سبيل ناحية مسكين حي ساعة حين عشية غداة صباح
مساء مكان موضع مرة طرف عدد عضو عظم شعرة داء دواء عين مسكر أمر ملك خير ضرر ظالم جبار
كافر فاجر سوء مرصد إناء حق ضعيف شرط ثوب بناء عيب ذنب خطيئة صغيرة كبيرة فريضة قرية
فرقة طائفة حر فعل عمل عامل جماعة شخص جهة دين عالم أمير ثقة واحده شجرة جزء أحد مسألة
ولد والد مدينة بلاد بلد شبر قدم وتر زوج طريق فتى امرؤ نقد عدو عهد مال ألف مائة مئة
خمسين أربعين عشرة ثلاث ثلاثة اثنين سنتين يومين زمان زمانه خطوة شطر قطر ميل قسم كلمة
معنى اسم فرد عاقل عبدين سبب شعبة واد حسنة معروف كبير صغير قلب قليل دقيقة ضلالة بدعة
محدثة كتاب سفينة متجر جنس لون خط حكم إقليم حادث بيع بيت نكاح فن صناعة حسن قبيح حد
إثم رأس دينار درهم عرق طائر مسجد قبلة رجس منافق يمين غادر غني مثقال مرحلة كف مؤمنة
عقل ذرة سبعة مسافر مقيم ذكر أنثى امرى طاهر خطأ خلق مهجة قول عدل سحر ساحر كذاب مرسل
صبار حلاف تسبيحة تكبيرة قنطار رطل جسد خوف رسول ثمر سبع دهر حجة مزاج مرض صورة مفصل
علة عصب ضلع ضلعين جزءين صفة حرفين عارض شدة نعمة مالك ملة ضرب فقير شيخ قاض مقدار مشرك
لسان ريح فرض طاعة شريف شريك ممزق سير شاعر غزوة مفرد جبل ولي دولة""".split())
NOUN.update("""شراب دم أناس كلام نسمة مبلغ قائل حديث ذراع مطرد ميت غلام تميمة
قفيز بيعين مرضعة أربعة سورة بعير مصيبة آية عيش حزب قوس فرق قتلة شاة سبت ربا طبقة
سبط ربع أسود حلقة مختال حجر كريم وارث أفعل ليله خليل حاجة امريء حمى طلاق نجم وقت
جواد أسير بنان خصلة أسبوع قرض فارس جان راع صيحة قتيل عداوة مأثرة قرحة بدنة مصدر
خميس حلة باغ منهل تاجر قبر صنم حركة نسب جارية سائل سماء قارئ ختار خوخة كوكب سيئة
رئيس قائم كفار معبود مفتاح شر فجاج نعيم موضع حيوان بلاء زاوية قرين صوم عميد
زيادة شقة علامة""".split())
DEMONSTRATIVE = set("ذلك هذا هذه هؤلاء أولئك تلك ذا هذين هاتين".split())
EMPHASIS = set("العجب البسط الفقه الميل الخير الشر الناس الأمر الحق الدين".split())
REPORT = set("قال قالوا قلت فقال قالت فقلت فقالت وقال يقول قل يقولون فقالوا وسلم لي له يا غلام بنى بني ثم فقل".split())
AGENT = set("""وإذا إذا فإذا إن وإن فإن ولو لو أن وأن بأن الذي التي حين حيث قد وقد كان وكان لما
فلما لأنه فإنما أنه أنهما أني كأنه حتى فلو ممن فلان كم ومن وما لم""".split())
AGENCY = set("""رجلا رجالا وكيلا الوكيل وكيل وكيله الوكالة يوكله يوكل وكلته وكيلين أحدهما صاحبه بقبض
بقبضه بالقبض بخصومة بالخصومة ببيع ببيعها بالبيع رجلين عليه بشراء بخصومته وأمره
بقبضها بتقاضي بمال يبيع يشتري بتزويج بكم بقتله بدفع به""".split())
FOOD = set("""كلوا أكل فأكل أكلت آكل يأكل تأكل تؤكل يأكله أكلها يأكلها الأكل بأكل نأكل طعمه طعام
طعاما الطعام اللحم لحم التمر كلبي كلب كلبك الكلب أرسلت صيد صيدا الصيد ذكاته ذكيت
ذبحت ذبح سميت وسميت أمسك أمسكن فأمسك أصاب سهمك سهم رميت بسهمك بحده قتله فقتل فقتله
أنهر الدم أدركت ميتة السمك ادن فادن اقترب هلم فسم سم بسم يمينك بيمينك مما يليك واشرب
فاشرب اشرب فتصدق وتصدق وادخر وأطعم ذقه واهد فأطعم لقطة عفاصها مائدته جائع ثريد سمين
خبزا الخبز رغيفا العشاء غداء فليأكل هنيئا وضع فأكلت لقمة خبز لونا قديد اللحم عكراش كسبك تمر ثمرة يديك""".split())

def hold(reason):
    return None, reason, None


def classify(surface, left=(), right=()):
    """Infer a selection from the unmarked surface and passage context."""
    spec = FORMS.get(surface)
    if spec is None:
        return hold("outside the rule")
    lead, tail = spec
    prev, nxt = (left[-1] if left else ""), (right[0] if right else "")
    second = right[1] if len(right)>1 else ""
    if surface.endswith("كلا"):
        if surface == "كلا" and ((prev == "يعرفون" and nxt == "بسيماهم") or
                                  (prev == "الله" and list(right[:2]) == ["من","سعته"])):
            return "kull","quoted accusative",KULL
        return hold("accusative, dual, particle or verb")
    target = triple(lead,tail)
    if "ال" in lead:
        return "kull","definite article",target
    if "ب" in lead or "ل" in lead:
        return "kull","bound preposition",target

    if surface == "كل" and nxt == "على" and second == "مولاه" and prev in ("وهو","فهو","هو"):
        return "kall.burden","quoted كل على مولاه",KALL
    if surface == "وكلنا" and prev == "فقد" and list(right[:2]) == ["بها","قوما"]:
        return "wakkala.verb","quoted فقد وكلنا بها قوما",WAKKALA
    if surface == "وكل" and prev == "الذي" and nxt == "بكم" and list(left[-3:-1]) == ["ملك","الموت"]:
        return "wukkila.verb","quoted ملك الموت الذي وكل بكم",WUKKILA
    if not tail and (nxt in {"على","عليه","عليهم","عليها","عليك","علينا","عليكم","إلى","إليه",
                              "مما","منه","منها","واشرب","بيمينك","لسانه","بصره","سيفه"}):
        return hold("possible burden, verb or imperative")
    if lead == ("و",) and (prev in AGENT or nxt in ("الله","الرجل","رجل","رجلا","فلان","المكاتب","الوكيل",
                                                    "العبد","بها","بكم","إلي","بنفسه","نفسه","أمره") or
                            AGENCY.intersection(right[:4])):
        return hold("possible delegation")
    if not tail and nxt in ("ما","من","هذا","هذه") and "يا" in left[-2:]:
        return hold("possible command after direct address")
    if not lead and not tail and prev in GOVERNOR:
        return "kull","governing preposition or adverb",target
    if not lead and not tail and prev in MODIFIED:
        return "kull","preceding construct noun",target

    # كُلْ, imperative of أكل, occurs freely after a speech verb and in hunting law.
    food = FOOD.intersection(list(left[-5:])+list(right[:4]))
    if tail:
        if tail in ("كما","ك") and prev not in ("أنت","أنتم","ادخل"):
            return hold("uncommon suffix")
        if lead == ("و",):
            if tail in ("ه","ها","نا","هما","ك","كما"):
                return hold("possible delegation or imperative")
            if tail in ("هم","هن","كم","كن") and nxt not in {
                "عن","قال","قالوا","قالت","قد","يقول","يقولون","يومئذ","مجمعون",
                "من","في","كان","كانوا","راع","حدثني","أجمعون","جميعا","سواء","على","يرى"}:
                return hold("possible delegation")
        if tail in ("ه","ها"):
            if (prev in REPORT or not prev or nxt in ("بيمينك","واشرب","وأطعمه","وعيالك") or
                    lead and nxt in ("أنت","أو","منه","منها","وإلا","ولا","ثم")):
                return hold("possible imperative with object")
            if lead == ("ف",) and nxt not in ("باطل","جائز","واحد","سواء","حق","حرام","حلال","له","خير","في","من"):
                return hold("possible imperative with object")
            if food and prev not in DEMONSTRATIVE and not prev.startswith(("ال","وال","بال","لل","فال")):
                return hold("food or hunting context")
            if prev in ("به","أمر","بكر","أن","أو","كأن","عن","يا","فإن","إذا","في","حتى","إلى","إن","وقال","بغير","من","وإن","ثم","على","فإذا","إلا","لا","بل"):
                return hold("ambiguous suffix attachment")
        if tail == "نا" and ("كيل" in left or "الكيل" in left or "الطعام" in right):
            return hold("possible measure verb")
        return "kull","matching pronominal suffix",target

    if not nxt:
        return hold("no following context")
    if nxt in ("من","ما"):
        if not second or food or second in ("ذا","هذا","هذه","طعامك","يدي","بين","أمامك","مال","ماله",
                                            "صاده","صيد","منها","شئت","يليك","حيث","الأرض","طعامه"):
            return hold("من or ما after a possible imperative")
        if prev in REPORT or lead == ("ف",):
            if second not in {"كان","كانت","يكون","يقول","في","فيه","جاء","ذكرنا","ذكره","ذكر","قال","عند","تقدم","عليها","صنع","هو","دخل","ذهب","وقع","فعل","جاز","روى","بين","ليس","يجوز"}:
                return hold("speech or command")
        if nxt == "من" and second.startswith(("ال","وال")):
            return hold("من before a definite noun")
        return "kull","following من or ما",target
    if (nxt == "ميسر" and prev in ("اعملوا","فاعملوا","فقال","قال","إنه","فإن")) or (nxt,second) in {
            ("ميسر","لما"),("في","فلك"),("آمن","بالله"),("يعمل","على"),("له","قانتون"),
            ("قد","علم"),("ابن","آدم"),("قد","حدثني"),("أتوه","داخرين")}:
        return "kull","attested clause",target
    if nxt in ("منهم","منهما") and surface == "كل" and not food and prev not in REPORT:
        return "kull","partitive",target
    if food and nxt not in ("شيء","واحد","واحدة","نفس","مسكر","مسلم","إنسان","امرئ","يوم","شهر","عام","ذي","ليلة","سنة","ساعة"):
        return hold("food or hunting context")
    if nxt in NOUN or nxt in DEMONSTRATIVE or nxt in EMPHASIS:
        if nxt in DEMONSTRATIVE and prev in REPORT and (not second or second in ("و","من","يا","أو","قال","فقال")):
            return hold("possible command before demonstrative")
        return "kull","following nominal expression",target
    return hold("insufficient nominal evidence")


def kull_candidate_index(surface, pool, left=(), right=(), *, written_marks=False):
    """Reuse without a work ID. Never synthesize a missing native candidate."""
    if written_marks:
        return None
    target = classify(surface, left, right)[2]
    choices = [i for i,t in enumerate(pool) if t and tuple(t) == target]
    return choices[0] if target and len(choices)==1 else None



def scan(job):
    site, work, entry, paired, blocked = job
    wid = work["id"]
    name = wid + ".json.gz"
    l02.require(entry["file"] == name and paired["url"] == "./analysis-candidates-v4/" + name, wid)
    selected = l02.read_gz(site / "analysis-v4-phase1" / name, entry["sha256"])
    l02.check_base(wid, selected, work)
    native = l02.read_gz(site / "analysis-candidates-v4" / name, paired["candidate_sha256"])
    for k in ("source_sha256", "token_count"):
        l02.require(entry[k] == paired[k] == work[k] == native["work"][k], wid)
    l02.require(native["work"]["id"] == wid and len(native["tokens"]) == work["token_count"], wid)
    st = selected["analysis_table"]
    nt = native["analysis_table"]
    groups, holds = defaultdict(list), defaultdict(list)
    checked = n = kept = 0
    reference = []
    if wid == MUSHAF:
        l02.require(work["source_sha256"] == SOURCE_SHA, "Unexpected Muṣḥaf source")
    for start in range(0, work["passage_count"], 32):
        chunk = site / "data" / wid / (str(start) + ".json.gz")
        for passage in json.loads(gzip.decompress(chunk.read_bytes())):
            words = [x for _,x in passage["tokens"]]
            for j,(ordinal, surface) in enumerate(passage["tokens"]):
                p, form, old = native["tokens"][n]
                si = selected["selected"][n]
                n += 1
                l02.require(n == ordinal and (st[si] if si >= 0 else None) ==
                            (nt[old] if old >= 0 else None), wid)
                if surface not in FORMS:
                    continue
                checked += 1
                l02.require(n not in blocked and 0 <= p < len(native["candidate_pools"]), wid)
                codes = native["candidate_pools"][p]
                l02.require(old in codes or old == -1 and not codes, wid)
                before = l02.reading(st, si)
                pool = [l02.reading(nt, i) for i in codes]
                left, right = words[max(0,j-6):j], words[j+1:j+7]
                origin = "native"
                if wid == MUSHAF:
                    family, reason, target = mushaf(n, surface, left, right)
                    reference.append([n,surface,family,target])
                    if n in SUPPLIED:
                        l02.require(target not in pool, "Unexpected native reading")
                        origin = "supplement"
                    else:
                        l02.require(pool.count(target) == 1, "Missing Muṣḥaf reading")
                else:
                    family, reason, target = classify(surface, left, right)
                    if not target:
                        holds[(surface,reason)].append(n)
                        continue
                    if pool.count(target) != 1:
                        holds[(surface,"no unique exact candidate")].append(n)
                        continue
                if before == target:
                    kept += 1
                else:
                    groups[(surface,before,target,family,origin,reason)].append(n)
    l02.require(n == work["token_count"], wid)
    if wid == MUSHAF:
        serial = json.dumps(reference, ensure_ascii=False, separators=(",",":")).encode()
        l02.require(len(reference) == 397 and l02.digest(serial) == REFERENCE_SHA, "Muṣḥaf alignment changed")
    return wid, checked, kept, groups, holds


def combine(parent, scans):
    patch = json.loads(parent)
    l02.require(l02.digest(parent) == PRIOR and patch["version"] == "4.0-phase1+L02.2", "Wrong parent")
    tally = Counter(checked=0, changed=0, native=0, supplement=0, filled=0,
                    changed_works=0, preserved=0, held=0)
    codes = {}
    held = {}
    for wid, checked, kept, groups, holds in scans:
        tally["checked"] += checked
        tally["preserved"] += kept
        if holds:
            held[wid] = [[surface,basis,ords] for (surface,basis),ords in holds.items()]
            tally["held"] += sum(len(v) for v in holds.values())
        if not groups:
            continue
        tally["changed_works"] += 1
        rows = patch["works"].setdefault(wid, [])
        for key, ordinals in groups.items():
            if key not in codes:
                codes[key] = len(patch["changes"])
                patch["changes"].append(dict(layer="L02.3", **dict(zip(
                    ("surface","before","after","form","origin","basis"), key))))
            rows.append([codes[key], ordinals])
            tally["changed"] += len(ordinals)
            tally[key[3]] += len(ordinals)
            tally[key[4]] += len(ordinals)
            if key[1] is None:
                tally["filled"] += len(ordinals)
    l02.require(tally["checked"] == tally["changed"]+tally["held"]+tally["preserved"]
                and tally["supplement"] == len(SUPPLIED) and tally["filled"] == 0, "Inconsistent pass")
    for field in ("checked","changed","native","supplement","filled"):
        patch["totals"][field] += tally[field]
    patch["totals"]["changed_works"] = len(patch["works"])
    patch["totals"]["context"] += tally["changed"]
    patch.update(version=VERSION, parent_patch_sha256=PRIOR, kull_totals=dict(tally),
                 kull_held=held)
    return patch


def build(site, dest):
    folder = site / "analysis-v4-phase1"
    parent = (folder / "l02-v2.json").read_bytes()
    l02.require(l02.digest(parent) == PRIOR, "Unexpected prior patch")
    previous = json.loads(parent)["works"]
    cat = json.loads((site / "catalogue.json").read_bytes())
    published = json.loads((folder / "manifest.json").read_bytes())
    paired = json.loads((site / "candidates-v4-manifest.json").read_bytes())
    entries = published["works"]
    works = {w["id"]:w for w in cat["works"]}
    l02.require(cat["chunk_size"] == 32 and
                published["archive_sha256"] == paired["selected_release_sha256"] == l02.BASE_ZIP
                and published["engine_revision"] == paired["engine_revision"] == l02.REVISION
                and published["version"] == paired["version"] == l02.BASE
                and len(entries) == 333 and entries.keys() == paired["works"].keys(), "Release mismatch")
    jobs = [(site, works[wid], entry, paired["works"][wid],
             {n for _, ns in previous.get(wid,[]) for n in ns}) for wid,entry in entries.items()]
    with ProcessPoolExecutor(max_workers=4) as executor:
        patch = combine(parent, executor.map(scan, jobs))
    with dest.open("xb") as out:
        out.write(l02.encode(patch))
    print(VERSION, patch["kull_totals"], patch["totals"], l02.digest(l02.encode(patch)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    build(args.site, args.output)
