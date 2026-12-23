"""Build the cumulative L02.14 selection patch from a pinned, occurrence-level review of جاء.

From a full v4 site checkout, run python l0214.py SITE NEW_FILE.
The ledger fixes all 278 Muṣḥaf positions. Outside the Muṣḥaf only complete
verses of eight or more tokens can support a change.
No spelling is substituted throughout the text. No candidate pool is rewritten.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import gzip
import json
from pathlib import Path
import l02

VERSION = "4.0-phase1+L02.14"
PRIOR = "cfdd693cac2729410b7a24d2f76db4c566c6c3ff27e5c7cbdb22b94a161b0728"
MUSHAF = "openiti_7aa5668ae4b76417864ba51f"
SOURCE_SHA = "1cc5a75239875040b644a6a3be7ce9edc22ceb894cb2fa4729ef2641a337c913"
LEDGER_SHA = "7971174593ee85a02bfa5b5f2e369fd68f5b492efb79ffc92842d2c016378985"
TEXT_SHA = "a2931a81f2070557803516c72e6eea1224760f0b97113414707f0d2e85a44483"


def review(folder):
    raw = (folder / "l0214-review.json").read_bytes()
    l02.require(l02.digest(raw) == LEDGER_SHA, "Unexpected L02.14 ledger")
    d = json.loads(raw)
    l02.require(d["work"] == MUSHAF and len(d["positions"]) == 278
                and len({r[1] for r in d["positions"].values()}) == 278, "Missing source positions")
    for x, before, after, status, role in d["rules"]:
        l02.require(status in ("prior","retain","native","supplement") and
                    (before == after) == (status in ("prior","retain")), "Invalid decision")
        l02.require(role in d["labels"] and role in d["reasons"] and
                    len(after) == 3 and len({s.count("@") for s in after}) == 1, x)
        tag = {"IV":"f3l04", "PASS":"f3l01pas"}.get(role,"f3l01")
        l02.require(tag in after[2].split("@") and set(after[1].split("@")) & {"جيأ","جيء"}
                    and after[2].count("DMT") <= 1, x)
        if x == "جاءكم":
            l02.require(after == ["جَاءَ@كم","جيأ@كم","f3l01@DMT"], x)
    l02.require(len(d["verses"]) == 40 and sum(map(len,d["verses"].values())) == 185,
                "Unexpected parallel passages")
    return d


def passages(site, work):
    for start in range(0, work["passage_count"], 32):
        chunk = site / "data" / work["id"] / (str(start) + ".json.gz")
        yield from json.loads(gzip.decompress(chunk.read_bytes()))


MIN_WORDS = 8
BARE = {"جاء","وجاء","فجاء"}


def anchor_index(source, ledger):
    """Match complete token sequences in a single passage, preserving source ordinals."""
    entries = ledger["positions"]
    index = defaultdict(list)
    for _, tokens in source:
        if len(tokens) < MIN_WORDS:
            continue
        hits = [(j, n) for j,(n,x) in enumerate(tokens) if str(n) in entries and x not in BARE]
        if hits:
            words = tuple(x for _, x in tokens)
            index[words[:5]].append((words,hits))
    return dict(index)


def align(tokens, index):
    words = tuple(x for n,x in tokens)
    found = defaultdict(set)
    for j in range(len(words) - MIN_WORDS + 1):
        for verse, hits in index.get(words[j:j+5], ()):
            if verse == words[j:j+len(verse)]:
                for offset, ordinal in hits:
                    found[tokens[j+offset][0]].add(ordinal)
    return {str(n): sorted(refs) for n,refs in found.items()}


def init_worker(ledger, index):
    global decisions, anchors, surfaces, links, source_codes
    decisions = ledger["rules"]
    anchors = index
    surfaces = {row[0] for row in decisions} - BARE
    links = ledger["verses"]
    source_codes = {n:k for k,ns in ledger["groups"][MUSHAF] for n in ns}


def scan(job):
    site, work, entry, paired, previous, groups = job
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

    wanted = {}
    for code, positions in groups:
        for pos in positions:
            l02.require(pos not in wanted and 1 <= pos <= work["token_count"], wid)
            wanted[pos] = code
    n = 0
    stats, matched, changes = Counter(), {}, []
    for passage in passages(site, work):
        tokens = passage["tokens"]
        if wid != MUSHAF and any(x in surfaces for _,x in tokens):
            matched.update(align(tokens, anchors))
        for ordinal, surface in tokens:
            pi, _, old = native["tokens"][n]
            si = selected["selected"][n]
            n += 1
            if ordinal != n or (st[si] if si >= 0 else None) != (nt[old] if old >= 0 else None):
                raise ValueError(f"{wid} source divergence at {n}")
            if n not in wanted:
                continue
            code = wanted.pop(n)
            x, before, after, status, role = decisions[code]
            refs = [n] if wid == MUSHAF else matched.get(str(n), [])
            l02.require(refs and all(source_codes[r] == code for r in refs), f"{wid} {n} verse")
            l02.require(x == surface and (n in previous) == (status == "prior"), f"{wid} {n} {x}")
            primary = st[si] if si >= 0 else None
            if status == "prior":
                prior = previous[n]
                l02.require(prior["layer"] == "L02.12" and prior["surface"] == x == "جاءهم"
                            and prior["before"] == primary, "Unexpected predecessor")
                primary = prior["after"]
            l02.require(primary == before, f"{wid} {n} prior")
            stats[status] += 1
            if status == "prior":
                continue
            stats["checked"] += 1
            indexes = native["candidate_pools"][pi] if pi >= 0 else []
            pool = [nt[k] for k in indexes]
            l02.require((old in indexes and before is not None) or
                        (old == -1 and before is None), f"{wid} {n} candidates")
            l02.require((after in pool) == (status != "supplement"), f"{wid} {n} origin")
            if status == "retain":
                continue
            stats["changed"] += 1
            stats["filled"] += int(primary is None)
            stats["mushaf" if wid == MUSHAF else "verse_matches"] += 1
            changes.append((code,n))
    l02.require(not wanted and n == work["token_count"], wid)
    l02.require(matched == links.get(wid, {}), f"Complete verse mismatch {wid}")
    return wid, changes, stats


def combine(parent, ledger, scans):
    patch = json.loads(parent)
    l02.require(l02.digest(parent) == PRIOR and patch["version"] == "4.0-phase1+L02.13", "Wrong parent")
    stats, seen, codes = Counter(), set(), {}
    for wid, changes, counts in scans:
        l02.require(wid not in seen, "Duplicate work")
        seen.add(wid)
        stats.update(counts)
        if not changes:
            continue
        stats["changed_works"] += 1
        groups = defaultdict(list)
        for code, n in changes:
            x, before, after, origin, role = ledger["rules"][code]
            key = code, wid == MUSHAF
            if key not in codes:
                codes[key] = len(patch["changes"])
                basis = "Muṣḥaf editorial alignment" if wid == MUSHAF else "Exact full-verse alignment"
                patch["changes"].append(dict(layer="L02.14", surface=x, before=before, after=after,
                    form=f"jaa.{role}.{code}", origin=origin, basis=basis))
            groups[codes[key]].append(n)
        patch["works"].setdefault(wid, []).extend([k,ns] for k,ns in groups.items())
    l02.require(len(seen) == 333 and stats == dict(
        native=96, supplement=94, filled=18, changed=190, changed_works=28, checked=400,
        mushaf=77, verse_matches=113, prior=63, retain=210), f"Review mismatch {stats}")
    for field in ("checked","changed","native","supplement","filled"):
        patch["totals"][field] += stats[field]
    patch["totals"]["changed_works"] = len(patch["works"])
    patch["totals"]["context"] += stats["changed"]
    protected, retained = [], {}
    for code, ns in ledger["groups"][MUSHAF]:
        x, before, target, status, role = ledger["rules"][code]
        for n in ns:
            row = ledger["positions"][str(n)]
            l02.require(row[0] == x and row[2:5] == ["V",role,role], "Inconsistent source evidence")
            if status == "prior":
                protected.append(n)
            if status == "retain":
                retained[str(n)] = before
    l02.require(len(protected) == 41 and len(retained) == 160, "Incomplete Muṣḥaf review")
    patch.update(version=VERSION, parent_patch_sha256=PRIOR, jaa_totals=dict(stats),
                 jaa_review=ledger["positions"], jaa_reasons=ledger["reasons"], jaa_labels=ledger["labels"],
                 jaa_retained=retained, jaa_protected=sorted(protected), jaa_verses=ledger["verses"])
    return patch


def build(site, dest):
    folder = site / "analysis-v4-phase1"
    parent = (folder / "l02-v13.json").read_bytes()
    l02.require(l02.digest(parent) == PRIOR, "Unexpected prior patch")
    previous = json.loads(parent)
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

    source = [[p["passage"]["index"],p["tokens"]] for p in passages(site, works[MUSHAF])]
    l02.require(l02.digest(json.dumps(source, ensure_ascii=False, separators=(",",":")).encode()) == TEXT_SHA, "Muṣḥaf sequence or passage boundaries changed")
    jobs = []
    for wid, entry in entries.items():
        prior = {n: previous["changes"][k] for k,ns in previous["works"].get(wid,[]) for n in ns}
        jobs.append((site, works[wid], entry, paired["works"][wid], prior, ledger["groups"].get(wid,[])))
    index = anchor_index(source, ledger)
    with ProcessPoolExecutor(max_workers=4, initializer=init_worker, initargs=(ledger,index)) as workers:
        patch = combine(parent, ledger, workers.map(scan, jobs))
    with dest.open("xb") as out:
        out.write(l02.encode(patch))
    print(VERSION, patch["jaa_totals"], patch["totals"], l02.digest(l02.encode(patch)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    build(args.site, args.output)
