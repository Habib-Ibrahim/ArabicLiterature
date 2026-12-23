"""L02.5. Distinguish الحق, its clitics and its homographs in AAW2 v4 Phase I.

The exceptions refer only to this corpus. Rebuilding checks the full set of
context windows, the original candidates and the mapped Muṣḥaf decisions.
Run with the site root and a new output file. Python 3.10 or later.
"""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import gzip
import json
import l02

VERSION = "4.0-phase1+L02.5"
PRIOR = "9ed27864aee0c9f35b53eaecf80c501be4f2ee4e1aa74c19843ebd30ad663b4a"
MUSHAF = "openiti_7aa5668ae4b76417864ba51f"
SOURCE_SHA = "1cc5a75239875040b644a6a3be7ce9edc22ceb894cb2fa4729ef2641a337c913"
REFERENCE_SHA = "d1f0abd2aa26868ee3a74db1fee08240e2c43b2d400b17e2bf18bb980bbe73c4"
WINDOW_SHA = "0cbb8eb2aeef1d52709e8b2ae3e78e71904c2c4a5f8ba798ae14a06325a85466"
FORMS = {
    "الحق": ("",""), "فالحق": ("ف@","FA@"), "والحق": ("و@","WAW@"),
    "بالحق": ("ب@","hrfgrr@"), "وبالحق": ("و@ب@","WAW@hrfgrr@"),
    "للحق": ("ل@","hrfgrr@"), "وللحق": ("و@ل@","WAW@hrfgrr@"),
    "كالحق": ("ك@","hrfgrr@"),
}
# The reference distinguishes the two uses in Q 24:25.
Q_ADJECTIVES = {7217:"Q 3:62:5", 42655:"Q 21:97:3", 45518:"Q 24:25:5"}
Q_EMPHATIC = 2715  # Q 2:149:10, after وإنه
HOLD = {
    "unclear verb":"possible verb, stem or voice uncertain",
    "camel age":"possible حِقّ for a camel of a particular age",
    "uncertain function":"nominal or attributive use unresolved",
    "uncertain wording":"uncertain wording or name",
    "citation":"grammatical discussion of a cited form",
}
# Keyed by work ID and one-based source ordinal. These exceptions take
# precedence over the default definite noun. No hamza folding or stemming.
REVIEW = {
    "openiti_051e04508c4a1c42e11df69a": {
        "attribute": [26809, 47347],
    },
    "openiti_0c54918d0241a1ffce62a9bf": {
        "camel age": [10165, 10166, 20387, 20388],
    },
    "openiti_0d6362216927d4892bcd719d": {
        "command": [6272],
    },
    "openiti_0e5de8516b7a46b02fe5d2d1": {
        "container": [23219, 23415],
    },
    "openiti_1025712f724d39afbc48d736": {
        "causative": [510894],
        "command": [234963, 254741, 279198, 372638, 380005, 439324, 460072, 460301, 460646, 477571, 483249, 497294, 505070, 505352, 509702, 515055, 532558, 566523, 569502, 578881, 592018, 613944, 670738, 680793, 684027, 691531, 692811, 727681, 982059, 1056955, 1081353, 1088159],
        "imperfect": [178943],
        "uncertain wording": [295081, 399210, 1022665],
        "unclear verb": [442986],
    },
    "openiti_11431e1f790d56a082e26a4d": {
        "command": [29344],
    },
    "openiti_1143519bd116ddffe4ac0db1": {
        "command": [142813, 163600],
        "container": [193171, 193182],
    },
    "openiti_11b3fc897de0b614c059c640": {
        "command": [567955, 844830, 860942, 929827, 1349100, 1349187, 1549431],
    },
    "openiti_12a5c0beb93842e73637b901": {
        "attribute": [16113, 16120, 16130, 16144],
        "command": [168713, 200620, 201420],
    },
    "openiti_19587eaac64312f192829b02": {
        "uncertain wording": [47245],
    },
    "openiti_300d10feb2c33add27970540": {
        "unclear verb": [637160],
    },
    "openiti_359b56d5f9eb46cdd1e4b4c8": {
        "command": [139046, 239299, 252100, 347014, 377105, 390165],
        "unclear verb": [120940],
    },
    "openiti_40f42b7dd1cab7cb181060d3": {
        "command": [32918],
    },
    "openiti_427fa04ee119827ddacb0935": {
        "attribute": [366077],
        "command": [136889, 443907],
    },
    "openiti_42800f0ead7de73b3179db86": {
        "command": [215919],
        "container": [1982, 2075, 2135],
    },
    "openiti_45606ce27d81585425a7689f": {
        "command": [7228],
        "uncertain function": [116852],
        "unclear verb": [47258],
    },
    "openiti_46e258eeba36460f63455f62": {
        "command": [41080, 104108],
    },
    "openiti_48a245a713d8d5875106c8ec": {
        "attribute": [1325, 2445],
    },
    "openiti_4908409c058ef01aab78305d": {
        "uncertain wording": [1087],
    },
    "openiti_4e85eb21c52193c580392322": {
        "command": [8907],
    },
    "openiti_509902b991be45f1fe2db996": {
        "command": [47288, 104644, 234692],
    },
    "openiti_5557e348a1205a7962ec4163": {
        "command": [42244, 54276, 64948],
    },
    "openiti_5ff2cf1bbf8ed397f75261e8": {
        "uncertain wording": [16062, 41517],
    },
    "openiti_611f745928037a150ef76173": {
        "causative": [102106],
        "unclear verb": [101967],
    },
    "openiti_61b68138f1f72873fa854faa": {
        "attribute": [15263],
    },
    "openiti_62632ff67221321eaee9ddf3": {
        "command": [21609],
    },
    "openiti_636c9cf58c6b499e06ca96fe": {
        "command": [524523],
        "emphatic": [705085],
    },
    "openiti_677881d75c359331315a2dc4": {
        "container": [59787],
    },
    "openiti_679b21e4d72428580ca52e3e": {
        "command": [11576, 27866, 75587],
        "uncertain wording": [25315],
    },
    "openiti_6b10f43a1c79910419e844e6": {
        "attribute": [114820],
        "command": [17571, 38758, 38858, 47506, 51453, 78814, 134493],
        "imperfect": [2007, 26096, 26116, 46469, 83486, 89293, 112151],
    },
    "openiti_6feec6cf384820c7dad26979": {
        "command": [31304, 47301],
    },
    "openiti_74f2aca44fe34de35317ae40": {
        "command": [9006, 39934],
    },
    "openiti_7543565a38adcb8c27badf66": {
        "command": [33654],
        "uncertain wording": [39693],
    },
    "openiti_768cb55a178ecb0c69e35301": {
        "command": [61783],
        "container": [8976, 9138],
    },
    "openiti_7a1cec38e6bed50b25f4b160": {
        "command": [7334],
    },
    "openiti_7ab3fb33f4b5faac2f31ebc5": {
        "command": [22577, 22713, 27680, 46350],
    },
    "openiti_7fd0e307c6dbbd832a5e6e2d": {
        "unclear verb": [475],
    },
    "openiti_827008b53fb72dadac8a4fd4": {
        "attribute": [33133, 74823, 230250, 573959, 574043, 574058, 574086, 574103, 574110, 574157, 574551, 575562, 579097, 640396, 756298, 758147, 943182, 944681, 996372, 1043459, 1098473, 1105717, 1106129, 1117291, 1151569, 1491308, 1677214, 1698772, 1715627, 1715631, 1792145, 1792157, 1792169, 1797347, 1861213, 1861229, 1995260, 2176882, 2177285, 2190284, 2262736, 2477541],
        "citation": [1479440, 1677158, 1677203, 1797356, 1861222, 1861244, 1861263, 1861290, 1861316],
        "command": [36455, 168046, 197710, 477342, 1331575],
        "uncertain function": [72528, 229182, 427348, 572369, 1045316, 1111859, 1770836, 1797352, 2267471],
        "variant": [1677201, 1861261, 1861302],
    },
    "openiti_841bf09648f72ce89ade21f1": {
        "attribute": [24616, 24629, 24652],
    },
    "openiti_842509a337b75e31c9d2cd0d": {
        "command": [100884],
        "imperfect": [32825],
    },
    "openiti_84735425f20cc62d49e70012": {
        "container": [35825],
        "imperfect": [51556],
    },
    "openiti_85cc8040eb18ef18ad9d2c3e": {
        "container": [35593, 35635, 35748],
    },
    "openiti_899f7e9fd1721160d895dc9e": {
        "command": [23630, 66589],
    },
    "openiti_91b8c9ca348c1d7f299d0f09": {
        "unclear verb": [11992],
    },
    "openiti_94d6e6a31e10552bebee6b3b": {
        "attribute": [360416],
        "command": [85151, 296445, 322512, 459412, 473625],
    },
    "openiti_98face7fbe04c14585d589a8": {
        "command": [23023, 41391, 63164, 268187, 348201, 375803, 399968, 455312],
        "unclear verb": [213572, 461343],
    },
    "openiti_9bc255128927e95387c59120": {
        "command": [10054],
    },
    "openiti_a0d2889601a6d76bafefab81": {
        "attribute": [108023],
        "command": [34408, 34494, 37087, 66300, 175582, 209138, 235041],
        "uncertain function": [107823],
    },
    "openiti_a2705a0892c3f8c8ee0255c4": {
        "command": [75505],
    },
    "openiti_a33898f7696891e62dd2bc20": {
        "command": [216043],
    },
    "openiti_a3f6af58ee65083fa6bce299": {
        "command": [54038, 96147],
    },
    "openiti_a89f23c872e41e220a1259be": {
        "attribute": [1212],
    },
    "openiti_a9beb62928b11cccea795fc9": {
        "attribute": [213546],
        "command": [199778],
    },
    "openiti_b3a620df761b4b05bcd04f91": {
        "command": [2855],
    },
    "openiti_b4d559737956d2d890d75849": {
        "command": [51330],
    },
    "openiti_b7b28f011814a000d78b1e19": {
        "unclear verb": [5668],
    },
    "openiti_bc68babec60988f4e0d73d98": {
        "command": [230601],
    },
    "openiti_c0aa809110030ec8b90c68af": {
        "command": [60494],
    },
    "openiti_c0fdd7c4b90fda9fbd6d338f": {
        "command": [121647, 169158],
    },
    "openiti_c2a417c071f8726af137518d": {
        "attribute": [581636],
        "command": [71789, 151490, 151710, 273848, 273851, 274186, 278046, 281187, 309125, 310898, 358423, 366258, 374333, 471873, 480504, 480542, 480625, 508251, 564157, 577238, 662613, 668812, 721554, 761522, 765946, 766471, 777262, 800641, 800647, 803443, 812204, 821441, 824634, 917624, 950452, 950479, 961794, 982373, 1048274, 1097870, 1175844, 1287086],
        "container": [155841, 156004, 156014, 156022],
    },
    "openiti_c7c05d493d9a5a93fc790e55": {
        "attribute": [652201],
        "command": [36561, 49338, 388924, 388990, 389972, 422433, 422721, 624808, 657391, 796496, 877691, 997838],
        "unclear verb": [114282],
    },
    "openiti_ca15256eeda9811a7de03900": {
        "command": [89528, 174076],
        "uncertain function": [139705],
        "unclear verb": [10872],
    },
    "openiti_ca55dd0b5d5a1e9aa8ef09ae": {
        "container": [2140, 2172],
    },
    "openiti_d2d261c4542218c24b211630": {
        "command": [123235, 142868, 174639, 174828, 208339, 208524, 216333],
    },
    "openiti_d766e99b722355c8581e16e3": {
        "command": [4242, 4268],
    },
    "openiti_d9c0ff62df9a4b7228f75b01": {
        "command": [48501, 64966, 70866, 98236, 130758, 133398, 265041, 277825, 284633, 302833, 318923, 319094, 391335, 417536],
        "imperfect": [22857],
    },
    "openiti_dbc4c02f449e538100c04c95": {
        "uncertain wording": [44197],
    },
    "openiti_dbedaf0b2ea75c9484b76f55": {
        "command": [18477],
    },
    "openiti_e24bc618e7785e1dd71b8edb": {
        "command": [3160],
    },
    "openiti_e3627dcca54ec175e2d35cdd": {
        "attribute": [406163],
        "container": [408423],
    },
    "openiti_ed83b0b54b328d1e79b76bae": {
        "command": [187428],
        "container": [89475],
        "uncertain function": [135415],
        "unclear verb": [207245],
    },
    "openiti_f00326d867408dcb2887f83e": {
        "causative": [797077],
        "command": [736150, 1080102, 1185268],
        "uncertain wording": [1216858],
        "unclear verb": [490663, 994218],
    },
    "openiti_f0403718e53548d7a553d8e5": {
        "attribute": [31715, 33310],
    },
    "openiti_f603873711af4b4f74e5cbe9": {
        "command": [13799, 38812, 60593],
        "emphatic": [25721],
    },
}


