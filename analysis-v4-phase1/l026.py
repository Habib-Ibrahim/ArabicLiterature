"""L02.6. Disambiguate تجري, selected associated forms and وجرين for Phase I.

The spelling inventory and exceptions are specific to this source snapshot.
Each decision is bound to the candidate table and verified passage windows.
Rebuild with Python 3.10 or later using the site root and a new output file.
"""
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import argparse
import gzip
import json
import l02

VERSION = "4.0-phase1+L02.6"
PRIOR = "c1737411f2fa6b701269b4da27c0a6fca37bce2579042ef0c3f1887ca60ac6c7"
MUSHAF = "openiti_7aa5668ae4b76417864ba51f"
SOURCE_SHA = "1cc5a75239875040b644a6a3be7ce9edc22ceb894cb2fa4729ef2641a337c913"
REFERENCE_SHA = "d41a4ebeb5fc060614a044bc904795048dc27c6ae53b86dcd9c6491d2d5da315"
WINDOW_SHA = "cf2318568fd68cc28fab8d461ebb5cad3b0383c011706896558932f06d0d702f"
# Exact tokens only. يجري is an unchanged Muṣḥaf control.
FORMS = frozenset("""
    تجري وتجري فتجري ستجري لتجري ولتجري تجريان وجرين
    تجرى وتجرى فتجرى لتجرى تجرين
    تجريه فتجريه وتجريه تجريها فتجريها وتجريها تجريهما تجريهن فتجريني تجريك
""".split())
PURPOSE = {"لتجري","ولتجري","لتجرى"}
HOLD = {
    "voice": "the stem or voice needs review in this context",
    "homograph": "possible homograph or alternate spelling, check the source",
    "wording": "uncertain wording, check against the edition",
    "lam distinction": "check the distinguishing lām after lightened إن",
    "construction": "the construction does not settle the verbal stem",
}
# One-based source ordinals. Check exclusions before generalizing from the spelling.
REVIEW = {
    "openiti_1025712f724d39afbc48d736": {
        "transitive": [454256, 581458, 581462, 581466, 581470, 996948],
        "wording": [644080],
    },
    "openiti_1143519bd116ddffe4ac0db1": {
        "construction": [235681, 272863],
        "transitive": [26445],
    },
    "openiti_12a5c0beb93842e73637b901": {
        "construction": [136591],
        "homograph": [107371],
    },
    "openiti_2626c1063748557aaa30a05f": {
        "emphatic": [166783],
        "homograph": [170738],
        "transitive": [172383],
    },
    "openiti_300d10feb2c33add27970540": {
        "voice": [337674],
    },
    "openiti_336ae33b518952b38a039948": {
        "transitive": [6661],
    },
    "openiti_3e7f2a768e982e945d2a3998": {
        "transitive": [15089],
    },
    "openiti_45606ce27d81585425a7689f": {
        "voice": [118449],
    },
    "openiti_503582f93460fc0e0d7483d2": {
        "wording": [4189],
    },
    "openiti_59aba8ab8493da7b962cb314": {
        "construction": [249330, 256531],
        "transitive": [21973, 32959, 40284, 48803, 60764, 69901, 78257, 92515, 141241, 162753, 247406, 252527, 255403, 259643, 260598, 262041, 264241],
        "voice": [26144, 28620, 58306, 211817, 224426, 255079],
        "wording": [254104],
    },
    "openiti_6feec6cf384820c7dad26979": {
        "homograph": [44311],
    },
    "openiti_74f2aca44fe34de35317ae40": {
        "transitive": [8137],
    },
    "openiti_7d1802989f25c8b8acfa7b17": {
        "wording": [16196],
    },
    "openiti_7fd0e307c6dbbd832a5e6e2d": {
        "transitive": [5830],
    },
    "openiti_827008b53fb72dadac8a4fd4": {
        "passive": [92068],
        "passive quotation": [1387643, 1387657],
        "transitive": [1780885, 2464510, 2465144],
        "voice": [124470, 1538981],
    },
    "openiti_841bf09648f72ce89ade21f1": {
        "emphatic": [93894],
    },
    "openiti_84735425f20cc62d49e70012": {
        "homograph": [4989],
    },
    "openiti_98face7fbe04c14585d589a8": {
        "lam distinction": [49423],
        "transitive": [272184],
    },
    "openiti_9ec7fde7847e2039baf17241": {
        "transitive": [6302],
    },
    "openiti_a16bc6eaabf8738b2a0cc66d": {
        "wording": [20822],
    },
    "openiti_a33898f7696891e62dd2bc20": {
        "transitive": [206083],
    },
    "openiti_a6283e5de7d23a360066e861": {
        "transitive": [879919],
    },
    "openiti_b92c0822e54e742d2fbf40f6": {
        "voice": [14965],
    },
    "openiti_bce11b363c24d1487fd683cb": {
        "homograph": [41068],
    },
    "openiti_c2a417c071f8726af137518d": {
        "passive": [1117447, 1399998],
        "transitive": [931645, 1252933],
        "voice": [487056, 847997],
    },
    "openiti_c5b2ae3592b8cf316fcde947": {
        "lam distinction": [67665],
    },
    "openiti_c8d1644931950d51112a8ddc": {
        "transitive": [40013, 63954, 124124, 139743, 144135, 146158, 154297],
        "voice": [63269, 126337],
    },
    "openiti_ca15256eeda9811a7de03900": {
        "wording": [93520],
    },
    "openiti_cd6b9a42037e457911e32ce4": {
        "construction": [41372],
    },
    "openiti_d9c0ff62df9a4b7228f75b01": {
        "transitive": [427668],
    },
    "openiti_dbc4c02f449e538100c04c95": {
        "voice": [6422],
    },
    "openiti_e3627dcca54ec175e2d35cdd": {
        "construction": [152061],
        "transitive": [79268, 1082637],
    },
    "openiti_ed83b0b54b328d1e79b76bae": {
        "homograph": [3890],
        "transitive": [184337],
        "voice": [98271],
    },
    "openiti_f00326d867408dcb2887f83e": {
        "emphatic": [1042699],
    },
    "openiti_f57607e66cb601a5e2ca0c4c": {
        "emphatic causative": [19160],
        "transitive": [7031],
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


def parts(surface):
    lead = []
    x = surface
    if x[0] in "وفس":
        lead.append((x[0],x[0],{"و":"WAW","ف":"FA","س":"SIN"}[x[0]]))
        x = x[1:]
    return lead, x


def triple(surface, kind):
    if surface not in FORMS | {"يجري"}:
        return None
    segs, x = parts(surface)
    if surface in PURPOSE:
        tag = {"purpose":"hrfnsb", "emphatic":"lamz", "emphatic.iv":"lamz"}.get(kind)
        if not tag or (kind != "purpose" and surface != "لتجري"):
            return None
        segs.append(("ل","ل",tag))
        x = x[1:]
    elif kind in {"purpose","emphatic","emphatic.iv"}:
        return None
    if kind == "perfect":
        if surface != "وجرين":
            return None
    elif kind == "imperfect":
        if x not in {"تجري","تجرى","تجريان","يجري"}:
            return None
    elif kind == "iv.passive":
        if x not in {"تجري","تجرى"}:
            return None
    elif kind == "iv":
        if x not in {"تجري","تجرى","تجرين","تجريه","تجريها","تجريهما","تجريهن"}:
            return None
    elif kind not in {"purpose","emphatic","emphatic.iv"}:
        return None
    segs.append({"iv":("أَجْرَى","جري","f3l04"),"emphatic.iv":("أَجْرَى","جري","f3l04"),
                 "iv.passive":("أُجْرِيَ","جري","f3l04pas")}.get(kind,("جَرَى","جري","f3l01")))
    # Verbal agreement is intrinsic to the AAW2 verb. Only object pronouns get DMT.
    if x in {"تجريه","تجريها","تجريهما","تجريهن"}:
        segs.append((x[4:],x[4:],"DMT"))
    return tuple("@".join(s) for s in zip(*segs))


def decide(wid, n, surface, before, pool, review=None):
    if surface not in FORMS and not (wid == MUSHAF and surface == "يجري"):
        return None, "outside scope", None, None
    if wid == MUSHAF:
        l02.require(not review, "Unexpected Muṣḥaf override")
    if review in HOLD:
        return None, HOLD[review], None, None
    if review:
        kind, reason = {
            "transitive": ("iv", "causative or transitive construction"),
            "emphatic": ("emphatic", "emphatic lām after إنّ"),
            "emphatic causative": ("emphatic.iv", "emphatic lām and transitive verb after إنّ"),
            "passive": ("iv.passive", "passive use of form IV"),
            "passive quotation": ("iv.passive", "hypothetical passive تُجْرَى discussed by al-Ṭabarī"),
        }[review]
    elif surface in PURPOSE:
        kind, reason = "purpose", "lām of purpose with the subjunctive"
    elif surface == "وجرين":
        kind, reason = "perfect", "feminine plural perfect with prefixed wāw"
    elif parts(surface)[1] in {"تجريه","تجريها","تجريهما","تجريهن"}:
        kind, reason = "iv", "transitive construction with an object pronoun"
    else:
        kind, reason = "imperfect", "intransitive imperfect in the reviewed context"
    target = triple(surface,kind)
    l02.require(target is not None, "Unexpected combination of spelling and analysis")
    if surface in PURPOSE:
        l02.require(target not in pool, "Lām inventory changed")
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
                if surface not in FORMS and not (wid == MUSHAF and surface == "يجري"):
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
                    l02.require(target and (origin == "supplement") == (surface in PURPOSE),
                                "Unverified Muṣḥaf selection")
                    reference.append([n, surface, family, target])
                if not target:
                    holds[(surface,basis)].append(n)
                    continue
                if before == target:
                    kept += 1
                else:
                    groups[(surface,before,target,family,origin,basis)].append(n)
    l02.require(n == work["token_count"], wid)
    if wid == MUSHAF:
        l02.require(len(reference) == 57 and digest(reference) == REFERENCE_SHA,
                    "Muṣḥaf alignment changed")
    l02.require(not reviews, "Missing reviewed position in " + wid)
    return wid, checked, kept, groups, holds, digest(windows)


def combine(parent, scans):
    patch = json.loads(parent)
    l02.require(l02.digest(parent) == PRIOR and patch["version"] == "4.0-phase1+L02.5", "Wrong parent")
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
                patch["changes"].append(dict(layer="L02.6", **dict(zip(
                    ("surface","before","after","form","origin","basis"), key))))
            rows.append([codes[key], ordinals])
            tally["changed"] += len(ordinals)
            tally[key[3]] += len(ordinals)
            tally[key[4]] += len(ordinals)
            if key[1] is None:
                tally["filled"] += len(ordinals)
    supplied = 17
    l02.require(not remaining and tally["checked"] == 1075, "Incomplete pass")
    l02.require(digest(dict(sorted(windows.items()))) == WINDOW_SHA, "Context changed")
    l02.require(tally["checked"] == tally["changed"]+tally["held"]+tally["preserved"]
                and tally["supplement"] == supplied and tally["filled"] == 0, "Inconsistent pass")
    for field in ("checked","changed","native","supplement","filled"):
        patch["totals"][field] += tally[field]
    patch["totals"]["changed_works"] = len(patch["works"])
    patch["totals"]["context"] += tally["changed"]
    patch.update(version=VERSION, parent_patch_sha256=PRIOR, tajri_totals=dict(tally),
                 tajri_held=held)
    return patch


def build(site, dest):
    folder = site / "analysis-v4-phase1"
    parent = (folder / "l02-v5.json").read_bytes()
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
    print(VERSION, patch["tajri_totals"], patch["totals"], l02.digest(l02.encode(patch)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    build(args.site, args.output)
