"""Coverage, derivation and clitic tests for L02.16."""
import unittest
from collections import Counter
import json
from pathlib import Path
import l02
import l0216 as r

HERE = Path(__file__).resolve().parent


class Mushaf(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = r.review(HERE)
        cls.raw = (HERE/"l02-v16.json").read_bytes()
        cls.parent = (HERE/"l02-v15.json").read_bytes()
        cls.patch = json.loads(cls.raw)
        cls.edits = {n:cls.patch["changes"][k]for k,ns in cls.patch["works"][r.Q]
                     for n in ns if cls.patch["changes"][k].get("layer")=="L02.16"}
        cls.refs = {a[0]:cls.edits[int(n)] for n,a in cls.patch["mu_refs"].items()}

    def test_hashes(self):
        manifest=json.loads((HERE/"manifest.json").read_bytes())
        cfg=manifest["selection_patch"]
        self.assertEqual(self.raw,l02.encode(r.combine(self.parent,self.ledger)))
        self.assertEqual(l02.digest(self.raw),cfg["history"]["l02-v16.json"])
        self.assertEqual(cfg["history"]["l02-v15.json"],r.PRIOR)
        self.assertEqual(r.LEDGER_SHA,cfg["mu_review_sha256"])
        self.assertEqual(self.patch["version"],r.VERSION)
        self.assertEqual(self.patch["totals"]["changed"],140401)
        self.assertEqual(manifest["annotated_tokens"]+self.patch["totals"]["filled"],27850156)
        self.assertEqual(cfg["mu_totals"],self.patch["mu_totals"])

    def test_only_mushaf(self):
        old=json.loads(self.parent)
        self.assertEqual(old["changes"],self.patch["changes"][:-42])
        for wid,groups in old["works"].items():
            new=self.patch["works"][wid]
            self.assertEqual(groups,new[:-42] if wid==r.Q else new)
        self.assertEqual(len(self.edits),624)
        self.assertEqual(Counter(t["origin"]for t in self.edits.values()),{"native":284,"supplement":340})
        self.assertEqual(sum(t["before"] is None for t in self.edits.values()),16)
        self.assertEqual(set(map(str,self.edits)),set(self.ledger["positions"]))
        for n,t in self.edits.items():
            entry=self.ledger["rules"][self.ledger["positions"][str(n)][0]]
            self.assertEqual(entry[:4],l02.MUSHAF_16[t["form"]])
            self.assertEqual(t["after"],entry[2])
            self.assertEqual(t["before"],entry[1])
            self.assertEqual(t["surface"],entry[0])
            self.assertNotEqual(t["before"],t["after"])

    def test_fatiha(self):
        self.assertEqual(self.edits[18]["after"],["هَدَى@نا","هدي@نا","f3l01@DMT"])
        self.assertEqual(self.edits[26]["after"],["ال@مَغْضُوب","ال@غضب","ART@adj1pas"])
        self.assertEqual([self.patch["mu_refs"][n][0]for n in ("18","26")],["1:6:1","1:7:6"])

    def test_lan(self):
        self.assertEqual(self.refs["2:88:5"]["after"],["لَعَنَ@هم","لعن@هم","f3l01@DMT"])
        self.assertEqual(self.edits[1475],self.refs["2:88:5"])
        self.assertEqual(sum("لعن"in v["after"][1].split("@")for v in self.edits.values()),20)
        self.assertEqual(self.refs["33:68:6"]["after"][2],"WAW@f3l01@DMT")
        self.assertEqual(self.refs["33:68:7"]["after"][2],"ismmas1")
        self.assertEqual(self.refs["4:47:22"]["after"][2],"f3l01")
        for loc in ("24:23:7","5:78:1","5:64:8"):
            self.assertTrue(self.refs[loc]["after"][2].endswith("f3l01pas"))
        for loc in ("3:61:22","24:7:3"):
            self.assertEqual(self.refs[loc]["after"][0],"لَعْنَة")
        self.assertEqual(self.refs["7:38:17"]["after"][2],"f3l01")

    def test_open(self):
        held=self.patch["mu_open"]
        self.assertEqual(held,self.ledger["open"])
        self.assertEqual(len(held),166)
        self.assertTrue(set(held).isdisjoint(self.patch["mu_refs"]))
        self.assertEqual({v[1] for v in held.values()if v[2]=="Interpretation"},{"18:19:28","39:19:1"})
        self.assertEqual(sum(d["surface"]=="أيها"for d in self.edits.values()),149)
        self.assertEqual(sum(d["surface"]=="أمر"for d in self.edits.values()),24)
        self.assertEqual(self.refs["53:59:1"]["after"][2],"hrfstf@FA@hrfgrr")
        self.assertEqual(self.refs["16:17:1"]["after"][2],"hrfstf@FA@ismwsl")

    def test_reject_drift(self):
        with self.assertRaises(ValueError):
            r.combine(b"{}",self.ledger)
        t=self.edits[1475]
        for bad in (dict(surface="عنهم"),dict(after=["لَعْن","لعن","ismmas1"]),dict(origin="supplement")):
            with self.assertRaises(ValueError):
                l02.apply_work({"analysis_table":[t["before"]],"selected":[0]},[{**t,**bad}],[[0,[1]]])


if __name__=="__main__":
    unittest.main()