def digest(value):
    return l02.digest(json.dumps(value,ensure_ascii=False,separators=(",",":")).encode())


def exceptions(wid):
    by_ordinal = {}
    for reason, positions in REVIEW.get(wid, {}).items():
        for position in positions:
            l02.require(position > 0 and position not in by_ordinal, wid)
            by_ordinal[position] = reason
    return by_ordinal


def triple(surface, kind):
    if surface not in FORMS:
        return None
    prefix, tags = FORMS[surface]
    if kind in {"lahiqa", "alhaqa"}:
        if surface not in {"الحق","والحق","فالحق"}:
            return None
        return (prefix+("لَحِقَ" if kind=="lahiqa" else "أَلْحَقَ"), prefix+"لحق",
                tags+("f3l01" if kind=="lahiqa" else "f3l04"))
    if kind == "haqq.emphatic":
        if surface != "للحق":
            return None
        tags = "lamz@"
    if kind == "haqq.adjective" and surface != "الحق":
        return None
    pos = {"haqq.noun":"ismtak", "haqq.masdar":"ismmas1", "haqq.emphatic":"ismtak",
           "haqq.adjective":"adjspl", "huqq":"ismori"}.get(kind)
    if pos is None:
        return None
    lemma = "حُقّ" if kind == "huqq" else "حَقّ"
    return prefix+"ال@"+lemma, prefix+"ال@حقق", tags+"ART@"+pos


