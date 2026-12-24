"""Rebuild the uncompressed L02.23 patch from L02.22 and decisions.jsonl."""
import argparse
from collections import defaultdict, Counter
import gzip
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PHASE = HERE.parents[1]
WORK = 'openiti_7aa5668ae4b76417864ba51f'
PARENT = 'bf252fa20d39478cbe9c6b22898ad2fb97d50c06171f6172c3d306164e7af4a3'
EXPECTED = 'a3a39dfda2976c10237c6de8ee01c5607236e46f58014dc48a3a32d01a974b52'


def rebuild():
    original = gzip.decompress((PHASE / 'l02-v22.json.gz').read_bytes())
    if hashlib.sha256(original).hexdigest() != PARENT:
        raise ValueError('Unexpected L02.22 parent')
    data = json.loads(original)
    data.update(version='4.0-phase1+L02.23', parent_patch_sha256=PARENT,
                review23_refs={}, review23_notes={})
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
        if decision == 'Retain':
            if row['before'] != row['after']:
                raise ValueError(f'Retained reading differs at {n}')
            continue
        if decision not in ('Select', 'Supply') or bool(row['candidate']) != (decision == 'Select'):
            raise ValueError(f'Invalid provenance at {n}')
        origin = 'native' if row['candidate'] else 'supplement'
        key = row['rule']
        groups[row['surface'], tuple(row['before']), tuple(row['after']), origin, key].append(n)
        data['review23_refs'][str(n)] = [
            row[k] for k in ('ref', 'comparison', 'masaq', 'candidate', 'verb', 'alternative')]
        data['review23_notes'][key] = [row['label'], row['reason']]
    for (surface, before, after, origin, key), ns in groups.items():
        data['works'][WORK].append([len(data['changes']), ns])
        data['changes'].append(dict(layer='L02.23', surface=surface, before=before,
                                    after=after, origin=origin, form=key,
                                    basis='Muṣḥaf · vocalization and syntax'))
    changed = status['Select'] + status['Supply']
    queued = status.total() - linked
    layer = dict(checked=status.total(), queued=queued, linked=linked, changed=changed,
                 retained=status['Retain'], open=0,
                 remaining=data['review22_totals']['remaining'] - queued,
                 native=status['Select'], supplement=status['Supply'], filled=0,
                 context=changed, changed_works=1)
    data['review23_totals'] = layer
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
    print(f'Verified L02.23 from L02.22 and the 114 decisions. SHA-256 {EXPECTED}')
