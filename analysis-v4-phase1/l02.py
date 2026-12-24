"""L02.1 through cumulative L02.24 for ArabicLiterature v4 Phase I. Python 3.10+, standard library.

Apply the versioned set of positional changes to the frozen selected ZIP:
    python l02.py apply l02-v24.json.gz ArabicLiterature-v4-phase1.zip revised.zip
Rebuild L02.16 with the L02.15 parent, l0216.py and l0216-review.json.
    python l0216.py SITE_ROOT rebuilt.json
The original build command produces only L02.1.
    python l02.py build SITE_ROOT l02-context.json rebuilt-v1.json
The native selection, its candidate list, and the surface remain recoverable.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import gzip
import hashlib
import json
from pathlib import Path
import tempfile
import zipfile

BASE = "4.0-phase1"
VERSION = BASE + "+L02.1"
BASE_ZIP = "be434a22e439d774c48821b25bd1a1b16a66e68c0ca75a7f9dcf720b6c5622dc"
REVISION = "b886dfb128fa6e6e40425197127b7bd9cd408904"
SCHEMA = "arabicliterature-selected-delta-v1"
# Keys distinguish morphology even where different analyses share the same rasm.
LEXEMES = {
    "ms": "الَّذِي", "fs": "الَّتِي",
    "md.nom": "اللَّذَانِ", "md.obl": "اللَّذَيْنِ",
    "fd.nom": "اللَّتَانِ", "fd.obl": "اللَّتَيْنِ",
    "mp": "الَّذِينَ", "fp.t": "اللَّاتِي", "fp.i": "اللَّائِي",
    "fp.w": "اللَّوَاتِي", "fp.short": "اللَّاءِ",
    "md.one": "الَّذَيْنِ", "fd.one": "الَّتَيْنِ",
    "mp.nom": "اللَّذُونَ", "mp.one.nom": "الَّذُونَ",
}
PREFIX = {"و": "WAW", "ف": "FA", "ب": "hrfgrr", "ك": "hrfgrr", "ل": "hrfgrr"}
# The positive rule never infers this from bare لذي. Only the pinned noun
# constructions may remove an existing false relative. Use v4's ذو convention.
GENITIVE = ("ل@ذُو", "ل@ذوي", "hrfgrr@ismorm")
# Match whole tokens. Do not normalize consonants, split arbitrary clitics,
# discard written marks, or send e.g. التين, اللات, لذي or ما through this map.
FORMS = {
    "الذي": "ms", "الذى": "ms", "التي": "fs", "التى": "fs",
    "اللذان": "md.nom", "اللذين": "md.obl", "اللتان": "fd.nom", "اللتين": "fd.obl",
    "الذين": "mp", "اللاتي": "fp.t", "اللاتى": "fp.t", "اللائي": "fp.i",
    "اللائى": "fp.i", "اللواتي": "fp.w", "اللواتى": "fp.w",
}
LAM = {"للذي": "ms", "للذى": "ms", "للتي": "fs", "للتى": "fs",
       "للذين": "mp", "للواتي": "fp.w", "للواتى": "fp.w"}
SURFACES = {}
for lead in ("", "و", "ف", "فو", "وو"):
    for written, feature in FORMS.items():
        SURFACES[lead + written] = (lead, feature)
        if lead in ("", "و", "ف") and not feature.endswith(".nom"):
            for prep in ("ب", "ك"):
                SURFACES[lead + prep + written] = (lead + prep, feature)
    if lead in ("", "و", "ف"):
        for written, feature in LAM.items():
            SURFACES[lead + written] = (lead + "ل", feature)


def triple(parts):
    prefix, feature = parts
    if (prefix, feature) == ("ل", "dhu.gen"):
        return GENITIVE
    return tuple("@".join([*(PREFIX[c] if i == 2 else c for c in prefix), tail])
                 for i, tail in enumerate((LEXEMES[feature], "الذي", "ismwsl")))


def relative_candidate_index(surface, candidates, written_marks=False):
    """Select a unique matching complete triple, or abstain. No new candidates.

    For future data without reviewed context, abstain on contracted للذين.
    Use the frozen exceptions only with the exact source and ordinal below.
    """
    if written_marks or surface not in SURFACES or surface in ("للذين", "وللذين", "فللذين"):
        return None
    target = triple(SURFACES[surface])
    matches = [i for i, c in enumerate(candidates) if
               (tuple(c) if isinstance(c, (tuple, list)) else (c.lemma, c.root, c.pos)) == target]
    return matches[0] if len(matches) == 1 else None


def require(test, message):
    if not test:
        raise ValueError(message)


def encode(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode() + b"\n"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def reading(table, i):
    require(type(i) is int and -1 <= i < len(table), "Bad reading code")
    return None if i == -1 else tuple(table[i])


def check_base(wid, obj, entry):
    require(obj["schema"] == "aaw2-selected-context-v1" and obj["work_id"] == wid
            and obj["fields"] == ["lemma", "root", "pos"]
            and obj["source_sha256"] == entry["source_sha256"]
            and obj["token_count"] == entry["token_count"] == len(obj["selected"]), wid)


def read_gz(path, sha):
    raw = path.read_bytes()
    require(digest(raw) == sha, f"Checksum mismatch for {path.name}")
    return json.loads(gzip.decompress(raw))


def scan(job):
    site, work, entry, paired, overrides = job
    wid = work["id"]
    name = wid + ".json.gz"
    require(entry["file"] == name and paired["url"] == "./analysis-candidates-v4/" + name, wid)
    selected = read_gz(site / "analysis-v4-phase1" / name, entry["sha256"])
    check_base(wid, selected, work)
    native = read_gz(site / "analysis-candidates-v4" / name, paired["candidate_sha256"])
    for key in ("source_sha256", "token_count"):
        require(entry[key] == paired[key] == work[key] == native["work"][key], wid)
    require(native["work"]["id"] == wid and len(native["tokens"]) == work["token_count"], wid)
    st = selected["analysis_table"]
    nt = native["analysis_table"]
    pools = native["candidate_pools"]
    groups = defaultdict(list)
    checked = n = 0
    for start in range(0, work["passage_count"], 32):
        chunk = site / "data" / wid / (str(start) + ".json.gz")
        for passage in json.loads(gzip.decompress(chunk.read_bytes())):
            for ordinal, surface in passage["tokens"]:
                p, form, old = native["tokens"][n]
                si = selected["selected"][n]
                n += 1
                require(n == ordinal and (st[si] if si >= 0 else None) ==
                        (nt[old] if old >= 0 else None), wid)
                override = overrides.pop(str(n), None)
                if override is not None:
                    written, prefix, feature, reason = override
                    require(written == surface, f"Context mismatch {wid} {n}")
                    if reason == "hold for review":
                        require(not feature and not prefix, "Hold cannot supply a reading")
                        continue
                    parts = (prefix, feature)
                else:
                    parts = SURFACES.get(surface)
                    reason = "paradigm"
                if not parts:
                    continue
                checked += 1
                expected = triple(parts)
                before = reading(st, si)
                if expected == GENITIVE:
                    require(override and surface == "لذي" and before == triple(("", "ms")),
                            "Unanchored false-positive correction")
                require(0 <= p < len(pools) and (old in pools[p] or old == -1 and not pools[p]), wid)
                if expected == before:
                    continue
                pool = [reading(nt, j) for j in pools[p]]
                origin = "native" if expected in pool else "supplement"
                groups[(surface, before, expected, parts[1], origin, reason)].append(n)
    require(not overrides and n == work["token_count"], wid)
    return wid, checked, groups


def assemble(scans, context_sha):
    types, codes, works = [], {}, {}
    total = Counter(checked=0, changed=0, native=0, supplement=0, filled=0,
                    context=0, changed_works=0)
    for wid, checked, groups in scans:
        total["checked"] += checked
        if not groups:
            continue
        total["changed_works"] += 1
        rows = []
        for key, ordinals in groups.items():
            if key not in codes:
                codes[key] = len(types)
                types.append(dict(zip(("surface","before","after","form","origin","basis"), key)))
            rows.append([codes[key], ordinals])
            total["changed"] += len(ordinals)
            total[key[4]] += len(ordinals)
            if key[1] is None:
                total["filled"] += len(ordinals)
            if key[5] != "paradigm":
                total["context"] += len(ordinals)
        works[wid] = rows
    return dict(schema=SCHEMA, version=VERSION, base_version=BASE, base_archive_sha256=BASE_ZIP,
                engine_revision=REVISION, context_sha256=context_sha, work_count=333,
                token_count=28346234, totals=dict(total), changes=types, works=works)


def build(site, context, dest):
    raw = context.read_bytes()
    exc = json.loads(raw)
    catalogue = json.loads((site / "catalogue.json").read_bytes())
    published = json.loads((site / "analysis-v4-phase1/manifest.json").read_bytes())
    paired = json.loads((site / "candidates-v4-manifest.json").read_bytes())
    require(catalogue["chunk_size"] == 32 and
            published["archive_sha256"] == paired["selected_release_sha256"] == BASE_ZIP
            and paired["engine_revision"] == published["engine_revision"] == REVISION
            and published["version"] == paired["version"] == BASE, "Wrong release")
    entries = published["works"]
    require(len(entries) == 333 and entries.keys() == paired["works"].keys()
            and exc.keys() <= entries.keys(), "Work set mismatch")
    cat = {w["id"]: w for w in catalogue["works"]}
    jobs = [(site, cat[k], e, paired["works"][k], exc.get(k, {})) for k, e in entries.items()]
    with ProcessPoolExecutor(max_workers=4) as executor:
        patch = assemble(executor.map(scan, jobs), digest(raw))
    with dest.open("xb") as out:
        out.write(encode(patch))
    print(VERSION, patch["totals"], digest(encode(patch)))


# Keep the offline applier standalone. These are the L02.6 spellings and triples.
TAJRI = {
    "تجرى|imperfect": ("جَرَى","جري","f3l01"),
    "تجرى|iv": ("أَجْرَى","جري","f3l04"),
    "تجرى|iv.passive": ("أُجْرِيَ","جري","f3l04pas"),
    "تجري|imperfect": ("جَرَى","جري","f3l01"),
    "تجري|iv": ("أَجْرَى","جري","f3l04"),
    "تجري|iv.passive": ("أُجْرِيَ","جري","f3l04pas"),
    "تجرين|iv": ("أَجْرَى","جري","f3l04"),
    "تجريه|iv": ("أَجْرَى@ه","جري@ه","f3l04@DMT"),
    "تجريها|iv": ("أَجْرَى@ها","جري@ها","f3l04@DMT"),
    "تجريهما|iv": ("أَجْرَى@هما","جري@هما","f3l04@DMT"),
    "تجريهن|iv": ("أَجْرَى@هن","جري@هن","f3l04@DMT"),
    "ستجري|imperfect": ("س@جَرَى","س@جري","SIN@f3l01"),
    "فتجرى|imperfect": ("ف@جَرَى","ف@جري","FA@f3l01"),
    "فتجرى|iv": ("ف@أَجْرَى","ف@جري","FA@f3l04"),
    "فتجري|imperfect": ("ف@جَرَى","ف@جري","FA@f3l01"),
    "فتجري|iv": ("ف@أَجْرَى","ف@جري","FA@f3l04"),
    "فتجريه|iv": ("ف@أَجْرَى@ه","ف@جري@ه","FA@f3l04@DMT"),
    "فتجريها|iv": ("ف@أَجْرَى@ها","ف@جري@ها","FA@f3l04@DMT"),
    "لتجري|emphatic": ("ل@جَرَى","ل@جري","lamz@f3l01"),
    "لتجري|emphatic.iv": ("ل@أَجْرَى","ل@جري","lamz@f3l04"),
    "لتجري|purpose": ("ل@جَرَى","ل@جري","hrfnsb@f3l01"),
    "وتجرى|imperfect": ("و@جَرَى","و@جري","WAW@f3l01"),
    "وتجرى|iv": ("و@أَجْرَى","و@جري","WAW@f3l04"),
    "وتجرى|iv.passive": ("و@أُجْرِيَ","و@جري","WAW@f3l04pas"),
    "وتجري|imperfect": ("و@جَرَى","و@جري","WAW@f3l01"),
    "وتجري|iv": ("و@أَجْرَى","و@جري","WAW@f3l04"),
    "وتجريه|iv": ("و@أَجْرَى@ه","و@جري@ه","WAW@f3l04@DMT"),
    "وتجريها|iv": ("و@أَجْرَى@ها","و@جري@ها","WAW@f3l04@DMT"),
    "وجرين|perfect": ("و@جَرَى","و@جري","WAW@f3l01"),
    "ولتجري|purpose": ("و@ل@جَرَى","و@ل@جري","WAW@hrfnsb@f3l01"),
}


# For each spelling and role, pin the origin, target and admissible prior triples.
INNA = {
    "إن|in.conditional": ["COND","native",["إِنْ","ان","hrfsrt"],[["إِنَّ","إنّ","hrfinna"],["إِنْ","ان","hrfjzm"]]],
    "إن|in.lightened": ["LIGHT","supplement",["إِنْ","إنّ","hrfinna"],[["إِنْ","ان","hrfsrt"],["إِنَّ","إنّ","hrfinna"]]],
    "إن|in.negative": ["NEG","supplement",["إِنْ","ان","hrfnaf"],[["إِنْ","ان","hrfsrt"],["إِنَّ","إنّ","hrfinna"]]],
    "إن|inna.heavy": ["ACC","native",["إِنَّ","إنّ","hrfinna"],[["إِنْ","ان","hrfsrt"]]],
    "فإن|in.conditional": ["COND","native",["ف@إِنْ","ف@ان","FA@hrfsrt"],[["ف@إِنَّ","ف@ان","FA@hrfinna"]]],
    "فإن|inna.heavy": ["ACC","native",["ف@إِنَّ","ف@ان","FA@hrfinna"],[["ف@إِنْ","ف@ان","FA@hrfsrt"]]],
    "وإن|in.conditional": ["COND","native",["و@إِنْ","و@ان","WAW@hrfsrt"],[["و@إِنَّ","و@إن","WAW@hrfinna"]]],
    "وإن|in.lightened": ["LIGHT","supplement",["و@إِنْ","و@إنّ","WAW@hrfinna"],[["و@إِن","و@إن","WAW@hrfsrt"],["و@إِنْ","و@ان","WAW@hrfsrt"]]],
    "وإن|in.negative": ["NEG","supplement",["و@إِنْ","و@ان","WAW@hrfnaf"],[["و@إِنَّ","و@إن","WAW@hrfinna"],["و@إِن","و@إن","WAW@hrfsrt"],["و@إِنْ","و@ان","WAW@hrfsrt"]]],
    "وإن|inna.heavy": ["ACC","native",["و@إِنَّ","و@إن","WAW@hrfinna"],[["و@إِن","و@إن","WAW@hrfsrt"],["و@إِنْ","و@ان","WAW@hrfsrt"]]],
}


# For each spelling and role, pin the origin, target and admissible prior triples.
LA = {
    "فلا|la.prohibitive": ["PRO","supplement",["ف@لَا","ف@لا","FA@hrfjzm"],[["ف@لَا","ف@لا","FA@hrfnaf"]]],
    "لا|la.negative": ["NEG","native",["لَا","لا","hrfnaf"],[["لاَ","لا","hrfwsl"]]],
    "لا|la.prohibitive": ["PRO","supplement",["لَا","لا","hrfjzm"],[["لَا","لا","hrfnaf"]]],
    "ولا|la.prohibitive": ["PRO","supplement",["و@لَا","و@لا","WAW@hrfjzm"],[["و@لَا","و@لا","WAW@hrfnaf"]]],
}


# Accepted transitions for the five spellings in L02.10.
IDH = {
    "إذ|idh.time": ["IDH","supplement",["إِذْ","إذ","zrfzam"],[["إِذْ","إذ","hrftfsr"]]],
    "إذا|idha.sudden": ["SUR","native",["إِذَا","إذا","hrfmufj"],[["إِذَا","إذا","ismshrt"]]],
    "إذا|idha.time": ["TIME","supplement",["إِذَا","إذا","zrfzam"],[["إِذَا","إذا","ismshrt"]]],
    "إذا|idhan.response": ["ANS","native",["إِذًا","إذا","hrfjwb"],[["إِذَا","إذا","ismshrt"]]],
    "فإذا|idha.condition": ["COND","native",["ف@إِذَا","ف@إذا","FA@ismshrt"],[["ف@إِذًا","ف@إذا","FA@hrfjwb"]]],
    "فإذا|idha.sudden": ["SUR","native",["ف@إِذَا","ف@إذا","FA@hrfmufj"],[["ف@إِذًا","ف@إذا","FA@hrfjwb"],["ف@إِذَا","ف@إذا","FA@ismshrt"]]],
    "وإذ|idh.time": ["IDH","supplement",["و@إِذْ","و@إذ","WAW@zrfzam"],[["و@إِذْ","و@إذ","WAW@hrftfsr"]]],
    "وإذا|idha.condition": ["COND","native",["و@إِذَا","و@إذا","WAW@ismshrt"],[["و@إِذَا","و@إذا","WAW@hrfmufj"]]],
    "وإذا|idha.time": ["TIME","supplement",["و@إِذَا","و@إذا","WAW@zrfzam"],[["و@إِذَا","و@إذا","WAW@ismshrt"],["و@إِذَا","و@إذا","WAW@hrfmufj"]]],
    "وإذا|idhan.response": ["ANS","supplement",["و@إِذًا","و@إذا","WAW@hrfjwb"],[["و@إِذَا","و@إذا","WAW@hrfmufj"],["و@إِذَا","و@إذا","WAW@ismshrt"]]],
}


# Accepted transitions for the twelve spellings in L02.11.
TEN = {
    "أعلم|ten.AE": ["AE","native",["أَعْلَمُ","علم","adjcmpsup"],[["عَلَّمَ","علم","f3l02"]]],
    "أعلم|ten.AV": ["AV","native",["عَلِمَ","علم","f3l01"],[["عَلَّمَ","علم","f3l02"]]],
    "ألا|ten.AL": ["AL","supplement",["أَنْ@لَا","أنّ@لا","hrfinna@hrfnaf"],[["أَن@لَا","أن@لا","hrfnsb@hrfnaf"]]],
    "ألا|ten.AQ": ["AQ","native",["أَ@لَا","أ@لا","hrfstf@hrfnaf"],[["أَن@لَا","أن@لا","hrfnsb@hrfnaf"]]],
    "ألا|ten.AT": ["AT","native",["أَلَا","ألا","hrftnbh"],[["أَن@لَا","أن@لا","hrfnsb@hrfnaf"]]],
    "ألا|ten.PH": ["PH","supplement",["أَنْ@لَا","أن@لا","hrftfsr@hrfjzm"],[["أَن@لَا","أن@لا","hrfnsb@hrfnaf"]]],
    "أمة|ten.UM": ["UM","native",["أُمَّة","أمم","ismfemplutak"],[["أَمَة","أمو","ismfemplutak"]]],
    "أن|ten.AA": ["AA","native",["أَن","أن","hrfnsb"],[["أَنَّ","أنّ","hrfinna"]]],
    "أن|ten.AH": ["AH","native",["أَنَّ","أنّ","hrfinna"],[["أَن","أن","hrfnsb"]]],
    "أن|ten.AP": ["AP","supplement",["أَنْ","أن","hrfmas"],[["أَن","أن","hrfnsb"],["أَنَّ","أنّ","hrfinna"]]],
    "أن|ten.AZ": ["AZ","supplement",["أَنْ","أن","particle"],[["أَن","أن","hrfnsb"]]],
    "أن|ten.EX": ["EX","supplement",["أَنْ","أن","hrftfsr"],[["أَن","أن","hrfnsb"],["أَنَّ","أنّ","hrfinna"]]],
    "أن|ten.LI": ["LI","supplement",["أَنْ","أنّ","hrfinna"],[["أَنَّ","أنّ","hrfinna"],["أَن","أن","hrfnsb"]]],
    "بعد|ten.BD": ["BD","native",["بُعْد","بعد","ismmas1"],[["بَعْد","بعد","zrfzam"]]],
    "بعد|ten.BT": ["BT","native",["بَعْد","بعد","zrfzam"],[["بُعْد","بعد","ismmas1"]]],
    "فلما|ten.LT": ["LT","native",["ف@لَمَّا","ف@لمّا","FA@zrfzam"],[["فِلْم","فلم","ismfor"]]],
    "قبل|ten.QD": ["QD","supplement",["قِبَل","قبل","zrfmak"],[["قَبْل","قبل","zrfzam"]]],
    "قبل|ten.QF": ["QF","native",["قُبُل","قبل","ismori"],[["قَبَل","قبل","ismori"]]],
    "قبل|ten.QP": ["QP","native",["قِبَل","قبل","ismori"],[["قَبِلَ","قبل","f3l01"],["قَبْل","قبل","zrfzam"]]],
    "قبل|ten.QT": ["QT","native",["قَبْل","قبل","zrfzam"],[["قَبَل","قبل","ismori"]]],
    "قبلهم|ten.QH": ["QH","native",["قَبْل@هم","قبل@هم","zrfzam@DMT"],[["قَبَل@هم","قبل@هم","ismori@DMT"],["قَبِلَ@هم","قبل@هم","f3l01@DMT"]]],
    "لما|ten.LB": ["LB","supplement",["ل@مَا","ل@ما","lamibt@ismwsl"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
    "لما|ten.LD": ["LD","supplement",["ل@مَا","ل@ما","hrfgrr@hrfmas"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
    "لما|ten.LJ": ["LJ","native",["لَمَّا","لم","hrfjzm"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
    "لما|ten.LM": ["LM","supplement",["ل@مَا","ل@ما","hrfgrr@hrfmas"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
    "لما|ten.LP": ["LP","native",["ل@مَا","ل@ما","hrfgrr@ismwsl"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
    "لما|ten.LR": ["LR","supplement",["لَمَّا","لمّا","hrfexc"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
    "لما|ten.LT": ["LT","native",["لَمَّا","لمّا","zrfzam"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
    "لما|ten.LZ": ["LZ","supplement",["ل@مَا","ل@ما","lamz@ismwsl"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
    "لما|ten.VN": ["VN","supplement",["لَمّ","لمم","ismmas1"],[["ل@ما","ل@ما","hrfgrr@MA"]]],
    "ما|ten.MM": ["MM","supplement",["مَا","ما","hrfmas"],[["مَا","ما","ismstfh"]]],
    "ما|ten.MR": ["MR","native",["مَا","ما","ismwsl"],[["مَا","ما","ismstfh"]]],
    "ولكن|ten.WK": ["WK","native",["و@لَكِنَّ","و@لكنّ","WAW@hrfinna"],[["و@لَكِنْ","و@لكن","WAW@hrfwsl"],["و@لَكَن","و@لكن","WAW@ismmas1"],["و@لَكَن","و@لكن","WAW@ismtak"]]],
    "ولكن|ten.WL": ["WL","native",["و@لَكِنْ","و@لكن","WAW@hrfwsl"],[["و@لَكَن","و@لكن","WAW@ismmas1"],["و@لَكَن","و@لكن","WAW@ismtak"]]],
    "ولما|ten.LJ": ["LJ","native",["و@لَمَّا","و@لم","WAW@hrfjzm"],[["أَوْلَمَ","ولم","f3l04"]]],
    "ولما|ten.LP": ["LP","native",["و@ل@مَا","و@ل@ما","WAW@hrfgrr@ismwsl"],[["أَوْلَمَ","ولم","f3l04"]]],
    "ولما|ten.LT": ["LT","native",["و@لَمَّا","و@لمّا","WAW@zrfzam"],[["أَوْلَمَ","ولم","f3l04"]]],
}


# Accepted transitions for the ten spellings in L02.12.
RANKS = {
    "أفلا|ranks.AFL": ["AFL","supplement",["أَ@ف@لَا","أ@ف@لا","hrfstf@FA@hrfnaf"],[["أَفَلَ","أفل","f3l01"],["أَفْل","أفل","ismmas1"]]],
    "أنزل|ranks.NZP": ["NZP","native",["أُنْزِلَ","نزل","f3l04pas"],[["أَنْزَلَ","نزل","f3l04"]]],
    "جاءهم|ranks.CAME": ["CAME","native",["جَاءَ@هم","جيأ@هم","f3l01@DMT"],[["جَاءٍ@هم","جيأ@هم","adj1act@DMT"]]],
    "علم|ranks.KN": ["KN","native",["عِلْم","علم","ismmas1"],[["عَلِمَ","علم","f3l01"]]],
    "علم|ranks.TEACH": ["TEACH","native",["عَلَّمَ","علم","f3l02"],[["عَلِمَ","علم","f3l01"]]],
    "على|ranks.PREP": ["PREP","native",["عَلَى","علو","hrfgrr"],[["عُلًى","علو","ismori"]]],
    "عند|ranks.IN_LOC": ["IN_LOC","native",["عِنْد","عند","zrfmak"],[["عِنْد","عند","zrfzam"],["عَنَد","عند","ismmas1"]]],
    "عند|ranks.IN_PRES": ["IN_PRES","native",["عِنْد","عند","zrfmak"],[["عِنْد","عند","zrfzam"],["عَنَد","عند","ismmas1"],["عَنَدَ","عند","f3l01"]]],
    "عند|ranks.IN_REL": ["IN_REL","native",["عِنْد","عند","zrfmak"],[["عِنْد","عند","zrfzam"],["عَنَد","عند","ismmas1"]]],
    "عند|ranks.IN_SRC": ["IN_SRC","native",["عِنْد","عند","zrfmak"],[["عَنَد","عند","ismmas1"]]],
    "كذبوا|ranks.K1P": ["K1P","native",["كُذِبَ","كذب","f3l01pas"],[["كَذَبَ","كذب","f3l01"]]],
    "كذبوا|ranks.K2A": ["K2A","native",["كَذَّبَ","كذب","f3l02"],[["كَذَبَ","كذب","f3l01"]]],
    "كذبوا|ranks.K2P": ["K2P","native",["كُذِّبَ","كذب","f3l02pas"],[["كَذَبَ","كذب","f3l01"]]],
    "لم|ranks.LAM": ["LAM","native",["لَمْ","لم","hrfjzm"],[["لِمَ","لم","ismstfh"]]],
    "لم|ranks.WHY": ["WHY","native",["لِمَ","لم","ismstfh"],[["لَم","لم","hrfjzm"]]],
    "واتقوا|ranks.WTI": ["WTI","native",["و@اِتَّقَى","و@وقي","WAW@f3l08"],[["و@تَاقَ","و@توق","WAW@f3l01"]]],
    "واتقوا|ranks.WTP": ["WTP","native",["و@اِتَّقَى","و@وقي","WAW@f3l08"],[["و@تَاقَ","و@توق","WAW@f3l01"]]],
    "يحب|ranks.LOVE": ["LOVE","native",["أَحَبَّ","حبب","f3l04"],[["حَبَا","حبو","f3l01"]]],
}


# Accepted transitions for the ten spellings in L02.13.
BATCH = {
    "آمنا|batch.BELIEVE": ["BELIEVE","native",["آمَنَ","أمن","f3l04"],[["آمِن","أمن","adj1act"]]],
    "أوتوا|batch.GIVEN": ["GIVEN","native",["أُؤْتِيَ","أتي","f3l04pas"],[["أُتِيَ","أتي","f3l01pas"]]],
    "اتقوا|batch.GUARD_I": ["GUARD_I","native",["اِتَّقَى","وقي","f3l08"],[["تَاقَ","توق","f3l01"]]],
    "اتقوا|batch.GUARD_P": ["GUARD_P","native",["اِتَّقَى","وقي","f3l08"],[["تَاقَ","توق","f3l01"]]],
    "تكذبان|batch.DENY2": ["DENY2","native",["كَذَّبَ","كذب","f3l02"],[["كَذَبَ","كذب","f3l01"]]],
    "حق|batch.DUE": ["DUE","native",["حَقَّ","حقق","f3l01"],[["حَاقَ","حوق","f3l01"]]],
    "حق|batch.FULL": ["FULL","native",["حَقّ","حقق","ismtak"],[["حَاقَ","حوق","f3l01"]]],
    "حق|batch.RIGHT": ["RIGHT","native",["حَقّ","حقق","ismtak"],[["حَاقَ","حوق","f3l01"]]],
    "حق|batch.TRUE": ["TRUE","native",["حَقّ","حقق","ismtak"],[["حَاقَ","حوق","f3l01"]]],
    "قيل|batch.SAID": ["SAID","native",["قِيلَ","قول","f3l01pas"],[["قَالَ","قول","f3l01"]]],
    "لمن|batch.ASK": ["ASK","native",["ل@مَنْ","ل@من","hrfgrr@ismstfh"],[["ل@مَن","ل@من","hrfgrr@ismwsl"]]],
    "لمن|batch.LF_MIN": ["LF_MIN","supplement",["ل@مِنْ","ل@من","lamibt@hrfgrr"],[["ل@مَن","ل@من","hrfgrr@ismwsl"]]],
    "لمن|batch.LI_REL": ["LI_REL","supplement",["ل@مَنْ","ل@من","lamibt@ismwsl"],[["ل@مَن","ل@من","hrfgrr@ismwsl"]]],
    "لمن|batch.LZ_MIN": ["LZ_MIN","native",["ل@مِن","ل@من","lamz@hrfgrr"],[["ل@مَن","ل@من","hrfgrr@ismwsl"]]],
    "لمن|batch.LZ_REL": ["LZ_REL","supplement",["ل@مَنْ","ل@من","lamz@ismwsl"],[["ل@مَن","ل@من","hrfgrr@ismwsl"]]],
    "لمن|batch.OATH_C": ["OATH_C","supplement",["لَ@مَنْ","ل@من","particle@ismshrt"],[["ل@مَن","ل@من","hrfgrr@ismwsl"]]],
    "هدى|batch.GUIDANCE": ["GUIDANCE","native",["هُدًى","هدي","ismmas1"],[["هَدَى","هدي","f3l01"]]],
    "هدى|batch.GUIDED": ["GUIDED","native",["هَدَى","هدي","f3l01"],[["هُدًى","هدي","ismmas1"]]],
    "وعد|batch.PROMISE": ["PROMISE","native",["وَعْد","وعد","ismmas1"],[["وَعَدَ","وعد","f3l01"]]],
    "وعد|batch.PROMISED_A": ["PROMISED_A","native",["وَعَدَ","وعد","f3l01"],[["وَعْد","وعد","ismmas1"]]],
    "وعد|batch.PROMISED_P": ["PROMISED_P","native",["وُعِدَ","وعد","f3l01pas"],[["وَعَدَ","وعد","f3l01"]]],
    "يروا|batch.SEE_COND": ["SEE_COND","native",["رَأَى","رأي","f3l01"],[["رَأَى","رأي","f3l04"]]],
    "يروا|batch.SEE_NEG": ["SEE_NEG","native",["رَأَى","رأي","f3l01"],[["رَأَى","رأي","f3l04"]]],
    "يروا|batch.SEE_SUB": ["SEE_SUB","native",["رَأَى","رأي","f3l01"],[["رَأَى","رأي","f3l04"]]],
}


# Closed, versioned transitions from the L02.14 review ledger.
JAA = {
    "jaa.ASKNA.24": ["أجئتنا",None,["أَ@جَاءَ@نا","أ@جيأ@نا","hrfstf@f3l01@DMT"],"supplement"],
    "jaa.BOTH.23": ["جئناهم",["جَوِيَ@نا@هم","جوي@نا@هم","f3l01@DMT@DMT"],["جَاءَ@هم","جيأ@هم","f3l01@DMT"],"supplement"],
    "jaa.BOTH.37": ["جئناك",None,["جَاءَ@ك","جيأ@ك","f3l01@DMT"],"supplement"],
    "jaa.BOTH.51": ["جئناكم",None,["جَاءَ@كم","جيأ@كم","f3l01@DMT"],"supplement"],
    "jaa.FEM.43": ["فجاءته",["فُجَاءَة@ه","فجأ@ه","ismmas1@DMT"],["ف@جَاءَ@ه","ف@جيأ@ه","FA@f3l01@DMT"],"native"],
    "jaa.LAMQ.44": ["لجاءهم",["ل@جَاءٍ@هم","ل@جيأ@هم","hrfgrr@adj1act@DMT"],["لَ@جَاءَ@هم","ل@جيأ@هم","particle@f3l01@DMT"],"supplement"],
    "jaa.OBJ.1": ["جاءكم",["جَاءٍ@كم","جيأ@كم","adj1act@DMT"],["جَاءَ@كم","جيأ@كم","f3l01@DMT"],"native"],
    "jaa.OBJ.11": ["وجاءهم",["و@جَاءٍ@هم","و@جيأ@هم","WAW@adj1act@DMT"],["و@جَاءَ@هم","و@جيأ@هم","WAW@f3l01@DMT"],"native"],
    "jaa.OBJ.22": ["فجاءها",["ف@جَاءٍ@ها","ف@جيأ@ها","FA@adj1act@DMT"],["ف@جَاءَ@ها","ف@جيأ@ها","FA@f3l01@DMT"],"native"],
    "jaa.OBJ.34": ["وجاءه",["و@جَاءٍ@ه","و@جيأ@ه","WAW@adj1act@DMT"],["و@جَاءَ@ه","و@جيأ@ه","WAW@f3l01@DMT"],"native"],
    "jaa.OBJ.35": ["وجاءك",["و@جَاءٍ@ك","و@جيأ@ك","WAW@adj1act@DMT"],["و@جَاءَ@ك","و@جيأ@ك","WAW@f3l01@DMT"],"native"],
    "jaa.OBJ.39": ["جاءني",["جَاءٍ@ني","جيأ@ني","adj1act@DMT"],["جَاءَ@ني","جيأ@ني","f3l01@DMT"],"native"],
    "jaa.OBJ.4": ["جاءك",["جَاءٍ@ك","جيأ@ك","adj1act@DMT"],["جَاءَ@ك","جيأ@ك","f3l01@DMT"],"native"],
    "jaa.OBJ.41": ["جاءها",["جَاءٍ@ها","جيأ@ها","adj1act@DMT"],["جَاءَ@ها","جيأ@ها","f3l01@DMT"],"native"],
    "jaa.OBJ.45": ["وجاءكم",["و@جَاءٍ@كم","و@جيأ@كم","WAW@adj1act@DMT"],["و@جَاءَ@كم","و@جيأ@كم","WAW@f3l01@DMT"],"native"],
    "jaa.ONA.18": ["جاءنا",["جَاءَ","جيأ","f3l01"],["جَاءَ@نا","جيأ@نا","f3l01@DMT"],"native"],
    "jaa.PASS.47": ["وجيء",["و@جَاءَ","و@جيء","WAW@f3l01"],["و@جِيءَ","و@جيأ","WAW@f3l01pas"],"native"],
    "jaa.READ.50": ["جاءنا",["جَاءٍ@نا","جيأ@نا","adj1act@DMT"],["جَاءَ@نا","جيأ@نا","f3l01@DMT"],"native"],
    "jaa.SUB.13": ["جئنا",["جَوِيَ@نا","جوي@نا","f3l01@DMT"],["جَاءَ","جيأ","f3l01"],"supplement"],
    "jaa.SUB.14": ["وجئنا",["و@جَوِيَ@نا","و@جوي@نا","WAW@f3l01@DMT"],["و@جَاءَ","و@جيأ","WAW@f3l01"],"supplement"],
    "jaa.T.32": ["جئتم",None,["جَاءَ","جيأ","f3l01"],"supplement"],
    "jaa.TMNA.20": ["جئتمونا",None,["جَاءَ@نا","جيأ@نا","f3l01@DMT"],"supplement"],
}


KUM = {
    "kum.0": ["جاءكم",["جَاءٍ@كم","جيأ@كم","adj1act@DMT"],["جَاءَ@كم","جيأ@كم","f3l01@DMT"],"native"],
    "kum.1": ["وجاءكم",["و@جَاءٍ@كم","و@جيأ@كم","WAW@adj1act@DMT"],["و@جَاءَ@كم","و@جيأ@كم","WAW@f3l01@DMT"],"native"],
    "kum.2": ["فجاءكم",["ف@جَاءٍ@كم","ف@جيأ@كم","FA@adj1act@DMT"],["ف@جَاءَ@كم","ف@جيأ@كم","FA@f3l01@DMT"],"native"],
}


MUSHAF_16 = {
    "mu.0": ["اهدنا",["هَدَنَ","هدن","f3l01"],["هَدَى@نا","هدي@نا","f3l01@DMT"],"native"],
    "mu.1": ["المغضوب",["ال@مَغْضُوب","ال@غضب","ART@ismori"],["ال@مَغْضُوب","ال@غضب","ART@adj1pas"],"native"],
    "mu.10": ["وإنا",["و@إِنَّ","و@إنّ","WAW@hrfinna"],["و@إِنَّ@نا","و@إنّ@نا","WAW@hrfinna@DMT"],"supplement"],
    "mu.11": ["لعنهم",["ل@عَنْ@هم","ل@رضي@هم","hrfgrr@zrfusl@DMT"],["لَعَنَ@هم","لعن@هم","f3l01@DMT"],"native"],
    "mu.12": ["فلعنة",["ف@لُعْنَة","ف@لعن","FA@adjspl"],["ف@لَعْنَة","ف@لعن","FA@ismorf"],"native"],
    "mu.13": ["لفي",["أُلْفِيَ","لفو","f3l04pas"],["ل@فِي","ل@في","lamz@hrfgrr"],"supplement"],
    "mu.14": ["أولم",["أَوْلَمَ","ولم","f3l04"],["أَ@و@لَم","أ@و@لم","hrfstf@WAW@hrfjzm"],"supplement"],
    "mu.15": ["ذلكم",["أَذَالَ@كم","ذيل@كم","f3l04@DMT"],["ذَلِكَ","ذلك","ismdem"],"supplement"],
    "mu.16": ["اللهم",["ال@لَهِم","ال@لهم","ART@adjspl"],["اللَّه","أله","ismAll"],"supplement"],
    "mu.17": ["وإلى",["و@إِلًى","و@إلى","WAW@ismtak"],["و@إِلَى","و@إلى","WAW@hrfgrr"],"native"],
    "mu.18": ["لعنت",["ل@عَنَت","ل@عنت","hrfgrr@ismmas1"],["لَعْنَة","لعن","ismorf"],"supplement"],
    "mu.19": ["أفمن",None,["أَ@ف@مَنْ","أ@ف@من","hrfstf@FA@ismwsl"],"supplement"],
    "mu.2": ["ريب",["رِيبَ","روب","f3l01pas"],["رَيْب","ريب","ismmas1"],"native"],
    "mu.20": ["لفي",["أُلْفِيَ","لفو","f3l04pas"],["لَ@فِي","ل@في","particle@hrfgrr"],"supplement"],
    "mu.21": ["لعنا",["لَعْن","لعن","ismmas1"],["لَعَنَ","لعن","f3l01"],"native"],
    "mu.22": ["أمر",["أَمَرَ","أمر","f3l01"],["أَمْر","أمر","ismmas1"],"native"],
    "mu.23": ["ولعنه",["و@ل@عَنْ@ه","و@ل@رضي@ه","WAW@hrfgrr@zrfusl@DMT"],["و@لَعَنَ@ه","و@لعن@ه","WAW@f3l01@DMT"],"native"],
    "mu.24": ["أمر",["أَمْر","أمر","ismmas1"],["أَمَرَ","أمر","f3l01"],"native"],
    "mu.25": ["فإنا",["ف@إِنَّ","ف@إنّ","FA@hrfinna"],["ف@إِنَّ@نا","ف@إنّ@نا","FA@hrfinna@DMT"],"supplement"],
    "mu.26": ["لعنه",["لَعْن@ه","لعن@ه","ismmas1@DMT"],["لَعَنَ@ه","لعن@ه","f3l01@DMT"],"native"],
    "mu.27": ["ولعنوا",["و@لَعَنَ","و@لعن","WAW@f3l01"],["و@لُعِنَ","و@لعن","WAW@f3l01pas"],"native"],
    "mu.28": ["لعن",["لَعَنَ","لعن","f3l01"],["لُعِنَ","لعن","f3l01pas"],"native"],
    "mu.29": ["ينجيكم",["نَجّى@كم","نجو","f3l02@DMT"],["نَجَّى@كم","نجو@كم","f3l02@DMT"],"native"],
    "mu.3": ["ينفقون",["نَفَقَ","نفق","f3l01"],["أَنْفَقَ","نفق","f3l04"],"native"],
    "mu.30": ["لعنت",["لُعْنَة","لعن","adjspl"],["لَعَنَ","لعن","f3l01"],"native"],
    "mu.31": ["ولعنهم",["و@ل@عَنْ@هم","و@ل@رضي@هم","WAW@hrfgrr@zrfusl@DMT"],["و@لَعَنَ@هم","و@لعن@هم","WAW@f3l01@DMT"],"native"],
    "mu.32": ["أبت",["أَبَتَ","أبت","f3l01"],["أَب","أبو","ismtak"],"supplement"],
    "mu.33": ["لعنت",["لَعَنَ","لعن","f3l01"],["لَعْنَة","لعن","ismorf"],"supplement"],
    "mu.34": ["لعنوا",["لَعَنَ","لعن","f3l01"],["لُعِنَ","لعن","f3l01pas"],"native"],
    "mu.35": ["والعنهم",["و@ال@عَنْ@هم","و@ال@رضي@هم","WAW@ART@zrfusl@DMT"],["و@لَعَنَ@هم","و@لعن@هم","WAW@f3l01@DMT"],"native"],
    "mu.36": ["لعنا",["لاَعَ","لوع","f3l01"],["لَعْن","لعن","ismmas1"],"native"],
    "mu.37": ["لعنتي",["ل@عَنَت@ي","ل@عنت@ي","hrfgrr@ismmas1@DMT"],["لَعْنَة@ي","لعن@ي","ismorf@DMT"],"native"],
    "mu.38": ["وذلكم",["و@ذَلَّلَ@كم","و@ذلل@كم","WAW@f3l02@DMT"],["و@ذَلِكَ","و@ذلك","WAW@ismdem"],"supplement"],
    "mu.39": ["ولعنهم",["و@ل@عَنْ@هم","و@ل@رضي@هم","WAW@hrfgrr@zrfusl@DMT"],["و@لَعَنَ@هم","و@لعن@هم","WAW@f3l01@DMT"],"native"],
    "mu.4": ["يوقنون",["يُقِنَ","يقن","f3l01pas"],["أَيْقَنَ","يقن","f3l04"],"native"],
    "mu.40": ["كذلكم",["ك@ذَلّ@كم","ك@ذلل@كم","hrfgrr@ismmas1@DMT"],["ك@ذَلِكَ","ك@ذلك","hrfgrr@ismdem"],"supplement"],
    "mu.41": ["أفمن",None,["أَ@ف@مِنْ","أ@ف@من","hrfstf@FA@hrfgrr"],"supplement"],
    "mu.5": ["إلى",["إِلًى","إلى","ismtak"],["إِلَى","إلى","hrfgrr"],"native"],
    "mu.6": ["إنا",["إِنَّ","إنّ","hrfinna"],["إِنَّ@نا","إنّ@نا","hrfinna@DMT"],"supplement"],
    "mu.7": ["فهم",["فَهِمَ","فهم","f3l01"],["ف@هُوَ","ف@هو","FA@prnprs"],"native"],
    "mu.8": ["أيها",["أَيْ@ها","أي@ها","hrfcll@DMT"],["أَيُّهَا","أيّ","nida"],"native"],
    "mu.9": ["ذلكم",["ذَلَّلَ@كم","ذلل@كم","f3l02@DMT"],["ذَلِكَ","ذلك","ismdem"],"supplement"],
}


def apply_work(data, changes, groups):
    st = data["analysis_table"]
    selected = data["selected"]
    positions = set()
    indices = {tuple(t): i for i, t in enumerate(st)}
    for index, ordinals in groups:
        require(type(index) is int and 0 <= index < len(changes), "Invalid change")
        rule = changes[index]
        new = tuple(rule["after"])
        if rule.get("layer") in ("L02.22", "L02.23", "L02.24"):
            require(data["work_id"] == "openiti_7aa5668ae4b76417864ba51f" and len(new)==3 and
                    len({x.count("@") for x in new})==1 and all(all(x.split("@")) for x in new) and
                    rule["origin"] in ("native","supplement"), "Invalid " + rule["layer"] + " reading")
        elif rule.get("layer") == "L02.21":
            require(data["work_id"] == "openiti_7aa5668ae4b76417864ba51f" and len(new)==3 and
                    len({x.count("@") for x in new})==1 and all(all(x.split("@")) for x in new) and
                    rule["origin"] in ("native","supplement"), "Invalid L02.21 reading")
        elif rule.get("layer") == "L02.20":
            require(data["work_id"] == "openiti_7aa5668ae4b76417864ba51f" and len(new)==3 and
                    len({x.count("@") for x in new})==1 and all(all(x.split("@")) for x in new) and
                    rule["origin"] in ("native","supplement"), "Invalid L02.20 reading")
        elif rule.get("layer") == "L02.19":
            require(data["work_id"] == "openiti_7aa5668ae4b76417864ba51f" and len(new)==3 and
                    len({x.count("@") for x in new})==1 and all(all(x.split("@")) for x in new) and
                    rule["origin"] in ("native","supplement"), "Invalid L02.19 reading")
        elif rule.get("layer") == "L02.18":
            initials = new == (rule["surface"], "", "INL") and rule["form"] == "Letters"
            require(data["work_id"] == "openiti_7aa5668ae4b76417864ba51f" and len(new)==3 and
                    (initials or (len({x.count("@") for x in new})==1 and all(all(x.split("@")) for x in new))) and
                    rule["origin"] in ("native","supplement"), "Invalid L02.18 reading")
        elif rule.get("layer") == "L02.17":
            require(data["work_id"] == "openiti_7aa5668ae4b76417864ba51f" and len(new) == 3 and
                    len({a.count("@") for a in new}) == 1 and all(all(a.split("@")) for a in new)
                    and rule["origin"] in ("native","supplement"), "Invalid L02.17 reading")
        elif rule.get("layer") == "L02.16":
            require(MUSHAF_16.get(rule["form"]) == [rule[k] for k in ("surface","before","after","origin")],
                    "Wrong L02.16 reading or prefix")
        elif rule.get("layer") == "L02.15":
            require(KUM.get(rule["form"]) == [rule[k] for k in ("surface","before","after","origin")],
                    "Wrong L02.15 reading or prefix")
        elif rule.get("layer") == "L02.14":
            require(JAA.get(rule["form"]) == [rule[k] for k in ("surface","before","after","origin")],
                    "Wrong L02.14 reading or prefix")
        elif rule.get("layer") == "L02.13":
            item = BATCH.get(rule["surface"] + "|" + rule["form"])
            require(item and rule["origin"] == item[1] and new == tuple(item[2])
                    and rule["before"] in item[3], "Wrong L02.13 reading or prefix")
        elif rule.get("layer") == "L02.12":
            item = RANKS.get(rule["surface"] + "|" + rule["form"])
            require(item and rule["origin"] == item[1] and new == tuple(item[2])
                    and rule["before"] in item[3], "Wrong L02.12 reading or prefix")
        elif rule.get("layer") == "L02.11":
            item = TEN.get(rule["surface"] + "|" + rule["form"])
            require(item and rule["origin"] == item[1] and new == tuple(item[2])
                    and rule["before"] in item[3], "Wrong L02.11 reading or prefix")
        elif rule.get("layer") == "L02.10":
            item = IDH.get(rule["surface"] + "|" + rule["form"])
            require(item and rule["origin"] == item[1] and new == tuple(item[2])
                    and rule["before"] in item[3], "Wrong L02.10 reading or prefix")
        elif rule.get("layer") == "L02.9":
            item = LA.get(rule["surface"] + "|" + rule["form"])
            require(item and rule["origin"] == item[1] and new == tuple(item[2])
                    and rule["before"] in item[3], "Wrong L02.9 reading or prefix")
            if rule["form"] == "la.negative":
                require(data["work_id"] == "openiti_7aa5668ae4b76417864ba51f" and ordinals == [35263],
                        "Unexpected L02.9 conjunction correction")
        elif rule.get("layer") == "L02.8":
            item = INNA.get(rule["surface"] + "|" + rule["form"])
            require(item and rule["origin"] == item[1] and new == tuple(item[2])
                    and rule["before"] in item[3], "Wrong L02.8 reading or prefix")
        elif rule.get("layer") == "L02.7":
            lead = {"من": ("", "", ""), "ومن": ("و@", "و@", "WAW@"), "فمن": ("ف@", "ف@", "FA@")}.get(rule["surface"])
            host = {"man.relative": ("مَنْ", "من", "ismwsl"), "man.conditional": ("مَنْ", "من", "ismshrt"),
                    "man.interrogative": ("مَنْ", "من", "ismstfh"), "manna.verb": ("مَنَّ", "منن", "f3l01")}.get(rule["form"])
            require(lead and host and rule["origin"] == "native" and
                    new == tuple(p+h for p,h in zip(lead,host)), "Wrong L02.7 analysis or prefix")
            prior = rule["before"]
            is_prep = any(prior == [p+h for p,h in zip(lead,(lemma,"من","hrfgrr"))] for lemma in ("مِن", "مِنْ"))
            require(is_prep or (data["work_id"] == "openiti_7aa5668ae4b76417864ba51f" and
                    rule["surface"] == "من" and rule["form"] == "man.interrogative" and
                    ordinals == [48638] and prior == ["مَنْ","من","ismwsl"]), "Unexpected L02.7 prior")
        elif rule.get("layer") == "L02.6":
            key = rule["surface"] + "|" + rule["form"]
            supplied = rule["form"] in {"purpose","emphatic","emphatic.iv"}
            require(TAJRI.get(key) == new and rule["origin"] == ("supplement" if supplied else "native"),
                    "Wrong L02.6 analysis or origin")
        elif rule.get("layer") == "L02.5":
            surface, form = rule["surface"], rule["form"]
            lead = {"الحق": ("",""), "فالحق": ("ف@","FA@"), "والحق": ("و@","WAW@"),
                    "بالحق": ("ب@","hrfgrr@"), "وبالحق": ("و@ب@","WAW@hrfgrr@"),
                    "للحق": ("ل@","hrfgrr@"), "وللحق": ("و@ل@","WAW@hrfgrr@"),
                    "كالحق": ("ك@","hrfgrr@")}.get(surface)
            host = {"haqq.noun": ("ال@حَقّ","ال@حقق","ART@ismtak"),
                    "haqq.adjective": ("ال@حَقّ","ال@حقق","ART@adjspl"),
                    "haqq.emphatic": ("ال@حَقّ","ال@حقق","ART@ismtak"),
                    "huqq": ("ال@حُقّ","ال@حقق","ART@ismori"),
                    "lahiqa": ("لَحِقَ","لحق","f3l01"), "alhaqa": ("أَلْحَقَ","لحق","f3l04")}.get(form)
            emphatic = form == "haqq.emphatic"
            require(lead and host and (not emphatic or surface == "للحق")
                    and (form != "haqq.adjective" or surface == "الحق")
                    and (form not in {"lahiqa","alhaqa"} or "hrfgrr" not in lead[1])
                    and rule["origin"] == ("supplement" if emphatic else "native")
                    and new == (lead[0]+host[0], lead[0]+host[1],
                                ("lamz@" if emphatic else lead[1])+host[2]), "Wrong L02.5 reading")
        elif rule.get("layer") == "L02.4":
            lead = {"لله": ("",""), "فلله": ("ف@","FA@"), "ولله": ("و@","WAW@")}.get(rule["surface"])
            emphatic = rule["form"] == "lillah.emphatic"
            lam = "lamibt" if emphatic else "hrfgrr"
            require(lead and (emphatic or rule["form"] == "lillah.prep") and
                    rule["origin"] == ("supplement" if emphatic else "native") and
                    new == (lead[0]+"ل@اللَّه", lead[0]+"ل@أله", lead[1]+lam+"@ismAll"),
                    "Wrong L02.4 analysis or origin")
        elif rule.get("layer") == "L02.3":
            host = {"kull": ("كُلّ","كلل","ismori"), "kall.burden": ("كَلّ","كلل","ismmas1"),
                    "kalla.particle": ("كَلاَّ","كلا","hrfrd3"), "akala.imperative": ("أَكَلَ","أكل","f3l01"),
                    "wakkala.verb": ("وَكَّلَ","وكل","f3l02"), "wukkila.verb": ("وُكِّلَ","وكل","f3l02pas")
                    }.get(rule["form"])
            parts = [s.split("@") for s in new]
            require(len(parts) == 3 and len(set(map(len,parts))) == 1 and
                    list(zip(*parts)).count(host) == 1, "Wrong L02.3 triple")
            if parts[2][-1] == "DMT":
                require(rule["surface"].endswith(parts[0][-1]) and parts[0][-1] == parts[1][-1],
                        "Mismatched suffix in L02.3")
        elif rule.get("layer") == "L02.2":
            particle = rule["form"] == "rubb.particle"
            word = "رُبَّ" if particle else "رَبّ"
            parts = new[0].split("@")
            require((particle or rule["form"] == "rabb.noun") and word in parts, "Wrong L02.2 form")
            at = parts.index(word)
            require(new[1].split("@")[at] == "ربب" and
                    new[2].split("@")[at] == ("hrfgrr" if particle else "ismtak"), "Wrong L02.2 triple")
        elif rule["form"] == "dhu.gen":
            require(new == GENITIVE and rule["surface"] == "لذي" and
                    rule["before"] == list(triple(("", "ms"))), "Not a genitive exclusion")
        else:
            require(len(new) == 3 and new[2].split("@")[-1] == "ismwsl"
                    and new[1].split("@")[-1] == "الذي", "Not an L02 selection")
        ni = indices.setdefault(new, len(st))
        if ni == len(st):
            st.append(list(new))
        for n in ordinals:
            require(type(n) is int and 1 <= n <= len(selected) and n not in positions, "Invalid ordinal")
            positions.add(n)
            old = reading(st, selected[n - 1])
            before = rule["before"]
            require(old == (tuple(before) if before is not None else None) and old != new,
                    f"Unexpected prior selection at {n}")
            selected[n - 1] = ni
    # Retain exactly the selected triples, as in the original archive.
    active = set(selected)
    remap = {i: j for j, i in enumerate(sorted(active - {-1}))}
    data["analysis_table"] = [st[i] for i in remap]
    remap[-1] = -1
    data["selected"] = [remap[j] for j in selected]
    return len(positions)


def apply(delta, base, dest):
    raw = delta.read_bytes()
    if raw.startswith(b"\x1f\x8b"):
        raw = gzip.decompress(raw)
    patch = json.loads(raw)
    version = patch["version"]
    releases = {
        VERSION: ("l02-v1.json","636c12ed5a07ce142acd19382ac3fe8008869f613372012b2d1818d2e2974fdc"),
        "4.0-phase1+L02.2": ("l02-v2.json","34dc2e0cec3ed536473afe4f87a23e21b184efb7f9bb202cd7b2a0873253b23c"),
        "4.0-phase1+L02.3": ("l02-v3.json","e29bda4330c23861ee7b4796904c5c3e512b22d7280975ae124757ffb19c9cb3"),
        "4.0-phase1+L02.4": ("l02-v4.json","9ed27864aee0c9f35b53eaecf80c501be4f2ee4e1aa74c19843ebd30ad663b4a"),
        "4.0-phase1+L02.5": ("l02-v5.json","c1737411f2fa6b701269b4da27c0a6fca37bce2579042ef0c3f1887ca60ac6c7"),
        "4.0-phase1+L02.6": ("l02-v6.json","c6408d1ebe22a404b21525e19876d2c9ab0bea2b0db6ba4634ab70d8ec326d85"),
        "4.0-phase1+L02.7": ("l02-v7.json","043ee8000b488fb048f852815d50e8b4fe2b8a3dd1dae651a0c8e54386173d1b"),
        "4.0-phase1+L02.8": ("l02-v8.json","237a9dea200a550a43fcfb54f3d32f62cf9a15a77d984dacb1cbb38daca62c4c"),
        "4.0-phase1+L02.9": ("l02-v9.json","1c7e6be8954946e6ad8b5f974d6a408e30b9c8289e185e288bdd2cfa9cc99622"),
        "4.0-phase1+L02.10": ("l02-v10.json","2aecf311601fc3e32a62911b49d2e7f4a0d526927776f22bf01dbcb9a266c28b"),
        "4.0-phase1+L02.11": ("l02-v11.json","5fc7f371ac5c21dbbda0f135c06447ea65a82f3054a050665318aa781a4cc153"),
        "4.0-phase1+L02.12": ("l02-v12.json","6b16f3755684c3678126da046eeb7584d4bce830dd28b1a2b865d374b0084e41"),
        "4.0-phase1+L02.13": ("l02-v13.json","cfdd693cac2729410b7a24d2f76db4c566c6c3ff27e5c7cbdb22b94a161b0728"),
        "4.0-phase1+L02.14": ("l02-v14.json","a5118d67e3efbbac4de1dad219d836558459cb94221266485dc2ba53fa8f815d"),
        "4.0-phase1+L02.15": ("l02-v15.json","519c47fe960033fee3dad53b0ca061422cfe79418bb7c7e809a680939d820f9c"),
        "4.0-phase1+L02.24": ("l02-v24.json","e99a65341671e974b3d77e47e4395e73beffe6a7827eae7dc8e233a456ba304f"),
        "4.0-phase1+L02.23": ("l02-v23.json","a3a39dfda2976c10237c6de8ee01c5607236e46f58014dc48a3a32d01a974b52"),
        "4.0-phase1+L02.22": ("l02-v22.json","bf252fa20d39478cbe9c6b22898ad2fb97d50c06171f6172c3d306164e7af4a3"),
        "4.0-phase1+L02.21": ("l02-v21.json","17255dc741668ce283ee728a3c98dd925d1c3251d1aa21cfe59b1ec3aaadb6ff"),
        "4.0-phase1+L02.20": ("l02-v20.json","fa84ab33b807e0ed55f88f5c0b66a9befdb4f0db310d34419c2fb8cb08c2287b"),
        "4.0-phase1+L02.19": ("l02-v19.json","0b2c0e2501b48b7ee81d909b93f2db84774c5f72357a7283dbd6ce08dbd7efdf"),
        "4.0-phase1+L02.18": ("l02-v18.json","55e85a201f6152972570d1e960c2ae182bc92951c6cc11c2760a19308284b4d2"),
        "4.0-phase1+L02.17": ("l02-v17.json","643a2cd428c7250c9daf5a44f71ee815ea8caf4db41d4b1e73713585c617e20a"),
        "4.0-phase1+L02.16": ("l02-v16.json","40561897dba605fe141d75bbf0750e61a11c2f9e250e258b4862b77d4e6d49a0"),
    }
    require(version in releases, "Unknown L02 version")
    filename, expected = releases[version]
    require(digest(raw) == expected, "Use the published L02 patch without modifications")
    require(patch["schema"] == SCHEMA and
            patch["base_archive_sha256"] == BASE_ZIP == digest(base.read_bytes()), "Wrong base release")
    require(not dest.exists(), "Use a new output file")
    count = changed = 0
    with zipfile.ZipFile(base) as src, tempfile.TemporaryFile(dir=dest.parent) as tmp:
        m = json.loads(src.read("manifest.json"))
        require(m["version"] == BASE and m["engine_revision"] == REVISION and
                len(m["works"]) == 333 and patch["works"].keys() <= {w["id"] for w in m["works"]},
                "Wrong work set")
        with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_STORED) as out:
            for w in m["works"]:
                wid = w["id"]
                blob = src.read(w["annotation_file"])
                require(digest(blob) == w["annotation_sha256"], wid)
                if wid in patch["works"]:
                    data = json.loads(gzip.decompress(blob))
                    check_base(wid, data, w)
                    changed += apply_work(data, patch["changes"], patch["works"][wid])
                    if "review24_totals" in patch and wid == "openiti_7aa5668ae4b76417864ba51f":
                        for key, row in patch["review24_unchanged"].items():
                            index = data["selected"][int(key)-1]
                            require(index >= 0 and data["analysis_table"][index] == row["before"],
                                    "Invalid L02.24 context at " + key)
                        data["lexical_spans"] = patch["lexical_spans"]
                        data["review24_contexts"] = patch["review24_unchanged"]
                    blob = gzip.compress(encode(data), compresslevel=6, mtime=0)
                    w["annotation_sha256"] = digest(blob)
                    w["unresolved_tokens"] = data["selected"].count(-1)
                    w["annotated_tokens"] = w["token_count"] - w["unresolved_tokens"]
                count += w["annotated_tokens"]
                out.writestr(zipfile.ZipInfo(w["annotation_file"]), blob)
            require(count == m["annotated_tokens"] + patch["totals"]["filled"]
                    and changed == patch["totals"]["changed"], "Delta totals differ")
            m.update(version=version, annotated_tokens=count, unresolved_tokens=m["token_count"] - count,
                     coverage_pct=count * 100 / m["token_count"], base_archive_sha256=BASE_ZIP,
                     patch_file=filename, patch_sha256=digest(raw), patch_counts=patch["totals"])
            out.writestr(zipfile.ZipInfo("manifest.json"), encode(m))
            out.writestr(zipfile.ZipInfo(filename), raw)
            for name in ("README.md", "RELEASE-NOTES.md"):
                out.writestr(zipfile.ZipInfo("BASE-" + name), src.read(name))
            notes = (f"# ArabicLiterature · AAW2 {version}\n\n"
                     f"This corrected Phase I selection covers {count:,} of {m['token_count']:,} positions. "
                     f"The cumulative patch changed {changed:,} readings, including {patch['totals']['filled']:,} previously unresolved positions. "
                     "The engine revision identifies the unmodified base. This is a separate rule-based revision. "
                     "The readings remain hypotheses.\n\n"
                     "Each selected array indexes its own file's lemma, root and POS table. A value of -1 marks an unresolved token. "
                     f"In {filename}, each work lists pairs of a zero-based change index and one-based source ordinals. "
                     "Each change gives the surface, before and after triples, grammatical form, source and basis. "
                     "Native means an exact match in the original candidate pool. The patch labels separately supplied readings as supplements. "
                     "The native candidate data retain the original rankings.\n\n"
                     "See BASE-README.md for the original schema, attribution and licensing. "
                     "The base counts there are historical. The revised counts are in manifest.json. "
                     "Credit ArabicLiterature and OpenITI, CC BY-NC-SA 4.0. "
                     "Base dataset https://doi.org/10.5281/zenodo.25202793\n")
            if "rabb_totals" in patch:
                stats = patch["rabb_totals"]
                notes += (f"\nL02.2 contributes {stats['changed']:,} changes on top of L02.1. "
                          "The changes carrying layer L02.2 concern رَبّ and رُبَّ. Entries without a layer belong to L02.1. "
                          "The rabb_held section lists unchanged spellings, reasons and ordinals by work ID. "
                          "See https://github.com/Habib-Ibrahim/ArabicLiterature/blob/main/analysis-v4-phase1/L02.2.md\n")
            if "kull_totals" in patch:
                stats = patch["kull_totals"]
                notes += (f"\nL02.3 contributes {stats['changed']:,} changes to كُلّ and its homographs. "
                          f"{stats['supplement']} readings are supplied separately in the Muṣḥaf. "
                          "The kull_held section records unchanged spellings, reasons and ordinals. "
                          "These may include correct readings. Review in context with the original text.\n"
                          "See https://github.com/Habib-Ibrahim/ArabicLiterature/blob/main/analysis-v4-phase1/L02.3.md\n")
            if "lillah_totals" in patch:
                stats = patch["lillah_totals"]
                notes += (f"\nL02.4 changes {stats['changed']:,} readings of لله, فلله and ولله. "
                          f"{stats['native']:,} restore the preposition لِـ from existing candidates. "
                          f"{stats['supplement']} supply an emphatic لَـ in named passages. "
                          "The tag lamibt records the emphatic use, including possible oath responses. "
                          f"The lillah_held section identifies {stats['held']} unchanged tokens for review. "
                          "The source spelling is preserved.\n"
                          "See https://github.com/Habib-Ibrahim/ArabicLiterature/blob/main/analysis-v4-phase1/L02.4.md\n")
            if "haqq_totals" in patch:
                stats = patch["haqq_totals"]
                notes += (f"\nL02.5 revises {stats['changed']:,} readings of الحق and prefixed forms. "
                          "It distinguishes the noun and adjective حَقّ, the small container حُقّ, "
                          "and forms of لَحِقَ and أَلْحَقَ. Existing compatible nominal subtypes are preserved. "
                          f"{stats['supplement']} analyses supply an emphatic lām after إنّ. "
                          f"The haqq_held section records {stats['held']} positions left unchanged for review. "
                          "Source spellings and earlier corrections are preserved.\n"
                          "See https://github.com/Habib-Ibrahim/ArabicLiterature/blob/main/analysis-v4-phase1/L02.5.md\n")
            if "tajri_totals" in patch:
                stats = patch["tajri_totals"]
                notes += (f"\nL02.6 revises {stats['changed']:,} readings of تجري and related forms. "
                          "It distinguishes جَرَى, أَجْرَى and its passive. The original source is unchanged. "
                          f"{stats['supplement']} analyses supply combinations with purpose or emphatic lām. "
                          f"The tajri_held section records {stats['held']} unchanged positions for review.\n"
                          "See https://github.com/Habib-Ibrahim/ArabicLiterature/blob/main/analysis-v4-phase1/L02.6.md\n")
            if "man_totals" in patch:
                stats = patch["man_totals"]
                notes += (f"\nL02.7 selects {stats['changed']:,} original candidates for من، ومن، فمن. "
                          f"This includes {stats['mushaf']} Muṣḥaf readings and {stats['verse_matches']} exact "
                          "full-verse matches in other works. Prepositions retain their original readings. "
                          "In the patch, man_review maps source ordinals to spelling, QAC word reference, "
                          "comparison tag, editorial tag, reason key and any recorded alternative. "
                          "See man_reasons for the explanations and man_verses for matched source ordinals. "
                          "Comparison with Quranic Arabic Corpus, morphology v0.4 © 2011 Kais Dukes "
                          "(https://corpus.quran.com/).\n"
                          "See https://github.com/Habib-Ibrahim/ArabicLiterature/blob/main/analysis-v4-phase1/L02.7.md\n")
            if "inna_totals" in patch:
                stats = patch["inna_totals"]
                notes += (f"\nL02.8 revises {stats['changed']:,} readings of إن، وإن، فإن. "
                          f"This includes {stats['mushaf']} Muṣḥaf readings and {stats['verse_matches']} exact "
                          "full-verse matches in other works. The heavy and conditional readings use original "
                          "candidates. The negative and lightened readings are explicit supplements. "
                          "The inna_review, inna_reasons and inna_verses fields follow the L02.7 evidence format. "
                          "LIGHT designates إِنْ المخففة من الثقيلة, with lemma إِنْ and tag hrfinna. "
                          "Comparison with Quranic Arabic Corpus, morphology v0.4 © 2011 Kais Dukes "
                          "(https://corpus.quran.com/).\n"
                          "See https://github.com/Habib-Ibrahim/ArabicLiterature/blob/main/analysis-v4-phase1/L02.8.md\n")
            if "la_totals" in patch:
                stats = patch["la_totals"]
                notes += (f"\nL02.9 revises {stats['changed']:,} readings of لا، ولا، فلا. "
                          f"This includes {stats['mushaf']} Muṣḥaf readings and {stats['verse_matches']} exact "
                          "full-verse matches in other works. The jussive particle uses hrfjzm, including requests. "
                          "Negative uses keep hrfnaf. One erroneous conjunction is replaced by a native negative. "
                          "Consult la_review for the function of every source occurrence, including retained "
                          "readings. JINS marks categorical negation, PRO negative directives and petitions, "
                          "OATH the oath formula, and NEG other negative uses. Resolve explanations in la_reasons. "
                          "la_verses maps every matched position in other works to its source ordinals. "
                          "Comparison with Quranic Arabic Corpus, morphology v0.4 © 2011 Kais Dukes "
                          "(https://corpus.quran.com/).\n"
                          "See https://github.com/Habib-Ibrahim/ArabicLiterature/blob/main/analysis-v4-phase1/L02.9.md\n")
            if "idh_totals" in patch:
                stats = patch["idh_totals"]
                notes += (f"\nL02.10 revises {stats['changed']:,} readings of إذ، وإذ، إذا، وإذا، فإذا. "
                          f"This includes {stats['mushaf']} Muṣḥaf readings and {stats['verse_matches']} exact "
                          "full-verse matches in other works. In idh_review, IDH marks temporal إِذْ. "
                          "TIME marks purely temporal إِذَا and COND marks إِذَا with conditional force. "
                          "SUR identifies an abrupt event and ANS the response إِذًا. CAUSE is an alternative. "
                          "Look up the explanation in idh_reasons and external matches in idh_verses. "
                          "The comparison uses Quranic Arabic Corpus, morphology v0.4 © 2011 Kais Dukes "
                          "(https://corpus.quran.com/).\n"
                          "See https://github.com/Habib-Ibrahim/ArabicLiterature/blob/main/analysis-v4-phase1/L02.10.md\n")
            if "ten_totals" in patch:
                stats = patch["ten_totals"]
                notes += (f"\nL02.11 revises {stats['changed']:,} readings across twelve spellings. "
                          f"This includes {stats['mushaf']} Muṣḥaf readings and {stats['verse_matches']} exact "
                          "full-verse matches in other works. Generic standalone MA is excluded. "
                          "See ten_review for position-level decisions and ten_labels for Arabic labels. "
                          "Look up the explanation in ten_reasons and external matches in ten_verses. "
                          "The comparison uses Quranic Arabic Corpus, morphology v0.4 © 2011 Kais Dukes "
                          "(https://corpus.quran.com/).\n"
                          "See https://github.com/Habib-Ibrahim/ArabicLiterature/blob/main/analysis-v4-phase1/L02.11.md\n")
            if "ranks_totals" in patch:
                stats = patch["ranks_totals"]
                notes += (f"\nL02.12 revises {stats['changed']:,} readings across ten spellings. "
                          f"This includes {stats['mushaf']} Muṣḥaf readings and {stats['verse_matches']} exact "
                          "full-verse matches in other works. The review covers all occurrences of ranks 23–32 in the Muṣḥaf. "
                          "See ranks_review for position-level decisions and ranks_labels for Arabic labels. "
                          "Look up the explanation in ranks_reasons and external matches in ranks_verses. "
                          "The comparison uses Quranic Arabic Corpus, morphology v0.4 © 2011 Kais Dukes "
                          "(https://corpus.quran.com/).\n"
                          "See https://github.com/Habib-Ibrahim/ArabicLiterature/blob/main/analysis-v4-phase1/L02.12.md\n")
            if "batch_totals" in patch:
                stats = patch["batch_totals"]
                notes += (f"\nL02.13 revises {stats['changed']:,} readings across ten spellings. "
                          f"This includes {stats['mushaf']} Muṣḥaf readings and {stats['verse_matches']} exact "
                          "full-verse matches in other works. See batch_review for the decisions, batch_labels "
                          "for the Arabic functions, batch_reasons for the grounds and batch_verses for matches. "
                          "The comparison uses Quranic Arabic Corpus, morphology v0.4 © 2011 Kais Dukes "
                          "(https://corpus.quran.com/).\n"
                          "See https://github.com/Habib-Ibrahim/ArabicLiterature/blob/main/analysis-v4-phase1/L02.13.md\n")
            if "jaa_totals" in patch:
                stats = patch["jaa_totals"]
                notes += (f"\nL02.14 revises {stats['changed']:,} readings of جاء and its inflected forms. "
                          f"This includes {stats['mushaf']} in the Muṣḥaf and {stats['verse_matches']} in exact "
                          f"full-verse quotations. It fills {stats['filled']} blank positions. "
                          "See jaa_review for all 278 source positions, jaa_verses for matched passages and "
                          "jaa_labels and jaa_reasons for the grammatical explanations. Comparison data from "
                          "Quranic Arabic Corpus, morphology v0.4 © 2011 Kais Dukes (https://corpus.quran.com/).\n"
                          "See https://github.com/Habib-Ibrahim/ArabicLiterature/blob/main/analysis-v4-phase1/L02.14.md\n")
            if "kum_totals" in patch:
                notes += ("\nL02.15 selects the original second candidate for 486 positions of جاءكم, وجاءكم "
                          "and فجاءكم outside the Muṣḥaf. It preserves all earlier selections. "
                          "The evidence for 186 positions includes a shorter run of words from a verse.\n"
                          "See https://github.com/Habib-Ibrahim/ArabicLiterature/blob/main/analysis-v4-phase1/L02.15.md\n")
            if "mu_totals" in patch:
                notes += ("\nL02.16 revises 624 positions in the Muṣḥaf. Of these, 284 select an original "
                          "candidate and 340 supply an analysis, including 16 previously empty positions. "
                          "L02.16 left 166 positions open at the time of that release.\n"
                          "https://habib-ibrahim.github.io/ArabicLiterature/mushaf-audit.html\n")
            if "dual_totals" in patch:
                notes += ("\nL02.17 applies 11,861 Muṣḥaf changes. 9,839 select original candidates and "
                          "2,022 supply readings, including 240 gaps. 8,628 positions remain for review. "
                          "134 of the previous 166 decisions are resolved.\n"
                          "https://habib-ibrahim.github.io/ArabicLiterature/mushaf-review.html\n")
            if "review18_totals" in patch:
                notes += ("\nL02.18 reviewed all 8,628 outstanding positions, changed 3,038, "
                          "retained 1,984 and left 3,606 open. The 30 INL records for the sūra initials have "
                          "an intentionally empty root. The base engine is unchanged.\n"
                          "https://habib-ibrahim.github.io/ArabicLiterature/mushaf-18.html\n")
            if "review19_totals" in patch:
                notes += ("\nL02.19 examined 2,334 distinct positions, changed 1,986, "
                          "retained 275 and left 73 in this pass open. All 188 blank positions now have a "
                          "reading. Of all 77,797 reader tokens, 1,345 still require review. "
                          "The engine and model are unchanged.\n"
                          "https://habib-ibrahim.github.io/ArabicLiterature/mushaf-19.html\n")
            if "review20_totals" in patch:
                notes += ("\nL02.20 examined 806 distinct positions, changed 644, "
                          "retained 157 and left five in this pass open. No positions were blank. "
                          "Of all 77,797 reader tokens, 544 still require review. "
                          "The engine and model are unchanged.\n"
                          "https://habib-ibrahim.github.io/ArabicLiterature/mushaf-20.html\n")
            if "review21_totals" in patch:
                notes += ("\nL02.21 examined 235 distinct positions involving ما and خير, "
                          "changed 228 and left seven open. The notes give alternatives for 49 changes. "
                          "Of all 77,797 reader tokens, 316 still require review. "
                          "The engine and model are unchanged.\n"
                          "https://habib-ibrahim.github.io/ArabicLiterature/mushaf-21.html\n")
            if "review22_totals" in patch:
                notes += ("\nL02.22 reviewed 133 queued pronoun and alignment cases and the linked word وأن at Q 72:16. "
                          "We changed 101, retained 31 and left two reader positions open at Q 37:130. "
                          "Of all 77,797 reader tokens, 185 still require review. "
                          "The engine and model are unchanged.\n"
                          "https://habib-ibrahim.github.io/ArabicLiterature/mushaf-22.html\n")
            if "review23_totals" in patch:
                notes += ("\nL02.23 reviewed 92 queued positions and 22 parallels from the Muṣḥaf. "
                          "We changed 105 selections and retained nine. The queue contains 93 positions. "
                          "The comparison covers 77,797 reader tokens. The model remains unchanged.\n"
                          "https://habib-ibrahim.github.io/ArabicLiterature/mushaf-23.html\n")
            if "review24_totals" in patch:
                notes += ("\nL02.24 resolves the last 93 entries in the Muṣḥaf queue and checks seven parallels. "
                          "83 selections changed, 15 were retained and two written parts form one name. "
                          "For lexical counts, use lexical_spans in the Muṣḥaf annotation to count "
                          "ordinals 58334 and 58335 once under إِلْيَاس. Their selected fields remain "
                          "the original token readings. See review24_contexts for retained decisions "
                          "and review24_refs and review24_notes in l02-v24.json for explanations. "
                          "The comparison covers 77,797 reader tokens. The model remains unchanged.\n"
                          "https://habib-ibrahim.github.io/ArabicLiterature/mushaf-24.html\n")
            out.writestr(zipfile.ZipInfo("README.md"), notes.encode())
        with zipfile.ZipFile(tmp) as check:
            require(check.testzip() is None, "Damaged output")
        tmp.seek(0)
        with dest.open("xb") as out:
            while block := tmp.read(1024 * 1024):
                out.write(block)
    print(version, changed, count, digest(dest.read_bytes()))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    cli.add_argument("command", choices=["build", "apply"])
    cli.add_argument("inputs", nargs=3, type=Path)
    args = cli.parse_args()
    (build if args.command == "build" else apply)(*args.inputs)
