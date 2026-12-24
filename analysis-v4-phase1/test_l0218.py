"""Regression tests for the L02.18 audit."""
from collections import Counter
import gzip
import json
from pathlib import Path
import unittest
import l02

HERE=Path(__file__).resolve().parent
Q='openiti_7aa5668ae4b76417864ba51f'


class Review18(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg=json.loads((HERE/'manifest.json').read_bytes())['selection_patch']
        cls.packed=(HERE/'l02-v18.json.gz').read_bytes()
        cls.raw=gzip.decompress(cls.packed)
        cls.patch=json.loads(cls.raw)
        cls.parent=gzip.decompress((HERE/'l02-v17.json.gz').read_bytes())
        cls.old=json.loads(cls.parent)
        cls.edits={n:cls.patch['changes'][k] for k,ns in cls.patch['works'][Q]
                   for n in ns if cls.patch['changes'][k].get('layer')=='L02.18'}

    def test_hashes(self):
        self.assertEqual(l02.digest(self.raw),self.cfg['history']['l02-v18.json'])
        self.assertEqual(l02.digest(self.packed),'943da6c4337aeb567f60d0a1909bc850334717e04b0c964b2aa7fd26b845e9f5')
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
            if wid==Q:self.assertEqual(len(positions),22178)
        self.assertEqual(len(self.edits),3038)
        self.assertEqual(set(self.patch['mu_open']),{'59618'})
        self.assertEqual(sum(len(ns)for g in self.patch['works'].values() for k,ns in g),155300)

    def test_sources(self):
        self.assertEqual(Counter(x["origin"] for x in self.edits.values()),{"native":1281,"supplement":1757})
        self.assertEqual(sum(x["before"] is None for x in self.edits.values()),130)
        self.assertEqual(json.loads((HERE/'manifest.json').read_bytes())['annotated_tokens']+self.patch['totals']['filled'],27850526)
        for n,r in self.edits.items():
            ref,q,m,slot,verb=self.patch['review18_refs'][str(n)]
            self.assertRegex(ref,r'^\d+:\d+:\d+$')
            self.assertIn(r['form'],self.patch['review18_notes'])
            self.assertEqual(slot>0,r['origin']=='native')
            self.assertNotEqual(r['before'],r['after'])
            self.assertEqual(len({t.count("@")for t in r['after']}),1)

    def test_letters(self):
        initials=[r for r in self.edits.values() if r['after'][2]=='INL']
        self.assertEqual(len(initials),30)
        for r in initials:self.assertEqual(r['after'],[r['surface'],'','INL'])
        self.assertEqual(self.edits[30]['after'],['الم','','INL'])

    def test_readings(self):
        self.assertEqual(self.edits[1873]['after'][0],'مُلْك')
        self.assertEqual(self.edits[38008]['after'][2],'ismstfh@DMT')
        self.assertEqual(self.edits[72623]['after'][0],'قَلْب@كما')
        self.assertEqual(self.edits[2411]['after'][2],'WAW@hrfnaf')
        self.assertEqual(self.edits[40410]['after'][2],'WAW@ismstfh')
        self.assertEqual(self.edits[1940]['after'][2],'WAW@ismshrt')
        for n in (1475,1479,1741,20443,57250,59618):self.assertNotIn(n,self.edits)
