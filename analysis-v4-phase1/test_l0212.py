"""Regression tests for the L02.12 selection patch and its evidence."""
import json
from collections import Counter, defaultdict
from pathlib import Path
import unittest

import l02
import l0212 as rule

HERE = Path(__file__).resolve().parent
Q = rule.MUSHAF


class Ranks23To32(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (HERE / "l02-v12.json").read_bytes()
        cls.patch = json.loads(cls.raw)
        cls.ledger = rule.review(HERE)
        cls.edits = {(w,n):cls.patch["changes"][k]
                     for w,groups in cls.patch["works"].items()
                     for k,ns in groups for n in ns
                     if cls.patch["changes"][k].get("layer") == "L02.12"}

    def test_review(self):
        d,ledger = self.patch,self.ledger
        self.assertEqual(d["ranks_review"],{str(n):list(r) for n,r in ledger["positions"].items()})
        for name in ("reasons","labels","retained"):
            self.assertEqual(d["ranks_"+name],ledger[name])
        self.assertEqual(len(d["ranks_review"]),1332)
        self.assertEqual(sum(bool(r[-1]) for r in ledger["positions"].values()),4)
        self.assertEqual(Counter(v["surface"] for (w,_),v in self.edits.items() if w==Q),
            {"أنزل":47,"أفلا":45,"على":44,"واتقوا":42,"جاءهم":41,
             "يحب":39,"لم":39,"كذبوا":39,"علم":38,"عند":119})
        self.assertEqual({v["surface"] for v in self.edits.values() if v["origin"]=="supplement"},{"أفلا"})
        self.assertEqual({tuple(v["after"]) for v in self.edits.values() if v["surface"]=="أفلا"},
                         {("أَ@ف@لَا","أ@ف@لا","hrfstf@FA@hrfnaf")})
        for x,counts in (("أنزل",dict(NZA=47,NZP=47,NZI=1)), ("واتقوا",dict(WTP=4,WTI=38)),
                         ("لم",dict(LAM=163,WHY=15)), ("كذبوا",dict(K1A=4,K1P=1,K2A=37,K2P=1)),
                         ("علم",dict(KN=48,KNOW=9,TEACH=3)),
                         ("عند",dict(IN_SRC=21,IN_LOC=9,IN_PRES=8,IN_REL=81))):
            self.assertEqual(Counter(v[3] for v in ledger["positions"].values() if v[0]==x),counts)

    def test_voice_and_segmentation(self):
        for n,after in {
            49:"أُنْزِلَ نزل f3l04pas",52:"أُنْزِلَ نزل f3l04pas",
            675:"أَ@ف@لَا أ@ف@لا hrfstf@FA@hrfnaf",2561:"عَلَى علو hrfgrr",
            705:"و@اِتَّقَى و@وقي WAW@f3l08",1802:"و@اِتَّقَى و@وقي WAW@f3l08",
            31961:"جَاءَ@هم جيأ@هم f3l01@DMT",12866:"أَحَبَّ حبب f3l04",
            3689:"لَمْ لم hrfjzm",7269:"لِمَ لم ismstfh",
            16790:"كُذِّبَ كذب f3l02pas",31960:"كُذِبَ كذب f3l01pas",
            6327:"كَذَّبَ كذب f3l02",68868:"عَلَّمَ علم f3l02",
            77226:"عَلَّمَ علم f3l02",77228:"عَلَّمَ علم f3l02",
            1276:"عِنْد عند zrfmak",43605:"عِنْد عند zrfmak"
        }.items():
            self.assertEqual(self.edits[Q,n]["after"],after.split(),n)
        for n,role in [(16118,"NZI"),(12648,"NZA"),(13192,"NZA"),(25602,"K1A"),
                       (45934,"KNOW"),(14470,"LAM"),(38992,"LAM"),(59,"PREP")]:
            self.assertNotIn((Q,n),self.edits)
            self.assertEqual(self.ledger["positions"][n][3],role)
        self.assertEqual(self.ledger["positions"][31960][5],"K2P")
        self.assertEqual(self.ledger["positions"][12648][5],"NZP")
        for n in (19694,19725):
            self.assertEqual(self.ledger["positions"][n][5],"IN_TIME")

    def test_matched_contexts(self):
        d = self.patch
        self.assertEqual(len(self.edits),1010)
        self.assertEqual(len(d["ranks_verses"]),106)
        evidence = {(w,int(n)):refs for w,t in d["ranks_verses"].items() for n,refs in t.items()}
        self.assertEqual(len(evidence),1415)
        self.assertEqual(Counter(map(len,evidence.values())),{1:1398,2:16,5:1})
        evidence.update({(Q,n):[n] for n in self.ledger["positions"]})
        self.assertEqual(len(evidence),2747)
        self.assertTrue(self.edits.keys() <= evidence.keys())
        for loc,refs in evidence.items():
            self.assertEqual(len({self.ledger["positions"][o][2:] for o in refs}),1)
            x,_,_,role,reason,_ = self.ledger["positions"][refs[0]]
            code = x+"|"+role
            self.assertIn(reason,d["ranks_reasons"])
            if loc not in self.edits:
                self.assertIn(code,d["ranks_retained"])
                continue
            v = self.edits[loc]
            self.assertEqual(v["surface"],x)
            self.assertEqual(v["form"],"ranks."+role)
            self.assertEqual(v["origin"],self.ledger["origins"][code])
            self.assertEqual(v["after"],self.ledger["targets"][code])
            item = l02.RANKS[x+"|"+v["form"]]
            self.assertEqual(item[:3],[role,v["origin"],v["after"]])
            self.assertIn(v["before"],item[3])
            self.assertNotEqual(v["before"],v["after"])

    def test_guards(self):
        active = ("أَنْزَلَ","نزل","f3l04")
        passive = ("أُنْزِلَ","نزل","f3l04pas")
        wrong = ("نَزَلَ","نزل","f3l01")
        pool = (active,passive,wrong)
        def decide(ids,choices=pool,before=active):
            return rule.decide("أنزل",before,choices,ids,self.ledger)
        self.assertEqual(decide([49]),("NZP",passive,"native"))
        self.assertEqual(decide([13192]),("NZA",active,"native"))
        self.assertEqual(decide([16118]),("NZI",active,"native"))
        for args in (([49,13192],),([49],[active]),([49],pool+(passive,)),
                     ([49],pool,wrong),([675],),([0],),([],)):
            with self.assertRaises(ValueError):
                decide(*args)
        old = tuple(self.edits[Q,675]["before"])
        after = tuple(self.edits[Q,675]["after"])
        with self.assertRaises(ValueError):
            rule.decide("أفلا",old,[old,after],[675],self.ledger)

    def test_whole_verse(self):
        v = tuple("أفلا تنظرون في سياق الكلمة وتراجعون ضبطها أولا".split())
        idx = defaultdict(list)
        rule.index_verse(idx,v[:-1],99)
        self.assertFalse(rule.align(v,idx))
        rule.index_verse(idx,v,100)
        rule.index_verse(idx,v,200)
        self.assertEqual(rule.align(("في",)+v+("هذا",),idx),{1:{100,200}})
        self.assertFalse(rule.align(v[:-1]+("لفظ",),idx))

    def test_offline(self):
        def apply(**updates):
            row = dict(self.edits[Q,675], **updates)
            data = {"work_id":Q,"selected":[0],"analysis_table":[self.edits[Q,675]["before"]]}
            l02.apply_work(data,[row],[[0,[1]]])
            return data["analysis_table"][data["selected"][0]]
        self.assertEqual(apply(),["أَ@ف@لَا","أ@ف@لا","hrfstf@FA@hrfnaf"])
        for bad in (dict(origin="native"),dict(surface="ألا"),dict(form="ranks.PREP"),
                    dict(after=["ف@أَ@لَا","ف@أ@لا","FA@hrfstf@hrfnaf"]),dict(before=["إِذَا","إذا","ismshrt"])):
            with self.assertRaises(ValueError):
                apply(**bad)

    def test_cumulative(self):
        cfg = json.loads((HERE / "manifest.json").read_bytes())
        m,d = cfg["selection_patch"],self.patch
        self.assertEqual(cfg["effective_version"],rule.VERSION)
        self.assertEqual(m["sha256"],l02.digest(self.raw))
        self.assertEqual(m["ranks_review_sha256"],rule.LEDGER_SHA)
        self.assertEqual(m["ranks_totals"],d["ranks_totals"])
        self.assertEqual(d["version"],rule.VERSION)
        raw = (HERE / "l02-v11.json").read_bytes()
        self.assertEqual(l02.digest(raw),rule.PRIOR)
        self.assertEqual(d["parent_patch_sha256"],rule.PRIOR)
        self.assertEqual(m["history"]["l02-v11.json"],rule.PRIOR)
        prev = json.loads(raw)
        self.assertEqual(d["changes"][:len(prev["changes"])],prev["changes"])
        for w,groups in prev["works"].items():
            self.assertEqual(d["works"][w][:len(groups)],groups)
        for k in prev.keys()-{"version","changes","works","parent_patch_sha256","totals"}:
            self.assertEqual(d[k],prev[k])
        for w,groups in d["works"].items():
            ords = [n for _,ns in groups for n in ns]
            self.assertEqual(len(ords),len(set(ords)),w)
        for k,added in {"changed":1010,"checked":2747,"native":943,"supplement":67,"filled":0,"context":1010}.items():
            self.assertEqual(d["totals"][k]-prev["totals"][k],added)
        self.assertEqual(m["changed_tokens"],138441)
        self.assertEqual(m["effective_annotated_tokens"],27850122)


if __name__ == "__main__":
    unittest.main()
