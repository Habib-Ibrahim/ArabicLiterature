"""Protect the L02.6 selection, including older layers and uncertain readings."""
import json
from collections import Counter
from pathlib import Path
from unittest import TestCase, main

import l02
import l026 as rule

HERE = Path(__file__).resolve().parent
OLD = ("تَجْر@ي","تجر@ي","ismmas1@DMT")
I = ("جَرَى","جري","f3l01")
IV = ("أَجْرَى","جري","f3l04")
PASS = ("أُجْرِيَ","جري","f3l04pas")
POOL = [OLD, I, IV, PASS]
Q = rule.MUSHAF


class Tajri(TestCase):
    def test_decisions(self):
        for pool in (POOL,POOL[::-1]):
            self.assertEqual(rule.decide(Q,336,"تجري",OLD,pool)[2:],(I,"native"))
            self.assertEqual(rule.decide("a",1,"تجري",OLD,pool,"transitive")[2],IV)
            self.assertEqual(rule.decide("a",2,"تجري",OLD,pool,"passive quotation")[2],PASS)
        for pool in ([],[OLD, IV],[OLD, I, I]):
            self.assertIsNone(rule.decide("a",2,"تجري",OLD,pool)[2])
        for why in rule.HOLD:
            self.assertIsNone(rule.decide("a",3,"تجري",OLD,POOL,why)[2])
        with self.assertRaises(ValueError):
            rule.decide(Q,336,"تجري",OLD,POOL,"transitive")

    def test_clitics(self):
        amr = ("ل@جَرَى","ل@جري","lamamr@f3l01")
        purpose = ("ل@جَرَى","ل@جري","hrfnsb@f3l01")
        self.assertEqual(rule.decide(Q,33415,"لتجري",amr,[amr])[2:],(purpose,"supplement"))
        with self.assertRaises(ValueError):
            rule.decide(Q,33415,"لتجري",amr,[amr,purpose])
        self.assertEqual(rule.triple("ولتجري","purpose"),("و@ل@جَرَى","و@ل@جري","WAW@hrfnsb@f3l01"))
        self.assertEqual(rule.triple("لتجري","emphatic"),("ل@جَرَى","ل@جري","lamz@f3l01"))
        self.assertEqual(rule.triple("لتجري","emphatic.iv"),("ل@أَجْرَى","ل@جري","lamz@f3l04"))
        self.assertEqual(rule.triple("وجرين","perfect"),("و@جَرَى","و@جري","WAW@f3l01"))
        self.assertEqual(rule.triple("تجريهما","iv"),("أَجْرَى@هما","جري@هما","f3l04@DMT"))
        self.assertEqual(rule.triple("تجريان","imperfect"),I)

    def test_bounds(self):
        for word in ("التجريد","تجريب","تجريد","تجريم","تجاري","تجرب","تَجْرِي","تجري ",
                     "فتجر","تجر","جار","يتجر","جرين","يجري","جارية","الجوار","وتجريان"):
            self.assertIsNone(rule.decide("elsewhere",1,word,OLD,POOL)[2])
        self.assertIsNone(rule.triple("تجري","perfect"))
        self.assertIsNone(rule.triple("تجريه","imperfect"))
        self.assertIsNone(rule.triple("تجري","purpose"))

    def test_reject_inconsistent_offline_patch(self):
        def apply(**kwargs):
            table = {"analysis_table":[list(OLD)],"selected":[0]}
            row = dict(layer="L02.6",surface="تجري",before=list(OLD),after=list(I),
                       origin="native",form="imperfect")
            row.update(kwargs)
            return l02.apply_work(table,[row],[[0,[1]]])
        self.assertEqual(apply(),1)
        for bad in (dict(surface="تجريه"),dict(form="perfect"),dict(after=IV),
                    dict(origin="supplement"),dict(before=None),dict(after=["جَرَى","تجر","f3l01"]),
                    dict(surface="لتجري",form="purpose",origin="supplement",
                         after=["ل@جَرَى","ل@جري","lamamr@f3l01"])):
            with self.assertRaises(ValueError):
                apply(**bad)

    def test_cumulative(self):
        m = json.loads((HERE / "manifest.json").read_bytes())
        raw = (HERE / "l02-v6.json").read_bytes()
        parent = (HERE / "l02-v5.json").read_bytes()
        d, prev = json.loads(raw), json.loads(parent)
        self.assertEqual(rule.PRIOR,l02.digest(parent))
        self.assertEqual(d["parent_patch_sha256"],rule.PRIOR)
        self.assertEqual(l02.digest(raw),m["selection_patch"]["sha256"])
        self.assertEqual(m["effective_version"],rule.VERSION)
        self.assertEqual(d["version"],rule.VERSION)
        self.assertEqual(d["changes"][:len(prev["changes"])],prev["changes"])
        for attr in prev.keys()-{"parent_patch_sha256","changes","version","works","totals"}:
            self.assertEqual(d[attr],prev[attr])
        for wid,groups in prev["works"].items():
            self.assertEqual(d["works"][wid][:len(groups)],groups)
        seen, latest, by_type, keys = set(), {}, Counter(), set()
        for wid,groups in d["works"].items():
            for ix,ns in groups:
                self.assertEqual(ns,sorted(set(ns)))
                self.assertTrue(1 <= ns[0] <= ns[-1] <= m["works"][wid]["token_count"])
                self.assertTrue(seen.isdisjoint((wid,n) for n in ns))
                seen.update((wid,n) for n in ns)
                row = d["changes"][ix]
                if row.get("layer") != "L02.6":
                    continue
                pair = row["surface"]+"|"+row["form"]
                keys.add(pair)
                target = rule.triple(row["surface"],row["form"])
                self.assertEqual(target,l02.TAJRI[pair])
                self.assertEqual(tuple(row["after"]),target)
                expected = "supplement" if row["surface"] in rule.PURPOSE else "native"
                self.assertEqual(row["origin"],expected)
                by_type[row["form"]] += len(ns)
                latest.update({(wid,n):row for n in ns})
        self.assertEqual(set(l02.TAJRI),keys)
        self.assertEqual(by_type,{"imperfect":885,"perfect":26,"purpose":13,"iv":95,
                                  "iv.passive":5,"emphatic":3,"emphatic.iv":1})
        held = {(w,n):reason for w,groups in d["tajri_held"].items()
                for x,reason,ns in groups for n in ns}
        self.assertTrue(seen.isdisjoint(held))
        reviewed = {(w,n):v for w in rule.REVIEW for n,v in rule.exceptions(w).items()}
        self.assertEqual(held,{k:rule.HOLD[v] for k,v in reviewed.items() if v in rule.HOLD})
        stats = d["tajri_totals"]
        self.assertEqual(stats,m["selection_patch"]["tajri_totals"])
        self.assertEqual(len(seen),d["totals"]["changed"])
        self.assertEqual(len(latest),stats["changed"])
        self.assertEqual(len({w for w,n in latest}),stats["changed_works"])
        self.assertEqual((len(held),stats["held"],stats["preserved"]),(38,38,9))
        self.assertEqual(stats["checked"],len(held)+len(latest)+stats["preserved"])
        q = {n:e for (w,n),e in latest.items() if w==Q}
        self.assertEqual(Counter(row["surface"] for row in q.values()),
                         {"تجري":48,"لتجري":2,"ولتجري":1,"وجرين":1})
        self.assertEqual({n for n,e in q.items() if e["origin"]=="supplement"},{33415,52857,64650})
        self.assertNotIn(Q,d["tajri_held"])
        key = "openiti_827008b53fb72dadac8a4fd4"
        for n in (1387643,1387657):
            self.assertEqual(latest[key,n]["after"],list(PASS))
        self.assertEqual(latest[key,1387663]["after"],list(I))


if __name__ == "__main__":
    main()