def decide(wid, n, surface, before, pool, review=None):
    """Apply only inside the verified release. Retain compatible nominal subtypes."""
    if surface not in FORMS:
        return None, "outside scope", None, None
    if wid == MUSHAF:
        l02.require(not review, "Unexpected Muṣḥaf override")
        if n in Q_ADJECTIVES:
            review = "attribute"
        if n == Q_EMPHATIC:
            review = "emphatic"
    if review in HOLD:
        return None, HOLD[review], None, None
    if review is None:
        kind, reason = "haqq.noun", "definite noun after homograph review"
        if before == triple(surface, "haqq.masdar"):
            kind = "haqq.masdar"
        if wid == MUSHAF:
            reason = "Muṣḥaf noun with article"
    else:
        kind, reason = {
            "attribute": ("haqq.adjective", "attributive use"),
            "variant": ("haqq.adjective", "attributive use in a reported variant"),
            "emphatic": ("haqq.emphatic", "emphatic lām after إنّ"),
            "container": ("huqq", "small container"),
            "command": ("lahiqa", "command to join or catch up"),
            "imperfect": ("lahiqa", "first-person imperfect in context"),
            "causative": ("alhaqa", "causative form IV"),
        }[review]
        if wid == MUSHAF:
            reason = Q_ADJECTIVES.get(n, "Q 2:149:10") + ", " + reason
    target = triple(surface, kind)
    l02.require(target is not None, "Inconsistent spelling or reading")
    if kind == "haqq.emphatic":
        l02.require(target not in pool, "Emphatic inventory changed")
        return kind, reason, target, "supplement"
    if pool.count(target) != 1:
        return None, "no unique exact candidate", None, None
    return kind, reason, target, "native"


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
    reference, windows = [], []
    reviews = exceptions(wid)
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
                windows.append([n, surface, words[max(0,j-8):j], words[j+1:j+9]])
                family, basis, target, origin = decide(wid,n,surface,before,pool,reviews.pop(n,None))
                if wid == MUSHAF:
                    l02.require(target and (origin == "supplement") == (n == Q_EMPHATIC),
                                "Unverified Muṣḥaf selection")
                    # The reference class N covers both native nominal subtypes.
                    category = "haqq.noun" if family == "haqq.masdar" else family
                    reference.append([n, surface, category, target])
                if not target:
                    holds[(surface,basis)].append(n)
                    continue
                if before == target:
                    kept += 1
                else:
                    groups[(surface,before,target,family,origin,basis)].append(n)
    l02.require(n == work["token_count"], wid)
    if wid == MUSHAF:
        l02.require(len(reference) == 194 and digest(reference) == REFERENCE_SHA,
                    "Muṣḥaf alignment changed")
    l02.require(not reviews, "Missing reviewed position in " + wid)
    return wid, checked, kept, groups, holds, digest(windows)


