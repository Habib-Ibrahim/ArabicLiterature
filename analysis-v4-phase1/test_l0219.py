"""Regression tests for the L02.19 audit."""
from collections import Counter
import gzip
import json
from pathlib import Path
import unittest
import l02

HERE=Path(__file__).resolve().parent
Q='openiti_7aa5668ae4b76417864ba51f'


class Review19(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg=json.loads((HERE/'manifest.json').read_bytes())['selection_patch']
        cls.packed=(HERE/'l02-v19.json.gz').read_bytes()
        cls.raw=gzip.decompress(cls.packed)
        cls.patch=json.loads(cls.raw)
        cls.parent=gzip.decompress((HERE/'l02-v18.json.gz').read_bytes())
        cls.old=json.loads(cls.parent)
        cls.edits={n:cls.patch['changes'][k] for k,ns in cls.patch['works'][Q]
                   for n in ns if cls.patch['changes'][k].get('layer')=='L02.19'}

    def test_hashes(self):
        self.assertEqual(l02.digest(self.raw),self.cfg['history']['l02-v19.json'])
        self.assertEqual(l02.digest(self.packed),'4272e7440e9e7c8c97847571443aecf8b85c1e2ba638c987b9192d7bd0b79588')
        self.assertEqual(l02.digest(self.parent),self.patch['parent_patch_sha256'])
        self.assertEqual(self.patch['engine_revision'],self.old['engine_revision'])
        self.assertEqual(self.patch['context_sha256'],self.old['context_sha256'])

    def test_scope(self):
        self.assertEqual(self.patch['changes'][:len(self.old['changes'])],self.old['changes'])
        self.assertEqual(self.old['works'].keys(),self.patch['works'].keys())
        for wid,g in self.old['works'].items():
            self.assertEqual(g,self.patch['works'][wid][:len(g)] if wid==Q else self.patch['works'][wid])
            positions=[n for _,ns in self.patch['works'][wid] for n in ns]
            self.assertEqual(len(positions),len(set(positions)))
            if wid==Q:self.assertEqual(len(positions),24164)
        self.assertEqual(len(self.edits),1986)
        self.assertEqual(set(self.patch['mu_open']),set())
        self.assertEqual(sum(len(ns)for g in self.patch['works'].values() for k,ns in g),157286)

    def test_sources(self):
        self.assertEqual(Counter(x["origin"] for x in self.edits.values()),{"native":598,"supplement":1388})
        self.assertEqual(sum(x["before"] is None for x in self.edits.values()),188)
        self.assertEqual(json.loads((HERE/'manifest.json').read_bytes())['annotated_tokens']+self.patch['totals']['filled'],27850714)
        for n,r in self.edits.items():
            ref,q,m,slot,verb=self.patch['review19_refs'][str(n)]
            self.assertRegex(ref,r'^\d+:\d+:\d+$')
            self.assertIn(r['form'],self.patch['review19_notes'])
            self.assertEqual(slot>0,r['origin']=='native')
            self.assertNotEqual(r['before'],r['after'])
            self.assertEqual(len({t.count("@")for t in r['after']}),1)


    def test_contexts(self):
        for n,lemma in {71734:'سِفْر',2270:'ال@قَاعِدَة',34615:'ال@قَاعِدَة',
                        46281:'و@ال@قَاعِد',59618:'أَ@ف@مَنْ',40475:'لِسَان@ي',
                        28722:'أَ@أَلْزَمَ@كم@ها',25132:'أَ@ب@اللَّه'}.items():
            self.assertEqual(self.edits[n]['after'][0],lemma)
        for n in (1475,30,55629,38008,1479):self.assertNotIn(n,self.edits)
        self.assertIn('conditional',self.patch['review19_notes']['Man'][1])
        self.assertEqual(self.patch['review19_refs']['3014'][4],'PERF')
        self.assertEqual(self.edits[68209]['after'][2],'hrfstf@FA@f3l03@DMT')
        self.assertEqual(self.edits[10228]['after'][2],'WAW@ismorf')

    def test_counts(self):
        t=self.patch['review19_totals']
        self.assertEqual(t['checked'],2334)
        self.assertEqual(t['checked'],t['changed']+t['retained']+t['open'])
        self.assertEqual(t['remaining'],3606-t['changed']-t['retained'])
        self.assertEqual(t['remaining'],1345)
        self.assertEqual(set(map(int,self.patch['review19_refs'])),set(self.edits))
        for n,r in self.edits.items():
            self.assertTrue(all(all(x.split('@')) for x in r['after']))
