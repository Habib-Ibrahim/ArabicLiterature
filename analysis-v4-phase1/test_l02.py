"""Run with python test_l02.py in this directory."""
from pathlib import Path
from unittest import TestCase, main
from collections import Counter
import json

import l02

HERE = Path(__file__).resolve().parent
MUSHAF = "openiti_7aa5668ae4b76417864ba51f"


class RelativeTests(TestCase):
    def test_entire_paradigm_and_affixes(self):
        for surface, parts in l02.SURFACES.items():
            with self.subTest(surface=surface):
                target = l02.triple(parts)
                if surface in ("للذين", "وللذين", "فللذين"):
                    self.assertIsNone(l02.relative_candidate_index(surface, [target]))
                    continue
                choices = [("لَذِيَ", "لذي", "f3l01"), target]
                self.assertEqual(l02.relative_candidate_index(surface, choices), 1)
                self.assertIsNone(l02.relative_candidate_index(surface, choices + [target]))
                self.assertIsNone(l02.relative_candidate_index(surface, choices[:-1]))
                self.assertIsNone(l02.relative_candidate_index(surface, choices, written_marks=True))

    def test_number_and_segmentation(self):
        choices = [l02.triple(("", f)) for f in ("ms", "md.one", "mp", "md.obl")]
        self.assertEqual(l02.relative_candidate_index("الذين", choices), 2)
        self.assertEqual(l02.relative_candidate_index("اللذين", choices), 3)
        self.assertEqual(l02.triple(l02.SURFACES["فوالذي"]),
                         ("ف@و@الَّذِي", "ف@و@الذي", "FA@WAW@ismwsl"))
        self.assertEqual(l02.triple(l02.SURFACES["وللذين"]),
                         ("و@ل@الَّذِينَ", "و@ل@الذي", "WAW@hrfgrr@ismwsl"))
        self.assertEqual(l02.triple(l02.SURFACES["بالتي"])[0], "ب@الَّتِي")
        self.assertEqual(l02.triple(l02.SURFACES["اللتين"])[0], "اللَّتَيْنِ")
        self.assertEqual(l02.triple(l02.SURFACES["اللاتي"])[0], "اللَّاتِي")
        self.assertEqual(l02.triple(l02.SURFACES["اللائى"])[0], "اللَّائِي")
        self.assertEqual(l02.triple(l02.SURFACES["اللواتي"])[0], "اللَّوَاتِي")

    def test_no_normalization_collisions(self):
        for f in "اللات التين والتين لذي ولذي ذا ذو ذي من ما أي الذينَ الذيه التيه الآتي".split():
            self.assertNotIn(f, l02.SURFACES)
        self.assertIsNone(l02.relative_candidate_index("والذي", [l02.triple(("", "ms"))]))

    def test_published_delta(self):
        raw = (HERE / "l02-v1.json").read_bytes()
        manifest = json.loads((HERE / "manifest.json").read_bytes())
        self.assertEqual(l02.digest(raw), manifest["selection_patch"].get("parent_sha256", manifest["selection_patch"]["sha256"]))
        data = json.loads(raw)
        self.assertEqual(data["context_sha256"], l02.digest((HERE / "l02-context.json").read_bytes()))
        self.assertEqual(data["base_archive_sha256"], l02.BASE_ZIP)
        self.assertEqual(data["version"], l02.VERSION)
        self.assertEqual(len(data["works"]), 288)
        stats = Counter()
        for wid, groups in data["works"].items():
            touched = set()
            for code, ns in groups:
                c = data["changes"][code]
                self.assertNotEqual(c["before"], c["after"])
                self.assertEqual(ns, sorted(set(ns)))
                self.assertFalse(touched.intersection(ns))
                self.assertLessEqual(max(ns), manifest["works"][wid]["token_count"])
                self.assertGreater(min(ns), 0)
                touched.update(ns)
                stats[c["origin"]] += len(ns)
                if c["form"] == "dhu.gen":
                    self.assertEqual(c["before"], ["الَّذِي", "الذي", "ismwsl"])
                    self.assertEqual(c["after"], list(l02.GENITIVE))
                    stats["excluded"] += len(ns)
                else:
                    self.assertEqual(c["after"][2].split("@")[-1], "ismwsl")
                if c["before"] is None:
                    stats["filled"] += len(ns)
        self.assertEqual(stats, dict(native=29493, supplement=1991, filled=9, excluded=483))
        changes = {n:data["changes"][code] for code, ns in data["works"][MUSHAF] for n in ns}
        self.assertEqual(len(changes), 1139)
        self.assertEqual(changes[22]["after"][0], "الَّذِينَ")
        self.assertEqual(changes[10083]["after"][0], "و@اللَّذَانِ")
        self.assertEqual(changes[54041]["after"][0], "اللَّائِي")
        self.assertEqual(changes[62067]["after"][0], "اللَّذَيْنِ")
        self.assertEqual(changes[76778]["after"], list(l02.GENITIVE))
        self.assertNotIn(68240, changes)  # اللات
        self.assertEqual(sum(r["surface"] in ("الذين", "والذين", "فالذين")
                             for r in changes.values()), 984)

    def test_fail_closed(self):
        data = {"analysis_table":[["لَذِيَ", "لذي", "f3l01"]], "selected":[0]}
        rule = dict(surface="الذين", form="mp", before=None, after=list(l02.triple(("", "mp"))))
        with self.assertRaises(ValueError):
            l02.apply_work(data, [rule], [[0,[1]]])
        with self.assertRaises(ValueError):
            l02.apply_work(data, [rule], [[0,[2]]])


if __name__ == "__main__":
    main()
