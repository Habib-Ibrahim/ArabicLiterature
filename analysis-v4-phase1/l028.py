"""Rebuild L02.8 for إن، وإن، فإن in ArabicLiterature v4 Phase I.

The source ledger distinguishes heavy, lightened, conditional and negative
readings. A decision transfers only with an exact whole verse of at least
eight words in one passage. All overlapping alignments must agree.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import gzip
import json
from pathlib import Path
import l02

VERSION = "4.0-phase1+L02.8"
PRIOR = "043ee8000b488fb048f852815d50e8b4fe2b8a3dd1dae651a0c8e54386173d1b"
MUSHAF = "openiti_7aa5668ae4b76417864ba51f"
SOURCE_SHA = "1cc5a75239875040b644a6a3be7ce9edc22ceb894cb2fa4729ef2641a337c913"
LEDGER_SHA = "a1173b7f75f081538905e2f799aeddef2411e16ad3c8d1093b7ad85f932861fe"
TEXT_SHA = "a2931a81f2070557803516c72e6eea1224760f0b97113414707f0d2e85a44483"
MATCH_SHA = "1fe2c3d3ffba97429ab70fbd6dce353e1f0780a4481f86b866d17f267f0cc5c3"
MIN_WORDS = 8
LEADS = {"إن": ("", "", ""), "وإن": ("و@", "و@", "WAW@"), "فإن": ("ف@", "ف@", "FA@")}
# The v4 tables use different root-field keys for the heavy particle by spelling.
HEAVY = {"إن": "إنّ", "وإن": "إن", "فإن": "ان"}
HOSTS = {
    "COND": ("إِنْ", "ان", "hrfsrt"),
    "NEG": ("إِنْ", "ان", "hrfnaf"),
    "LIGHT": ("إِنْ", "إنّ", "hrfinna"),
}
FORMS = {"ACC":"inna.heavy", "COND":"in.conditional", "NEG":"in.negative", "LIGHT":"in.lightened"}
SOURCES = {"ACC":"native", "COND":"native", "NEG":"supplement", "LIGHT":"supplement"}
REASONS = {
    "heavy": "The doubled nūn identifies إِنَّ introducing its subject and predicate.",
    "vowel": "The vocalized word begins with kasra and has a doubled nūn despite the comparison lemma.",
    "condition": "إِنْ introduces a condition whose consequence is stated or understood from the context.",
    "nominal": "A nominal precedes the overt verb in the condition. The noun alone does not establish إِنَّ.",
    "split": "ما reinforces the condition. The source writes the two particles separately.",
    "elliptic": "On the conditional reading the preceding clause supplies the sense of the omitted result.",
    "son": "The clause beginning فَأَنَا supplies the result of the hypothetical condition.",
    "except": "Negation with إِنْ and restriction with إِلَّا belong to the same construction.",
    "know": "إِنْ أَدْرِي denies knowledge of what follows.",
    "min": "The indefinite expression with مِنْ occurs in the scope of negation.",
    "enable": "The relative clause contrasts what they were given with what you were not given.",
    "denial": "The reading لِتَزُولَ supports a negated كَانَ with لام الجحود.",
    "lamma": "With the doubled mīm, لَمَّا has the restrictive sense of إِلَّا after negative إِنْ.",
    "light": "The distinguishing lām in the predicate of كَانَ identifies إِنْ المخففة من الثقيلة.",
    "almost": "The distinguishing lām in the complement of كَادَ marks lightened إِنْ.",
    "object": "The distinguishing lām introduces the second object of a verb of judgment.",
    "dual": "With lightened إِنْ, هَذَانِ is nominative and the distinguishing lām marks لَسَاحِرَانِ.",
}


def digest(value):
    return l02.digest(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode())


def triple(surface, role):
    if surface not in LEADS or role not in FORMS:
        return None
    host = ("إِنَّ", HEAVY[surface], "hrfinna") if role == "ACC" else HOSTS[role]
    return tuple(p+h for p, h in zip(LEADS[surface], host))


def review(folder):
    raw = (folder / "l028-review.json").read_bytes()
    l02.require(l02.digest(raw) == LEDGER_SHA, "Unexpected editorial ledger")
    ledger = json.loads(raw)
    l02.require(ledger["work"] == MUSHAF, "Unexpected source")
    by_id, refs = {}, set()
    for n, x, ref, initial, role, reason, alternative in ledger["readings"]:
        l02.require(type(n) is int and n > 0 and n not in by_id and ref not in refs and
                    x in LEADS and initial in {"ACC","COND","NEG","CERT"} and role in FORMS and reason in REASONS and
                    (not alternative or alternative in {*FORMS,"EXTRA"} and alternative != role), "Invalid decision")
        by_id[n] = (x, ref, initial, role, reason, alternative)
        refs.add(ref)
    l02.require(len(by_id) == 1388 and Counter(v[3] for v in by_id.values()) ==
                {"ACC":761, "COND":486, "NEG":117, "LIGHT":24}, "Incomplete Muṣḥaf ledger")
    return by_id


def passages(site, work):
    for start in range(0, work["passage_count"], 32):
        chunk = site / "data" / work["id"] / (str(start) + ".json.gz")
        yield from json.loads(gzip.decompress(chunk.read_bytes()))


def index_verse(index, words, first):
    if len(words) >= MIN_WORDS and any(x in LEADS for x in words):
        index[words[:5]].append((words, first))


def align(words, index):
    """Match complete token sequences, retaining all possible source ordinals."""
    result = defaultdict(set)
    for start in range(len(words) - MIN_WORDS + 1):
        for verse, offset in index.get(words[start:start+5], ()):
            if words[start:start+len(verse)] != verse:
                continue
            for j, x in enumerate(verse):
                if x in LEADS:
                    result[start+j].add(offset+j)
    return result


def decide(surface, before, pool, refs, ledger):
    if surface not in LEADS or not refs:
        return None
    roles = set()
    for src in refs:
        l02.require(src in ledger and ledger[src][0] == surface, "Source spelling mismatch")
        roles.add(ledger[src][3])
    l02.require(len(roles) == 1, "Conflicting verse matches")
    role = roles.pop()
    allowed = {triple(surface, "ACC"), triple(surface, "COND")}
    if surface == "وإن":
        allowed.add(("و@إِن", "و@إن", "WAW@hrfsrt"))
    if surface == "إن" and set(refs) in ({7430}, {69550}):
        allowed.add(("إِنْ", "ان", "hrfjzm"))
    l02.require(before in allowed and before in pool, "Unexpected earlier reading")
    target = triple(surface, role)
    # Preserve the shorter, already conditional native spelling of وَإِنْ.
    if role == "COND" and before[2].split("@")[-1] == "hrfsrt":
        target = before
    l02.require(pool.count(target) == int(SOURCES[role] == "native"), "Candidate pool mismatch")
    return role, target


def init_worker(ledger, index):
    global decisions, anchors
    decisions, anchors = ledger, index


def scan(job):
    site, work, entry, paired, blocked = job
    wid = work["id"]
    name = wid + ".json.gz"
    l02.require(entry["file"] == name and paired["url"] == "./analysis-candidates-v4/" + name, wid)
    selected = l02.read_gz(site / "analysis-v4-phase1" / name, entry["sha256"])
    l02.check_base(wid, selected, work)
    native = l02.read_gz(site / "analysis-candidates-v4" / name, paired["candidate_sha256"])
    for field in ("source_sha256", "token_count"):
        l02.require(entry[field] == paired[field] == work[field] == native["work"][field], wid)
    l02.require(native["work"]["id"] == wid and len(native["tokens"]) == work["token_count"], wid)
    st, nt = selected["analysis_table"], native["analysis_table"]
    n, screened = 0, 0
    applied, offsets = [], []
    stats = Counter()
    seen = set()
    for passage in passages(site, work):
        tokens = passage["tokens"]
        words = tuple(x for _, x in tokens)
        possible = [j for j, x in enumerate(words) if x in LEADS]
        screened += len(possible)
        if wid == MUSHAF:
            aligned = {j: {tokens[j][0]} for j in possible}
        else:
            aligned = align(words, anchors) if possible else {}
        for j, (ordinal, surface) in enumerate(tokens):
            pi, _, old = native["tokens"][n]
            si = selected["selected"][n]
            n += 1
            l02.require(ordinal == n and (st[si] if si >= 0 else None) ==
                        (nt[old] if old >= 0 else None), wid)
            if j not in aligned:
                continue
            l02.require(n not in blocked and 0 <= pi < len(native["candidate_pools"]), wid)
            indexes = native["candidate_pools"][pi]
            l02.require(old in indexes, wid)
            before = l02.reading(st, si)
            pool = [l02.reading(nt, i) for i in indexes]
            refs = sorted(aligned[j])
            role, target = decide(surface, before, pool, refs, decisions)
            stats["checked"] += 1
            if wid != MUSHAF:
                offsets.append([wid, n, passage["passage"]["index"], surface, refs])
            elif n in decisions:
                seen.add(n)
            if before == target:
                stats["preserved"] += 1
                continue
            applied.append((n, surface, before, target, FORMS[role], SOURCES[role], refs))
    l02.require(n == work["token_count"], wid)
    if wid == MUSHAF:
        l02.require(seen == decisions.keys() and screened == 1388
                    and len(applied) == 441, "Incomplete Muṣḥaf audit")
    stats["screened"] = screened
    return wid, applied, offsets, stats


def combine(parent, ledger, scans):
    patch = json.loads(parent)
    l02.require(l02.digest(parent) == PRIOR and patch["version"] == "4.0-phase1+L02.7", "Wrong parent")
    stats = Counter(changed=0, changed_works=0, filled=0, native=0, supplement=0)
    codes, matches, offsets, seen = {}, {}, [], set()
    for wid, applied, evidence, totals in scans:
        l02.require(wid not in seen, "Duplicate work")
        seen.add(wid)
        offsets.extend(evidence)
        stats.update(totals)
        if not applied:
            continue
        stats["changed_works"] += 1
        stats["mushaf" if wid == MUSHAF else "verse_matches"] += len(applied)
        groups = defaultdict(list)
        for n, surface, before, target, form, origin, refs in applied:
            if wid != MUSHAF:
                matches.setdefault(wid, {})[n] = refs
            basis = "Muṣḥaf editorial alignment" if wid == MUSHAF else "Exact full-verse alignment"
            key = (surface, before, target, form, origin, basis)
            if key not in codes:
                codes[key] = len(patch["changes"])
                patch["changes"].append(dict(layer="L02.8", **dict(zip(
                    ("surface","before","after","form","origin","basis"), key))))
            groups[codes[key]].append(n)
            stats[origin] += 1
            stats["changed"] += 1
            stats[form] += 1
        patch["works"].setdefault(wid, []).extend([k, ns] for k, ns in groups.items())
    l02.require(digest(sorted(offsets)) == MATCH_SHA, "Full-verse evidence changed")
    l02.require(len(seen) == 333 and stats["screened"] == 183395 and stats["checked"] == 2765
                and stats["changed"] == stats["mushaf"] + stats["verse_matches"] == 838
                and stats["changed_works"] == 80 and stats["native"] == 592 and stats["supplement"] == 246
                and stats["preserved"] + stats["changed"] == stats["checked"], "Incomplete review")
    for field in ("checked","changed","native","supplement","filled"):
        patch["totals"][field] += stats[field]
    patch["totals"]["changed_works"] = len(patch["works"])
    patch["totals"]["context"] += stats["changed"]
    patch.update(version=VERSION, parent_patch_sha256=PRIOR, inna_totals=dict(stats),
                 inna_review=ledger, inna_reasons=REASONS, inna_verses=matches)
    return patch


def build(site, dest):
    folder = site / "analysis-v4-phase1"
    parent = (folder / "l02-v7.json").read_bytes()
    l02.require(l02.digest(parent) == PRIOR, "Unexpected prior patch")
    previous = json.loads(parent)["works"]
    ledger = review(folder)
    cat = json.loads((site / "catalogue.json").read_bytes())
    published = json.loads((folder / "manifest.json").read_bytes())
    paired = json.loads((site / "candidates-v4-manifest.json").read_bytes())
    entries = published["works"]
    works = {w["id"]:w for w in cat["works"]}
    l02.require(cat["chunk_size"] == 32 and
                published["archive_sha256"] == paired["selected_release_sha256"] == l02.BASE_ZIP
                and published["engine_revision"] == paired["engine_revision"] == l02.REVISION
                and published["version"] == paired["version"] == l02.BASE and
                len(entries) == 333 and entries.keys() == paired["works"].keys(), "Release mismatch")
    l02.require(works[MUSHAF]["source_sha256"] == SOURCE_SHA, "Unexpected Muṣḥaf source")
    index = defaultdict(list)
    source = [[p["passage"]["index"], p["tokens"]] for p in passages(site, works[MUSHAF])]
    l02.require(digest(source) == TEXT_SHA, "Muṣḥaf sequence or passage boundaries changed")
    for _, tokens in source:
        if tokens:
            index_verse(index, tuple(x for _,x in tokens), tokens[0][0])
    jobs = [(site, works[wid], entry, paired["works"][wid],
             {n for _, ns in previous.get(wid, []) for n in ns}) for wid,entry in entries.items()]
    with ProcessPoolExecutor(max_workers=4, initializer=init_worker, initargs=(ledger, dict(index))) as executor:
        patch = combine(parent, ledger, executor.map(scan, jobs))
    with dest.open("xb") as out:
        out.write(l02.encode(patch))
    print(VERSION, patch["inna_totals"], patch["totals"], l02.digest(l02.encode(patch)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    build(args.site, args.output)

