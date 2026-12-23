"""L02.2, contextual selection of رَبّ in ArabicLiterature v4 Phase I.

The generic selector returns an exact, unique native reading or abstains. The
release builder adds only the token-specific decisions for the frozen inputs.
"""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import gzip
import json
import re
import l02

VERSION = "4.0-phase1+L02.2"
PRIOR = "636c12ed5a07ce142acd19382ac3fe8008869f613372012b2d1818d2e2974fdc"
MUSHAF = "openiti_7aa5668ae4b76417864ba51f"
HAWI = "openiti_e3627dcca54ec175e2d35cdd"
SIBAWAYHI = "openiti_59aba8ab8493da7b962cb314"
PREFIX = {"و": ("و","و","WAW"), "ف": ("ف","ف","FA"),
          "ل": ("ل","ل","hrfgrr"), "ب": ("ب","ب","hrfgrr"),
          "يا": ("يَا","يا","hrfcll"), "أ": ("أَ","أ","hrfstf")}
SUFFIXES = ("", "ك", "كما", "كم", "كن", "ه", "ها", "هما", "هم", "هن", "نا", "ي", "ى")
FORMS = {lead+"رب"+s: (tuple(lead), s)
         for lead in ("", "و", "ف", "فو", "ب", "ل", "وب", "ول", "فب", "فل") for s in SUFFIXES}
