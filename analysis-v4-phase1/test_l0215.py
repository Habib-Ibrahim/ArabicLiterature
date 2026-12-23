"""Regression tests for the positional جاءكم review."""
import json
from collections import Counter
from pathlib import Path
import unittest
import l02
import l0215 as r

HERE = Path(__file__).resolve().parent


class KumReview(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = (HERE / "l02-v15.json").read_bytes()
        cls.patch = json.loads(cls.raw)
        cls.previous = (HERE / "l02-v14.json").read_bytes()
        cls.ledger = r.review(HERE)
        cls.edits = {(w,n):cls.patch["changes"][k]
                     for w,groups in cls.patch["works"].items()
                     for k,ns in groups for n in ns
                     if cls.patch["changes"][k].get("layer") == "L02.15"}

    def test_derivation(self):
        self.assertEqual(self.raw, l02.encode(r.combine(self.previous, self.ledger)))
        m = json.loads((HERE / "manifest.json").read_bytes())
        cfg = m["selection_patch"]
        self.assertEqual(cfg["history"]["l02-v14.json"],r.PRIOR)
        self.assertEqual(cfg["kum_review_sha256"],r.LEDGER_SHA)
        self.assertEqual(cfg["sha256"],l02.digest(self.raw))
        self.assertEqual(cfg["kum_totals"],self.patch["kum_totals"])
        self.assertEqual(m["effective_version"],r.VERSION)
        self.assertEqual(cfg["changed_tokens"],139777)
        self.assertEqual(cfg["effective_annotated_tokens"],27850140)

    def test_no_prior_positions_changed(self):
        old = json.loads(self.previous)
        self.assertEqual(old["changes"],self.patch["changes"][:-3])
        for wid, groups in old["works"].items():
            self.assertEqual(groups, self.patch["works"][wid][:len(groups)])
            for _,ns in groups:
                self.assertFalse(any((wid,n) in self.edits for n in ns))
        self.assertEqual(old["works"][r.Q],self.patch["works"][r.Q])
        for k in old.keys()-{"parent_patch_sha256","version","changes","works","totals"}:
            self.assertEqual(old[k],self.patch[k])

    def test_scope_and_prefixes(self):
        self.assertEqual(len(self.edits),486)
        self.assertEqual(len(set(w for w,n in self.edits)),76)
        self.assertFalse({r.Q,"openiti_360f74a2cb9aafbf822916ff"} & set(self.ledger["groups"]))
        self.assertEqual(Counter(v["surface"]for v in self.edits.values()),
                         {"جاءكم":470,"وجاءكم":15,"فجاءكم":1})
        for v in self.edits.values():
            self.assertEqual(v["origin"],"native")
            self.assertEqual(v["before"][1],v["after"][1])
            self.assertEqual(v["before"][2].replace("adj1act","f3l01"),v["after"][2])
            self.assertEqual(v["before"][0].replace("جَاءٍ","جَاءَ"),v["after"][0])
            self.assertEqual(l02.KUM[v["form"]],r.transition(int(v["form"][-1])))

    def test_evidence(self):
        count=total=0
        for wid, rows in self.ledger["groups"].items():
            for n,p,code,why,size,refs in rows:
                total+=1
                item = self.patch["kum_evidence"][wid][str(n)]
                self.assertEqual(item,[size,refs] if refs else why)
                x = self.edits[wid,n]["surface"]
                self.assertEqual(x,r.transition(code)[0])
                for ref in refs:
                    row = self.patch["jaa_review"][str(ref)]
                    self.assertEqual([row[0],*row[2:4]],[x,"V","OBJ"])
                count+=bool(refs)
        self.assertEqual((total,count),(486,186))

    def test_short_and_tied_sequences(self):
        words = "من قبل ما جاءكم به الرسول".split()
        v={1:(3,words),2:(3,words),3:(2,words[1:])}
        self.assertEqual(r.parallels(words,3,v),(6,[1,2]))
        self.assertEqual(r.parallels(words[1:],2,v),(5,[1,2,3]))
        self.assertEqual(r.parallels(words[2:],1,v),(0,[]))
        self.assertEqual(r.parallels(["جائيكم"],0,v),(0,[]))

    def test_reject_mismatch(self):
        for k in range(3):
            x,b,a,_ = r.transition(k)
            rule=dict(layer="L02.15",form="kum."+str(k),surface=x,before=b,after=a,origin="native")
            for bad in (dict(surface="جائيكم"),dict(origin="supplement"),dict(after=b),
                        dict(form="kum.7"),dict(after=["جَاءَ","جيأ","f3l01"])):
                with self.assertRaises(ValueError):
                    l02.apply_work({"analysis_table":[b],"selected":[0]},[{**rule,**bad}],[[0,[1]]])
        with self.assertRaises(ValueError):
            r.combine(b"{}",self.ledger)


if __name__ == "__main__":
    unittest.main()
