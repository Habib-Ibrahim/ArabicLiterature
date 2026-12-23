"""Regression tests for the L02.13 selection patch and its evidence."""
import json
from collections import Counter, defaultdict
from pathlib import Path
import unittest

import l02
import l0213 as rule

HERE = Path(__file__).resolve().parent
Q = rule.MUSHAF


class NextTenFromQila(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (HERE / "l02-v13.json").read_bytes()
        cls.patch = json.loads(cls.raw)
        cls.ledger = rule.review(HERE)
        cls.edits = {(w,n):cls.patch["changes"][k]
                     for w,groups in cls.patch["works"].items()
                     for k,ns in groups for n in ns
                     if cls.patch["changes"][k].get("layer") == "L02.13"}

    def test_review(self):
        d,ledger = self.patch,self.ledger
        self.assertEqual(d["batch_review"],{str(n):list(r) for n,r in ledger["positions"].items()})
        for name in ("reasons","labels","retained"):
            self.assertEqual(d["batch_"+name],ledger[name])
        self.assertEqual(len(d["batch_review"]),394)
        self.assertEqual(sum(bool(r[-1]) for r in ledger["positions"].values()),2)
        self.assertEqual(Counter(v["surface"] for (w,_),v in self.edits.items() if w==Q),
            {"قيل":34,"حق":34,"أوتوا":32,"هدى":31,"آمنا":31,
             "تكذبان":31,"لمن":37,"اتقوا":29,"وعد":29,"يروا":27})
        self.assertEqual({v["surface"] for v in self.edits.values() if v["origin"]=="supplement"},{"لمن"})
        for x,counts in (
            ("لمن",dict(LZ_MIN=24,LF_MIN=4,ASK=4,FOR_REL=57,LZ_REL=2,LI_REL=2,OATH_C=1)),
            ("قيل",dict(SAID=34)), ("حق",dict(DUE=7,FULL=7,TRUE=12,RIGHT=8)),
            ("أوتوا",dict(GIVEN=32)), ("هدى",dict(GUIDANCE=32,GUIDED=6)),
            ("آمنا",dict(BELIEVE=31,SAFE_A=3,SAFE_O=1,SAFE_H=1,SAFE_K=1)),
            ("تكذبان",dict(DENY2=31)), ("اتقوا",dict(GUARD_P=15,GUARD_I=14)),
            ("وعد",dict(PROMISE=25,PROMISED_A=10,PROMISED_P=3)),
            ("يروا",dict(SEE_NEG=18,SEE_COND=6,SEE_SUB=3))):
            self.assertEqual(Counter(v[3] for v in ledger["positions"].values() if v[0]==x),counts)

    def test_voice_and_segmentation(self):
        for n,after in {
            123:"قِيلَ قول f3l01pas", 1716:"أُؤْتِيَ أتي f3l04pas",
            19707:"حَقَّ حقق f3l01", 27407:"حَقّ حقق ismtak",
            36:"هُدًى هدي ismmas1", 34799:"هَدَى هدي f3l01",
            93:"آمَنَ أمن f3l04", 3985:"اِتَّقَى وقي f3l08", 5849:"اِتَّقَى وقي f3l08",
            11848:"وَعَدَ وعد f3l01", 32697:"وُعِدَ وعد f3l01pas",
            68116:"رَأَى رأي f3l01",68530:"رَأَى رأي f3l01",
            2330:"ل@مِن ل@من lamz@hrfgrr", 3771:"ل@مِنْ ل@من lamibt@hrfgrr",
            1783:"ل@مَنْ ل@من lamibt@ismwsl",9634:"ل@مَنْ ل@من lamz@ismwsl",
            19502:"لَ@مَنْ ل@من particle@ismshrt",
        }.items():
            self.assertEqual(self.edits[Q,n]["after"],after.split())
        for n in (16427,32830,44848,60680):
            self.assertEqual(self.edits[Q,n]["after"],["ل@مَنْ","ل@من","hrfgrr@ismstfh"])
        for n in (2244,7821,33453,50758,52223,62238,2790,4575,62522):
            self.assertNotIn((Q,n),self.edits)
        rows=self.ledger["positions"]
        self.assertEqual(rows[1783][3:6:2],("LI_REL","OATH_C"))
        self.assertEqual(rows[19502][3:6:2],("OATH_C","OATH_R"))
        self.assertEqual(rows[2790][3],"FOR_REL")
        self.assertEqual(rows[64942][3],"SAID")
        self.assertEqual(rows[64944][3],"PROMISE")
        self.assertEqual(rows[64946][3],"TRUE")
        for n in (68116,68530):
            self.assertEqual(rows[n][3],"SEE_COND")
        self.assertEqual(rows[27921][3],"SEE_SUB")
        self.assertEqual(rows[16335][3],"SEE_NEG")

    def test_matched_contexts(self):
        d = self.patch
        self.assertEqual(len(self.edits),660)
        self.assertEqual(len(d["batch_verses"]),64)
        evidence = {(w,int(n)):refs for w,t in d["batch_verses"].items() for n,refs in t.items()}
        self.assertEqual(len(evidence),394)
        self.assertEqual(Counter(map(len,evidence.values())),{1:392,2:2})
        evidence.update({(Q,n):[n] for n in self.ledger["positions"]})
        self.assertEqual(len(evidence),788)
        self.assertTrue(self.edits.keys() <= evidence.keys())
        for loc,refs in evidence.items():
            self.assertEqual(len({self.ledger["positions"][o][2:] for o in refs}),1)
            x,_,_,role,reason,_ = self.ledger["positions"][refs[0]]
            code = x+"|"+role
            self.assertIn(reason,d["batch_reasons"])
            if loc not in self.edits:
                self.assertIn(code,d["batch_retained"])
                continue
            v = self.edits[loc]
            self.assertEqual(v["surface"],x)
            self.assertEqual(v["form"],"batch."+role)
            self.assertEqual(v["origin"],self.ledger["origins"][code])
            self.assertEqual(v["after"],self.ledger["targets"][code])
            item = l02.BATCH[x+"|"+v["form"]]
            self.assertEqual(item[:3],[role,v["origin"],v["after"]])
            self.assertIn(v["before"],item[3])
            self.assertNotEqual(v["before"],v["after"])

    def test_guards(self):
        old = ("ل@مَن","ل@من","hrfgrr@ismwsl")
        ask = ("ل@مَنْ","ل@من","hrfgrr@ismstfh")
        supplement = ("ل@مَنْ","ل@من","lamibt@ismwsl")
        pool = (old,ask)
        def decide(ids,choices=pool,before=old):
            return rule.decide("لمن",before,choices,ids,self.ledger)
        self.assertEqual(decide([16427]),("ASK",ask,"native"))
        self.assertEqual(decide([2790]),("FOR_REL",old,"native"))
        self.assertEqual(decide([1783]),("LI_REL",supplement,"supplement"))
        for args in (([2790,16427],),([16427],[old]),([16427],pool+(ask,)),
                     ([16427],pool,ask),([93],),([0],),([],),([1783],pool+(supplement,))):
            with self.assertRaises(ValueError):
                decide(*args)

    def test_whole_verse(self):
        v = tuple("وإذا قيل لهم لا تفسدوا في الأرض قالوا إنما نحن مصلحون".split())
        idx = defaultdict(list)
        rule.index_verse(idx,v[:7],99)
        self.assertFalse(rule.align(v,idx))
        rule.index_verse(idx,v,100)
        rule.index_verse(idx,v,200)
        self.assertEqual(rule.align(("في",)+v+("هذا",),idx),{2:{101,201}})
        self.assertFalse(rule.align(v[:-1]+("لفظ",),idx))

    def test_offline(self):
        def apply(**updates):
            row=dict(self.edits[Q,1783], **updates)
            data={"work_id":Q,"selected":[0],"analysis_table":[self.edits[Q,1783]["before"]]}
            l02.apply_work(data,[row],[[0,[1]]])
            return data["analysis_table"][data["selected"][0]]
        self.assertEqual(apply(),["ل@مَنْ","ل@من","lamibt@ismwsl"])
        for bad in (dict(origin="native"),dict(surface="من"),dict(form="batch.ASK"),
                    dict(after=["ل@مِن","ل@من","lamz@hrfgrr"]),dict(before=["مَنْ","من","ismwsl"])):
            with self.assertRaises(ValueError):
                apply(**bad)

    def test_cumulative(self):
        cfg = json.loads((HERE / "manifest.json").read_bytes())
        m,d = cfg["selection_patch"],self.patch
        self.assertEqual(cfg["effective_version"],rule.VERSION)
        self.assertEqual(m["sha256"],l02.digest(self.raw))
        self.assertEqual(m["batch_review_sha256"],rule.LEDGER_SHA)
        self.assertEqual(m["batch_totals"],d["batch_totals"])
        self.assertEqual(d["version"],rule.VERSION)
        raw = (HERE / "l02-v12.json").read_bytes()
        self.assertEqual(l02.digest(raw),rule.PRIOR)
        self.assertEqual(d["parent_patch_sha256"],rule.PRIOR)
        self.assertEqual(m["history"]["l02-v12.json"],rule.PRIOR)
        prev = json.loads(raw)
        self.assertEqual(d["changes"][:len(prev["changes"])],prev["changes"])
        for w,groups in prev["works"].items():
            self.assertEqual(d["works"][w][:len(groups)],groups)
        for k in prev.keys()-{"version","changes","works","parent_patch_sha256","totals"}:
            self.assertEqual(d[k],prev[k])
        for w,groups in d["works"].items():
            ords = [n for _,ns in groups for n in ns]
            self.assertEqual(len(ords),len(set(ords)),w)
        for k,added in {"changed":660,"checked":788,"native":646,"supplement":14,"filled":0,"context":660}.items():
            self.assertEqual(d["totals"][k]-prev["totals"][k],added)
        self.assertEqual(m["changed_tokens"],139101)
        self.assertEqual(m["effective_annotated_tokens"],27850122)


if __name__ == "__main__":
    unittest.main()
