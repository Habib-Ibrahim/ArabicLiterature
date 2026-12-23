"""Rebuild L02.9 for لا، ولا، فلا in ArabicLiterature v4 Phase I.

The source ledger distinguishes the syntactic function of لا from the mood
of the next verb. Retained negative selections carry the same contextual
evidence as changes. Other works need an exact, complete verse of at least
eight words in one passage. All alignments at a position must agree.
"""
import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
import gzip
import json
from pathlib import Path
import l02

VERSION = "4.0-phase1+L02.9"
PRIOR = "237a9dea200a550a43fcfb54f3d32f62cf9a15a77d984dacb1cbb38daca62c4c"
MUSHAF = "openiti_7aa5668ae4b76417864ba51f"
SOURCE_SHA = "1cc5a75239875040b644a6a3be7ce9edc22ceb894cb2fa4729ef2641a337c913"
LEDGER_SHA = "76bbbaf0302faf9afcc145375cfdfac58619162cb2d36f8480896569d3d414b3"
TEXT_SHA = "a2931a81f2070557803516c72e6eea1224760f0b97113414707f0d2e85a44483"
MATCH_SHA = "8562c8942ee00317d610c5102a7d9bf8cd874147c30cb4f8ba8b1a688a4cb930"
MIN_WORDS = 8
LEADS = {"لا": ("", "", ""), "ولا": ("و@", "و@", "WAW@"), "فلا": ("ف@", "ف@", "FA@")}
FORMS = {"PRO":"la.prohibitive", "NEG":"la.negative", "JINS":"la.genus", "OATH":"la.oath"}
SOURCES = {"PRO":"supplement", "NEG":"native", "JINS":"native", "OATH":"native"}
REASONS = {
    "negative": "لَا negates the verbal statement without governing the verb as a prohibition.",
    "nominal": "Negation extends to this expression without لَا governing a noun as in لَا رَيْبَ.",
    "genus": "The following indefinite noun is the subject of لَا, which excludes the entire class.",
    "ilah": "إِلٰهَ is the subject of categorical لَا. The following إِلَّا introduces the exception.",
    "hajj": "In this reading the three coordinated nouns each have a separate categorical لَا.",
    "misas": "مِسَاسَ is a verbal noun governed by لَا. The phrase expresses a ban through a nominal construction.",
    "bushra": "بُشْرَى is the subject of categorical لَا. The final alif prevents the fatḥa from appearing.",
    "jaram": "This analysis takes جَرَمَ as the noun of لَا. Another analysis treats جَرَمَ as a verb.",
    "prohibit": "لَا introduces a negative directive and governs the imperfect in the jussive.",
    "direct": "The speaker addresses the listener directly. لَا governs the jussive in a negative directive.",
    "prayer": "The speaker petitions God. The request has the same jussive syntax as a prohibition.",
    "protection": "The indicative nūn drops. The remaining نِ is نون الوقاية before the understood first-person object.",
    "emphatic": "The verb carries نون التوكيد. The directive with لَا has jussive syntax.",
    "dual": "The dual subject is followed by emphatic nūn. The indicative nūn has dropped.",
    "feminine": "The verb with نون النسوة is in the syntactic position of a jussive after prohibitive لَا.",
    "choice": "The negative directive after أَوْ is paired with an imperative to present the two alternatives.",
    "elided": "The verb of mockery is understood from لَا يَسْخَرْ. نِسَاءٌ is the subject of the omitted verb.",
    "doubled": "The final fatḥa on the doubled rāʾ allows assimilation. The prohibition governs a jussive.",
    "address": "The positive command to build the Ark is followed by a negative command addressed to Noah.",
    "explain": "On the explanatory reading of أَنْ, لَا introduces a negative directive.",
    "angel": "The angels address the listeners with reassurance. The two negative directives precede وَأَبْشِرُوا.",
    "ants": "The warning after the command to enter the dwellings is read as a separate prohibition.",
    "retained": "The retained indicative nūn marks a statement. لَا does not govern a jussive here.",
    "indicative": "In the vocalized reading used here, the verb is indicative and لَا is negative.",
    "passive": "The passive تُظْلَمُ retains its final ḍamma. The clause denies that any soul suffers injustice.",
    "count": "تُحْصُوهَا answers the condition إِنْ تَعُدُّوا. The conditional construction accounts for the jussive.",
    "find": "تَجِدُوا continues the preceding أَنْ clause after ثُمَّ. The missing nūn reflects the subjunctive.",
    "joy": "تَفْرَحُوا is coordinated with تَأْسَوْا under لِكَيْلَا. Both verbs are subjunctive.",
    "purpose": "The verb is subjunctive under كَيْ. لَا negates the purpose clause.",
    "result": "The verb belongs to a conditional result. Its jussive follows from the condition.",
    "condition": "مَنْ introduces the condition. لَا negates the condition verb, whose jussive is governed by مَنْ.",
    "pledge": "The women pledge that they will refrain from these acts. The coordinated verbs fall under أَنْ.",
    "covenant": "The covenant conveys an injunction through an indicative clause with the nūn retained.",
    "nominative": "The nominative with nunation rules out the construction of لَا النافية للجنس here.",
    "fear": "خَوْفٌ is nominative in this reading. لَا does not govern it as a categorical negative.",
    "welcome": "مَرْحَبًا retains nunation. The negative formula expresses a wish against the addressee.",
    "repeat": "لَا reinforces the preceding prohibition before a coordinated noun. It governs no additional verb here.",
    "compare": "The comparative continues the preceding enumeration under negation. A categorical analysis is also possible.",
    "warning": "The clause describes the extent of the trial. A prohibitive reading is also attested.",
    "prayerResult": "On this reading فَـ introduces the result of the prayer, with a subjunctive verb.",
    "harm": "On the indicative reading, the clause denies harm to those who are guided.",
    "hearts": "يَكُونُوا is coordinated within the preceding أَنْ clause on the subjunctive reading.",
    "oath": "لَا occurs with أُقْسِمُ. The formula admits readings of rebuttal or emphasis.",
    "rabb": "لَا precedes the oath وَرَبِّكَ and reinforces the negation in its response.",
}


