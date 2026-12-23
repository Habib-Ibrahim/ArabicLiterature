"""Regression tests for the five cumulative Phase I selection layers."""
from collections import Counter
import json
from pathlib import Path
from unittest import TestCase, main

import l02
import l025 as rule

HERE = Path(__file__).resolve().parent
NOUN = ("ال@حَقّ","ال@حقق","ART@ismtak")
ADJ = ("ال@حَقّ","ال@حقق","ART@adjspl")
FORM1 = ("لَحِقَ","لحق","f3l01")
FORM4 = ("أَلْحَقَ","لحق","f3l04")
BOX = ("ال@حُقّ","ال@حقق","ART@ismori")
POOL = [NOUN, ADJ, FORM1, FORM4, BOX]
BI = ("ب@ال@حَقّ","ب@ال@حقق","hrfgrr@ART@ismmas1")
LI = ("ل@ال@حَقّ","ل@ال@حقق","hrfgrr@ART@ismmas1")
LA = ("ل@ال@حَقّ","ل@ال@حقق","lamz@ART@ismtak")


class Haqq(TestCase):
    def test_reference(self):
        for n in (378,7217,42655,45518,45523):
            result = rule.decide(rule.MUSHAF,n,"الحق",FORM4,POOL)
            self.assertEqual(result[2],ADJ if n in (7217,42655,45518) else NOUN)
            self.assertEqual(result[3],"native")
        self.assertEqual(rule.decide(rule.MUSHAF,2715,"للحق",LI,[LI])[2:],(LA,"supplement"))
        self.assertEqual(rule.decide(rule.MUSHAF,27101,"للحق",LI,[LI])[2:],(LI,"native"))
        with self.assertRaises(ValueError):
            rule.decide(rule.MUSHAF,2715,"للحق",LI,[LI,LA])
        with self.assertRaises(ValueError):
            rule.decide(rule.MUSHAF,45523,"الحق",FORM4,POOL,"attribute")

    def test_exact_candidates(self):
        for pool in (POOL,POOL[::-1]):
            self.assertEqual(rule.decide("a",1,"الحق",FORM4,pool)[2],NOUN)
            for reason, expected in (("attribute",ADJ),("variant",ADJ),("container",BOX),
                                     ("command",FORM1),("imperfect",FORM1),("causative",FORM4)):
                self.assertEqual(rule.decide("a",1,"الحق",FORM4,pool,reason)[2],expected)
        for pool in ([], [FORM4], [ADJ,NOUN,NOUN]):
            self.assertIsNone(rule.decide("a",1,"الحق",FORM4,pool)[2])
        for reason in rule.HOLD:
            self.assertIsNone(rule.decide("a",1,"الحق",FORM4,POOL,reason)[2])
        self.assertEqual(rule.decide("a",1,"بالحق",BI,[BI])[2],BI)

    def test_spelling_guards(self):
        for word in ("حق","لحق","أحق","ألحق","إلحق","فألحق","وألحق","أُلْحِقَ","الحَقّ",
                     "الحقّ","الحقوق","الحقة","الحقين","الحقه","الحقا","اللحق","الحقيقة",
                     "حقا","يحق","استحق","جاءالحق"," الحق","الحق "):
            self.assertIsNone(rule.triple(word,"haqq.noun"))
            self.assertIsNone(rule.decide("a",1,word,FORM4,POOL)[2])
        for word in ("بالحق","وبالحق","للحق","وللحق","كالحق"):
            for kind in ("lahiqa","alhaqa"):
                self.assertIsNone(rule.triple(word,kind))
        self.assertEqual(rule.triple("والحق","lahiqa"),("و@لَحِقَ","و@لحق","WAW@f3l01"))
        self.assertEqual(rule.triple("فالحق","alhaqa"),("ف@أَلْحَقَ","ف@لحق","FA@f3l04"))

    def test_archive_rejects_bad_readings(self):
        def apply(**kwargs):
            table = {"analysis_table":[list(FORM4)], "selected":[0]}
            row = dict(layer="L02.5",surface="الحق",form="haqq.noun",origin="native",
                       before=list(FORM4),after=list(NOUN))
            row.update(kwargs)
            self.assertEqual(l02.apply_work(table,[row],[[0,[1]]]),1)
            return l02.reading(table["analysis_table"],table["selected"][0])
        self.assertEqual(apply(),NOUN)
        self.assertEqual(apply(form="haqq.adjective",after=ADJ),ADJ)
        self.assertEqual(apply(form="lahiqa",after=FORM1),FORM1)
        for bad in (dict(surface="ألحق"), dict(surface="والحق"), dict(after=BOX),
                    dict(form="haqq.adjective"),dict(origin="supplement"), dict(before=None),
                    dict(form="haqq.emphatic",surface="للحق",after=LA),dict(after=["ال@حَقّ","لحق","ART@ismtak"])):
            with self.assertRaises(ValueError):
                apply(**bad)

    def test_cumulative_patch(self):
        m = json.loads((HERE / "manifest.json").read_bytes())
        raw = (HERE / "l02-v5.json").read_bytes()
        parent = (HERE / "l02-v4.json").read_bytes()
        d, prev = json.loads(raw), json.loads(parent)
        self.assertEqual(l02.digest(parent),rule.PRIOR)
        self.assertEqual(d["parent_patch_sha256"],rule.PRIOR)
        self.assertEqual(l02.digest(raw),m["selection_patch"]["sha256"])
        self.assertEqual(m["effective_version"],rule.VERSION)
        self.assertEqual(d["version"],rule.VERSION)
        self.assertEqual(d["changes"][:len(prev["changes"])],prev["changes"])
        for attr in prev.keys()-{"parent_patch_sha256","changes","version","works","totals"}:
            self.assertEqual(d[attr],prev[attr])
        for wid,groups in prev["works"].items():
            self.assertEqual(d["works"][wid][:len(groups)],groups)
        seen, latest, by_type = set(), {}, Counter()
        for wid,groups in d["works"].items():
            for ix,ns in groups:
                self.assertEqual(ns,sorted(set(ns)))
                self.assertTrue(1 <= ns[0] <= ns[-1] <= m["works"][wid]["token_count"])
                self.assertTrue(seen.isdisjoint((wid,n) for n in ns))
                seen.update((wid,n) for n in ns)
                row = d["changes"][ix]
                if row.get("layer") != "L02.5":
                    continue
                self.assertEqual(tuple(row["after"]),rule.triple(row["surface"],row["form"]))
                self.assertEqual(row["origin"],"supplement" if row["form"]=="haqq.emphatic" else "native")
                by_type[row["form"]] += len(ns)
                latest.update({(wid,n):row for n in ns})
        self.assertEqual(by_type,{"haqq.noun":6022,"haqq.adjective":71,"haqq.emphatic":3,
                                  "huqq":22,"lahiqa":228,"alhaqa":2})
        held = {(w,n):reason for w,groups in d["haqq_held"].items()
                for x,reason,ns in groups for n in ns}
        self.assertTrue(seen.isdisjoint(held))
        reviewed = {(w,n):v for w in rule.REVIEW for n,v in rule.exceptions(w).items()}
        self.assertEqual(held,{k:rule.HOLD[v] for k,v in reviewed.items() if v in rule.HOLD})
        stats = d["haqq_totals"]
        self.assertEqual(stats,m["selection_patch"]["haqq_totals"])
        self.assertEqual(len(seen),d["totals"]["changed"])
        self.assertEqual(len(latest),stats["changed"])
        self.assertEqual(len({w for w,n in latest}),stats["changed_works"])
        self.assertEqual((len(held),stats["held"],stats["preserved"]),(52,52,1767))
        self.assertEqual(stats["checked"],len(held)+len(latest)+stats["preserved"])
        q = {n:e for (w,n),e in latest.items() if w==rule.MUSHAF}
        self.assertEqual(Counter(row["surface"] for row in q.values()),
                         {"الحق":109,"بالحق":19,"والحق":1,"للحق":1})
        self.assertEqual({n for n,e in q.items() if tuple(e["after"])==ADJ},{7217,42655,45518})
        self.assertEqual(q[45523]["after"],list(NOUN))
        self.assertEqual(q[2715]["after"],list(LA))
        self.assertNotIn(27101,q)
        self.assertNotIn(rule.MUSHAF,d["haqq_held"])
        self.assertEqual(latest["openiti_94d6e6a31e10552bebee6b3b",459412]["after"],list(FORM1))
        self.assertEqual(latest["openiti_c2a417c071f8726af137518d",156022]["after"],list(BOX))
        self.assertEqual(latest["openiti_827008b53fb72dadac8a4fd4",1861261]["after"],list(ADJ))


if __name__ == "__main__":
    main()