def combine(parent, scans):
    patch = json.loads(parent)
    l02.require(l02.digest(parent) == PRIOR and patch["version"] == "4.0-phase1+L02.4", "Wrong parent")
    tally = Counter(checked=0, changed=0, native=0, supplement=0, filled=0,
                    changed_works=0, preserved=0, held=0)
    codes = {}
    held = {}
    remaining = set(REVIEW) | {MUSHAF}
    windows = {}
    for wid, checked, kept, groups, holds, fingerprint in scans:
        if checked:
            windows[wid] = fingerprint
        remaining.discard(wid)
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
                patch["changes"].append(dict(layer="L02.5", **dict(zip(
                    ("surface","before","after","form","origin","basis"), key))))
            rows.append([codes[key], ordinals])
            tally["changed"] += len(ordinals)
            tally[key[3]] += len(ordinals)
            tally[key[4]] += len(ordinals)
            if key[1] is None:
                tally["filled"] += len(ordinals)
    supplied = 1 + sum(len(reasons.get("emphatic", [])) for reasons in REVIEW.values())
    l02.require(not remaining and tally["checked"] == 8167, "Incomplete pass")
    l02.require(digest(dict(sorted(windows.items()))) == WINDOW_SHA, "Context changed")
    l02.require(tally["checked"] == tally["changed"]+tally["held"]+tally["preserved"]
                and tally["supplement"] == supplied and tally["filled"] == 0, "Inconsistent pass")
    for field in ("checked","changed","native","supplement","filled"):
        patch["totals"][field] += tally[field]
    patch["totals"]["changed_works"] = len(patch["works"])
    patch["totals"]["context"] += tally["changed"]
    patch.update(version=VERSION, parent_patch_sha256=PRIOR, haqq_totals=dict(tally),
                 haqq_held=held)
    return patch


def build(site, dest):
    folder = site / "analysis-v4-phase1"
    parent = (folder / "l02-v4.json").read_bytes()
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
    print(VERSION, patch["haqq_totals"], patch["totals"], l02.digest(l02.encode(patch)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    build(args.site, args.output)
