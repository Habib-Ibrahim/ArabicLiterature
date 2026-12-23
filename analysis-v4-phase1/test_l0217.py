"""Cross-release invariants and selected linguistic regressions."""
from collections import Counter
import gzip
import json
from pathlib import Path
import unittest
import l02

HERE=Path(__file__).resolve().parent
Q='openiti_7aa5668ae4b76417864ba51f'


class SecondPass(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.man=json.loads((HERE/'manifest.json').read_bytes())
        cls.cfg=cls.man['selection_patch']
        cls.packed=(HERE/'l02-v17.json.gz').read_bytes()
        cls.raw=gzip.decompress(cls.packed)
        cls.patch=json.loads(cls.raw)
        cls.old=json.loads((HERE/'l02-v16.json').read_bytes())
        cls.edits={n:cls.patch['changes'][k] for k,ns in cls.patch['works'][Q]
                   for n in ns if cls.patch['changes'][k].get('layer')=='L02.17'}

    def test_digest(self):
        self.assertEqual(l02.digest(self.raw), self.cfg['history']['l02-v17.json'])
        self.assertEqual(l02.digest(self.packed),'2e076fdab5f461685beb5a3d6cb8b9a46a84d030cfa5555f97de5de0a9bce311')
        self.assertEqual(self.patch['version'],'4.0-phase1+L02.17')
        self.assertEqual(self.patch['parent_patch_sha256'],self.cfg['history']['l02-v16.json'])
        self.assertEqual(self.patch['context_sha256'],self.old['context_sha256'])
        self.assertEqual(self.patch['engine_revision'],self.old['engine_revision'])

    def test_history(self):
        self.assertEqual(self.patch['changes'][:len(self.old['changes'])],self.old['changes'])
        self.assertEqual(self.old['works'].keys(),self.patch['works'].keys())
        for wid,g in self.old['works'].items():
            self.assertEqual(g,self.patch['works'][wid][:len(g)] if wid==Q else self.patch['works'][wid])
        self.assertEqual(len(self.edits),11861)
        self.assertEqual(len(self.patch['mu_open']),32)
        self.assertEqual(set(self.old['mu_open'])-set(self.patch['dual_refs']),set(self.patch['mu_open']))
        self.assertEqual(len(self.patch['dual_refs']),11861)
        for wid,groups in self.patch['works'].items():
            positions=[n for _,ns in groups for n in ns]
            self.assertEqual(len(positions),len(set(positions)))
            if wid==Q:self.assertEqual(len(positions),19140)
        self.assertEqual(sum(len(ns)for g in self.patch['works'].values() for k,ns in g),152262)

    def test_sources(self):
        self.assertEqual(Counter(x["origin"] for x in self.edits.values()),{"native":9839,"supplement":2022})
        self.assertEqual(sum(x["before"] is None for x in self.edits.values()),240)
        for n,r in self.edits.items():
            ref,q,m,slot,p,i,verb=self.patch['dual_refs'][str(n)]
            self.assertRegex(ref,r'^\d+:\d+:\d+$')
            self.assertIn(r['form'],self.patch['dual_notes'])
            self.assertEqual(slot>0,r['origin']=='native')
            self.assertNotEqual(r['before'],r['after'])
            self.assertEqual(len({t.count("@")for t in r['after']}),1)
            if verb:self.assertIn("f3l",r["after"][2])

    def test_readings(self):
        for n in (1473,13008):
            self.assertEqual(self.edits[n]['after'],['أَغْلَف','غلف','adjaf3alfa3la2'])
        self.assertEqual(self.edits[1477]['after'][0],'ب@كُفْر@هم')
        self.assertEqual(self.edits[14]['after'][2],'dmm')
        self.assertEqual(self.edits[16]['after'][2],'WAW@dmm')
        self.assertEqual(self.edits[13844]['after'][2],'WAW@f3l01')
        self.assertNotIn(1475,self.edits)
        self.assertNotIn(1479,self.edits)
        self.assertEqual(self.man['annotated_tokens']+self.patch['totals']['filled'],27850396)
