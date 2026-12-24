"""Regression tests for the L02.23 audit."""
from collections import Counter
import gzip
import json
from pathlib import Path
import unittest
import l02

HERE=Path(__file__).resolve().parent
Q='openiti_7aa5668ae4b76417864ba51f'


class Review23(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg=json.loads((HERE/'manifest.json').read_bytes())['selection_patch']
        cls.packed=(HERE/'l02-v23.json.gz').read_bytes()
        cls.raw=gzip.decompress(cls.packed)
        cls.patch=json.loads(cls.raw)
        cls.parent=gzip.decompress((HERE/'l02-v22.json.gz').read_bytes())
        cls.old=json.loads(cls.parent)
        cls.edits={n:cls.patch['changes'][k] for k,ns in cls.patch['works'][Q]
                   for n in ns if cls.patch['changes'][k].get('layer')=='L02.23'}

    def test_hashes(self):
        self.assertEqual(l02.digest(self.raw),self.cfg['history']['l02-v23.json'])
        self.assertEqual(l02.digest(self.packed),'e3d405835cf7f13cf690d13e3dd6f043d4fae08ca463ea5b5d423f1dfb1eeffd')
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
            if wid==Q:self.assertEqual(len(positions),25242)
        self.assertEqual(len(self.edits),105)
        self.assertEqual(set(self.patch['mu_open']),set())
        self.assertEqual(sum(len(ns)for g in self.patch['works'].values() for k,ns in g),158364)

    def test_sources(self):
        self.assertEqual(Counter(x["origin"] for x in self.edits.values()),{"native":64,"supplement":41})
        self.assertEqual(sum(x["before"] is None for x in self.edits.values()),0)
        self.assertEqual(json.loads((HERE/'manifest.json').read_bytes())['annotated_tokens']+self.patch['totals']['filled'],27850714)
        for n,r in self.edits.items():
            ref,q,m,slot,verb,alt=self.patch['review23_refs'][str(n)]
            self.assertRegex(ref,r'^\d+:\d+:\d+$')
            self.assertIn(r['form'],self.patch['review23_notes'])
            self.assertEqual(slot>0,r['origin']=='native')
            self.assertNotEqual(r['before'],r['after'])
            self.assertEqual(len({t.count("@")for t in r['after']}),1)





    def test_decisions(self):
        path = HERE / 'mushaf' / 'L02.23' / 'decisions.jsonl'
        rows = [json.loads(s) for s in path.read_text('utf8').splitlines()]
        self.assertEqual(len(rows), 114)
        self.assertEqual(len({r['ordinal'] for r in rows}), 114)
        self.assertEqual(Counter(r['group'] for r in rows), {'Linked':22, 'Nominal':46, 'Vowels':46})
        self.assertEqual(Counter(r['status'] for r in rows), {'Select':64, 'Supply':41, 'Retain':9})
        self.assertEqual(sum(bool(r['alternative']) for r in rows), 11)
        for r in rows:
            n = r['ordinal']
            if r['status'] == 'Retain':
                self.assertNotIn(n, self.edits)
                self.assertEqual(r['before'], r['after'])
                continue
            edit = self.edits[n]
            for field in ('surface', 'before', 'after'):
                self.assertEqual(edit[field], r[field])
            self.assertEqual(edit['form'], r['rule'])
            self.assertEqual(self.patch['review23_refs'][str(n)],
                [r[k] for k in ('ref','comparison','masaq','candidate','verb','alternative')])
            self.assertEqual(self.patch['review23_notes'][r['rule']], [r['label'],r['reason']])

    def test_contexts(self):
        for n in (19056,30496,36640,38979,42913,50015,61454,65258):
            self.assertEqual(self.edits[n]['after'][0].split('@')[0], 'أَشُدّ')
            self.assertEqual(self.edits[n]['after'][2], 'ismori@DMT')
        for n in (8589,31875,43560,43611,52120,65827,72465):
            self.assertEqual(self.edits[n]['after'][0].split('@')[1:], ['كَأَيِّنْ'])
        self.assertEqual(self.edits[11535]['after'][0], 'و@أَشَدّ')
        self.assertEqual(self.edits[11117]['after'][2], 'hrfnsb@f3l04pas')
        self.assertEqual(self.patch['review23_refs']['11117'][4], 'IMPF')
        self.assertEqual(self.edits[58908]['after'][0], 'ب@ال@سَاق')
        self.assertEqual(self.edits[53583]['after'], ['جَازٍ','جزي','adj1act'])
        self.assertEqual(self.edits[67893]['after'], ['دَعّ','دعع','ismmas1'])
        self.assertEqual(self.edits[37700]['after'][2], 'ismshrt')
        for n in (24061,24087):
            self.assertEqual(self.edits[n]['after'], ['إِلّ','ألل','noun'])
        for n in (3958,5358,37988,45082,35468,37854,68470,58334,58335,1475):
            self.assertNotIn(n, self.edits)
        for n in (6223,15017,52892):
            self.assertEqual(self.edits[n]['after'][2], 'ismshrt')
        self.assertEqual(sum(t['after'][2].endswith('kamkhab') for t in self.edits.values()), 17)

    def test_history(self):
        t = self.patch['review23_totals']
        self.assertEqual(t['remaining'], self.old['review22_totals']['remaining'] - t['queued'] + t['open'])
        self.assertEqual(t['checked'], t['queued'] + t['linked'])
        self.assertEqual(t['checked'], t['changed'] + t['retained'] + t['open'])
        self.assertEqual(t['remaining'], 93)
        self.assertEqual(set(map(int,self.patch['review23_refs'])), set(self.edits))
        for k, v in self.old.items():
            if k not in ('version','parent_patch_sha256','changes','works','totals'):
                self.assertEqual(self.patch[k], v)
