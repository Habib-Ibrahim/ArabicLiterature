"""Rebuild the uncompressed L02.24 patch from L02.23 and decisions.jsonl."""
import argparse
from collections import defaultdict, Counter
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PHASE = HERE.parents[1]
WORK = 'openiti_7aa5668ae4b76417864ba51f'
PARENT = 'a3a39dfda2976c10237c6de8ee01c5607236e46f58014dc48a3a32d01a974b52'
EXPECTED = 'e99a65341671e974b3d77e47e4395e73beffe6a7827eae7dc8e233a456ba304f'


def rebuild():
    original = gzip.decompress((PHASE / 'l02-v23.json.gz').read_bytes())
    if hashlib.sha256(original).hexdigest() != PARENT:
        raise ValueError('Unexpected L02.23 parent')
    data = json.loads(original)
    data.update(version='4.0-phase1+L02.24', parent_patch_sha256=PARENT,
                review24_refs={}, review24_notes={}, review24_unchanged={},
                lexical_spans=json.loads((HERE / 'lexical-spans.json').read_bytes()))
    used = {n for _, indices in data['works'][WORK] for n in indices}
    groups = defaultdict(list)
    status = Counter()
    linked = 0
    for line in (HERE / 'decisions.jsonl').read_text('utf8').splitlines():
        row = json.loads(line)
        n = row['ordinal']
        if n in used or not 1 <= n <= 77797:
            raise ValueError(f'Invalid or repeated ordinal {n}')
        used.add(n)
        decision = row['status']
        status[decision] += 1
        linked += row['group'] == 'Linked'
        key = row['rule']
        data['review24_refs'][str(n)] = [
            row[k] for k in ('ref', 'comparison', 'masaq', 'candidate', 'verb', 'alternative')]
        data['review24_notes'][key] = [row['label'], row['reason']]
        if decision in ('Retain', 'Span'):
            data['review24_unchanged'][str(n)] = dict(
                surface=row['surface'], rule=key, before=row['before'], status=decision)
            if row['before'] != row['after']:
                raise ValueError(f'Retained reading differs at {n}')
            continue
        if decision not in ('Select', 'Supply') or bool(row['candidate']) != (decision == 'Select'):
            raise ValueError(f'Invalid provenance at {n}')
        origin = 'native' if row['candidate'] else 'supplement'
        groups[row['surface'], tuple(row['before']), tuple(row['after']), origin, key].append(n)
    for (surface, before, after, origin, key), ns in groups.items():
        data['works'][WORK].append([len(data['changes']), ns])
        data['changes'].append(dict(layer='L02.24', surface=surface, before=before,
                                    after=after, origin=origin, form=key,
                                    basis='Muṣḥaf · contextual reading'))
    changed = status['Select'] + status['Supply']
    queued = status.total() - linked
    layer = dict(checked=status.total(), queued=queued, linked=linked, changed=changed,
                 retained=status['Retain'], span_positions=status['Span'], open=0,
                 remaining=data['review23_totals']['remaining'] - queued,
                 native=status['Select'], supplement=status['Supply'], filled=0,
                 context=changed, changed_works=1)
    data['review24_totals'] = layer
    for k in ('changed', 'native', 'supplement', 'filled', 'context'):
        data['totals'][k] += layer[k]
    reconstructed = (json.dumps(data, ensure_ascii=False, separators=(',', ':')) + '\n').encode()
    if hashlib.sha256(reconstructed).hexdigest() != EXPECTED:
        raise ValueError('Rebuilt patch does not match the published digest')
    return reconstructed


if __name__ == '__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('output', type=Path, nargs='?', help='Optional new uncompressed JSON file')
    destination = args.parse_args().output
    result = rebuild()
    if destination:
        with destination.open('xb') as f:
            f.write(result)
    print(f'Verified L02.24 from L02.23 and the 100 decisions. SHA-256 {EXPECTED}')
