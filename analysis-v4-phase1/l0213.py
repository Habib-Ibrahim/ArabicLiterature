"""Rebuild L02.13 for ranks 33–34, 37–40 and 42–45 in ArabicLiterature v4 Phase I.

The ledger fixes readings in their source context, including unchanged
selections. Use exact complete verses of eight or more tokens in one
passage for other works. All references at a position must agree.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import gzip
import json
from pathlib import Path
import l02

VERSION = "4.0-phase1+L02.13"
PRIOR = "6b16f3755684c3678126da046eeb7584d4bce830dd28b1a2b865d374b0084e41"
MUSHAF = "openiti_7aa5668ae4b76417864ba51f"
SOURCE_SHA = "1cc5a75239875040b644a6a3be7ce9edc22ceb894cb2fa4729ef2641a337c913"
LEDGER_SHA = "b0dc2f0924225ffbc81875137623a439db2d8aa6e62211157f0bd86a0b494bec"
TEXT_SHA = "a2931a81f2070557803516c72e6eea1224760f0b97113414707f0d2e85a44483"
MATCH_SHA = "12595bbb982b2461dab3adf650eeb40ff4d2f6d02e203317704fc83b923dac09"
MIN_WORDS = 8
LEADS = {'قيل','حق','أوتوا','هدى','آمنا','تكذبان','لمن','اتقوا','وعد','يروا'}

def digest(value):
    return l02.digest(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode())


def review(folder):
    raw = (folder / "l0213-review.json").read_bytes()
    l02.require(l02.digest(raw) == LEDGER_SHA, "Unexpected editorial ledger")
    ledger = json.loads(raw)
    l02.require(ledger["work"] == MUSHAF, "Unexpected source")
    by_id, refs = {}, set()
    for n, x, ref, initial, role, reason, alternative in ledger.pop("readings"):
        code = x + "|" + role
        l02.require(type(n) is int and n > 0 and n not in by_id and ref not in refs and x in LEADS
                    and role in ledger["labels"] and initial and reason in ledger["reasons"]
                    and code in ledger["targets"] and code in ledger["originals"]
                    and ledger["origins"][code] in ("native", "supplement")
                    and (not alternative or alternative in ledger["labels"] and alternative != role),
                    "Invalid decision")
        by_id[n] = (x, ref, initial, role, reason, alternative)
        refs.add(ref)
    l02.require(Counter(r[0] for r in by_id.values()) == {
        "قيل":34, "حق":34, "أوتوا":32, "هدى":38, "آمنا":37,
        "تكذبان":31, "لمن":94, "اتقوا":29, "وعد":38, "يروا":27
    }, "Incomplete Muṣḥaf ledger")
    ledger["positions"] = by_id
    return ledger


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
    l02.require(surface in LEADS and refs, "No source")
    records = set()
    for src in refs:
        row = ledger["positions"].get(src)
        l02.require(row and row[0] == surface, "Source spelling mismatch")
        records.add(row[2:])
    l02.require(len(records) == 1, "Conflicting verse matches")
    _, role, _, _ = records.pop()
    code = surface + "|" + role
    l02.require(list(before) in ledger["originals"][code] and before in pool, "Unexpected earlier reading")
    origin = ledger["origins"][code]
    target = tuple(ledger["targets"][code])
    if list(before) in ledger["retained"].get(code, []):
        l02.require(before == target,
                    "Unexpected retained spelling")
    l02.require(pool.count(target) == int(origin == "native"), "Candidate pool mismatch")
    return role, target, origin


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
            role, target, origin = decide(surface, before, pool, refs, decisions)
            stats["checked"] += 1
            stats[role] += 1
            if wid != MUSHAF:
                offsets.append([wid, n, passage["passage"]["index"], surface, refs])
            elif n in decisions["positions"]:
                seen.add(n)
            if before == target:
                stats["preserved"] += 1
                continue
            applied.append((n, surface, before, target, 'batch.' + role, origin, refs))
    l02.require(n == work["token_count"], wid)
    if wid == MUSHAF:
        l02.require(seen == decisions["positions"].keys() and screened == 394
                    and len(applied) == 315, "Incomplete Muṣḥaf audit")
    stats["screened"] = screened
    return wid, applied, offsets, stats


def combine(parent, ledger, scans):
    patch = json.loads(parent)
    l02.require(l02.digest(parent) == PRIOR and patch["version"] == "4.0-phase1+L02.12", "Wrong parent")
    stats = Counter(changed=0, changed_works=0, filled=0, native=0, supplement=0)
    codes, matches, offsets, seen = {}, {}, [], set()
    for wid, applied, evidence, totals in scans:
        l02.require(wid not in seen, "Duplicate work")
        seen.add(wid)
        offsets.extend(evidence)
        for source_work, ordinal, _, _, refs in evidence:
            l02.require(source_work == wid and wid != MUSHAF, "Unexpected external match")
            matches.setdefault(wid, {})[ordinal] = refs
        stats.update(totals)
        if not applied:
            continue
        stats["changed_works"] += 1
        stats["mushaf" if wid == MUSHAF else "verse_matches"] += len(applied)
        groups = defaultdict(list)
        for n, surface, before, target, form, origin, refs in applied:
            if wid != MUSHAF:
                l02.require(matches[wid][n] == refs, "Missing verse evidence")
            basis = "Muṣḥaf editorial alignment" if wid == MUSHAF else "Exact full-verse alignment"
            key = (surface, before, target, form, origin, basis)
            if key not in codes:
                codes[key] = len(patch["changes"])
                patch["changes"].append(dict(layer="L02.13", **dict(zip(
                    ("surface","before","after","form","origin","basis"), key))))
            groups[codes[key]].append(n)
            stats[origin] += 1
            stats["changed"] += 1
            stats[form] += 1
        patch["works"].setdefault(wid, []).extend([k, ns] for k, ns in groups.items())
    l02.require(digest(sorted(offsets)) == MATCH_SHA, "Full-verse evidence changed")
    l02.require(len(seen) == 333 and stats["screened"] == 27038 and stats["checked"] == 788
                and stats["changed"] == stats["mushaf"] + stats["verse_matches"] == 660
                and stats["changed_works"] == 60 and stats["native"] == 646 and stats["supplement"] == 14
                and len(matches) == 64 and len(offsets) == 394
                and stats["preserved"] + stats["changed"] == stats["checked"], "Incomplete review")
    for field in ("checked","changed","native","supplement","filled"):
        patch["totals"][field] += stats[field]
    patch["totals"]["changed_works"] = len(patch["works"])
    patch["totals"]["context"] += stats["changed"]
    patch.update(version=VERSION, parent_patch_sha256=PRIOR, batch_totals=dict(stats),
                 batch_review=ledger["positions"], batch_reasons=ledger["reasons"], batch_verses=matches,
                 batch_labels=ledger["labels"], batch_retained=ledger["retained"])
    return patch


def build(site, dest):
    folder = site / "analysis-v4-phase1"
    parent = (folder / "l02-v12.json").read_bytes()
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
    print(VERSION, patch["batch_totals"], patch["totals"], l02.digest(l02.encode(patch)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    build(args.site, args.output)
