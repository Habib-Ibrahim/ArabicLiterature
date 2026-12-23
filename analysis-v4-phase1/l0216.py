"""Rebuild the Muṣḥaf-only L02.16 release with python l0216.py SITE NEW_FILE."""
import argparse
from collections import Counter, defaultdict
import gzip
import json
from pathlib import Path
import l02

PRIOR = "519c47fe960033fee3dad53b0ca061422cfe79418bb7c7e809a680939d820f9c"
LEDGER_SHA = "c2caff86e46dfb3482f9eb36c68df2229be9a7518ff5882719efa68eac1baa8b"
VERSION = "4.0-phase1+L02.16"
Q = "openiti_7aa5668ae4b76417864ba51f"
SOURCE = "1cc5a75239875040b644a6a3be7ce9edc22ceb894cb2fa4729ef2641a337c913"
TEXT = "a2931a81f2070557803516c72e6eea1224760f0b97113414707f0d2e85a44483"


def review(folder):
    raw = (folder/"l0216-review.json").read_bytes()
    l02.require(l02.digest(raw) == LEDGER_SHA, "Unexpected L02.16 ledger")
    d = json.loads(raw)
    l02.require(d["work"] == Q and d["source"] == SOURCE, "Source mismatch")
    l02.require(len(d["positions"]) == 624 and len(d["open"]) == 166 and
                d["positions"].keys().isdisjoint(d["open"]), "Scope mismatch")
    l02.require(Counter(r[2] for r in d["open"].values()) == {
        "Inventory choice":132,"Special category":30,"Interpretation":2,"Convention":2
    }, "Open decisions")
    l02.require(len(d["rules"]) == 42 and
                {v[0] for v in d["positions"].values()} == set(range(42)), "Unknown rule")
    for x, before, after, origin, slot, label, note in d["rules"]:
        l02.require(len(after)==3 and len({s.count("@")for s in after})==1 and label and note, x)
        l02.require(origin == ("native" if slot else "supplement") and before != after, x)
    return d


def combine(parent, d):
    l02.require(l02.digest(parent)==PRIOR, "Expected the L02.15 parent")
    patch = json.loads(parent)
    old = {n for _, ns in patch["works"][Q] for n in ns}
    for group in ("man","inna","la","idh","ten","ranks","batch","jaa"):
        old.update(map(int, patch[group+"_review"]))
    l02.require(len(old) == 10692 and old.isdisjoint(map(int,d["positions"])) and
                old.isdisjoint(map(int,d["open"])), "Previous review conflict")
    by_rule = defaultdict(list)
    refs, labels, reasons, stats = {}, {}, {}, Counter()
    for no, (k, ref, pos, passage, word) in d["positions"].items():
        n = int(no)
        x, before, target, origin, slot, label, note = d["rules"][k]
        l02.require(1<=n<=77797 and n not in old and passage>=0 and word>=1, x)
        old.add(n)
        role = "mu."+str(k)
        refs[no] = [ref,pos]
        labels[role], reasons[role] = label,note
        stats[origin] += 1
        stats["filled"] += before is None
        by_rule[k].append(n)
    l02.require(stats==dict(native=284,supplement=340,filled=16), "Unexpected totals")
    for k,(x,before,target,origin,slot,label,note) in enumerate(d["rules"]):
        patch["works"][Q].append([len(patch["changes"]),by_rule[k]])
        patch["changes"].append(dict(layer="L02.16",surface=x,before=before,after=target,
                                     form="mu."+str(k),origin=origin,basis="Muṣḥaf review"))
    stats.update(checked=790,changed=624,changed_works=1,open=166,context=624)
    for field in ("checked","changed","native","supplement","filled","context"):
        patch["totals"][field] += stats[field]
    patch.update(version=VERSION,parent_patch_sha256=PRIOR,mu_totals=dict(stats),
                 mu_refs=refs,mu_labels=labels,mu_reasons=reasons,mu_open=d["open"])
    return patch


def build(site, dest):
    folder=site/"analysis-v4-phase1"
    d = review(folder)
    patch = combine((folder/"l02-v15.json").read_bytes(),d)
    entry=json.loads((folder/"manifest.json").read_bytes())["works"][Q]
    paired=json.loads((site/"candidates-v4-manifest.json").read_bytes())["works"][Q]
    name=Q+".json.gz"
    sel=l02.read_gz(folder/name,entry["sha256"])
    nat=l02.read_gz(site/"analysis-candidates-v4"/name,paired["candidate_sha256"])
    l02.check_base(Q,sel,entry)
    l02.require(nat["work"]["id"]==Q and sel["source_sha256"]==nat["work"]["source_sha256"]==
                paired["source_sha256"]==SOURCE and len(nat["tokens"])==sel["token_count"]==77797,
                "Unexpected input release")
    items=[]
    for start in range(0,6237,32):
        file=site/"data"/Q/(str(start)+".json.gz")
        items.extend(json.loads(gzip.decompress(file.read_bytes())))
    seq=[[p["passage"]["index"],p["tokens"]] for p in items]
    def digest(obj):
        return l02.digest(json.dumps(obj,ensure_ascii=False,separators=(",",":")).encode())
    l02.require(len(items)==6237 and digest(seq)==TEXT, "Revised source")
    contexts=[]
    for no,(code,ref,tag,p,j) in d["positions"].items():
        n=int(no)
        x,before,after,origin,slot,*_=d["rules"][code]
        tokens=seq[p][1]
        l02.require(tokens[j-1]==[n,x], "Ordinal mismatch")
        context=" ".join("‹"+v+"›" if a==n else v for a,v in tokens[max(0,j-6):j+5])
        contexts.append([n,context])
        si=sel["selected"][n-1]
        pi,_,ci=nat["tokens"][n-1]
        options=[nat["analysis_table"][k]for k in nat["candidate_pools"][pi]]
        l02.require((sel["analysis_table"][si]if si>=0 else None)==before==
                    (nat["analysis_table"][ci]if ci>=0 else None), "Unexpected baseline")
        l02.require(options[slot-1]==after if slot else after not in options,"Candidate provenance")
    l02.require(digest(contexts)==d["context_sha256"],"Context drift")
    with dest.open("xb")as f:
        f.write(l02.encode(patch))
    print(VERSION,patch["mu_totals"],patch["totals"],l02.digest(l02.encode(patch)))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site",type=Path)
    cli.add_argument("output",type=Path)
    args=cli.parse_args()
    build(args.site,args.output)
