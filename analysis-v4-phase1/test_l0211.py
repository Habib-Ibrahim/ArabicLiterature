"""Regression tests for the L02.11 selection patch and its evidence."""
import json
from collections import Counter, defaultdict
from pathlib import Path
import unittest

import l02
import l0211 as rule

HERE = Path(__file__).resolve().parent
Q = rule.MUSHAF


class RankedReadings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (HERE / "l02-v11.json").read_bytes()
        cls.patch = json.loads(cls.raw)
        cls.ledger = rule.review(HERE)
        cls.edits = {(w,n):cls.patch["changes"][k]
                     for w,groups in cls.patch["works"].items()
                     for k,ns in groups for n in ns
                     if cls.patch["changes"][k].get("layer") == "L02.11"}

    def test_review(self):
        d,ledger = self.patch,self.ledger
        self.assertEqual(d["ten_review"],{str(n):list(r) for n,r in ledger["positions"].items()})
        for name in ("reasons","labels","retained"):
            self.assertEqual(d["ten_"+name],ledger[name])
        self.assertEqual(len(d["ten_review"]),1533)
        self.assertEqual(sum(bool(r[-1]) for r in ledger["positions"].values()),45)
        self.assertEqual(Counter(v["surface"] for (w,_),v in self.edits.items() if w==Q),
            {"فلما":101,"ولما":32,"لما":74,"قبل":95,"بعد":88,"أن":156,"ولكن":72,
             "ما":57,"ألا":67,"أعلم":54,"قبلهم":52,"أمة":49})
        self.assertEqual({tuple(r["after"]) for r in self.edits.values() if r["surface"]=="فلما"},
                         {("ف@لَمَّا","ف@لمّا","FA@zrfzam")})
        self.assertEqual({tuple(r["after"]) for r in self.edits.values() if r["surface"]=="قبلهم"},
                         {("قَبْل@هم","قبل@هم","zrfzam@DMT")})
        for x,counts in (("ما",dict(MR=46,MM=11)), ("أعلم",dict(AV=8,AE=47)),
                         ("أن",dict(AA=419,AH=99,EX=49,LI=22,AP=46,AZ=3)),
                         ("ألا",dict(AT=39,AQ=15,LA=30,EL=2,PH=9,AL=4)),
                         ("ولكن",dict(WL=59,WK=53))):
            self.assertEqual(Counter(v[3] for v in ledger["positions"].values() if v[0]==x),counts)

    def test_homographs(self):
        for n,after in {
            198:"ف@لَمَّا ف@لمّا FA@zrfzam", 4049:"و@لَمَّا و@لم WAW@hrfjzm",
            42331:"و@ل@مَا و@ل@ما WAW@hrfgrr@ismwsl",1182:"ل@مَا ل@ما lamz@ismwsl",
            7566:"ل@مَا ل@ما lamibt@ismwsl",37855:"ل@مَا ل@ما hrfgrr@hrfmas",
            57223:"لَمَّا لمّا hrfexc",63688:"لَمَّا لمّا hrfexc",76552:"لَمَّا لمّا hrfexc",
            76852:"لَمّ لمم ismmas1",30038:"لَمَّا لم hrfjzm",3194:"قِبَل قبل zrfmak",
            30582:"قُبُل قبل ismori",49114:"قِبَل قبل ismori",63722:"بُعْد بعد ismmas1",
            477:"عَلِمَ علم f3l01",3419:"مَا ما hrfmas",3867:"مَا ما ismwsl",
            36070:"أُمَّة أمم ismfemplutak",42551:"أَنْ أن hrftfsr",25324:"أَنْ أن hrfmas",
            31726:"أَنْ أن particle",74593:"أَنْ أنّ hrfinna",41101:"أَنْ@لَا أنّ@لا hrfinna@hrfnaf",
            49042:"أَنْ@لَا أن@لا hrftfsr@hrfjzm"
        }.items():
            self.assertEqual(self.edits[Q,n]["after"],after.split(),n)
        for n in (19439,41145,36484):
            self.assertNotIn((Q,n),self.edits)
        self.assertEqual(self.ledger["positions"][30038][5],"LEM")
        self.assertEqual(self.ledger["positions"][6777][3],"AE")

    def test_matched_contexts(self):
        d = self.patch
        self.assertEqual(len(self.edits),1647)
        self.assertEqual(len(d["ten_verses"]),97)
        evidence = {(w,int(n)):refs for w,t in d["ten_verses"].items() for n,refs in t.items()}
        self.assertEqual(len(evidence),1322)
        evidence.update({(Q,n):[n] for n in self.ledger["positions"]})
        self.assertEqual(len(evidence),2855)
        self.assertTrue(self.edits.keys() <= evidence.keys())
        for loc,refs in evidence.items():
            self.assertEqual(len({self.ledger["positions"][o][2:] for o in refs}),1)
            x,_,_,role,reason,_ = self.ledger["positions"][refs[0]]
            code = x+"|"+role
            self.assertIn(reason,d["ten_reasons"])
            if loc not in self.edits:
                self.assertIn(code,d["ten_retained"])
                continue
            v = self.edits[loc]
            self.assertEqual(v["surface"],x)
            self.assertEqual(v["form"],"ten."+role)
            self.assertEqual(v["origin"],self.ledger["origins"][code])
            self.assertEqual(v["after"],self.ledger["targets"][code])
            item = l02.TEN[x+"|"+v["form"]]
            self.assertEqual(item[:3],[role,v["origin"],v["after"]])
            self.assertIn(v["before"],item[3])
            self.assertNotEqual(v["before"],v["after"])

    def test_guards(self):
        old = tuple(self.edits[Q,3419]["before"])
        relative = ("مَا","ما","ismwsl")
        generic = ("مَا","ما","MA")
        particle = ("مَا","ما","hrfmas")
        pool = (old,relative,generic)
        def decide(ids,choices=pool,before=old):
            return rule.decide("ما",before,choices,ids,self.ledger)
        self.assertEqual(decide([3419]),("MM",particle,"supplement"))
        self.assertEqual(decide([3867]),("MR",relative,"native"))
        for args in (([3419,3867],),([3867],[old]),([3867],pool+(relative,)),
                     ([3419],pool+(particle,)),([3867],pool,generic),([477],),([0],),([],)):
            with self.assertRaises(ValueError):
                decide(*args)

    def test_whole_verse(self):
        v = tuple("فلما تشابه لفظان لم يكف التطابق وحده للحكم".split())
        idx = defaultdict(list)
        rule.index_verse(idx,v[:-1],99)
        self.assertFalse(rule.align(v,idx))
        rule.index_verse(idx,v,100)
        rule.index_verse(idx,v,200)
        self.assertEqual(rule.align(("في",)+v+("هذا",),idx),{1:{100,200}})
        self.assertFalse(rule.align(v[:-1]+("لفظ",),idx))

    def test_offline(self):
        def apply(**updates):
            row = dict(self.edits[Q,198], **updates)
            data = {"work_id":Q,"selected":[0],"analysis_table":[self.edits[Q,198]["before"]]}
            l02.apply_work(data,[row],[[0,[1]]])
            return data["analysis_table"][data["selected"][0]]
        self.assertEqual(apply(),["ف@لَمَّا","ف@لمّا","FA@zrfzam"])
        for bad in (dict(origin="supplement"),dict(surface="ولما"),dict(form="ten.LJ"),
                    dict(after=["ف@لَمَّا","ف@لمّا","WAW@zrfzam"]),dict(before=["إِذَا","إذا","ismshrt"])):
            with self.assertRaises(ValueError):
                apply(**bad)

    def test_cumulative(self):
        cfg = json.loads((HERE / "manifest.json").read_bytes())
        m,d = cfg["selection_patch"],self.patch
        self.assertEqual(cfg["effective_version"],rule.VERSION)
        self.assertEqual(m["sha256"],l02.digest(self.raw))
        self.assertEqual(m["ten_review_sha256"],rule.LEDGER_SHA)
        self.assertEqual(m["ten_totals"],d["ten_totals"])
        self.assertEqual(d["version"],rule.VERSION)
        raw = (HERE / "l02-v10.json").read_bytes()
        self.assertEqual(l02.digest(raw),rule.PRIOR)
        self.assertEqual(d["parent_patch_sha256"],rule.PRIOR)
        self.assertEqual(m["history"]["l02-v10.json"],rule.PRIOR)
        prev = json.loads(raw)
        self.assertEqual(d["changes"][:len(prev["changes"])],prev["changes"])
        for w,groups in prev["works"].items():
            self.assertEqual(d["works"][w][:len(groups)],groups)
        for k in prev.keys()-{"version","changes","works","parent_patch_sha256","totals"}:
            self.assertEqual(d[k],prev[k])
        for w,groups in d["works"].items():
            ords = [n for _,ns in groups for n in ns]
            self.assertEqual(len(ords),len(set(ords)),w)
        for k,added in {"changed":1647,"checked":2855,"native":1370,"supplement":277,"filled":0,"context":1647}.items():
            self.assertEqual(d["totals"][k]-prev["totals"][k],added)
        self.assertEqual(m["changed_tokens"],137431)
        self.assertEqual(m["effective_annotated_tokens"],27850122)


if __name__ == "__main__":
    unittest.main()

