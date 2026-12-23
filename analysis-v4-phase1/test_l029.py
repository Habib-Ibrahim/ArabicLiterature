"""Regression tests for the L02.9 selection patch and its evidence."""
import json
from collections import Counter, defaultdict
from pathlib import Path
import unittest

import l02
import l029 as rule

HERE = Path(__file__).resolve().parent
Q = rule.MUSHAF


class La(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (HERE / "l02-v9.json").read_bytes()
        cls.patch = json.loads(cls.raw)
        cls.ledger = rule.review(HERE)
        cls.edits = {(w,n):cls.patch["changes"][k]
                     for w,groups in cls.patch["works"].items()
                     for k,ns in groups for n in ns
                     if cls.patch["changes"][k].get("layer") == "L02.9"}

    def test_review(self):
        self.assertEqual(self.patch["la_review"],{str(n):list(r) for n,r in self.ledger.items()})
        self.assertEqual(self.patch["la_reasons"],rule.REASONS)
        self.assertEqual(Counter((a,b) for _,_,a,b,_,_ in self.ledger.values()),{
            ("PRO","PRO"):316,("PRO","NEG"):10,("PRO","JINS"):1,("NEG","NEG"):1073,
            ("NEG","PRO"):88,("NEG","JINS"):129,("NEG","OATH"):9})
        self.assertEqual(Counter(v["surface"] for (w,_),v in self.edits.items() if w==Q),
                         {"لا":102,"ولا":224,"فلا":79})

    def test_directives(self):
        for n,ref,selection in (
            (125,"2:11:4",["لَا","لا","hrfjzm"]),
            (556,"2:35:12",["و@لَا","و@لا","WAW@hrfjzm"]),
            (1757,"2:102:33",["ف@لَا","ف@لا","FA@hrfjzm"]),
            (4591,"2:233:22",["لَا","لا","hrfjzm"]),
            (6134,"2:286:14",["لَا","لا","hrfjzm"]),
            (24705,"9:40:19",["لَا","لا","hrfjzm"]),
            (66951,"49:11:14",["و@لَا","و@لا","WAW@hrfjzm"]),
            (67844,"51:59:8",["ف@لَا","ف@لا","FA@hrfjzm"]),
        ):
            self.assertEqual(self.ledger[n][1],ref)
            self.assertEqual(self.edits[Q,n]["after"],selection)
            self.assertEqual(self.edits[Q,n]["origin"],"supplement")
        self.assertEqual(self.ledger[6134][4],"prayer")
        self.assertEqual(self.ledger[66951][4],"elided")
        self.assertEqual(self.ledger[67844][4],"protection")

    def test_negative_controls(self):
        # The conditional, an earlier subjunctive governor, or an intact indicative nūn
        # can all rule out a prohibition.
        for n in (5721,5874,11379,23625,24679,33440,34529,37129,37149,70026):
            self.assertEqual(self.ledger[n][2:4],("PRO","NEG"))
            self.assertNotIn((Q,n),self.edits)
        for n in (604,5184,5872,7433,42157,57438,65581):
            self.assertEqual(self.ledger[n][3],"NEG")
            self.assertNotIn((Q,n),self.edits)
        self.assertEqual(self.edits[Q,35263]["before"],["لاَ","لا","hrfwsl"])
        self.assertEqual(self.edits[Q,35263]["after"],["لَا","لا","hrfnaf"])
        self.assertEqual(self.edits[Q,35263]["origin"],"native")

    def test_nominal_and_oath(self):
        for n in (33,2912,3724,3726,3728,5244,41198,46765):
            self.assertEqual(self.ledger[n][3],"JINS")
            self.assertNotIn((Q,n),self.edits)
        self.assertEqual(self.ledger[41198][2:5],("PRO","JINS","misas"))
        for n in (11135,69504,74896,74900):
            self.assertEqual(self.ledger[n][3],"OATH")
            self.assertNotIn((Q,n),self.edits)
        for n,alt in ((28625,"REBUT"),(23012,"PRO"),(27918,"PRO"),(48891,"NEG")):
            self.assertEqual(self.ledger[n][-1],alt)

    def test_matched_contexts(self):
        d = self.patch
        self.assertEqual(len(self.edits),898)
        self.assertEqual(len(d["la_verses"]),119)
        evidence = {(w,int(n)):refs for w,t in d["la_verses"].items() for n,refs in t.items()}
        self.assertEqual(Counter(map(len,evidence.values())),{1:1726,2:9})
        self.assertEqual(Counter(self.ledger[v[0]][3] for v in evidence.values()),
                         {"PRO":493,"NEG":1116,"JINS":121,"OATH":5})
        evidence.update({(Q,n):[n] for n in self.ledger})
        for (w,n),refs in evidence.items():
            self.assertEqual(len({self.ledger[o][2:] for o in refs}),1)
            x,_,_,role,reason,_ = self.ledger[refs[0]]
            self.assertIn(reason,rule.REASONS)
            self.assertEqual((w,n) in self.edits,role=="PRO" or (w==Q and n==35263))
        for (w,n),v in self.edits.items():
            for ref in evidence[w,n]:
                x,_,_,role,_,_ = self.ledger[ref]
                self.assertEqual(v["surface"],x)
                self.assertEqual(v["form"],rule.FORMS[role])
                self.assertEqual(v["origin"],rule.SOURCES[role])
                self.assertEqual(tuple(v["after"]),rule.triple(x,role))
            item = l02.LA[v["surface"]+"|"+v["form"]]
            self.assertEqual(item[:3],[role,v["origin"],v["after"]])
            self.assertIn(v["before"],item[3])

    def test_guards(self):
        neg = rule.triple("لا","NEG")
        pro = rule.triple("لا","PRO")
        conj = ("لاَ","لا","hrfwsl")
        def decide(ids,pool=(neg,conj),before=neg):
            return rule.decide("لا",before,pool,ids,self.ledger)
        self.assertEqual(decide([33]),("JINS",neg))
        self.assertEqual(decide([125]),("PRO",pro))
        self.assertEqual(decide([35263],before=conj),("NEG",neg))
        for args in (([33,125],),([33],[neg,neg]),([125],[pro,neg]),([125],[conj]),
                     ([125],[conj,neg],conj),([35263],[conj],conj),([556],),([0],)):
            with self.assertRaises(ValueError):
                decide(*args)
        self.assertIsNone(rule.decide("ألا",neg,[neg],[33],self.ledger))
        self.assertIsNone(decide([]))

    def test_whole_verse(self):
        v = tuple("لا يكفي التطابق الجزئي لنقل التصنيف بين النصوص".split())
        idx = defaultdict(list)
        rule.index_verse(idx,v[:-1],99)
        self.assertFalse(rule.align(v,idx))
        rule.index_verse(idx,v,100)
        rule.index_verse(idx,v,200)
        self.assertEqual(rule.align(("قبل",)+v+("بعد",),idx),{1:{100,200}})
        self.assertFalse(rule.align(v[:-1]+("لفظ",),idx))

    def test_offline(self):
        def apply(**updates):
            row = dict(self.edits[Q,556], **updates)
            data = {"work_id":Q,"selected":[0],"analysis_table":[self.edits[Q,556]["before"]]}
            l02.apply_work(data,[row],[[0,[1]]])
            return data["analysis_table"][data["selected"][0]]
        self.assertEqual(apply(),["و@لَا","و@لا","WAW@hrfjzm"])
        for bad in (dict(origin="native"),dict(surface="فلا"),dict(form="la.negative"),
                    dict(after=["و@لَا","و@لا","FA@hrfjzm"]),dict(before=["لَا","لا","hrfnaf"])):
            with self.assertRaises(ValueError):
                apply(**bad)
        with self.assertRaises(ValueError):
            l02.apply_work({"work_id":Q,"selected":[0],"analysis_table":[["لاَ","لا","hrfwsl"]]},
                           [self.edits[Q,35263]],[[0,[1]]])

    def test_cumulative(self):
        cfg = json.loads((HERE / "manifest.json").read_bytes())
        m,d = cfg["selection_patch"],self.patch
        self.assertEqual(cfg["effective_version"],rule.VERSION)
        self.assertEqual(m["sha256"],l02.digest(self.raw))
        self.assertEqual(m["la_review_sha256"],rule.LEDGER_SHA)
        self.assertEqual(m["la_totals"],d["la_totals"])
        self.assertEqual(d["version"],rule.VERSION)
        raw = (HERE / "l02-v8.json").read_bytes()
        self.assertEqual(l02.digest(raw),rule.PRIOR)
        self.assertEqual(d["parent_patch_sha256"],rule.PRIOR)
        self.assertEqual(m["history"]["l02-v8.json"],rule.PRIOR)
        prev = json.loads(raw)
        self.assertEqual(d["changes"][:len(prev["changes"])],prev["changes"])
        for w,groups in prev["works"].items():
            self.assertEqual(d["works"][w][:len(groups)],groups)
        for k in prev.keys()-{"version","changes","works","parent_patch_sha256","totals"}:
            self.assertEqual(d[k],prev[k])
        for w,groups in d["works"].items():
            ords = [n for _,ns in groups for n in ns]
            self.assertEqual(len(ords),len(set(ords)),w)
        for k,added in {"changed":898,"checked":3361,"native":1,"supplement":897,"filled":0,"context":898}.items():
            self.assertEqual(d["totals"][k]-prev["totals"][k],added)
        self.assertEqual(m["changed_tokens"],134834)
        self.assertEqual(m["effective_annotated_tokens"],27850122)


if __name__ == "__main__":
    unittest.main()

