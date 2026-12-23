"""Regression tests for the third cumulative Phase I selection patch."""
from collections import Counter
import json
from pathlib import Path
from unittest import TestCase, main

import l02
import l023 as rule

HERE = Path(__file__).resolve().parent
KULL = ("كُلّ","كلل","ismori")
VERB = ("كَالَ","كيل","f3l01")
KALL = ("كَلّ","كلل","ismmas1")
ADJ = ("كُلّ","كلل","adjspl")
POOL = [VERB, KALL, ADJ, KULL]


class KullTests(TestCase):
    def test_bare_and_construct(self):
        for left,right in [
            (["على"],["كلب"]), (["عن"],["سؤال"]), ([],["نفس","ذائقة"]),
            (["هذا"],["يوم"]), ([],["من","عليها","فان"]), (["في"],["حين"])
        ]:
            with self.subTest(left=left,right=right):
                self.assertEqual(rule.kull_candidate_index("كل",POOL,left,right),3)
        self.assertEqual(rule.kull_candidate_index("كل",POOL,["وهو"],["على","مولاه"]),1)
        self.assertIsNone(rule.kull_candidate_index("كل",POOL,["وهو"],["على","قومه"]))
        self.assertIsNone(rule.kull_candidate_index("كل",POOL,[],[]))
        self.assertIsNone(rule.kull_candidate_index("كل",POOL+[KULL],[],["شيء"]))
        self.assertIsNone(rule.kull_candidate_index("كل",POOL[:-1],[],["شيء"]))
        self.assertIsNone(rule.kull_candidate_index("كل",POOL,[],["شيء"],written_marks=True))

    def test_boundaries(self):
        he = ("كُلّ@ه","كلل@ه","ismori@DMT")
        her = ("كُلّ@ها","كلل@ها","ismori@DMT")
        pool = [her,he,KULL]
        self.assertEqual(rule.kull_candidate_index("كله",pool,["الدين"]),1)
        self.assertEqual(rule.kull_candidate_index("كلها",pool,["الأسماء"]),0)
        self.assertIsNone(rule.kull_candidate_index("كله",[her],["المال"]))
        self.assertIsNone(rule.kull_candidate_index("كله",pool,["قال"],["أنت","وعيالك"]))
        for surface,tag,lemma in [("بكل","hrfgrr@ismori","ب@كُلّ"),
                                  ("ولكل","WAW@hrfgrr@ismori","و@ل@كُلّ"),
                                  ("للكل","hrfgrr@ART@ismori","ل@ال@كُلّ"),
                                  ("كلهم","ismori@DMT","كُلّ@هم"),
                                  ("فكل","FA@ismori","ف@كُلّ")]:
            with self.subTest(surface=surface):
                self.assertEqual(rule.classify(surface,[],["شيء"])[2],
                                 (lemma,lemma.replace("كُلّ","كلل"),tag))

    def test_protected_readings(self):
        for x in "كُلّ كَلّ كَلَّ كُلْ كُلًّا كلي كلى الكلى كليّا كلما أفكلما كلاهما وكلت أكل نكل فوكل كلكل".split():
            with self.subTest(x=x):
                self.assertIsNone(rule.classify(x,["في"],["شيء"])[2])
        for x,l,r in [("وكل","وإذا","الرجل رجلا"),("وكل","فقد","به"),
                      ("وكل","ثم","الله به ملكا"),("وكله","لو","ببيع"),
                      ("كل","يا على","من هذا"),("كل","يا غلام","مما يليك"),
                      ("كل","قال","من طعامك"),("فكل","إذا رميت سهمك","ما أمسكن"),
                      ("كلا","قال","والله"),("كلا","قال","الرجلين"),
                      ("وكلا","الجنة","منها رغدا"),("فكل","فسميت","واشرب")]:
            with self.subTest(x=x,l=l,r=r):
                self.assertIsNone(rule.classify(x,l.split(),r.split())[2])
        self.assertEqual(rule.classify("وكل",["ملك","الموت","الذي"],["بكم"])[2],
                         ("وُكِّلَ","وكل","f3l02pas"))
        self.assertEqual(rule.classify("وكلنا",["فقد"],["بها","قوما"])[2],
                         ("وَكَّلَ","وكل","f3l02"))

    def test_pinned_passages(self):
        self.assertEqual(rule.mushaf(551,"وكلا",["الجنة"],["منها"])[2],
                         ("و@أَكَلَ","و@أكل","WAW@f3l01"))
        self.assertEqual(rule.mushaf(11847,"وكلا",["درجة"],["وعد"])[2],
                         ("و@كُلّ","و@كلل","WAW@ismori"))
        self.assertEqual(rule.mushaf(40148,"كلا",[],["سنكتب"])[2],
                         ("كَلاَّ","كلا","hrfrd3"))
        with self.assertRaises(ValueError):
            rule.mushaf(35378,"كل",["وهو"],["على","شيء"])
        with self.assertRaises(ValueError):
            rule.mushaf(19515,"فكلا",["الناس"],["من"])

    def test_delta(self):
        manifest = json.loads((HERE / "manifest.json").read_bytes())
        patch = (HERE / "l02-v3.json").read_bytes()
        parent = (HERE / "l02-v2.json").read_bytes()
        d,prev = json.loads(patch),json.loads(parent)
        self.assertEqual(l02.digest(patch),manifest["selection_patch"]["sha256"])
        self.assertEqual(l02.digest(parent),d["parent_patch_sha256"])
        self.assertEqual(manifest["effective_version"],rule.VERSION)
        self.assertEqual(d["version"],rule.VERSION)
        self.assertEqual(d["changes"][:len(prev["changes"])],prev["changes"])
        self.assertEqual(d["rabb_held"],prev["rabb_held"])
        for wid,groups in prev["works"].items():
            self.assertEqual(d["works"][wid][:len(groups)],groups)
        counts,latest,arms,seen = Counter(),{},set(),set()
        for wid,groups in d["works"].items():
            for ix,ns in groups:
                self.assertEqual(ns,sorted(set(ns)))
                self.assertTrue(1 <= ns[0] <= ns[-1] <= manifest["works"][wid]["token_count"])
                entry = d["changes"][ix]
                self.assertTrue(seen.isdisjoint((wid,n) for n in ns))
                seen.update((wid,n) for n in ns)
                if entry.get("layer") != "L02.3":
                    continue
                counts[entry["form"]] += len(ns)
                counts[entry["origin"]] += len(ns)
                self.assertNotEqual(entry["before"],entry["after"])
                if entry["origin"] == "supplement":
                    self.assertEqual(wid,rule.MUSHAF)
                    arms.update(ns)
                for n in ns:
                    latest[wid,n] = entry
        self.assertEqual(len(seen),114784)
        self.assertEqual(len(latest),56062)
        self.assertEqual(len({w for w,n in latest}),313)
        self.assertEqual(arms,rule.SUPPLIED)
        self.assertEqual(counts, {"native":56051,"supplement":11,"kull":56003,"kall.burden":6,
                                  "kalla.particle":33,"akala.imperative":2,"wakkala.verb":15,"wukkila.verb":3})
        held = {(w,n) for w,groups in d["kull_held"].items() for x,reason,ns in groups for n in ns}
        self.assertTrue(held.isdisjoint(seen))
        self.assertEqual(len(held),12100)
        q = {n:e for (w,n),e in latest.items() if w==rule.MUSHAF}
        self.assertEqual(len(q),374)
        self.assertEqual(sum(e["after"]==list(KULL) and e["surface"]=="كل" for e in q.values()),244)
        self.assertEqual(q[35378]["after"],list(KALL))
        self.assertEqual(q[8214]["after"],["كُلّ@ه","كلل@ه","ismori@DMT"])
        self.assertEqual(q[11684]["basis"],"Q 4:91, temporal كل ما")
        self.assertEqual({n for n,e in q.items() if e["form"]=="kalla.particle"},rule.AVR)
        self.assertEqual({n for n,e in q.items() if e["form"]=="kull" and e["surface"].endswith("كلا")},rule.ACC)
        self.assertTrue(set((239,1459,1693,39561)).isdisjoint(q))


if __name__ == "__main__":
    main()

