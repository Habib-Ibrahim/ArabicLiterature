"""Regression tests for the L02.10 selection patch and its evidence."""
import json
from collections import Counter, defaultdict
from pathlib import Path
import unittest

import l02
import l0210 as rule

HERE = Path(__file__).resolve().parent
Q = rule.MUSHAF


class TemporalParticles(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (HERE / "l02-v10.json").read_bytes()
        cls.patch = json.loads(cls.raw)
        cls.ledger = rule.review(HERE)
        cls.edits = {(w,n):cls.patch["changes"][k]
                     for w,groups in cls.patch["works"].items()
                     for k,ns in groups for n in ns
                     if cls.patch["changes"][k].get("layer") == "L02.10"}

    def test_review(self):
        self.assertEqual(self.patch["idh_review"],{str(n):list(r) for n,r in self.ledger.items()})
        self.assertEqual(self.patch["idh_reasons"],rule.REASONS)
        self.assertEqual(Counter((a,b) for _,_,a,b,_,_ in self.ledger.values()), {
            ("T","IDH"):237, ("T","TIME"):52, ("T","COND"):312, ("T","SUR"):29,
            ("COND","COND"):1, ("SUR","SUR"):17, ("SUR","ANS"):18, ("ANS","ANS"):13})
        self.assertEqual(Counter(v["surface"] for (w,_),v in self.edits.items() if w==Q),
                         {"إذ":165,"وإذ":72,"إذا":96,"وإذا":126,"فإذا":78})
        self.assertEqual(sum(bool(r[-1]) for r in self.ledger.values()),22)
        self.assertEqual(set(v[4] for v in self.ledger.values()),set(rule.REASONS))

    def test_temporal(self):
        for n,ref,selection in (
            (453,"2:30:1",["و@إِذْ","و@إذ","WAW@zrfzam"]),
            (3226,"2:177:38",["إِذَا","إذا","zrfzam"]),
            (63729,"43:39:4",["إِذْ","إذ","zrfzam"]),
            (68166,"53:1:2",["إِذَا","إذا","zrfzam"]),
        ):
            self.assertEqual(self.ledger[n][1],ref)
            self.assertEqual(self.edits[Q,n]["after"],selection)
            self.assertEqual(self.edits[Q,n]["origin"],"supplement")
        self.assertEqual(self.ledger[63729][-1],"CAUSE")
        for n in (5980,6014,37927,37934,73787,73791):
            self.assertEqual(self.ledger[n][3::2],("TIME","COND"))

    def test_conditional_and_sudden(self):
        self.assertEqual(self.ledger[52540][1:5],("30:25:9","T","COND","first"))
        self.assertEqual(self.ledger[52545][1:5],("30:25:14","SUR","SUR","abruptResult"))
        self.assertNotIn((Q,52540),self.edits)
        self.assertEqual(self.edits[Q,52545]["after"],["إِذَا","إذا","hrfmufj"])
        self.assertEqual(self.edits[Q,22633]["after"],["و@إِذَا","و@إذا","WAW@ismshrt"])
        for a,b in [(21058,47584),(21064,47590),(21139,47674)]:
            self.assertEqual(self.ledger[a][2],"SUR")
            self.assertEqual(self.ledger[b][2],"T")
            self.assertEqual(self.ledger[a][3:],self.ledger[b][3:])
            for n in (a,b):
                self.assertEqual(self.edits[Q,n]["after"],["ف@إِذَا","ف@إذا","FA@hrfmufj"])
        for n in (75970,75973,76006,76074,76324,77698):
            self.assertEqual(self.ledger[n][3],"COND")

    def test_response(self):
        self.assertEqual(self.ledger[68250][2:4],("SUR","ANS"))
        self.assertEqual(self.edits[Q,68250]["after"],["إِذًا","إذا","hrfjwb"])
        self.assertEqual(self.edits[Q,68250]["origin"],"native")
        for n in (11181,37208,37239,54260):
            self.assertEqual(self.edits[Q,n]["after"],["و@إِذًا","و@إذا","WAW@hrfjwb"])
            self.assertEqual(self.edits[Q,n]["origin"],"supplement")
        self.assertNotIn((Q,10907),self.edits)
        self.assertEqual(self.ledger[10907][3],"ANS")

    def test_matched_contexts(self):
        d = self.patch
        self.assertEqual(len(self.edits),950)
        self.assertEqual(len(d["idh_verses"]),77)
        evidence = {(w,int(n)):refs for w,t in d["idh_verses"].items() for n,refs in t.items()}
        self.assertEqual(Counter(map(len,evidence.values())),{1:583,2:6})
        self.assertEqual(Counter(self.ledger[v[0]][3] for v in evidence.values()),
                         {"COND":272,"SUR":55,"TIME":56,"ANS":34,"IDH":172})
        evidence.update({(Q,n):[n] for n in self.ledger})
        for (w,n),refs in evidence.items():
            self.assertEqual(len({self.ledger[o][2:] for o in refs}),1)
            x,_,_,role,reason,_ = self.ledger[refs[0]]
            self.assertIn(reason,rule.REASONS)
            if (w,n) not in self.edits:
                self.assertTrue(role=="COND" or (role=="ANS" and x=="فإذا"))
        for (w,n),v in self.edits.items():
            for ref in evidence[w,n]:
                x,_,_,role,_,_ = self.ledger[ref]
                self.assertEqual(v["surface"],x)
                self.assertEqual(v["form"],rule.FORMS[role])
                self.assertEqual(v["origin"],rule.origin(x,role))
                self.assertEqual(tuple(v["after"]),rule.triple(x,role))
            item = l02.IDH[v["surface"]+"|"+v["form"]]
            self.assertEqual(item[:3],[role,v["origin"],v["after"]])
            self.assertIn(v["before"],item[3])

    def test_guards(self):
        cond = rule.triple("إذا","COND")
        sudden = rule.triple("إذا","SUR")
        wrong = ("إِذَا","إذ","hrfmufj")
        pool = (cond,sudden,wrong)
        def decide(ids,choices=pool,before=cond):
            return rule.decide("إذا",before,choices,ids,self.ledger)
        self.assertEqual(decide([52540]),("COND",cond))
        self.assertEqual(decide([52545]),("SUR",sudden))
        self.assertEqual(decide([68166]),("TIME",("إِذَا","إذا","zrfzam")))
        for args in (([52540,52545],),([52545],[cond,wrong]),([52545],pool+(sudden,)),
                     ([68166],pool+(rule.triple("إذا","TIME"),)),([52545],pool,wrong),([453],),([0],)):
            with self.assertRaises(ValueError):
                decide(*args)
        self.assertIsNone(rule.decide("أإذا",cond,[cond],[52540],self.ledger))
        self.assertIsNone(rule.triple("وإذ","SUR"))
        self.assertIsNone(rule.triple("فإذا","IDH"))
        self.assertIsNone(decide([]))

    def test_whole_verse(self):
        v = tuple("إذا تشابه لفظان فلا يكفي التطابق وحده للحكم".split())
        idx = defaultdict(list)
        rule.index_verse(idx,v[:-1],99)
        self.assertFalse(rule.align(v,idx))
        rule.index_verse(idx,v,100)
        rule.index_verse(idx,v,200)
        self.assertEqual(rule.align(("قبل",)+v+("بعد",),idx),{1:{100,200}})
        self.assertFalse(rule.align(v[:-1]+("لفظ",),idx))

    def test_offline(self):
        def apply(**updates):
            row = dict(self.edits[Q,11181], **updates)
            data = {"work_id":Q,"selected":[0],"analysis_table":[self.edits[Q,11181]["before"]]}
            l02.apply_work(data,[row],[[0,[1]]])
            return data["analysis_table"][data["selected"][0]]
        self.assertEqual(apply(),["و@إِذًا","و@إذا","WAW@hrfjwb"])
        for bad in (dict(origin="native"),dict(surface="فإذا"),dict(form="idha.condition"),
                    dict(after=["و@إِذًا","و@إذا","FA@hrfjwb"]),dict(before=["إِذَا","إذا","ismshrt"])):
            with self.assertRaises(ValueError):
                apply(**bad)

    def test_cumulative(self):
        cfg = json.loads((HERE / "manifest.json").read_bytes())
        m,d = cfg["selection_patch"],self.patch
        self.assertEqual(cfg["effective_version"],rule.VERSION)
        self.assertEqual(m["sha256"],l02.digest(self.raw))
        self.assertEqual(m["idh_review_sha256"],rule.LEDGER_SHA)
        self.assertEqual(m["idh_totals"],d["idh_totals"])
        self.assertEqual(d["version"],rule.VERSION)
        raw = (HERE / "l02-v9.json").read_bytes()
        self.assertEqual(l02.digest(raw),rule.PRIOR)
        self.assertEqual(d["parent_patch_sha256"],rule.PRIOR)
        self.assertEqual(m["history"]["l02-v9.json"],rule.PRIOR)
        prev = json.loads(raw)
        self.assertEqual(d["changes"][:len(prev["changes"])],prev["changes"])
        for w,groups in prev["works"].items():
            self.assertEqual(d["works"][w][:len(groups)],groups)
        for k in prev.keys()-{"version","changes","works","parent_patch_sha256","totals"}:
            self.assertEqual(d[k],prev[k])
        for w,groups in d["works"].items():
            ords = [n for _,ns in groups for n in ns]
            self.assertEqual(len(ords),len(set(ords)),w)
        for k,added in {"changed":950,"checked":1268,"native":421,"supplement":529,"filled":0,"context":950}.items():
            self.assertEqual(d["totals"][k]-prev["totals"][k],added)
        self.assertEqual(m["changed_tokens"],135784)
        self.assertEqual(m["effective_annotated_tokens"],27850122)


if __name__ == "__main__":
    unittest.main()

