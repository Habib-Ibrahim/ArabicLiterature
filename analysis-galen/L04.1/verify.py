"""Verify the L04.1 publication. Optional arguments check a corpus checkout plus two GRAR files."""
import argparse
import csv
import difflib
import gzip
import json
import re
from collections import Counter
from hashlib import sha256
from pathlib import Path
from io import StringIO
from fractions import Fraction

here = Path(__file__).resolve().parent


def read(name):
    raw = (here / name).read_bytes()
    if name.endswith('.gz'):
        raw = gzip.decompress(raw)
    return raw


def table(name):
    text = read(name).decode('utf-8-sig')
    return list(csv.DictReader(StringIO(text, newline='')))


def triple(row, prefix):
    return [row[prefix + '_' + k] for k in ('lemma', 'root', 'pos')] if row[prefix + '_lemma'] else []


def publication():
    for line in read('SHA256SUMS').decode().splitlines():
        h, name = line.split('  ', 1)
        assert sha256((here / name).read_bytes()).hexdigest() == h, name
    s = json.loads(read('summary.json'))
    src = json.loads(read('sources.json'))
    rows = table('readings.csv.gz')
    audit = table('review.csv')
    changes = json.loads(read('reader.json.gz'))
    assert sha256(read('reader.json.gz')).hexdigest() == s['reader_sha256']
    assert changes['release'] == s['release'] == 'L04.1'
    assert changes['version'] == s['version'] == src['version']
    assert changes['source'] == src['work']['source_sha256']
    assert changes['work'] == s['work'] == src['work']['id']
    assert len(rows) == s['tokens'] == 2874
    assert len(set(r['surface'] for r in rows)) == s['forms']
    assert len(set(r['passage_index'] for r in rows)) == s['passages_with_tokens']
    assert Counter(r['state'] for r in rows) == s['states']
    assert Counter(r['focus'] for r in audit) == s['focus']
    assert [r for r in rows if r['state'] != 'baseline'] == audit
    assert [r for r in rows if r['state'] == 'open'] == table('open.csv')
    assert len(audit) == len(changes['rows']) == s['notes']
    assert [r for r in rows if r['legacy_gap'] == '1' or r['v4_gap'] == '1'] == table('gaps.csv')
    assert len(table('gaps.csv')) == s['union_gaps'] and Counter(r['state'] for r in table('gaps.csv')) == s['gap_review']
    assert sum(int(r['legacy_gap']) for r in rows) == s['legacy_gaps']
    assert sum(int(r['v4_gap']) for r in rows) == s['v4_gaps']
    assert sum(int(r['legacy_gap']) * int(r['v4_gap']) for r in rows) == s['shared_gaps']
    assert Counter(r['state'] for r in rows if r['v4_gap'] == '1') == s['v4_gap_review']
    assert sum(bool(r['prior_layer']) for r in rows) == s['prior_edits']
    proposals = [r for r in rows if r['proposed_lemma']]
    assert len(proposals) == s['proposals'] == 610
    assert Counter(r['change_type'] for r in proposals) == s['change_types']
    assert Counter(r['candidate_match'] for r in proposals) == s['candidate_match']
    rebuilt = []
    for n, r in enumerate(rows, 1):
        assert int(r['ordinal']) == n and r['token_id'] == s['work'] + '.w%08d' % n
        assert r['surface'] and r['token_id'] in r['permalink']
        b, z = triple(r, 'v4'), triple(r, 'proposed')
        assert bool(b) == (r['v4_gap'] == '0')
        assert bool(triple(r, 'legacy')) == (r['legacy_gap'] == '0')
        assert bool(z) == (r['state'] in ['supply', 'revise'])
        if r['state'] == 'baseline':
            assert not r['note_ar'] and b and r['legacy_gap'] == '0'
            continue
        assert not r['prior_layer'] and r['note_ar'].strip()
        if z:
            assert b != z and all(z) and len({len(v.split('@')) for v in z}) == 1
            assert bool(b) == (r['state'] == 'revise')
        if r['state'] == 'keep':
            assert b
            z = b
        rebuilt.append([n, r['surface'], b, z, r['state'], r['focus'], r['note_ar']])
    assert rebuilt == changes['rows']
    variants = table('variants.csv')
    assert len(variants) == s['variants'] and Counter(v['kind'] for v in variants) == s['variant_kinds']
    used = {int(r['revised_match']) for r in rows if r['revised_match']}
    assert len(used) == s['aligned'] == sum(bool(r['revised_match']) for r in rows)
    for i, v in enumerate(variants, 1):
        x, y, j, k = (int(v[t]) for t in ('start', 'end', 'revStart', 'revEnd'))
        assert int(v['id']) == i and x <= y + 1 and j <= k + 1
        assert v['before'] == ' '.join(r['surface'] for r in rows[x-1:y])
        assert all(r['variant_id'] == str(i) for r in rows[x-1:y])
        assert len(v['revised'].split()) == k - j + 1
        assert not used.intersection(range(j, k+1))
        used.update(range(j, k+1))
    assert all(bool(r['revised_match']) != bool(r['variant_id']) for r in rows)
    assert used == set(range(1, s['comparison_tokens']+1))
    assert sum(r['surface'] == 'اشهر' and r['proposed_lemma'] == 'شَهْر' for r in rows) == 35
    assert rows[1129]['proposed_pos'] == 'adjcmpsup'
    assert rows[2795]['surface'] == 'وسبعين' and rows[2795]['state'] == 'open'
    calc = table('calculations.csv')
    assert len(calc) == s['calculations']
    for m in calc:
        assert Fraction(m['compared']) - Fraction(m['computed']) == Fraction(m['delta'])
    assert [(int(m['ordinal']), int(m['delta'])) for m in calc if m['delta'] != '0'] == [(2796, 10), (2815, 10)]
    assert Fraction(365*4 + 1, 8) - (15 + 5 * Fraction(59, 2)) == 20 + Fraction(1, 8)
    print('Publication verified. %d words, %d notes, %d proposals, %d open.' %
          (len(rows), len(audit), len(proposals), s['states']['open']))
    return src, rows, variants


