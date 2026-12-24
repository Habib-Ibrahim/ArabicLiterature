"""Rebuild the L03.1 article index for the exact reader edition. Python 3.10+."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter
import csv
import gzip
import hashlib
import json
from pathlib import Path
import re
import unicodedata

HERE = Path(__file__).resolve().parent
WORK = 'openiti_360f74a2cb9aafbf822916ff'
VERSION = '0711IbnManzurIfriqi.LisanCarab.Shamela0001687-ara1.mARkdown'
SOURCE = '34fa56710a5b701532a34cb70f8fe440b261e80ae3c40d9667d18b65be7ed86d'
BASE = '6e0f6ab89c181aae4eff11513041943011fb3936'
ARABIC = re.compile(r'[\u0621-\u063A\u0641-\u064A\u066E-\u066F\u0671-\u06D3\u06FA-\u06FF]+(?:[\u064B-\u065F\u0670\u06D6-\u06ED]+[\u0621-\u063A\u0641-\u064A\u066E-\u066F\u0671-\u06D3\u06FA-\u06FF]+)*')
PAGE = re.compile(r'PageV\d+P\d+[AB]?(?!\w)')
ENTRY = re.compile(r'^###\s+\$\s+(.+)$')
READER = 'https://habib-ibrahim.github.io/ArabicLiterature/'
ROOT = READER + 'dictionary.html?line='


def check(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def blob(data):
    return hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':')).encode()


def write_csv(path, columns, rows):
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(columns)
        writer.writerows(rows)


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def physical_lines(path):
    data = path.read_bytes()
    check(sha(data) == SOURCE, 'Wrong Lisān edition')
    return [''] + data.decode('utf-8-sig').splitlines()


def passages(lines):
    """Match the reader's zero-based passage boundaries and Arabic tokenization."""
    start = lines.index('#META#Header#End#') + 1
    buf = []
    first = None
    page = ''
    for i in range(start, len(lines)):
        s = lines[i].strip()
        if not s:
            continue
        para = bool(re.match(r'^#\s+(?!#)', s))
        skip = (s.startswith('#') and not para) or s == '~~'
        if (para or skip) and buf:
            yield first, page, ' '.join(buf)
            buf.clear()
        if skip:
            continue
        s = re.sub(r'^#\s+|^~~\s?', '', s, count=1)
        for part in re.split('(' + PAGE.pattern + ')', s):
            part = part.strip()
            if not part:
                continue
            marker = PAGE.fullmatch(part)
            if marker or '%~%' in part:
                if buf:
                    yield first, page, ' '.join(buf)
                    buf.clear()
                if marker:
                    page = part
                else:
                    yield i, page, part
            else:
                if not buf:
                    first = i
                buf.append(part)
    if buf:
        yield first, page, ' '.join(buf)


def read_base(path):
    raw = path.read_bytes()
    check(blob(raw) == BASE, 'Wrong original headword index')
    data = json.loads(gzip.decompress(raw))
    check(data['work_id'] == WORK and data['source_sha256'] == SOURCE, 'Source mismatch')
    return {r[1]: r for r in data['entries']}


def title_of(s):
    return re.sub(r'^(?:###\s+(?:\$|\|\|)|#)\s+', '', s).partition(':')[0].lstrip('.؟ ').strip()


def clean(s):
    s = re.sub(r'^(?:###\s+(?:\$|\|+)|#|~~)\s*', '', s)
    return ' '.join(re.sub(r'\bms\d+\b', '', PAGE.sub('', s)).split())


def text_opening(lines, line, end):
    first = clean(lines[line]).partition(':')[2].strip()
    parts = [first] if first else []
    for i in range(line+1, end):
        s = lines[i]
        if parts and (s.startswith('#') or len(' '.join(parts)) >= 190):
            break
        t = clean(s)
        if not parts:
            t = t.lstrip(': ')
        if t:
            parts.append(t)
    value = ' '.join(parts)
    return value if len(value) <= 235 else value[:235].rsplit(' ', 1)[0] + '…'


