"""Rebuild L02.15 with python l0215.py SITE_ROOT NEW_FILE. Requires Python 3.10+.

Select the positional, context-checked perfect of جاء with the object كم.
The retained readings and the Muṣḥaf remain on the L02.14 baseline.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import gzip
import json
from pathlib import Path
import l02

PRIOR = "a5118d67e3efbbac4de1dad219d836558459cb94221266485dc2ba53fa8f815d"
LEDGER_SHA = "24a0808267c3f66e5aa78fa61bf7a9485c9df6cf51d65c7e50a8b9f755c636bc"
VERSION = "4.0-phase1+L02.15"
Q = "openiti_7aa5668ae4b76417864ba51f"
REASONS = {
    "excerpt":"The passage shares a sequence of words with the Muṣḥaf. The local construction supports the same perfect verb and object.",
    "qad":"The preceding قَدْ introduces the perfect verb. The object كم is attached to جاء.",
    "clause":"The conditional or temporal construction takes a verbal clause. The object is كم.",
    "question":"The question asks whether someone or something has come to the addressees. The object is كم.",
    "link":"The preceding expression introduces a clause with جاء and the pronominal object كم.",
    "event":"The passage describes someone or something reaching the addressees. The object كم is attached to the perfect جاء."
}


def transition(code):
    l02.require(type(code) is int and 0 <= code < 3, "Unknown prefix")
    prefix, tag = [("", ""), ("و@", "WAW@"), ("ف@", "FA@")][code]
    x = prefix[:1] + "جاءكم"
    root = prefix + "جيأ@كم"
    return [x, [prefix+"جَاءٍ@كم", root, tag+"adj1act@DMT"],
            [prefix+"جَاءَ@كم", root, tag+"f3l01@DMT"], "native"]


def review(folder):
    raw = (folder/"l0215-review.json").read_bytes()
    l02.require(l02.digest(raw) == LEDGER_SHA, "Unrecognised L02.15 ledger")
    d = json.loads(raw)
    groups = d["groups"]
    l02.require(len(groups) == 76 and Q not in groups, "Invalid scope")
    codes, reasons = Counter(), Counter()
    for wid, rows in groups.items():
        prev = 0
        for n, p, k, reason, size, refs in rows:
            l02.require(n > prev and p >= 0 and reason in REASONS, wid)
            l02.require((reason == "excerpt" and size >= 5 and len(refs) > 0) or
                        (reason != "excerpt" and size == 0 and not refs), wid)
            prev = n
            codes[k] += 1
            reasons[reason] += 1
    l02.require(codes == {0:470, 1:15, 2:1} and reasons["excerpt"] == 186, "Coverage mismatch")
    return d


def passages(site, wid, blocks):
    for start in sorted(blocks):
        path = site/"data"/wid/(str(start)+".json.gz")
        yield from json.loads(gzip.decompress(path.read_bytes()))


def index_verses(site, patch, book):
    result = {}
    for p in passages(site, Q, range(0, book["passage_count"], 32)):
        tokens = p["tokens"]
        for j, (n, x) in enumerate(tokens):
            if x in ("جاءكم", "وجاءكم"):
                row = patch["jaa_review"][str(n)]
                l02.require(row[0] == x and row[2:4] == ["V","OBJ"], "Unexpected anchor")
                result[n] = (j, [v for _, v in tokens])
    l02.require(len(result) == 26, "Expected 26 Muṣḥaf anchors")
    return result


def parallels(words, j, anchors):
    scores = []
    for n, (pos, verse) in anchors.items():
        if verse[pos] != words[j]:
            continue
        a, b = 0, 1
        while a < min(j, pos) and words[j-a-1] == verse[pos-a-1]:
            a += 1
        while b < min(len(words)-j, len(verse)-pos) and words[j+b] == verse[pos+b]:
            b += 1
        if a+b >= 5:
            scores.append((a+b, n))
    best = max(scores, default=(0,0))[0]
    return best, sorted(n for length, n in scores if length == best)


def scan(job):
    site, w, base, pair, rows, anchors = job
    wid = w["id"]
    name = wid+".json.gz"
    l02.require(base["file"] == name and pair["url"] == "./analysis-candidates-v4/"+name, wid)
    sel = l02.read_gz(site/"analysis-v4-phase1"/name, base["sha256"])
    l02.check_base(wid, sel, w)
    nat = l02.read_gz(site/"analysis-candidates-v4"/name, pair["candidate_sha256"])
    for k in ("source_sha256","token_count"):
        l02.require(w[k] == nat["work"][k] == base[k] == pair[k], wid)
    l02.require(wid == nat["work"]["id"] and len(nat["tokens"]) == w["token_count"], wid)
    todo = {n:(p, k, why, size, refs) for n,p,k,why,size,refs in rows}
    contexts = []
    for item in passages(site, wid, {p//32*32 for _,p,*_ in rows}):
        tokens = item["tokens"]
        for j, (n,x) in enumerate(tokens):
            if n not in todo:
                continue
            p, k, why, size, refs = todo.pop(n)
            exact, old, target, _ = transition(k)
            l02.require(item["passage"]["index"] == p and x == exact and n > 0, wid)
            si = sel["selected"][n-1]
            pi, _, ni = nat["tokens"][n-1]
            l02.require(min(pi, si, ni) >= 0 and
                        sel["analysis_table"][si] == nat["analysis_table"][ni] == old, wid)
            pool = [nat["analysis_table"][a] for a in nat["candidate_pools"][pi]]
            l02.require(old in pool and len(pool) == (3 if k == 0 else 7)
                        and pool[1] == target and pool.count(target) == 1, wid)
            words = [v for _,v in tokens]
            l02.require(parallels(words,j,anchors) == (size, sorted(refs)), wid)
            window = words[max(j-9,0):j] + ["‹"+x+"›"] + words[j+1:j+10]
            contexts.append([wid,n," ".join(window)])
    l02.require(not todo, "Positions missing from "+wid)
    return contexts


def combine(parent, ledger):
    l02.require(l02.digest(parent) == PRIOR, "Unexpected L02.14 patch")
    patch = json.loads(parent)
    start = len(patch["changes"])
    for k in range(3):
        x, old, target, origin = transition(k)
        patch["changes"].append(dict(layer="L02.15", surface=x, before=old, after=target,
                                      form="kum."+str(k), origin=origin, basis="Reviewed perfect with object كم"))
    evidence = {}
    for wid, rows in ledger["groups"].items():
        existing = {n for _, ns in patch["works"][wid] for n in ns}
        existing.update(map(int, patch["jaa_verses"].get(wid, {})))
        by_code = defaultdict(list)
        evidence[wid] = {}
        for n, p, code, reason, size, refs in rows:
            l02.require(n not in existing and wid != Q, "Overlapping position")
            existing.add(n)
            by_code[code].append(n)
            evidence[wid][str(n)] = [size, refs] if refs else reason
        patch["works"][wid].extend([start+k, ns] for k,ns in sorted(by_code.items()))
    for field in ("checked","changed","native","context"):
        patch["totals"][field] += 486
    patch.update(version=VERSION, parent_patch_sha256=PRIOR,
                 kum_totals=dict(checked=486,changed=486,changed_works=76,native=486,
                                 supplement=0,filled=0,excerpts=186,other=300),
                 kum_evidence=evidence, kum_reasons=REASONS)
    return patch


def build(site, dest):
    folder = site/"analysis-v4-phase1"
    parent = (folder/"l02-v14.json").read_bytes()
    ledger = review(folder)
    patch = combine(parent, ledger)
    cat = json.loads((site/"catalogue.json").read_bytes())
    selected = json.loads((folder/"manifest.json").read_bytes())
    candidates = json.loads((site/"candidates-v4-manifest.json").read_bytes())
    l02.require(cat["chunk_size"] == 32 and
                selected["archive_sha256"] == candidates["selected_release_sha256"] == l02.BASE_ZIP
                and selected["engine_revision"] == candidates["engine_revision"] == l02.REVISION
                and selected["version"] == candidates["version"] == l02.BASE
                and len(selected["works"]) == 333 and
                selected["works"].keys() == candidates["works"].keys(), "Release mismatch")
    works = {w["id"]:w for w in cat["works"]}
    anchors = index_verses(site, patch, works[Q])
    jobs = [(site,works[k],selected["works"][k],candidates["works"][k],rows,anchors)
            for k, rows in ledger["groups"].items()]
    with ProcessPoolExecutor(max_workers=3) as executor:
        contexts = [row for part in executor.map(scan, jobs) for row in part]
    raw = json.dumps(contexts, ensure_ascii=False, separators=(",",":")).encode()
    l02.require(len(contexts) == 486 and l02.digest(raw) == ledger["contexts_sha256"],
                "Unexpected context or order")
    with dest.open("xb") as f:
        f.write(l02.encode(patch))
    print(VERSION, patch["kum_totals"], patch["totals"], l02.digest(l02.encode(patch)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    build(args.site, args.output)