FORMS.update({"يارب": (("يا",), ""), "فيارب": (("ف","يا"), ""), "ويارب": (("و","يا"), "")})
# Construct nouns and epithets attested with a determinate possessor.
CONSTRUCT = set("""المال الأرض الارض العالمين العالمينا الكعبة الدار الناس العرش السلم الثوب الفلق
الدابة السماوات السموات العبد البيت العزة الوديعة المنزل الجارية الملائكة المتاع العباد الحمام
الغلام المشارق السماء الأرضين الشياطين الغنم الشعرى المغربين الأرباب الارباب المشرقين الرياح
الخورنق الحائط الراقصات السلعة المشرق المغرب الصريمة الطعام النخل النار الدراهم البضاعة
الإبل الرحى الماشية المعروف البرية الغنيمة الدين الرهن الفسطاط القصر الحل الحرم الأنام الجلد
البعير الدنيا الشويهة القرآن النجم البلد اللجام الأمة النهر الغزل الخف الدواب البذر الحرون
النساء المستضعفين البلاد الخلق المسجد الضيعة الجيران البحار السحاب الطيبين الحصن الصباح المشعر
المغارب البقعة الدنانير الدرع الحلي الدابتين مكة إبراهيم ابراهيم إسحاق إسماعيل إسرائيل يعقوب
موسى هارون محمد جبريل جبرائيل ميكائيل إسرافيل عيسى يوسف نوح آدم يونس داود سليمان
البئر السرقة المارة معد كندة
آبائكم آبائنا آبائهم آبائي آباءكم أبي آباءهم آباءنا البيت الحرام هذا هذه كل""".split())
VOCATIVE = set("""اغفر ارحمني ارحمهما اجعل اجعلني أرني هب أدخلني يسر قني زدني ارجعون أعوذ
أوزعني نجني أعني خفف اشرح أنزلني فأنظرني احكم تقبل آتني أدخل أخرجني آت آتنا أنصرني
انصرني ابعث اهدني ارزقني ارفع سلم أجرني تب ارحم أدركني استجب أعطني اغفرلي ارحمنا
إني إنني إنا أنت إنهن إنهم إنك إنى أنى""".split())
SPEECH = set("قال وقال فقال قالت فقالت يقول ويقول فيقول أقول فأقول قل فقلت قلت".split())
PRAYER = set("لا ما لم لو لولا إن ابن إما إنى أصحابي أمتي بما إني عندي هؤلاء هل أين".split())
# Indefinite complements in recognizable particle constructions. No rule for
# رب + any bare noun. In particular رب مال can still denote an owner.
PARTICLE = set("""رجل يوم حامل مبلغ متخوض ملوم عجلة متمن خرق ساع أكلة عذق كلمة كاسية
رام أشعث صائم قائم قارئ طالب محدث أخ ضارة امرأة غلام ساعة مدع مستمع قائل
ذي امرئ خصم مستدرج صديق صامت معلم عالم حاسد راغب ناصح مخبر باغ باكية
داع راكب فتنة حاجة رمية""".split())
AFTER_YA = set("""قائلة كاسية سائل ذي خصم خود غابطنا قرن مكرم مهين متخوض جعد مهر غاز
خال يوم ليل حامل أباز جارية نهب كاسيات قينة مولى شلو بيضاء""".split())
ADDRESS = set("""كيف من قد قال فقال فاغفر فيقول سل يا ولكن وما ومن أمي إذا فمن وأنت وعزتك
أنا فهل وأي بل إنه أما على في زده جنب قربني قطعت رب خطيئة حدثنا كم سلطني ثلاثا قتلني
شقي دلني رضيت خلقتني ذهبت مني حتى سلط مرداس خذ قرح خطيئتي دمي غفرانك سبعين حملته
قدمني ظلمت حولني خير خليلك حدثني مضغة ثم جبار جمعته منك رد زد رجعت آتنى مالي موعدك
قل فعلت عبدك هؤلاء عبادك لقد هذا هذه كل أذكر وعدتني أي عجل أدنني
أرأيت فامنع بماذا فأين أخاف فأعطني أسألك أرني أين فإني إلهي وجدتها فيقال وأنا أنت إني
ومطعمه ألم ارحمني خفف قلت فغفر إنا فكيف لي أعلم اغفر أغفر ارزقني""".split())
MEDICINE = set("""الحصرم التفاح العسل الرمان السفرجل الآس السوس التوت التوث الزبيب العنب
الجوز الحماض الخروب الرطب التمر السماق الخشخاش الورد الخوخ المشمش الموز الأترج التين
الإجاص الكرز حماض""".split())
POSS_PREV = set("""يا أي الله اللهم لله سبحان إن ان إنما أنت إني إنك من إلى على عن عند وجه
قال يقول قالت قالوا قلت أقول بذكر أمر أمرني نادوا دعا فدعا سأل سألت أسأل وعدني بيان لقاء
أطيع أعبد أستغفر حسبنا حسبه بإذن هذا هو كان ورسول أمره أعوذ عبد وعبد عباد وقول قوله
الى بسم باسم رأيت حمدت لقي توكلت ذكر شكر مقام فاذكر حق خيرني فسألت لأمر""".split())
POSS_NEXT = set("""عز جل تبارك سبحانه تعالى الأعلى العظيم أعلم الله وربك وربكم وربنا وربهم
وربه ورب صدق حقا يطعمني يغفر يرحم ربي ربنا فاعبدوه غفور رحيم أن لا لك ولك
آتنا اغفر إني إنك تقبل ما إن وبحمدك صلى ذو إلا إله إلا قد لا أنزل قال""".split())


def construct(prefix, suffix, kind):
    pieces = [PREFIX[c] for c in prefix]
    pieces.append(("رُبَّ", "ربب", "hrfgrr") if kind == "particle" else ("رَبّ", "ربب", "ismtak"))
    if suffix:
        pronoun = "ي" if suffix == "ى" else suffix
        pieces.append((pronoun, pronoun, "DMT"))
    return tuple("@".join(col) for col in zip(*pieces))