def make_index(lines, base, pp, folder):
    next_index = dict(zip(sorted(base), sorted(base)[1:]+[len(lines)]))
    marked = {i: title_of(s) for i,s in enumerate(lines) if ENTRY.match(s)}
    check(len(base) == len(marked) == 9155, 'Unexpected number of tags')
    check(marked == {i:r[0] for i,r in base.items()}, 'Original index is out of sync')
    decisions = {}
    starts = dict(marked)
    for row in read_csv(HERE / 'boundaries.csv'):
        i = int(row['line'])
        check(i not in decisions and title_of(lines[i]) == row['title'], f'Bad decision at {i}')
        kind = row['decision']
        if kind == 'Attach':
            del starts[i]
        elif kind in ('Recover','Section'):
            check(i not in base and lines[i].startswith('# ' if kind=='Recover' else '### || '), f'Bad recovery {i}')
            starts[i] = row['title']
        else:
            check(kind=='Keep' and i in base, 'Unknown decision')
        decisions[i] = row
    cuts = sorted(set(starts) | {i for i,s in enumerate(lines) if s.startswith('### |')} | {len(lines)})
    page = ''
    pages = {}
    for i,s in enumerate(lines):
        if i in starts:
            pages[i] = page
        marks = PAGE.findall(s)
        if marks:
            page = marks[-1]
    plines = [p[0] for p in pp]
    entries = []
    by_line = {}
    changes = []
    rowlist = []
    for i in sorted(starts):
        end = cuts[bisect_right(cuts, i)]
        low, high = bisect_left(plines, i), bisect_left(plines, end)
        a,b = (low, high-1) if low < high else (None,None)
        decision = decisions.get(i, {})
        typ = decision.get('decision','Marked')
        why = decision.get('reason','')
        aliases = list(filter(None, decision.get('additional_keys','').split('|')))
        opening = text_opening(lines,i,end)
        check(opening and pages[i], f'No opening or page for {i}')
        old = base.get(i)
        if old:
            pos = bisect_right(plines, i)
            check(old[2] == (pos if pos < len(pp) and plines[pos] < next_index[i] else None), f'Bad baseline passage at {i}')
        article = [starts[i],i,a,pages[i],opening,end-1,b,typ,aliases,why]
        entries.append(article)
        by_line[i] = article
        rowlist.append([starts[i],i,end-1,pages[i],typ,why,'|'.join(aliases),a,b,
                        old[2] if old else None,old[3] if old else '',opening,ROOT+str(i),
                        READER+'?work='+WORK+'&passage='+str(a) if a is not None else ''])
    for i,d in sorted(decisions.items()):
        owner = cuts[bisect_right(cuts,i)-1]
        check(owner in by_line, f'No article for {i}')
        changes.append([i,d['title'],d['decision'],d['reason'],owner,starts[owner],pages[owner],
                        clean(lines[i-1])[-80:],clean(lines[i]),clean(lines[i+1])[:80],ROOT+str(owner)])
    check(len(entries)==len(set(by_line)), 'Duplicate entry line')
    write_csv(folder/'articles.csv',['headword','line','end_line','source_page','status','reason','extra_keys',
              'first_passage','last_passage','old_first_passage','old_reader_marker','opening','article','reader'],rowlist)
    write_csv(folder/'evidence.csv',['line','source_label','decision','reason','article_line','article','article_page',
              'before','source_text','after','link'],changes)
    return entries


def main(args):
    lines = physical_lines(args.source)
    base = read_base(args.base)
    pp = list(passages(lines))
    check(len(pp)==132076, f'Passages {len(pp)}')
    tokens = sum(len(ARABIC.findall(text)) for _,_,text in pp)
    check(tokens==2908903, f'Tokens {tokens}')
    args.out.mkdir(exist_ok=True, parents=True)
    records = make_index(lines, base, pp, args.out)
    data = dict(work_id=WORK,source_version=VERSION,source_sha256=SOURCE,license='CC BY-NC-SA 4.0',
                release='L03.1',entries=records)
    body = compact(data)
    (args.out/'articles.json.gz').write_bytes(gzip.compress(body,compresslevel=7,mtime=0))
    stats = dict(source_lines=len(lines)-1,reader_passages=len(pp),reader_tokens=tokens,
                 old_tags=len(base),old_unlinked=sum(r[2] is None for r in base.values()),
                 old_no_opening=sum(not r[4] for r in base.values()),
                 articles=len(records),distinct_titles=len(set(r[0] for r in records)),
                 statuses=dict(Counter(r[7] for r in records)),
                 linked=sum(r[2] is not None for r in records),unlinked=sum(r[2] is None for r in records),
                 separate_sections=sum(r[7]=='Section' for r in records),
                 revised_links=sum(r[1] in base and base[r[1]][2]!=r[2] for r in records),
                 source_page_differs=sum(base[r[1]][3]!=r[3] for r in records if r[1] in base and base[r[1]][3]),
                 articles_json_sha256=sha(body))
    stats['attached'] = len(set(base) - {r[1] for r in records})
    (args.out/'summary.json').write_bytes((json.dumps(stats,indent=2)+'\n').encode())
    print(stats)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('base',type=Path)
    parser.add_argument('out',type=Path)
    main(parser.parse_args())
