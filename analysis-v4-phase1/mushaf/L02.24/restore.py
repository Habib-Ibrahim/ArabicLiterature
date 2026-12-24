"""Verify the L02.24 audit and export the complete current and parent CSVs.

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
LEDGER = '12a13abe322e4b755c056914f9e16183d06c71c6d065235a7c115f1cac5ce7ae'
PARENT = 'fb06d5b02ef0260f6ff007ee334e2d675537c380b825dabf149d4c70f6cd0c43'
PATCH = 'e99a65341671e974b3d77e47e4395e73beffe6a7827eae7dc8e233a456ba304f'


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
    body = gzip.decompress((PHASE / 'l02-v24.json.gz').read_bytes())
    check(hashlib.sha256(body).hexdigest() == PATCH, 'Incorrect cumulative patch')
    data = json.loads(body)
    indexed = {n: data['changes'][k] for k, ns in data['works'][WORK] for n in ns}
    check(len(indexed) == 25325, 'Incomplete cumulative index')
    decisions = {r['ordinal']: r for r in map(json.loads,
                 (HERE / 'decisions.jsonl').read_text('utf8').splitlines())}
    check(len(decisions) == 100, 'Expected 100 decisions')
    queue = review_positions('Queued-93.csv')
    sheets = review_positions('Repeated-53.csv') + review_positions('Singleton-40.csv')
    check(sorted(sheets) == sorted(queue) and len(set(queue)) == 93, 'Queue mismatch')
    prior = HERE.parent / 'L02.23' / 'Review-93.csv'
    with prior.open(encoding='utf-8-sig', newline='') as stream:
        check(queue == [int(row['Ordinal']) for row in csv.DictReader(stream)], 'Parent queue mismatch')
    check(sorted(n for n, d in decisions.items() if d['group'] != 'Linked') == queue, 'Missing question')
    span, = data['lexical_spans']
    check(span['ordinals'] == [58334,58335] and span['work_id'] == WORK, 'Invalid shared name')
    destination.mkdir(parents=True, exist_ok=False)
    current = destination / 'All-77797.csv'
    parent = destination / 'All-77797-L02.23.csv'
    with lzma.open(HERE / 'All-77797.csv.xz', 'rb') as src, current.open('xb') as dst:
        while chunk := src.read(1048576):
            dst.write(chunk)
    verify(current, LEDGER)
    counts = Counter()
    opened = []
    lexical = destination / 'Lexical-77796.csv'
    with lexical.open('x', encoding='utf-8-sig', newline='') as lf, \
            current.open(encoding='utf-8-sig', newline='') as stream, \
            parent.open('x', encoding='utf-8-sig', newline='') as prev:
        lex = csv.writer(lf)
        lex.writerow(['First ordinal','Last ordinal','First token ID','Last token ID','QAC','Surface','Lemma','Root','POS'])
        rows = csv.DictReader(stream)
        earlier = [k for k in rows.fieldnames if not k.startswith('L02.24 ')
                   and k not in ('This pass', 'Evidence link')]
        rename = {'L02.23 included': 'This pass', 'L02.23 evidence link': 'Evidence link'}
        writer = csv.writer(prev)
        writer.writerow([rename.get(k, k) for k in earlier])
        for n, row in enumerate(rows, 1):
            check(row['Token ID'] == f'{WORK}.w{n:08d}' and int(row['Ordinal']) == n,
                  f'Order mismatch at {n}')
            before, after = [[row[f'L02.{rev} {key}'] for key in ('lemma','root','POS')]
                             for rev in (23, 24)]
            shared = n in span['ordinals']
            reading = span['reading'] if shared else after
            check(reading == [row['L02.24 lexical ' + k] for k in ('lemma','root','POS')], f'Lexical mismatch at {n}')
            check(int(row['L02.24 lexical weight']) == (n != 58335), f'Weight mismatch at {n}')
            if shared:
                check(row['Surface'] == span['surfaces'][n-58334] and row['QAC'] == span['ref'], 'Span mismatch')
            if n != 58335:
                end = 58335 if shared else n
                lex.writerow([n,end,row['Token ID'],f'{WORK}.w{end:08d}',row['QAC'],
                              ' '.join(span['surfaces']) if shared else row['Surface'],*reading])
            if n in indexed:
                check(indexed[n]['after'] == after, f'Patch disagreement at {n}')
            if n in decisions:
                d = decisions[n]
                check(d['before'] == before and d['after'] == after and d['ref'] == row['QAC']
                      and d['surface'] == row['Surface'] and row['This pass'] == 'Yes'
                      and d['status'] == row['L02.24 status'], f'Decision mismatch at {n}')
                counts[d['status']] += 1
            else:
                check(before == after and row['This pass'] == 'No', f'Extra edit at {n}')
            if row['L02.24 status'] == 'Review':
                opened.append(n)
            row['Review'] = row['Review'].replace('mushaf-24.html','mushaf-23.html')
            writer.writerow([row[k] for k in earlier])
    check(n == 77797 and not opened, 'Ledger coverage mismatch')
    check(counts == {'Select':36, 'Supply':47, 'Retain':15, 'Span':2}, 'Unexpected totals')
    verify(parent, PARENT)
    verify(lexical, 'fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4')
    print('Verified both ledgers, all 25,325 cumulative corrections, the joint name and all 93 queue decisions.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('destination', type=Path, help='New directory for three exported CSV files')
    export(parser.parse_args().destination)