def classify(surface, left, right, *, work="", ordinal=0):
    """Return family, evidence and exact target, or a hold with a reason."""
    if surface not in FORMS:
        return None, "outside", None
    prefix, suffix = FORMS[surface]
    prev = left[-1] if left else ""
    following = right[0] if right else ""
    second = right[1] if len(right)>1 else ""
    def noun(reason):
        return "rabb.noun", reason, construct(prefix, suffix, "noun")
    def particle():
        return "rubb.particle", "particle construction", construct(prefix, suffix, "particle")
    def hold(reason):
        return None, reason, None
    if work == HAWI and not (surface == "ربه" and prev == "عبد"):
        return hold("medical context")
    if work == SIBAWAYHI and ordinal in {152890,155801,155842,190236}:
        return hold("grammatical citation")
    if surface in ("ربه", "وربه", "فربه") and (following == "رجلا" or
            work == SIBAWAYHI and ordinal == 75747 and following == "وتسكت"):
        return particle()
    if suffix:
        if suffix == "ى" and prev not in POSS_PREV and following not in {"الأعلى","العظيم","الاعلى","وربكم"}:
            return hold("ambiguous final alif")
        if suffix in {"ي","ى"}:
            if prev in {"الربيين","الرباب","الواحد","واحدها","واحدهم","وشاة","واحده","الربيون"} or following in {"ورباب","وربابها"}:
                return hold("lexical homograph")
            if (prev in {"الذي","الذى","التي","التى","قد","وقد","الناشئ","ونشأ","نشأ","الطفل","شاة","يعلو","بن","فهي"}
                    or following == "بينة" and second == "الرباب"
                    or following in {"فيه","فيها","به","بها","أصله","بالعسل","بين","يتيم","ولدها","ابن"}
                    and prev not in POSS_PREV or prev in {"وكان","كان"} and following == "في"):
                return hold("possible verb or homograph")
            if suffix == "ى" and prev in {"كان","وكان","إذا","وإذا","الذي","التي"}:
                return hold("possible verb or homograph")
        if suffix in {"ه","ها","هم","هما","هن"} and (prev in {"قد","وقد","ثم","إذا","وإذا"}
                or following in {"يربه","يربها","يربهم","يرب","يربونه","يربون","يربني"}):
            return hold("possible transitive verb")
        if prefix and prefix[-1] in {"ب","ل"}:
            return noun("preposition and possessive")
        if suffix == "ه" and prev in {"عبد","وعبد","بعبد","لعبد"}:
            return noun("name in construct")
        if prev in POSS_PREV or following in POSS_NEXT:
            return noun("possessive in noun context")
        return noun("possessive suffix")
    if "يا" in prefix or prev in {"يا","ويا","فيا","أيا"}:
        if (following in AFTER_YA or (following,second) in {
                ("من","يبغض"),("مثلك","فى"),("مثلك","في"),("نفس","طاعمة"),
                ("نفس","جائعة"),("بيت","بفضاء"),("بيت","زرته")}):
            return particle()
        if (following in ADDRESS | CONSTRUCT | VOCATIVE | PRAYER or not following
                or (following,second) == ("مسكين","مع")):
            return noun("vocative")
        return hold("يا with ambiguous complement")
    if prev in {"أي","أى","اللهم"}:
        return noun("vocative")
    if following in MEDICINE:
        return hold("possible medicinal preparation")
    if following in CONSTRUCT or (following,second) in {("عالم","الدنيا"),("عالم","الآخرة")}:
        return noun("construct state")
    if surface == "رب" and (following in VOCATIVE or (following,second)==("السجن","أحب") or
            prev in SPEECH and following in PRAYER or
            (prev, following) in {("بدعائك","شقيا"), ("واجعله","رضيا"), ("إليك","لترضى"),
                                  ("ربه","لا"), ("بك","أن"), ("نوح","لا")} or
            (following, second) in {("قد","آتيتني"),("فلا","تجعلني"),("لا","تذر"),("لا","تذرني")}):
        return noun("prayer")
    if surface == "رب" and prev == "عبد":
        return noun("name in construct")
    if (surface == "رب" and prev in {"لا","ولا"} and following in {"لها","له","لهم","غيري","غيره","غيرك","لكم","سواه","سواك","إلا"}
            or surface == "ورب" and following == "غير" and second == "غضبان"
            or surface == "رب" and prev == "بك" and following == "ان" and second == "يحضرون"):
        return noun("nominal formula")
    if following in {"غفور","رحيم"} or (surface == "رب" and prev == "من" and
            following in {"يضحك","كريم","عزيز","واحد"}):
        return noun("epithet")
    if surface == "رب" and prev == "ألا" and following and following != "منهم" and not following.startswith("ال"):
        return particle()
    if following in {"ذي","يوم","غلام"} and (second.startswith("ال") or second == "أخيك"):
        return hold("possible construct or quotation")
    if surface in {"ورب","فرب","رب"} and following in PARTICLE:
        return particle()
    return hold("unresolved construction")


