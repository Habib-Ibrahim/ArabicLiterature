"""Rebuild L02.10 for إذ، وإذ، إذا، وإذا، فإذا in ArabicLiterature v4 Phase I.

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

VERSION = "4.0-phase1+L02.10"
PRIOR = "1c7e6be8954946e6ad8b5f974d6a408e30b9c8289e185e288bdd2cfa9cc99622"
MUSHAF = "openiti_7aa5668ae4b76417864ba51f"
SOURCE_SHA = "1cc5a75239875040b644a6a3be7ce9edc22ceb894cb2fa4729ef2641a337c913"
LEDGER_SHA = "f5f431e8655107a1fa9be2dbc6e6c4be907eb0e1314171d042b058f7037d9883"
TEXT_SHA = "a2931a81f2070557803516c72e6eea1224760f0b97113414707f0d2e85a44483"
MATCH_SHA = "2808882c8ac24f36463091d978cf1d917f4373de8cee1c9c931bb301c4a8bafa"
MIN_WORDS = 8
LEADS = {"إذ": ("", "", ""), "وإذ": ("و@", "و@", "WAW@"), "إذا": ("", "", ""),
         "وإذا": ("و@", "و@", "WAW@"), "فإذا": ("ف@", "ف@", "FA@")}
FORMS = {"IDH":"idh.time", "TIME":"idha.time", "COND":"idha.condition",
         "SUR":"idha.sudden", "ANS":"idhan.response"}
HOSTS = {"IDH":("إِذْ", "إذ", "zrfzam"), "TIME":("إِذَا", "إذا", "zrfzam"),
         "COND":("إِذَا", "إذا", "ismshrt"), "SUR":("إِذَا", "إذا", "hrfmufj"),
         "ANS":("إِذًا", "إذا", "hrfjwb")}
REASONS = {
    "occasion": "إِذْ locates the event in time. Its complement gives the circumstances of the surrounding statement.",
    "waw": "The wāw remains separate. إِذْ introduces the occasion being recalled or coordinated with an earlier scene.",
    "recall": "The command to remember takes the time or event introduced by إِذْ as its object.",
    "after": "إِذْ follows بَعْدَ in a genitive construction and identifies the earlier event.",
    "vision": "In وَلَوْ تَرَىٰ إِذْ, the temporal expression places the listener at the scene being described.",
    "scene": "إِذْ sets the scene of judgment or its anticipation. The temporal function does not require past reference here.",
    "detail": "This إِذْ specifies a moment or further detail within the preceding scene.",
    "idhOath": "إِذْ specifies the phase of the night invoked in the oath. The following morning has إِذَا.",
    "cause": "This reading retains the temporal construction. The circumstances also explain the event, allowing a causal reading.",
    "wronged": "On the temporal reading, the wrongdoing becomes manifest on that day. A causal reading takes إِذْ in the sense of بِسَبَبِ ظُلْمِكُمْ.",
    "guidance": "The temporal reading supplies an earlier event from context. A causal reading takes the failure to accept guidance as the reason for the next statement.",
    "condition": "إِذَا sets a time with conditional force. The result depends on the event in its clause. It does not govern the jussive.",
    "understood": "The surrounding clause supplies the sense of the result. This reading takes إِذَا as a non-jussive condition.",
    "ellipsis": "The context supplies an unexpressed result for this temporal condition.",
    "limit": "حَتَّى marks a limit. إِذَا introduces the event reached at that point and the subsequent clause gives the result.",
    "ma": "مَا follows temporal conditional إِذَا for emphasis. The result belongs to the whole condition.",
    "first": "This first إِذَا introduces the condition. The second introduces the sudden result in a nominal clause.",
    "listen": "قُرِئَ الْقُرْآنُ gives the condition and فَاسْتَمِعُوا gives the response. The particle does not govern the jussive.",
    "takwir": "This condition belongs to the series in Q 81:1–13. The shared response is عَلِمَتْ نَفْسٌ مَا أَحْضَرَتْ in Q 81:14.",
    "infitar": "These coordinated conditions share the response عَلِمَتْ نَفْسٌ مَا قَدَّمَتْ وَأَخَّرَتْ in Q 82:5.",
    "series": "A noun precedes the verb in a sequence of coordinated conditions. The result is understood from the following verses.",
    "victory": "The condition extends across Q 110:1–2. The response begins with فَسَبِّحْ in Q 110:3.",
    "time": "The clause specifies when the adjacent action occurs. On this reading it requires no separate result.",
    "noun": "The temporal clause qualifies the adjacent nominal expression. No independent conditional response is required.",
    "oath": "إِذَا identifies the phase of the phenomenon invoked in the oath. The oath has its own response.",
    "question": "إِذَا specifies the time of the situation in the question. This reading takes it as a temporal adjunct.",
    "return": "The return fixes the time of the act described in the preceding clause.",
    "sun": "Sunrise and sunset fix the times of the sun’s movements in this pair. A conditional analysis is also possible.",
    "apposition": "This إِذَا restates the time in Q 56:1 through the shaking of the earth. It introduces no separate condition.",
    "throat": "The soul reaching the throat specifies the time of the challenge introduced by فَلَوْلَا.",
    "adjective": "The temporal clause modifies the adjective describing the human reaction. A conditional analysis supplies an omitted verb.",
    "refuge": "إِذَا limits the evil from which protection is sought to the time named in the clause.",
    "resurrection": "The clause supplies the time of the promised resurrection. A conditional reading can supply a result from مُخْرَجُونَ.",
    "summons": "The call to set out supplies the time of اثَّاقَلْتُمْ within the question.",
    "hearing": "The temporal adjunct specifies the circumstances in which the summons goes unheard.",
    "sudden": "إِذَا introduces a nominal clause presenting the new state abruptly. No answer to a fresh condition follows.",
    "abruptResult": "The condition has already been stated. إِذَا introduces the unexpected result in a nominal clause.",
    "lamma": "لَمَّا has already supplied the time. إِذَا marks the sudden development that follows.",
    "relative": "The relative pronoun الَّذِي is the subject of the sudden scene introduced by فَإِذَا.",
    "staff": "هِيَ ثُعْبَانٌ مُبِينٌ presents the sudden transformation of the staff. Compare Q 7:107 and Q 26:32.",
    "hand": "هِيَ بَيْضَاءُ presents the sudden appearance of the hand. Compare Q 7:108 and Q 26:33.",
    "swallow": "The pronoun هِيَ introduces the new scene and تَلْقَفُ supplies its predicate. Compare Q 7:117 and Q 26:45.",
    "dispute": "The abrupt transition to هُوَ خَصِيمٌ مُبِينٌ follows the account of creation. Compare Q 16:4 and Q 36:77.",
    "consequence": "The vocalized form إِذًا expresses a conclusion from the preceding statement or assumption.",
    "verdict": "إِذًا stands between تِلْكَ and its predicate. It draws a conclusion from what precedes.",
    "hypothesis": "The consequence follows an explicit or implied hypothesis. The lām introduces its response after إِذًا.",
    "denial": "إِذًا marks the negative consequence. The negation belongs to the clause stating that consequence.",
    "reply": "In Moses’ reply, إِذًا with tanwīn acknowledges the preceding charge. It follows the verb فَعَلْتُهَا."
}


def digest(value):
    return l02.digest(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode())


def prefixed(surface, host):
    return tuple(p+h for p, h in zip(LEADS[surface], host))


def triple(surface, role):
    if surface not in LEADS or role not in HOSTS or (role == "IDH") != surface.endswith("إذ"):
        return None
    return prefixed(surface, HOSTS[role])


def origin(surface, role):
    gap = role in ("IDH", "TIME") or (surface == "وإذا" and role == "ANS")
    return "supplement" if gap else "native"


def review(folder):
    raw = (folder / "l0210-review.json").read_bytes()
    l02.require(l02.digest(raw) == LEDGER_SHA, "Unexpected editorial ledger")
    ledger = json.loads(raw)
    l02.require(ledger["work"] == MUSHAF, "Unexpected source")
    by_id, refs = {}, set()
    for n, x, ref, initial, role, reason, alternative in ledger["readings"]:
        l02.require(type(n) is int and n > 0 and n not in by_id and ref not in refs and
                    triple(x, role) and initial in {"T","COND","ANS","SUR"} and reason in REASONS and
                    (not alternative or (role,alternative) in {("IDH","CAUSE"),("TIME","COND"),("COND","TIME")}),
                    "Invalid decision")
        by_id[n] = (x, ref, initial, role, reason, alternative)
        refs.add(ref)
    l02.require(len(by_id) == 679 and Counter(v[3] for v in by_id.values()) ==
                {"IDH":237, "TIME":52, "COND":313, "SUR":46, "ANS":31}, "Incomplete Muṣḥaf ledger")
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
    if surface.endswith("إذ"):
        allowed = {prefixed(surface, ("إِذْ","إذ","hrftfsr"))}
    else:
        earlier = {"إذا":("COND",), "وإذا":("COND","SUR"), "فإذا":("COND","ANS")}
        allowed = {triple(surface, r) for r in earlier[surface]}
    l02.require(before in allowed and before in pool, "Unexpected earlier reading")
    target = triple(surface, role)
    l02.require(target and pool.count(target) == int(origin(surface, role) == "native"),
                "Candidate pool mismatch")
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
            applied.append((n, surface, before, target, FORMS[role], origin(surface, role), refs))
    l02.require(n == work["token_count"], wid)
    if wid == MUSHAF:
        l02.require(seen == decisions.keys() and screened == 679
                    and len(applied) == 537, "Incomplete Muṣḥaf audit")
    stats["screened"] = screened
    return wid, applied, offsets, stats


def combine(parent, ledger, scans):
    patch = json.loads(parent)
    l02.require(l02.digest(parent) == PRIOR and patch["version"] == "4.0-phase1+L02.9", "Wrong parent")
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
                patch["changes"].append(dict(layer="L02.10", **dict(zip(
                    ("surface","before","after","form","origin","basis"), key))))
            groups[codes[key]].append(n)
            stats[origin] += 1
            stats["changed"] += 1
            stats[form] += 1
        patch["works"].setdefault(wid, []).extend([k, ns] for k, ns in groups.items())
    l02.require(digest(sorted(offsets)) == MATCH_SHA, "Full-verse evidence changed")
    l02.require(len(seen) == 333 and stats["screened"] == 150049 and stats["checked"] == 1268
                and stats["changed"] == stats["mushaf"] + stats["verse_matches"] == 950
                and stats["changed_works"] == 64 and stats["native"] == 421 and stats["supplement"] == 529
                and len(matches) == 77 and len(offsets) == 589
                and (stats["IDH"],stats["TIME"],stats["COND"],stats["SUR"],stats["ANS"]) == (409,108,585,101,65)
                and stats["preserved"] + stats["changed"] == stats["checked"], "Incomplete review")
    for field in ("checked","changed","native","supplement","filled"):
        patch["totals"][field] += stats[field]
    patch["totals"]["changed_works"] = len(patch["works"])
    patch["totals"]["context"] += stats["changed"]
    patch.update(version=VERSION, parent_patch_sha256=PRIOR, idh_totals=dict(stats),
                 idh_review=ledger, idh_reasons=REASONS, idh_verses=matches)
    return patch


def build(site, dest):
    folder = site / "analysis-v4-phase1"
    parent = (folder / "l02-v9.json").read_bytes()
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
    print(VERSION, patch["idh_totals"], patch["totals"], l02.digest(l02.encode(patch)))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("site", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    build(args.site, args.output)

