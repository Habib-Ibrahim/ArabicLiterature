"""Regression tests for the L02.22 audit."""
from collections import Counter
import gzip
import json
from pathlib import Path
import unittest
import l02

HERE=Path(__file__).resolve().parent
Q='openiti_7aa5668ae4b76417864ba51f'


class Review22(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cfg=json.loads((HERE/'manifest.json').read_bytes())['selection_patch']
        cls.packed=(HERE/'l02-v22.json.gz').read_bytes()
        cls.raw=gzip.decompress(cls.packed)
        cls.patch=json.loads(cls.raw)
        cls.parent=gzip.decompress((HERE/'l02-v21.json.gz').read_bytes())
        cls.old=json.loads(cls.parent)
        cls.edits={n:cls.patch['changes'][k] for k,ns in cls.patch['works'][Q]
                   for n in ns if cls.patch['changes'][k].get('layer')=='L02.22'}

    def test_hashes(self):
        self.assertEqual(l02.digest(self.raw),self.cfg['history']['l02-v22.json'])
        self.assertEqual(l02.digest(self.packed),'10b134c4777cac6c668cdeff97566a2124bfe987a3f21759ae5e06672dd96366')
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
            if wid==Q:self.assertEqual(len(positions),25137)
        self.assertEqual(len(self.edits),101)
        self.assertEqual(set(self.patch['mu_open']),set())
        self.assertEqual(sum(len(ns)for g in self.patch['works'].values() for k,ns in g),158259)

    def test_sources(self):
        self.assertEqual(Counter(x["origin"] for x in self.edits.values()),{"native":34,"supplement":67})
        self.assertEqual(sum(x["before"] is None for x in self.edits.values()),0)
        self.assertEqual(json.loads((HERE/'manifest.json').read_bytes())['annotated_tokens']+self.patch['totals']['filled'],27850714)
        for n,r in self.edits.items():
            ref,q,m,slot,verb,alt=self.patch['review22_refs'][str(n)]
            self.assertRegex(ref,r'^\d+:\d+:\d+$')
            self.assertIn(r['form'],self.patch['review22_notes'])
            self.assertEqual(slot>0,r['origin']=='native')
            self.assertNotEqual(r['before'],r['after'])
            self.assertEqual(len({t.count("@")for t in r['after']}),1)





    def test_contexts(self):
        for n,lemma in {2201:'ف@أَتَمَّ@هن',3649:'أُحْصِرَ',5376:'تَسَنَّهَ',12970:'ف@عَفَا',17758:'اِقْتَدَى@ه',
                        28951:'بُنَيّ@ي',29027:'سَأَلَ@ني',30807:'صَاحِب',30849:'صَاحِب',31237:'آتَى@ني',
                        47875:'أَحْيَا@ني',47902:'ل@أَب@ي',49059:'شَهِدَ@ني',57143:'أَرَادَ@ني',
                        73559:'كِتَاب@ي@ه',73607:'سُلْطَان@ي@ه',74305:'و@أَنْ',77719:'أَب'}.items():
            self.assertEqual(self.edits[n]['after'][0],lemma)
        for n in (30,1475,49404,49405,59021,62391,47931,54679,58334,58335,74306):
            self.assertNotIn(n,self.edits)
        for n,tag in {2614:'WAW@ismshrt',2615:'particle',2693:'ismshrt',2694:'particle',3649:'f3l04pas',
                      7437:'hrfmas',12970:'FA@f3l01',17758:'f3l08@particle',30807:'ismtak',30849:'ismtak',
                      33261:'hrfgrr@adj4act@DMT',33722:'particle',33723:'particle',47932:'ismwsl',
                      59214:'hrfgrr@ismfemplutak@DMT',69922:'ART@adjfe33il',74305:'WAW@hrfinna',
                      77719:'ismtak'}.items():
            self.assertEqual(self.edits[n]['after'][2],tag)
        for field in ('review21_refs','review21_notes','review21_totals','review20_refs','review20_notes'):
            self.assertEqual(self.patch[field],self.old[field])

    def test_suffixes(self):
        for n in (29027,31151,31237,37040,38364,38373,38778,47871,47875,49059,57143,57152,
                  57161,57978,64311,64316,67829,76828,76838):
            lemma,root,tag=self.edits[n]['after']
            self.assertTrue(lemma.endswith('@ني') and root.endswith('@ني') and tag.endswith('@DMT'))
        for n in (73559,73564,73592,73596,73604,73607):
            lemma,root,tag=self.edits[n]['after']
            self.assertTrue(lemma.endswith('@ي@ه') and tag.endswith('@DMT@particle'))
        for n in (28951,30245,53217,53272,53297,58192):
            self.assertEqual(self.edits[n]['after'],['بُنَيّ@ي','بنو@ي','noun@DMT'])
        for n,tense in {29027:'IMPF',17758:'IMPV',3649:'PERF',35899:'PERF',73559:''}.items():
            self.assertEqual(self.patch['review22_refs'][str(n)][4],tense)
        self.assertEqual(self.patch['review22_refs']['74305'][0],'72:16:1')

    def test_counts(self):
        t=self.patch['review22_totals']
        self.assertEqual((t['queued'],t['linked'],t['checked']),(133,1,134))
        self.assertEqual(t['checked'],t['changed']+t['retained']+t['open'])
        self.assertEqual(t['remaining'],316-t['queued']+t['open'])
        self.assertEqual((t['remaining'],t['retained'],t['open'],t['filled']),(185,31,2,0))
        self.assertEqual(set(map(int,self.patch['review22_refs'])),set(self.edits))
        self.assertEqual(sum(bool(x[5]) for x in self.patch['review22_refs'].values()),6)
        for r in self.edits.values():
            self.assertTrue(all(all(x.split('@')) for x in r['after']))