def rabb_candidate_index(surface, candidates, left=(), right=(), *, written_marks=False):
    """Abstain on written marks, tied identities, missing candidates and uncertainty."""
    if written_marks:
        return None
    kind, basis, target = classify(surface, left, right)
    if not target:
        return None
    indices = [i for i, c in enumerate(candidates)
               if (tuple(c) if isinstance(c,(list,tuple)) else (c.lemma,c.root,c.pos)) == target]
    return indices[0] if len(indices)==1 else None


# The base pool lacks the noun in 6:164 and is empty in 37:149. Never extend
# these two exceptions to other ربا/ألربك spellings by normalization.
SPECIAL = {
    19281: ("ربا", "أبغي", "وهو", construct((), "", "noun")),
    58414: ("ألربك", "فاستفتهم", "البنات", construct(("أ","ل"), "ك", "noun")),
}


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
    special = SPECIAL if wid == MUSHAF else {}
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
                if surface not in FORMS and n not in special:
                    continue
                checked += 1
                l02.require(n not in blocked and 0 <= p < len(native["candidate_pools"]), wid)
                codes = native["candidate_pools"][p]
                l02.require(old in codes or old == -1 and not codes, wid)
                before = l02.reading(st, si)
                pool = [l02.reading(nt, i) for i in codes]
                left, right = words[max(0,j-4):j], words[j+1:j+5]
                if n in special:
                    text, prev, following, target = special[n]
                    l02.require(text == surface and left[-1:] == [prev] and right[:1] == [following]
                                and target not in pool, "Unexpected Muṣḥaf context")
                    family, reason, origin = "rabb.noun", "verified Quranic context", "supplement"
                else:
                    family, reason, target = classify(surface, left, right, work=wid, ordinal=n)
                    if not target:
                        holds[(surface,reason)].append(n)
                        continue
                    if pool.count(target) != 1:
                        holds[(surface,"no unique exact candidate")].append(n)
                        continue
                    origin = "native"
                if before == target:
                    kept += 1
                else:
                    groups[(surface,before,target,family,origin,reason)].append(n)
    l02.require(n == work["token_count"], wid)
    return wid, checked, kept, groups, holds


def combine(parent, scans):
    patch = json.loads(parent)
    l02.require(l02.digest(parent) == PRIOR and patch["version"] == l02.VERSION, "Wrong parent")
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
                patch["changes"].append(dict(layer="L02.2", **dict(zip(
                    ("surface","before","after","form","origin","basis"), key))))
            rows.append([codes[key], ordinals])
            tally["changed"] += len(ordinals)
            tally[key[3]] += len(ordinals)
            tally[key[4]] += len(ordinals)
            if key[1] is None:
                tally["filled"] += len(ordinals)
    l02.require(tally["checked"] == tally["changed"]+tally["held"]+tally["preserved"]
                and tally["supplement"] == 2 and tally["filled"] == 1, "Inconsistent pass")
    for field in ("checked","changed","native","supplement","filled"):
        patch["totals"][field] += tally[field]
    patch["totals"]["changed_works"] = len(patch["works"])
    patch["totals"]["context"] += tally["changed"]
    patch.update(version=VERSION, parent_patch_sha256=PRIOR, rabb_totals=dict(tally),
                 rabb_held=held)
    return patch


def build(site, dest):
    folder = site / "analysis-v4-phase1"
    parent = (folder / "l02-v1.json").read_bytes()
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
    print(VERSION, patch["rabb_totals"], patch["totals"], l02.digest(l02.encode(patch)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    build(args.site, args.output)
