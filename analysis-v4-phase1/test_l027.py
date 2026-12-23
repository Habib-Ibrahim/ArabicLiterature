"""Run with python -m unittest test_l027 in the release directory."""
from collections import Counter, defaultdict
from pathlib import Path
from unittest import TestCase, main
import json
import l02
import l027 as rule

HERE = Path(__file__).resolve().parent
Q = rule.MUSHAF


class TestMan(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ledger = rule.review(HERE)
        cls.raw = (HERE / "l02-v7.json").read_bytes()
        cls.patch = json.loads(cls.raw)
        cls.changes = {(w,n): cls.patch["changes"][k]
                       for w,groups in cls.patch["works"].items()
                       for k,ns in groups for n in ns
                       if cls.patch["changes"][k].get("layer") == "L02.7"}

    def test_exact_candidates(self):
        self.assertEqual(rule.triple("من","REL"), ("مَنْ","من","ismwsl"))
        self.assertEqual(rule.triple("ومن","COND"), ("و@مَنْ","و@من","WAW@ismshrt"))
        self.assertEqual(rule.triple("فمن","INTG"), ("ف@مَنْ","ف@من","FA@ismstfh"))
        self.assertEqual(rule.triple("فمن","V"), ("ف@مَنَّ","ف@منن","FA@f3l01"))
        for x in ("لمن","ممن","منه","أمن","فمنكم","فمَنْ","منّ","المن","منها"):
            self.assertIsNone(rule.triple(x,"REL"))
        prep = ("مِن","من","hrfgrr")
        rel = ("مَنْ","من","ismwsl")
        self.assertEqual(rule.decide("من",prep,[prep,rel],[91],self.ledger), ("REL",rel))
        self.assertEqual(rule.decide("من",prep,[prep,rel],[],self.ledger),None)
        for pool in ([prep],[rel,rel],[("مَن","من","ismwsl")],[("و@مَنْ","و@من","WAW@ismwsl")]):
            with self.assertRaises(ValueError):
                rule.decide("من",prep,pool,[91],self.ledger)
        with self.assertRaises(ValueError):
            rule.decide("من",prep,[prep,rel],[91,48638],self.ledger)

    def test_syntax(self):
        for n,pos in {
                91:"ismwsl", 8987:"f3l01", 11815:"FA@f3l01", 11586:"WAW@ismstfh",
                12356:"WAW@ismstfh", 17835:"WAW@ismstfh", 17850:"WAW@ismwsl",
                38201:"FA@ismshrt", 38204:"WAW@ismshrt", 48638:"ismstfh",
                52608:"FA@ismstfh", 52610:"ismwsl", 66186:"ismwsl", 66188:"WAW@ismshrt",
                73552:"ismwsl", 77433:"FA@ismshrt", 77439:"WAW@ismshrt"}.items():
            self.assertEqual(self.changes[Q,n]["after"][2],pos)
        for n in (89,1523,22,336,52857):
            self.assertNotIn((Q,n),self.changes)
        self.assertEqual(self.changes[Q,48638]["before"],["مَنْ","من","ismwsl"])
        self.assertEqual(sum(r[2]!=r[3] for r in self.ledger.values()),172)
        self.assertEqual(sum(bool(r[-1]) for r in self.ledger.values()),16)
        self.assertEqual(sum(r[4]=="amma" for r in self.ledger.values()),15)
        self.assertEqual(self.ledger[48638][1],"26:221:4")

    def test_full_verses(self):
        index = defaultdict(list)
        text = tuple("إن هذه تذكرة فمن شاء اتخذ إلى ربه سبيلا".split())
        for start in (74553,75273):
            rule.index_verse(index,text,start)
        self.assertEqual(rule.align(("قال",)+text+("انتهى",),index),{4:{74556,75276}})
        self.assertFalse(rule.align(text[:-1],index))
        self.assertFalse(rule.align(text[:-1]+("طريقا",),index))
        self.assertFalse(rule.align(text[:3]+("ومن",)+text[4:],index))
        short = text[2:]
        rule.index_verse(index,short,111)
        self.assertFalse(rule.align(short,index))
        self.assertEqual(len(self.patch["man_verses"]),72)
        self.assertEqual(sum(len(v) for v in self.patch["man_verses"].values()),611)

    def test_offline_guards(self):
        def apply(**updates):
            data = {"work_id":Q,"selected":[0],"analysis_table":[["مِن","من","hrfgrr"]]}
            row = dict(self.changes[Q,91], **updates)
            l02.apply_work(data,[row],[[0,[1]]])
            return data["analysis_table"][data["selected"][0]]
        self.assertEqual(apply(),["مَنْ","من","ismwsl"])
        for bad in (dict(origin="supplement"), dict(form="man.conditional"), dict(surface="ومن"),
                    dict(after=["مَنْ","الذي","ismwsl"]), dict(after=["مِن","من","ismwsl"]),
                    dict(after=["مَنَّ","من","f3l01"]), dict(before=["مَنْ","من","ismwsl"])):
            with self.assertRaises(ValueError):
                apply(**bad)

    def test_parent_and_totals(self):
        m = json.loads((HERE / "manifest.json").read_bytes())
        cfg, d = m["selection_patch"], self.patch
        self.assertEqual(cfg["sha256"],l02.digest(self.raw))
        self.assertEqual(cfg["man_review_sha256"],rule.LEDGER_SHA)
        self.assertEqual(cfg["man_totals"],d["man_totals"])
        self.assertEqual(m["effective_version"],rule.VERSION)
        old = (HERE / "l02-v6.json").read_bytes()
        self.assertEqual(l02.digest(old),rule.PRIOR)
        self.assertEqual(d["parent_patch_sha256"],rule.PRIOR)
        self.assertEqual(cfg["history"]["l02-v6.json"],rule.PRIOR)
        prev = json.loads(old)
        self.assertEqual(d["changes"][:len(prev["changes"])],prev["changes"])
        for w,ns in prev["works"].items():
            self.assertEqual(d["works"][w][:len(ns)],ns)
        for k in prev.keys()-{"version","changes","works","parent_patch_sha256","totals"}:
            self.assertEqual(d[k],prev[k])
        all_positions = [(w,n) for w,entries in d["works"].items() for _,ns in entries for n in ns]
        self.assertEqual(len(set(all_positions)),len(all_positions))
        self.assertEqual(len(all_positions),d["totals"]["changed"])
        self.assertEqual(d["totals"]["changed"],133098)
        for key in ("filled","supplement"):
            self.assertEqual(d["totals"][key],prev["totals"][key])
        stats = d["man_totals"]
        self.assertEqual(stats["screened"],603128)
        self.assertEqual(stats["checked"],stats["changed"]+stats["preserved"])
        self.assertEqual(stats["prepositions"],4741)
        self.assertEqual(len(self.changes),stats["changed"])
        self.assertEqual(len({w for w,n in self.changes}),73)
        self.assertEqual(stats["native"],1319)
        self.assertEqual(stats["supplement"],0)
        self.assertEqual(d["man_review"],{str(k):list(v) for k,v in self.ledger.items()})
        local, outside = Counter(), Counter()
        for (w,n),rule_row in self.changes.items():
            self.assertEqual(rule_row["origin"],"native")
            refs = [n] if w==Q else d["man_verses"][w][str(n)]
            self.assertTrue(refs)
            for src in refs:
                x,ref,initial,role,reason,alternate = self.ledger[src]
                self.assertEqual(rule_row["surface"],x)
                self.assertEqual(rule_row["form"],rule.FORMS[role])
                self.assertIn(reason,d["man_reasons"])
                self.assertEqual(rule_row["after"],list(rule.triple(x,role)))
            (local if w==Q else outside)[role]+=1
        self.assertEqual(local,dict(REL=347,COND=273,INTG=82,V=6))
        self.assertEqual(outside,dict(REL=287,COND=264,INTG=55,V=5))


if __name__ == "__main__":
    main()

