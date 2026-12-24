"""Regression tests for the L02.24 audit."""
from collections import Counter
import gzip
import json
from pathlib import Path
import unittest
import l02

HERE=Path(__file__).resolve().parent
Q='openiti_7aa5668ae4b76417864ba51f'


class Review24(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg=json.loads((HERE/'manifest.json').read_bytes())['selection_patch']
        cls.packed=(HERE/'l02-v24.json.gz').read_bytes()
        cls.raw=gzip.decompress(cls.packed)
        cls.patch=json.loads(cls.raw)
        cls.parent=gzip.decompress((HERE/'l02-v23.json.gz').read_bytes())
        cls.old=json.loads(cls.parent)
        cls.edits={n:cls.patch['changes'][k] for k,ns in cls.patch['works'][Q]
                   for n in ns if cls.patch['changes'][k].get('layer')=='L02.24'}

    def test_hashes(self):
        self.assertEqual(l02.digest(self.raw),self.cfg['sha256'])
        self.assertEqual(l02.digest(self.packed),self.cfg['compressed_sha256'])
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
            if wid==Q:self.assertEqual(len(positions),25325)
        self.assertEqual(len(self.edits),83)
        self.assertEqual(set(self.patch['mu_open']),set())
        self.assertEqual(sum(len(ns)for g in self.patch['works'].values() for k,ns in g),158447)

    def test_sources(self):
        self.assertEqual(Counter(x["origin"] for x in self.edits.values()),{"native":36,"supplement":47})
        self.assertEqual(sum(x["before"] is None for x in self.edits.values()),0)
        self.assertEqual(self.cfg['effective_annotated_tokens'],27850714)
        for n,r in self.edits.items():
            ref,q,m,slot,verb,alt=self.patch['review24_refs'][str(n)]
            self.assertRegex(ref,r'^\d+:\d+:\d+$')
            self.assertIn(r['form'],self.patch['review24_notes'])
            self.assertEqual(slot>0,r['origin']=='native')
            self.assertNotEqual(r['before'],r['after'])
            self.assertEqual(len({t.count("@")for t in r['after']}),1)

    def test_decisions(self):
        target=HERE/'mushaf/L02.24'
        rows=[json.loads(line) for line in (target/'decisions.jsonl').read_text('utf8').splitlines()]
        self.assertEqual(len(rows),100)
        self.assertEqual(Counter(r['group'] for r in rows),{'Linked':7,'Repeated':53,'Singleton':40})
        self.assertEqual(Counter(r['status'] for r in rows),{'Retain':15,'Select':36,'Supply':47,'Span':2})
        self.assertEqual(sum(bool(r['alternative']) for r in rows),82)
        self.assertEqual(self.patch['review24_totals']['remaining'],0)
        self.assertEqual(self.old['review23_totals']['remaining'],93)
        self.assertEqual(set(self.patch['review24_refs']),{str(r['ordinal']) for r in rows})
        self.assertEqual(len(self.patch['review24_refs']),100)
        for r in rows:
            n=r['ordinal']
            self.assertTrue(r['evidence'].startswith('https://'))
            self.assertEqual(self.patch['review24_notes'][r['rule']],[r['label'],r['reason']])
            self.assertEqual(self.patch['review24_refs'][str(n)],
                             [r[x] for x in ('ref','comparison','masaq','candidate','verb','alternative')])
            if n in self.edits:
                self.assertEqual(self.edits[n]['after'],r['after'])
                self.assertEqual(self.edits[n]['before'],r['before'])
            else:
                self.assertEqual(r['before'],r['after'])
                self.assertEqual(r['status'],self.patch['review24_unchanged'][str(n)]['status'])
        self.assertEqual(self.patch['lexical_spans'],json.loads((target/'lexical-spans.json').read_bytes()))
        shared,=self.patch['lexical_spans']
        self.assertEqual(shared['reading'],['إِلْيَاس','إلياس','ismprs'])
        self.assertEqual(shared['ordinals'],[58334,58335])
        self.assertEqual([r['surface'] for r in rows if r['status']=='Span'],shared['surfaces'])
        self.assertEqual({r['ref'] for r in rows if r['status']=='Span'},{'37:130:3'})

    def test_constructions(self):
        final={n:self.patch['changes'][k]['after'] for k,ns in self.patch['works'][Q] for n in ns}
        for n in (28625,34569,35129,35898,61110):
            self.assertEqual(final[n+1],['جَرَمَ','جرم','f3l01'])
            self.assertEqual(self.patch['review24_unchanged'][str(n)]['rule'],'Rebut')
            self.assertEqual(self.old['la_review'][str(n)],self.patch['la_review'][str(n)])
        for n in (41925,46174,74416):
            self.assertEqual(final[n],['اِرْتَضَى','رضي','f3l08'])
        self.assertEqual(final[1507][2],'f3lirr@ismwsl')
        self.assertEqual(final[21659][2],'f3lirr@noun')


if __name__ == '__main__':
    unittest.main()
