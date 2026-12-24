"""Verify the L02.23 audit and export the complete current and parent CSVs.

Run with Python 3.10+ and a new output directory. No network or original
analyzer is required. All paths except the destination are relative to this file.
"""
import argparse
import csv
import gzip
import hashlib
import json
import lzma
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
PHASE = HERE.parents[1]
WORK = 'openiti_7aa5668ae4b76417864ba51f'
LEDGER = 'fb06d5b02ef0260f6ff007ee334e2d675537c380b825dabf149d4c70f6cd0c43'
PARENT = '55df858046e4c32f0a0990913579664aa405d80fce1ccaae7c7979850d636d6c'
PATCH = 'a3a39dfda2976c10237c6de8ee01c5607236e46f58014dc48a3a32d01a974b52'


def check(ok, message):
    if not ok:
        raise ValueError(message)


def verify(path, expected):
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    check(digest == expected, f'Checksum mismatch for {path.name}')


def review_positions(name):
    with (HERE / name).open(encoding='utf-8-sig', newline='') as stream:
        return [int(row['Ordinal']) for row in csv.DictReader(stream)]


def export(destination):
    body = gzip.decompress((PHASE / 'l02-v23.json.gz').read_bytes())
    check(hashlib.sha256(body).hexdigest() == PATCH, 'Incorrect cumulative patch')
    data = json.loads(body)
    indexed = {n: data['changes'][k] for k, ns in data['works'][WORK] for n in ns}
    check(len(indexed) == 25242, 'Incomplete cumulative index')
    decisions = {r['ordinal']: r for r in map(json.loads,
                 (HERE / 'decisions.jsonl').read_text('utf8').splitlines())}
    check(len(decisions) == 114, 'Expected 114 decisions')
    queue = review_positions('Review-93.csv')
    sheets = review_positions('Repeated-53.csv') + review_positions('Singletons-40.csv')
    check(sorted(sheets) == sorted(queue) and len(set(queue)) == 93, 'Queue mismatch')
    destination.mkdir(parents=True, exist_ok=False)
    current = destination / 'All-77797.csv'
    parent = destination / 'All-77797-L02.22.csv'
    with lzma.open(HERE / 'All-77797.csv.xz', 'rb') as src, current.open('xb') as dst:
        while chunk := src.read(1048576):
            dst.write(chunk)
    verify(current, LEDGER)
    counts = Counter()
    opened = []
    with current.open(encoding='utf-8-sig', newline='') as stream, \
            parent.open('x', encoding='utf-8-sig', newline='') as prev:
        rows = csv.DictReader(stream)
        earlier = [k for k in rows.fieldnames if not k.startswith('L02.23 ')
                   and k not in ('This pass', 'Evidence link')]
        rename = {'L02.22 included': 'This pass', 'L02.22 evidence link': 'Evidence link'}
        writer = csv.writer(prev)
        writer.writerow([rename.get(k, k) for k in earlier])
        for n, row in enumerate(rows, 1):
            check(row['Token ID'] == f'{WORK}.w{n:08d}' and int(row['Ordinal']) == n,
                  f'Order mismatch at {n}')
            before, after = [[row[f'L02.{rev} {key}'] for key in ('lemma','root','POS')]
                             for rev in (22, 23)]
            if n in indexed:
                check(indexed[n]['after'] == after, f'Patch disagreement at {n}')
            if n in decisions:
                d = decisions[n]
                check(d['before'] == before and d['after'] == after and d['ref'] == row['QAC']
                      and d['surface'] == row['Surface'] and row['This pass'] == 'Yes'
                      and d['status'] == row['L02.23 status'], f'Decision mismatch at {n}')
                counts[d['status']] += 1
            else:
                check(before == after and row['This pass'] == 'No', f'Extra edit at {n}')
            if row['L02.23 status'] == 'Review':
                opened.append(n)
            row['Review'] = row['Review'].replace('mushaf-23.html','mushaf-22.html')
            writer.writerow([row[k] for k in earlier])
    check(n == 77797 and opened == queue, 'Ledger coverage mismatch')
    check(counts == {'Select':64, 'Supply':41, 'Retain':9}, 'Unexpected totals')
    verify(parent, PARENT)
    print('Verified both ledgers, all 25,242 cumulative corrections and 93 open positions.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path, help='New directory for both exported CSV files')
    export(parser.parse_args().destination)
