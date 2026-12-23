"""Rebuild L02.7 for من، ومن، فمن in ArabicLiterature v4 Phase I.

The Muṣḥaf ledger assigns a role to the host before clitics are reattached.
Outside it, require a full verse match of at least eight source tokens in
one passage. Multiple alignments at one position must agree. No fallback
to a surface-based guess or a synthetic candidate is permitted.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import gzip
import json
from pathlib import Path
import l02

VERSION = "4.0-phase1+L02.7"
PRIOR = "c6408d1ebe22a404b21525e19876d2c9ab0bea2b0db6ba4634ab70d8ec326d85"
MUSHAF = "openiti_7aa5668ae4b76417864ba51f"
SOURCE_SHA = "1cc5a75239875040b644a6a3be7ce9edc22ceb894cb2fa4729ef2641a337c913"
LEDGER_SHA = "0634bc20cb3d402a7e19699f1684803940fe8a0da786bb4c0a8ecf86e1f26f63"
TEXT_SHA = "a2931a81f2070557803516c72e6eea1224760f0b97113414707f0d2e85a44483"
MATCH_SHA = "b00ed500217ecfefde06256c0f7e05961f9348366512e6b795168759606061c9"
MIN_WORDS = 8
LEADS = {"من": ("", "", ""), "ومن": ("و@", "و@", "WAW@"), "فمن": ("ف@", "ف@", "FA@")}
HOSTS = {
    "REL": ("مَنْ", "من", "ismwsl"),
    "COND": ("مَنْ", "من", "ismshrt"),
    "INTG": ("مَنْ", "من", "ismstfh"),
    "V": ("مَنَّ", "منن", "f3l01"),
}
FORMS = {"REL": "man.relative", "COND": "man.conditional", "INTG": "man.interrogative", "V": "manna.verb"}
REASONS = {
    "relative": "The following clause or phrase identifies the referent of مَنْ.",
    "condition": "The clause introduced by مَنْ states the condition for a result.",
    "direct": "مَنْ asks for the identity of a person or agent.",
    "reported": "مَنْ introduces an embedded question about identity.",
    "degree": "مَنْ opens a rhetorical question with a comparative predicate.",
    "upon": "After عَلَى, مَنْ asks upon whom the devils descend. The next verse gives the answer.",
    "coordinated": "وَمَنْ قَالَ coordinates with the relative in مِمَّنِ افْتَرَى earlier in the verse.",
    "amma": "أَمَّا introduces the contrast. مَنْ heads the relative expression that follows.",
    "verb": "مَنَّ is a perfect verb of root منن. The following divine name is its subject.",
    "partitive": "The opening prepositional phrase is followed by a relative subject introduced by مَنْ.",
    "guide": "فَمَنْ asks who can guide. The second مَنْ introduces the object of يَهْدِي.",
    "object": "The second مَنْ is the relative object of يَهْدِي. Its clause has an understood object pronoun.",
    "subject": "After فَمِنْكُمْ, مَنْ introduces a relative subject. The following يَبْخَلُ is indicative.",
    "result": "Here يَبْخَلْ is jussive and فَإِنَّمَا introduces the result.",
    "imperative": "The imperative with لام الأمر follows the condition مَنْ شَاءَ.",
}


def digest(value):
    return l02.digest(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode())


def triple(surface, role):
    if surface not in LEADS or role not in HOSTS:
        return None
    return tuple(p+h for p, h in zip(LEADS[surface], HOSTS[role]))


def is_prep(surface, before):
    return surface in LEADS and any(
        before == tuple(p+h for p, h in zip(LEADS[surface], (lemma, "من", "hrfgrr")))
        for lemma in ("مِن", "مِنْ"))


def review(folder):
    raw = (folder / "l027-review.json").read_bytes()
    l02.require(l02.digest(raw) == LEDGER_SHA, "Unexpected editorial ledger")
    ledger = json.loads(raw)
    l02.require(ledger["work"] == MUSHAF, "Unexpected source")
    by_id, refs = {}, set()
    for n, x, ref, initial, role, reason, alternative in ledger["readings"]:
        l02.require(type(n) is int and n > 0 and n not in by_id and ref not in refs and
                    x in LEADS and initial in HOSTS and role in HOSTS and reason in REASONS and
                    (not alternative or alternative in HOSTS and alternative != role), "Invalid decision")
        by_id[n] = (x, ref, initial, role, reason, alternative)
        refs.add(ref)
    l02.require(len(by_id) == 721, "Incomplete Muṣḥaf ledger")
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
        if src in ledger:
            l02.require(ledger[src][0] == surface, "Source spelling mismatch")
            roles.add(ledger[src][3])
        else:
            roles.add("P")
    l02.require(len(roles) == 1, "Conflicting verse matches")
    role = roles.pop()
    if role == "P":
        l02.require(is_prep(surface, before), "Unverified preposition")
        return role, before
    target = triple(surface, role)
    l02.require(target is not None and pool.count(target) == 1, "No unique native reading")
    l02.require(before == target or is_prep(surface, before) or
                (surface == "من" and set(refs) == {48638} and before == triple(surface, "REL")),
                "Unexpected earlier reading")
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
            if role == "P":
                stats["prepositions"] += 1
            if before == target:
                stats["preserved"] += 1
                continue
            l02.require(role != "P", wid)
            applied.append((n, surface, before, target, FORMS[role], refs))
    l02.require(n == work["token_count"], wid)
    if wid == MUSHAF:
        l02.require(seen == decisions.keys() and screened == 3195 and stats["prepositions"] == 2474
                    and len(applied) == 708, "Incomplete Muṣḥaf audit")
    stats["screened"] = screened
    return wid, applied, offsets, stats


def combine(parent, ledger, scans):
    patch = json.loads(parent)
    l02.require(l02.digest(parent) == PRIOR and patch["version"] == "4.0-phase1+L02.6", "Wrong parent")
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
        for n, surface, before, target, form, refs in applied:
            if wid != MUSHAF:
                matches.setdefault(wid, {})[n] = refs
            basis = "Muṣḥaf editorial alignment" if wid == MUSHAF else "Exact full-verse alignment"
            key = (surface, before, target, form, "native", basis)
            if key not in codes:
                codes[key] = len(patch["changes"])
                patch["changes"].append(dict(layer="L02.7", **dict(zip(
                    ("surface","before","after","form","origin","basis"), key))))
            groups[codes[key]].append(n)
            stats["native"] += 1
            stats["changed"] += 1
            stats[form] += 1
        patch["works"].setdefault(wid, []).extend([k, ns] for k, ns in groups.items())
    l02.require(digest(sorted(offsets)) == MATCH_SHA, "Full-verse evidence changed")
    l02.require(len(seen) == 333 and stats["screened"] == 603128 and stats["checked"] == 6082
                and stats["changed"] == stats["mushaf"] + stats["verse_matches"] == 1319
                and stats["changed_works"] == 73 and stats["prepositions"] == 4741
                and stats["preserved"] + stats["changed"] == stats["checked"], "Incomplete review")
    for field in ("checked","changed","native","supplement","filled"):
        patch["totals"][field] += stats[field]
    patch["totals"]["changed_works"] = len(patch["works"])
    patch["totals"]["context"] += stats["changed"]
    patch.update(version=VERSION, parent_patch_sha256=PRIOR, man_totals=dict(stats),
                 man_review=ledger, man_reasons=REASONS, man_verses=matches)
    return patch


def build(site, dest):
    folder = site / "analysis-v4-phase1"
    parent = (folder / "l02-v6.json").read_bytes()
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
    print(VERSION, patch["man_totals"], patch["totals"], l02.digest(l02.encode(patch)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    build(args.site, args.output)

