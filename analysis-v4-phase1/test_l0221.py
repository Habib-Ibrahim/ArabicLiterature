"""Regression tests for the L02.21 audit."""
from collections import Counter
import gzip
import json
from pathlib import Path
import unittest
import l02

HERE=Path(__file__).resolve().parent
Q='openiti_7aa5668ae4b76417864ba51f'


class Review21(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg=json.loads((HERE/'manifest.json').read_bytes())['selection_patch']
        cls.packed=(HERE/'l02-v21.json.gz').read_bytes()
        cls.raw=gzip.decompress(cls.packed)
        cls.patch=json.loads(cls.raw)
        cls.parent=gzip.decompress((HERE/'l02-v20.json.gz').read_bytes())
        cls.old=json.loads(cls.parent)
        cls.edits={n:cls.patch['changes'][k] for k,ns in cls.patch['works'][Q]
                   for n in ns if cls.patch['changes'][k].get('layer')=='L02.21'}

    def test_hashes(self):
        self.assertEqual(l02.digest(self.raw),self.cfg['history']['l02-v21.json'])
        self.assertEqual(l02.digest(self.packed),'f701ff12632db035d9fb33dbdf09dc65e6f7db6ee32848949842d6efa5b5b22e')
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
            if wid==Q:self.assertEqual(len(positions),25036)
        self.assertEqual(len(self.edits),228)
        self.assertEqual(set(self.patch['mu_open']),set())
        self.assertEqual(sum(len(ns)for g in self.patch['works'].values() for k,ns in g),158158)

    def test_sources(self):
        self.assertEqual(Counter(x["origin"] for x in self.edits.values()),{"native":34,"supplement":194})
        self.assertEqual(sum(x["before"] is None for x in self.edits.values()),0)
        self.assertEqual(json.loads((HERE/'manifest.json').read_bytes())['annotated_tokens']+self.patch['totals']['filled'],27850714)
        for n,r in self.edits.items():
            ref,q,m,slot,verb,alt=self.patch['review21_refs'][str(n)]
            self.assertRegex(ref,r'^\d+:\d+:\d+$')
            self.assertIn(r['form'],self.patch['review21_notes'])
            self.assertEqual(slot>0,r['origin']=='native')
            self.assertNotEqual(r['before'],r['after'])
            self.assertEqual(len({t.count("@")for t in r['after']}),1)




    def test_contexts(self):
        for n,lemma in {144:'ك@مَا',3171:'ف@مَا',37532:'كُلّ@مَا',39043:'أَمَّا',
                        40838:'إِنَّ@مَا',42769:'إِنَّ@مَا',49404:'خَيْر',49405:'أَمْ@مَا',
                        59021:'ال@خَيِّر',59029:'ال@خَيِّر',62391:'ال@خَيْر'}.items():
            self.assertEqual(self.edits[n]['after'][0],lemma)
        for n in (1475,30,59618,71734,46281,47460,75171,76689,369,9231,21419,30556,57250,58158,67559):
            self.assertNotIn(n,self.edits)
        for n,tag in {144:'hrfgrr@hrfmas',1237:'hrfgrr@ismwsl',3171:'FA@noun',37532:'ismori@hrfmas',
                      39043:'hrftfsl',40838:'hrfinna@ismwsl',42769:'hrfinna@particle',75316:'hrfinna@ismwsl',
                      49404:'adjcmpsup',49405:'hrfwsl@ismwsl',59021:'ART@adjective',59029:'ART@adjective',
                      62391:'ART@ismori',12482:'adjfa3l',25062:'ismori',50284:'ismshrt@particle'}.items():
            self.assertEqual(self.edits[n]['after'][2],tag)
        for field in ('review20_refs','review20_notes','review20_totals','review19_refs','review19_notes'):
            self.assertEqual(self.patch[field],self.old[field])

    def test_counts(self):
        t=self.patch['review21_totals']
        self.assertEqual(t['checked'],235)
        self.assertEqual(t['checked'],t['changed']+t['retained']+t['open'])
        self.assertEqual(t['remaining'],544-t['changed']-t['retained'])
        self.assertEqual(t['remaining'],316)
        self.assertEqual(t['open'],7)
        self.assertEqual(t['filled'],0)
        self.assertEqual(set(map(int,self.patch['review21_refs'])),set(self.edits))
        self.assertEqual(sum(bool(x[5]) for x in self.patch['review21_refs'].values()),49)
        for n,r in self.edits.items():
            self.assertTrue(all(all(x.split('@')) for x in r['after']))
