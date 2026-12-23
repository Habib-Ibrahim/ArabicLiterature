"""Run with python -m unittest test_l02 test_l022 in this directory."""
from collections import Counter
import json
from pathlib import Path
from unittest import TestCase, main

import l02
import l022 as rule

HERE = Path(__file__).resolve().parent
NOUN = ("رَبّ", "ربب", "ismtak")
PARTICLE = ("رُبَّ", "ربب", "hrfgrr")
VERB = ("رَبَّ", "ربب", "f3l01")
OTHER = ("رَابَ", "روب", "f3l01")
POOL = [OTHER, VERB, NOUN, PARTICLE]


class ContextTests(TestCase):
    def test_nominal_and_particle(self):
        for left, right, expected in [
            (["لله"], ["العالمين"], 2), (["على"], ["المال"], 2),
            (["يا"], ["اغفر","لي"], 2), (["يا"], ["كاسية", "في"], 3),
            (["ألا"], ["رجل"], 3), (["يا"], ["من","يبغض"], 3),
            (["قال"], ["السجن","أحب"], 2), ([], ["عالم","الدنيا"], 2),
            (["يا"], ["مسكين","مع"], 2), ([], ["السوس"], None),
            ([], ["يَرُبُّه"], None), ([], [], None),
        ]:
            with self.subTest(left=left,right=right):
                self.assertEqual(rule.rabb_candidate_index("رب", POOL, left, right), expected)

    def test_exact_candidates(self):
        expected = ("ف@و@رَبّ@ك", "ف@و@ربب@ك", "FA@WAW@ismtak@DMT")
        self.assertEqual(rule.rabb_candidate_index("فوربك", [OTHER, expected]), 1)
        self.assertEqual(rule.rabb_candidate_index("ربه", [
            ("رَبّ@ه", "ربب@ه", "ismtak@DMT"), ("رُبَّ@ه", "ربب@ه", "hrfgrr@DMT")
        ], ["ذلك"], ["رجلا"]), 1)
        self.assertIsNone(rule.rabb_candidate_index("رب", POOL+[NOUN], [], ["العالمين"]))
        self.assertIsNone(rule.rabb_candidate_index("رب", [VERB], [], ["العالمين"]))
        self.assertIsNone(rule.rabb_candidate_index("رب", POOL, [], ["العالمين"], written_marks=True))
        self.assertIsNone(rule.rabb_candidate_index("ربك", POOL))

    def test_abstentions(self):
        for surface in "رَبّ رُبَّ رَبَّ رَابَ راب رابني كرب كربه نربك ربياني ربائبكم ربا أرباب".split():
            self.assertIsNone(rule.classify(surface, [], ["العالمين"])[2])
        for prev, word, nxt in [("الذي","ربي","فيه"), ("كان","ربي","في"),
                                ("بن","ربي","بن"), ("شاة","ربى","وغنم"),
                                ("واحدهم","ربي","وهم"),("قد","ربه","يربه")]:
            self.assertIsNone(rule.classify(word,[prev],[nxt])[2])
        self.assertIsNone(rule.classify("ربه",["يخرج"],["على"],work=rule.HAWI)[2])

    def test_cumulative_release(self):
        raw = (HERE / "l02-v2.json").read_bytes()
        manifest = json.loads((HERE / "manifest.json").read_bytes())
        patch = json.loads(raw)
        sha = l02.digest(raw)
        self.assertEqual(sha, manifest["selection_patch"]["history"]["l02-v2.json"])
        prior = (HERE / "l02-v1.json").read_bytes()
        self.assertEqual(l02.digest(prior), patch["parent_patch_sha256"])
        before = json.loads(prior)
        self.assertEqual(patch["changes"][:len(before["changes"])], before["changes"])
        for wid, groups in before["works"].items():
            self.assertEqual(patch["works"][wid][:len(groups)], groups)
        stats = Counter()
        new = {}
        for wid, groups in patch["works"].items():
            touched = set()
            for code, ns in groups:
                c = patch["changes"][code]
                self.assertFalse(touched.intersection(ns))
                self.assertEqual(ns, sorted(set(ns)))
                self.assertTrue(1 <= ns[0] <= ns[-1] <= manifest["works"][wid]["token_count"])
                touched.update(ns)
                if c.get("layer") != "L02.2":
                    continue
                stats[c["origin"]] += len(ns)
                stats[c["form"]] += len(ns)
                if c["origin"] == "supplement":
                    self.assertEqual(wid, rule.MUSHAF)
                    self.assertTrue(set(ns) <= rule.SPECIAL.keys())
                for n in ns:
                    new[wid,n] = c
        held = {(wid,n) for wid,groups in patch["rabb_held"].items() for _,_,ns in groups for n in ns}
        self.assertEqual(len(held), 2205)
        self.assertFalse(held.intersection(new))
        self.assertEqual(len(new), 27238)
        self.assertEqual(len({w for w,n in new}), 277)
        self.assertEqual(stats, {"native":27236, "supplement":2, "rabb.noun":26853, "rubb.particle":385})
        q = {n:r for (w,n),r in new.items() if w==rule.MUSHAF}
        self.assertEqual(len(q), 965)
        self.assertEqual(q[7]["after"], list(NOUN))
        self.assertEqual(q[19281]["after"], list(NOUN))
        self.assertEqual(q[58414]["after"], ["أَ@ل@رَبّ@ك","أ@ل@ربب@ك","hrfstf@hrfgrr@ismtak@DMT"])
        for n in (17321,36517,47482,52742):
            self.assertNotIn(n, q)
        self.assertEqual(patch["totals"]["changed"], 58722)
        self.assertEqual(patch["version"], rule.VERSION)


if __name__ == "__main__":
    main()