def sources(src, rows, variants, root, old, revision):
    data = {}
    for key, entry in src['inputs'].items():
        path = old if key == 'orig1' else revision if key == 'orig' else root / entry['path']
        buf = path.read_bytes()
        assert sha256(buf).hexdigest() == entry['sha256'], path
        if key in ['orig1', 'orig']:
            data[key] = re.findall('[ء-يٮ]+', buf.decode().split('#META#Header#End#')[1])
        else:
            data[key] = json.loads(gzip.decompress(buf))
    base, comp = data['orig1'], data['orig']
    assert [r['surface'] for r in rows] == base
    assert [(i, s, q['passage']['index']) for q in data['pack'] for i, s in q['tokens']] == [
        (int(r['ordinal']), r['surface'], int(r['passage_index'])) for r in rows]
    norm = str.maketrans('يأإآ', 'ىااا')
    sm = difflib.SequenceMatcher(a=[t.translate(norm) for t in base],
                                b=[t.translate(norm) for t in comp], autojunk=False)
    diff = []
    for tag, x, y, j, k in sm.get_opcodes():
        if tag == 'equal':
            assert [int(r['revised_match']) for r in rows[x:y]] == list(range(j+1, k+1))
        else:
            diff.append([tag, x+1, y, j+1, k, ' '.join(comp[j:k])])
    assert diff == [[v['kind'], int(v['start']), int(v['end']), int(v['revStart']),
                     int(v['revEnd']), v['revised']] for v in variants]
    v4, delta, pool = data['basev4'], data['delta'], data['candidates']
    wid = src['work']['id']
    earlier = {}
    for ix, ids in delta['works'][wid]:
        for n in ids:
            assert n not in earlier
            earlier[n] = delta['changes'][ix]
    for n, r in enumerate(rows, 1):
        old_row = data['table'][data['1'][1][n-1]]
        a = old_row[:3] if old_row[0] else old_row[5:8] if old_row[5] else []
        assert a == triple(r, 'legacy')
        ix = v4['selected'][n-1]
        b = v4['analysis_table'][ix] if ix >= 0 else []
        group, _, which = pool['tokens'][n-1]
        assert b == (pool['analysis_table'][which] if which >= 0 else [])
        if n in earlier:
            c = earlier[n]
            assert c['before'] == b and c['surface'] == r['surface']
            assert r['prior_layer'] == c.get('layer', 'L02.1')
            b = c['after']
        assert b == triple(r, 'v4')
        z = triple(r, 'proposed')
        if z:
            opts = [pool['analysis_table'][t] for t in pool['candidate_pools'][group]]
            assert r['candidate_match'] == ('exact' if z in opts else 'outside' if opts else 'empty')
            assert r['pool_position'] == (str(opts.index(z)+1) if z in opts else '')
    print('Pinned sources, prior analyses, candidate lists, and alignment verified.')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Run without -O so assertions are active.')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs', nargs=3, type=Path, metavar=('CORPUS', 'READER_MD', 'REVISED_MD'))
    args = parser.parse_args()
    published = publication()
    if args.inputs:
        sources(*published, *args.inputs)
