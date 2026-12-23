"""Regression checks for the contracted forms of the divine name."""
from collections import Counter
import json
from pathlib import Path
from unittest import TestCase, main
import unicodedata

import l02
import l024 as rule

HERE = Path(__file__).resolve().parent
PREP = ("ل@اللَّه", "ل@أله", "hrfgrr@ismAll")
FA = ("ف@ل@اللَّه", "ف@ل@أله", "FA@hrfgrr@ismAll")
WAW = ("و@ل@اللَّه", "و@ل@أله", "WAW@hrfgrr@ismAll")
ALLAH = ["اللَّه", "أله", "ismAll"]


class ContractedName(TestCase):
    def test_exact_native_candidates(self):
        for surface, expected in (("لله",PREP),("فلله",FA),("ولله",WAW)):
            alt = tuple(unicodedata.normalize("NFC",s) for s in expected)
            self.assertNotEqual(alt, expected)
            for pool in ([expected], [expected,alt], [alt,expected]):
                family, _, target, origin = rule.decide(surface,pool)
                self.assertEqual((family,target,origin), ("lillah.prep",expected,"native"))
            for pool in ([], [alt], [expected,expected], [tuple(ALLAH)]):
                self.assertIsNone(rule.decide(surface,pool)[2])

    def test_boundaries(self):
        for x in ("الله","والله","فالله","بالله","ألله","ل", "له","للهو","فللهدى",
                  "الحمدلله","يضلله","لِلَّهِ","فَلِلَّهِ","للهِ"," لله","لله "):
            self.assertIsNone(rule.triple(x))
            self.assertIsNone(rule.decide(x,[PREP,FA,WAW])[2])
        self.assertIsNone(rule.decide("لله",[FA,WAW])[2])

    def test_emphasis_and_holds(self):
        for wid, n, x, prep in (
            ("openiti_427fa04ee119827ddacb0935",438801,"لله",PREP),
            ("openiti_427fa04ee119827ddacb0935",439112,"فلله",FA),
            ("openiti_11b3fc897de0b614c059c640",573054,"ولله",WAW)):
            reason = rule.exceptions(wid)[n]
            family, _, target, origin = rule.decide(x,[prep],reason)
            self.assertEqual(family,"lillah.emphatic")
            self.assertEqual(origin,"supplement")
            self.assertEqual(target, (*prep[:2],prep[2].replace("hrfgrr","lamibt")))
            with self.assertRaises(ValueError):
                rule.decide(x,[target,prep],reason)
        for wid, n in (("openiti_b0570628712348c7b5ad6825",31065),
                       ("openiti_6b10f43a1c79910419e844e6",90907)):
            self.assertIsNone(rule.decide("لله",[PREP],rule.exceptions(wid)[n])[2])
        self.assertFalse(rule.exceptions(rule.MUSHAF))

    def test_offline_checks(self):
        def apply(**kwargs):
            table = {"analysis_table":[ALLAH], "selected":[0]}
            row = dict(layer="L02.4",surface="لله",form="lillah.prep",origin="native",
                       before=ALLAH,after=list(PREP))
            row.update(kwargs)
            self.assertEqual(l02.apply_work(table,[row],[[0,[1]]]),1)
            return l02.reading(table["analysis_table"],table["selected"][0])
        self.assertEqual(apply(),PREP)
        for bad in (dict(surface="الله"),dict(surface="فلله"),dict(after=list(WAW)),
                    dict(form="lillah.emphatic"),dict(origin="supplement"),dict(before=None),
                    dict(after=["ل@اللَّه","أله","hrfgrr@ismAll"])):
            with self.assertRaises(ValueError):
                apply(**bad)

    def test_release(self):
        m = json.loads((HERE / "manifest.json").read_bytes())
        raw = (HERE / "l02-v4.json").read_bytes()
        parent = (HERE / "l02-v3.json").read_bytes()
        d, prev = json.loads(raw), json.loads(parent)
        self.assertEqual(l02.digest(parent),rule.PRIOR)
        self.assertEqual(d["parent_patch_sha256"],rule.PRIOR)
        self.assertEqual(l02.digest(raw),m["selection_patch"]["sha256"])
        self.assertEqual(m["effective_version"],rule.VERSION)
        self.assertEqual(d["version"],rule.VERSION)
        self.assertEqual(d["changes"][:len(prev["changes"])],prev["changes"])
        for attr in ("kull_held","rabb_held","rabb_totals","kull_totals"):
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
                if row.get("layer") != "L02.4":
                    continue
                x = row["surface"]
                emphatic = row["form"] == "lillah.emphatic"
                self.assertEqual(tuple(row["after"]),rule.triple(x,emphatic))
                self.assertEqual(row["origin"],"supplement" if emphatic else "native")
                by_type[x, row["origin"]] += len(ns)
                latest.update({(wid,n):row for n in ns})
        self.assertEqual(by_type, {("لله","native"):9375, ("فلله","native"):188,
                                  ("لله","supplement"):53, ("فلله","supplement"):1,
                                  ("ولله","supplement"):2})
        held = {(w,n):reason for w,groups in d["lillah_held"].items()
                for x,reason,ns in groups for n in ns}
        self.assertTrue(seen.isdisjoint(held))
        reviewed = {(w,n):v for w in rule.REVIEW for n,v in rule.exceptions(w).items()}
        self.assertEqual(reviewed,{**held,**{k:v["basis"] for k,v in latest.items()
                                            if v["origin"]=="supplement"}})
        stats = d["lillah_totals"]
        self.assertEqual(stats,m["selection_patch"]["lillah_totals"])
        self.assertEqual(len(seen),d["totals"]["changed"])
        self.assertEqual(len(latest),stats["changed"])
        self.assertEqual(len({w for w,n in latest}),stats["changed_works"])
        self.assertEqual((len(held),stats["held"],stats["preserved"]),(141,141,367))
        self.assertEqual(stats["checked"],len(held)+len(latest)+stats["preserved"])
        q = {n:e for (w,n),e in latest.items() if w==rule.MUSHAF}
        self.assertEqual(Counter(row["surface"] for row in q.values()),{"لله":116,"فلله":6})
        self.assertEqual(q[6]["after"],list(PREP))
        self.assertEqual(q[18970]["after"],list(FA))
        self.assertEqual(q[13319]["after"],list(PREP))  # عَبْدًا لِلَّهِ in Q 4:172
        self.assertNotIn(2049,q)
        self.assertNotIn(rule.MUSHAF,d["lillah_held"])
        self.assertTrue(all(v["origin"]=="native" for v in q.values()))


if __name__ == "__main__":
    main()

