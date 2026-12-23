"""Regression tests for the L02.8 selection patch and its evidence."""
import json
from collections import Counter, defaultdict
from pathlib import Path
import unittest

import l02
import l028 as rule

HERE = Path(__file__).resolve().parent
Q = rule.MUSHAF


class Inna(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (HERE / "l02-v8.json").read_bytes()
        cls.patch = json.loads(cls.raw)
        cls.ledger = rule.review(HERE)
        cls.edits = {(w,n):cls.patch["changes"][k]
                     for w,groups in cls.patch["works"].items()
                     for k,ns in groups for n in ns
                     if cls.patch["changes"][k].get("layer") == "L02.8"}

    def test_examples(self):
        for n,ref,selection in (
            (66,"2:6:1",["إِنَّ","إنّ","hrfinna"]),
            (945,"2:61:33",["ف@إِنَّ","ف@ان","FA@hrfinna"]),
            (1179,"2:74:12",["و@إِنَّ","و@إن","WAW@hrfinna"]),
            (1263,"2:78:8",["و@إِنْ","و@ان","WAW@hrfnaf"]),
            (4462,"2:230:1",["ف@إِنْ","ف@ان","FA@hrfsrt"]),
            (7430,"3:75:12",["إِنْ","ان","hrfsrt"]),
            (12466,"4:128:1",["و@إِنْ","و@ان","WAW@hrfsrt"]),
            (31681,"12:91:7",["و@إِنْ","و@إنّ","WAW@hrfinna"]),
            (33616,"14:46:7",["و@إِنْ","و@ان","WAW@hrfnaf"]),
            (40774,"20:63:2",["إِنْ","إنّ","hrfinna"]),
            (48037,"26:113:1",["إِنْ","ان","hrfnaf"]),
            (57221,"36:32:1",["و@إِنْ","و@ان","WAW@hrfnaf"]),
            (76549,"86:4:1",["إِنْ","ان","hrfnaf"]),
        ):
            self.assertEqual(self.ledger[n][1],ref)
            self.assertEqual(self.edits[Q,n]["after"],selection)
        self.assertEqual(self.ledger[33616][-1],"COND")
        self.assertEqual(self.ledger[65471][-1],"EXTRA")
        for n in (41804,64104):
            self.assertEqual(self.ledger[n][-1],"NEG")
            self.assertNotIn((Q,n),self.edits)

    def test_comparison(self):
        self.assertEqual({str(k):list(v) for k,v in self.ledger.items()},self.patch["inna_review"])
        self.assertEqual(self.patch["inna_reasons"],rule.REASONS)
        self.assertEqual(Counter((a,b) for _,_,a,b,_,_ in self.ledger.values()),{
            ("ACC","ACC"):761,("NEG","NEG"):114,("COND","COND"):486,
            ("CERT","LIGHT"):5,("COND","LIGHT"):19,("COND","NEG"):3})
        self.assertEqual(Counter(v["surface"] for (w,_),v in self.edits.items() if w==Q),
                         {"إن":356,"وإن":69,"فإن":16})
        self.assertEqual(Counter(v["form"] for (w,_),v in self.edits.items() if w==Q),
                         {"inna.heavy":277,"in.negative":117,"in.conditional":23,"in.lightened":24})

    def test_evidence(self):
        d = self.patch
        self.assertEqual(len(self.edits),838)
        self.assertEqual(len(d["inna_verses"]),79)
        evidence = {(w,int(n)):refs for w,t in d["inna_verses"].items() for n,refs in t.items()}
        self.assertEqual(evidence.keys(),{k for k in self.edits if k[0]!=Q})
        self.assertEqual(Counter(map(len,evidence.values())),{1:395,2:1,5:1})
        for (w,n),v in self.edits.items():
            refs = [n] if w==Q else evidence[w,n]
            for ref in refs:
                x,_,_,role,reason,_ = self.ledger[ref]
                self.assertEqual(v["surface"],x)
                self.assertEqual(v["form"],rule.FORMS[role])
                self.assertEqual(v["origin"],rule.SOURCES[role])
                self.assertEqual(tuple(v["after"]),rule.triple(x,role))
                self.assertIn(reason,rule.REASONS)
            item = l02.INNA[v["surface"]+"|"+v["form"]]
            self.assertEqual(item[:3],[role,v["origin"],v["after"]])
            self.assertIn(v["before"],item[3])

    def test_guards(self):
        bare = rule.triple("إن","ACC")
        cond = rule.triple("إن","COND")
        neg = rule.triple("إن","NEG")
        pool = [bare,cond]
        def decide(ids,candidates=pool):
            return rule.decide("إن",bare,candidates,ids,self.ledger)
        self.assertEqual(decide([48037]),("NEG",neg))
        self.assertEqual(decide([4906]),("COND",cond))
        for args in (([4906,48037],),([4906],[bare]),([4906],pool+[cond]),([48037],pool+[neg]),
                     ([31681],),([0],),([4906],[cond])):
            with self.assertRaises(ValueError):
                decide(*args)
        self.assertIsNone(rule.decide("إنما",bare,pool,[66],self.ledger))
        self.assertIsNone(decide([]))
        prior = ("و@إِن","و@إن","WAW@hrfsrt")
        self.assertEqual(rule.decide("وإن",prior,[prior],[295],self.ledger),("COND",prior))

    def test_whole_verse(self):
        v = tuple("إن هذا مثال لاختبار مطابقة الألفاظ داخل الفقرة".split())
        idx = defaultdict(list)
        rule.index_verse(idx,v[:-1],99)
        self.assertFalse(rule.align(v,idx))
        rule.index_verse(idx,v,100)
        rule.index_verse(idx,v,200)
        self.assertEqual(rule.align(("قبل",)+v+("بعد",),idx),{1:{100,200}})
        self.assertFalse(rule.align(v[:-1]+("لفظ",),idx))

    def test_offline(self):
        def apply(**updates):
            row = dict(self.edits[Q,31681], **updates)
            data = {"work_id":Q,"selected":[0],"analysis_table":[self.edits[Q,31681]["before"]]}
            l02.apply_work(data,[row],[[0,[1]]])
            return data["analysis_table"][data["selected"][0]]
        self.assertEqual(apply(),["و@إِنْ","و@إنّ","WAW@hrfinna"])
        for bad in (dict(origin="native"),dict(surface="فإن"),dict(form="in.negative"),
                    dict(after=["و@إِنَّ","و@إنّ","WAW@hrfinna"]),dict(before=["إِنْ","ان","hrfsrt"])):
            with self.assertRaises(ValueError):
                apply(**bad)

    def test_cumulative(self):
        cfg = json.loads((HERE / "manifest.json").read_bytes())
        m,d = cfg["selection_patch"],self.patch
        self.assertEqual(cfg["effective_version"],rule.VERSION)
        self.assertEqual(m["sha256"],l02.digest(self.raw))
        self.assertEqual(m["inna_review_sha256"],rule.LEDGER_SHA)
        self.assertEqual(m["inna_totals"],d["inna_totals"])
        self.assertEqual(d["version"],rule.VERSION)
        raw = (HERE / "l02-v7.json").read_bytes()
        self.assertEqual(l02.digest(raw),rule.PRIOR)
        self.assertEqual(d["parent_patch_sha256"],rule.PRIOR)
        self.assertEqual(m["history"]["l02-v7.json"],rule.PRIOR)
        prev = json.loads(raw)
        self.assertEqual(d["changes"][:len(prev["changes"])],prev["changes"])
        for w,groups in prev["works"].items():
            self.assertEqual(d["works"][w][:len(groups)],groups)
        for k in prev.keys()-{"version","changes","works","parent_patch_sha256","totals"}:
            self.assertEqual(d[k],prev[k])
        for w,groups in d["works"].items():
            ords = [n for _,ns in groups for n in ns]
            self.assertEqual(len(ords),len(set(ords)),w)
        for k,added in {"changed":838,"checked":2765,"native":592,"supplement":246,"filled":0,"context":838}.items():
            self.assertEqual(d["totals"][k]-prev["totals"][k],added)
        self.assertEqual(m["changed_tokens"],133936)
        self.assertEqual(m["effective_annotated_tokens"],27850122)


if __name__ == "__main__":
    unittest.main()