def digest(value):
    return l02.digest(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode())


def triple(surface, role):
    if surface not in LEADS or role not in FORMS:
        return None
    host = ("لَا", "لا", "hrfjzm" if role == "PRO" else "hrfnaf")
    return tuple(p+h for p, h in zip(LEADS[surface], host))


def review(folder):
    raw = (folder / "l029-review.json").read_bytes()
    l02.require(l02.digest(raw) == LEDGER_SHA, "Unexpected editorial ledger")
    ledger = json.loads(raw)
    l02.require(ledger["work"] == MUSHAF, "Unexpected source")
    by_id, refs = {}, set()
    for n, x, ref, initial, role, reason, alternative in ledger["readings"]:
        l02.require(type(n) is int and n > 0 and n not in by_id and ref not in refs and
                    x in LEADS and initial in {"NEG","PRO"} and role in FORMS and reason in REASONS and
                    (not alternative or alternative in {*FORMS,"REBUT"} and alternative != role), "Invalid decision")
        by_id[n] = (x, ref, initial, role, reason, alternative)
        refs.add(ref)
    l02.require(len(by_id) == 1626 and Counter(v[3] for v in by_id.values()) ==
                {"PRO":404, "NEG":1083, "JINS":130, "OATH":9}, "Incomplete Muṣḥaf ledger")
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
    records = set()
    for src in refs:
        l02.require(src in ledger and ledger[src][0] == surface, "Source spelling mismatch")
        records.add(ledger[src][2:])
    l02.require(len(records) == 1, "Conflicting verse matches")
    _, role, _, _ = records.pop()
    normal = triple(surface, "NEG")
    conjunction = surface == "لا" and set(refs) == {35263} and before == ("لاَ","لا","hrfwsl")
    l02.require((before == normal or conjunction) and before in pool, "Unexpected earlier reading")
    target = triple(surface, role)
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
            stats[role] += 1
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
        l02.require(seen == decisions.keys() and screened == 1626
                    and len(applied) == 405, "Incomplete Muṣḥaf audit")
    stats["screened"] = screened
    return wid, applied, offsets, stats


def combine(parent, ledger, scans):
    patch = json.loads(parent)
    l02.require(l02.digest(parent) == PRIOR and patch["version"] == "4.0-phase1+L02.8", "Wrong parent")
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
            elif form == "la.negative":
                l02.require(n == 35263, "Unrecognized conjunction correction")
            basis = "Muṣḥaf editorial alignment" if wid == MUSHAF else "Exact full-verse alignment"
            key = (surface, before, target, form, origin, basis)
            if key not in codes:
                codes[key] = len(patch["changes"])
                patch["changes"].append(dict(layer="L02.9", **dict(zip(
                    ("surface","before","after","form","origin","basis"), key))))
            groups[codes[key]].append(n)
            stats[origin] += 1
            stats["changed"] += 1
            stats[form] += 1
        patch["works"].setdefault(wid, []).extend([k, ns] for k, ns in groups.items())
    l02.require(digest(sorted(offsets)) == MATCH_SHA, "Full-verse evidence changed")
    l02.require(len(seen) == 333 and stats["screened"] == 292572 and stats["checked"] == 3361
                and stats["changed"] == stats["mushaf"] + stats["verse_matches"] == 898
                and stats["changed_works"] == 61 and stats["native"] == 1 and stats["supplement"] == 897
                and len(matches) == 119 and len(offsets) == 1735
                and (stats["PRO"],stats["NEG"],stats["JINS"],stats["OATH"]) == (897,2199,251,14)
                and stats["preserved"] + stats["changed"] == stats["checked"], "Incomplete review")
    for field in ("checked","changed","native","supplement","filled"):
        patch["totals"][field] += stats[field]
    patch["totals"]["changed_works"] = len(patch["works"])
    patch["totals"]["context"] += stats["changed"]
    patch.update(version=VERSION, parent_patch_sha256=PRIOR, la_totals=dict(stats),
                 la_review=ledger, la_reasons=REASONS, la_verses=matches)
    return patch


def build(site, dest):
    folder = site / "analysis-v4-phase1"
    parent = (folder / "l02-v8.json").read_bytes()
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
    print(VERSION, patch["la_totals"], patch["totals"], l02.digest(l02.encode(patch)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    build(args.site, args.output)

