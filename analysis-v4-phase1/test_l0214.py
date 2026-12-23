"""Source, clitic, exception and predecessor tests for the L02.14 review."""
from collections import Counter
import json
from pathlib import Path
import unittest

import l02
import l0214 as rule

HERE = Path(__file__).resolve().parent
Q = rule.MUSHAF


class JaaReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (HERE / "l02-v14.json").read_bytes()
        cls.patch = json.loads(cls.raw)
        cls.ledger = rule.review(HERE)
        cls.edits = {(w,n):cls.patch["changes"][k]
                     for w,groups in cls.patch["works"].items()
                     for k,ns in groups for n in ns
                     if cls.patch["changes"][k].get("layer") == "L02.14"}
        cls.rows = {(w,n):cls.ledger["rules"][code]
                    for w,groups in cls.ledger["groups"].items()
                    for code,ns in groups for n in ns}

    def test_positions(self):
        d = self.patch
        self.assertEqual(len(self.rows),sum(len(ns) for gs in self.ledger["groups"].values() for _,ns in gs))
        self.assertEqual(d["jaa_review"],self.ledger["positions"])
        for f in ("labels","reasons"):
            self.assertEqual(d["jaa_"+f],self.ledger[f])
        self.assertEqual(Counter(row[3] for row in self.rows.values()),
                         dict(native=96,supplement=94,prior=63,retain=210))
        self.assertEqual(set(self.edits),{key for key,v in self.rows.items() if v[1] != v[2]})
        for key,v in self.edits.items():
            row = self.rows[key]
            self.assertEqual(row[:4],[v["surface"],v["before"],v["after"],v["origin"]])
            self.assertEqual(l02.JAA[v["form"]],row[:4])
            self.assertEqual(v["form"].split(".")[1],row[-1])
        self.assertEqual(len({w for w,n in self.edits}),28)
        self.assertEqual(sum(v["before"] is None for v in self.edits.values()),18)

    def test_mushaf(self):
        d = self.patch
        self.assertEqual(len(d["jaa_review"]),278)
        self.assertEqual(len(d["jaa_retained"]),160)
        self.assertEqual(len(d["jaa_protected"]),41)
        self.assertEqual(Counter(v["origin"] for (w,n),v in self.edits.items() if w==Q),
                         dict(native=55,supplement=22))
        self.assertEqual(sum(v["before"] is None for (w,n),v in self.edits.items() if w==Q),13)
        for n,r in d["jaa_review"].items():
            x,old,new,status,role = self.rows[Q,int(n)]
            self.assertEqual(r[:5],[x,r[1],"V",role,role])
            self.assertNotIn("adj1act",new[2])
            self.assertEqual(n in d["jaa_retained"],status=="retain")
            self.assertEqual(int(n) in d["jaa_protected"],status=="prior")
            if status=="prior":
                self.assertEqual(x,"جاءهم")
        self.assertEqual(Counter(v[3] for (w,n),v in self.rows.items() if w==Q and v[0]=="جاءكم"),
                         {"native":24,"retain":1})
        self.assertEqual(self.rows[Q,60966][3],"retain")
        self.assertEqual(self.rows[Q,1460][1:3],
                         [["جَاءٍ@كم","جيأ@كم","adj1act@DMT"],["جَاءَ@كم","جيأ@كم","f3l01@DMT"]])

    def test_morphology(self):
        self.assertEqual(self.rows[Q,10664][2],["جَاءَ","جيأ","f3l01"])
        self.assertEqual(self.rows[Q,14026][2],["جَاءَ@نا","جيأ@نا","f3l01@DMT"])
        self.assertEqual(self.rows[Q,20145][2],["جَاءَ@هم","جيأ@هم","f3l01@DMT"])
        self.assertEqual(self.rows[Q,52056][2][2],"particle@f3l01@DMT")
        self.assertEqual(self.rows[Q,60356][2][2],"WAW@f3l01pas")
        self.assertEqual(self.rows[Q,63716][-1],"READ")
        roles = {v[0]:v[2][2] for (w,n),v in self.rows.items() if w==Q}
        self.assertEqual(roles["فأجاءها"],"FA@f3l04@DMT")
        self.assertEqual(roles["أجئتنا"],"hrfstf@f3l01@DMT")
        self.assertEqual(roles["جئتمونا"],"f3l01@DMT")
        self.assertEqual(roles["فجاءته"],"FA@f3l01@DMT")
        self.assertEqual(self.patch["jaa_verses"],self.ledger["verses"])
        matches = self.ledger["verses"]
        self.assertEqual(sum(map(len,matches.values())),185)
        self.assertEqual(len(matches),40)
        for wid,positions in matches.items():
            for n,refs in positions.items():
                self.assertEqual(len(refs),1)
                r = self.rows[wid,int(n)]
                self.assertEqual(r,self.rows[Q,refs[0]])
                self.assertNotIn(r[0],rule.BARE)
        self.assertEqual(sum(w != Q for w,n in self.edits),113)
        self.assertEqual(sum(v["surface"]=="جاءكم" for v in self.edits.values()),39)
        self.assertEqual(sum(v["surface"]=="جاءهم" for v in self.edits.values()),0)
        self.assertNotIn("جائيكم",{v["surface"] for v in self.edits.values()})

    def test_exact_quote_boundaries(self):
        words = "أ ب ج د جاءكم ه و ز".split()
        tokens = list(enumerate(words,1))
        source = [(1,tokens)]
        idx = rule.anchor_index(source,{"positions":{"5":[]}})
        self.assertEqual(rule.align(tokens,idx),{"5":[5]})
        self.assertEqual(rule.align(tokens[:-1],idx),{})
        self.assertEqual(rule.align(tokens[1:],idx),{})
        self.assertEqual(rule.align(tokens[:4]+[(5,"جاءك")]+tokens[5:],idx),{})
        self.assertEqual(rule.align(tokens[:6]+[(7,"ك")]+tokens[7:],idx),{})
        self.assertFalse(rule.anchor_index([(1,tokens[:-1])],{"positions":{"5":[]}}))
        self.assertFalse(rule.anchor_index([(1,tokens[:4]+[(5,"جاء")]+tokens[5:])],{"positions":{"5":[]}}))
        self.assertEqual(rule.align([(1,"ثم")]+list(enumerate(words,2)),idx),{"6":[5]})

    def test_reject_wrong_transition(self):
        import copy
        row = copy.deepcopy(self.edits[Q,1460])
        for k,bad in (("after",row["before"]),("origin","supplement"),("surface","جائيكم")):
            data = {"work_id":Q,"selected":[0],"analysis_table":[row["before"]]}
            with self.assertRaises(ValueError):
                l02.apply_work(data,[dict(row,**{k:bad})],[(0,[1])])

    def test_prior_and_version(self):
        cfg = json.loads((HERE / "manifest.json").read_bytes())
        m,d = cfg["selection_patch"],self.patch
        self.assertEqual(cfg["effective_version"],rule.VERSION)
        self.assertEqual(m["sha256"],l02.digest(self.raw))
        self.assertEqual(m["jaa_review_sha256"],rule.LEDGER_SHA)
        self.assertEqual(m["jaa_totals"],d["jaa_totals"])
        self.assertEqual(d["version"],rule.VERSION)
        raw = (HERE / "l02-v13.json").read_bytes()
        self.assertEqual(l02.digest(raw),rule.PRIOR)
        self.assertEqual(d["parent_patch_sha256"],rule.PRIOR)
        self.assertEqual(m["history"]["l02-v13.json"],rule.PRIOR)
        prev = json.loads(raw)
        self.assertEqual(d["changes"][:len(prev["changes"])],prev["changes"])
        for w,groups in prev["works"].items():
            self.assertEqual(d["works"][w][:len(groups)],groups)
        for k in prev.keys()-{"version","changes","works","parent_patch_sha256","totals"}:
            self.assertEqual(d[k],prev[k])
        for w,groups in d["works"].items():
            ords = [n for _,ns in groups for n in ns]
            self.assertEqual(len(ords),len(set(ords)),w)
        for k,added in {"changed":190,"checked":400,"native":96,"supplement":94,"filled":18,"context":190}.items():
            self.assertEqual(d["totals"][k]-prev["totals"][k],added)
        self.assertEqual(m["changed_tokens"],139291)
        self.assertEqual(m["effective_annotated_tokens"],27850140)


if __name__ == "__main__":
    unittest.main()
