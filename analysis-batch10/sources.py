"""Verify the source line index and comparison boundaries from original OpenITI files.
Pass a directory containing each version under its exact filename. No downloads.
"""
from pathlib import Path
from bisect import bisect_right
from verify import P, read, checked, sha
import re, sys

WORD = re.compile('[ء-يٮپگچژڤی]+')
def run(fetch):
    m = read(P/'manifest.json')
    markers = checked(P/'source-lines.json.gz', m['markerHash'])
    spans = checked(P/'comparisons.json.gz', m['parallelHash'])['spans']
    books = dict(enumerate(m['works'],1))
    books.update({int(k): w for k,w in m['previous'].items()})
    count = 0
    for i,w in books.items():
        b = fetch(i,w)
        assert sha(b) == w['source'], w['version']
        raw = b.decode('utf-8-sig').splitlines()
        words, lines, breaks, entries, leads = [], [], set(), [], {}
        for ln, line in enumerate(raw,1):
            if line.startswith('###'):
                k = len(words)
                breaks.add(k)
                leads[k] = ln
                if line.startswith('### ') and i<=10 and WORD.search(line):
                    code = line.split()[1]
                    kind = {1:'person',2:'isnad',5:'place'}[i] if code.startswith('$') else 'title'
                    entries.append((ln,code,line,k,len(WORD.findall(line)),kind))
            if line.startswith(('#META','##','# #')) or line.startswith('#') and not line.startswith('# '):
                continue
            for u in WORD.findall(line):
                words.append(u)
                lines.append(ln)
        if i<=10:
            d = checked(P/w['file'], w['hash'])
            assert len(words)==d['counts']['positions'] and sorted(breaks)==d['breaks']
            assert len(entries)==len(markers[str(i)])
            count += len(entries)
            for entry,h in zip(entries,markers[str(i)]):
                ln,code,rawline,k,n,kind = entry
                assert (h[0],h[1],h[2],h[3],h[6],h[9])==entry
                assert h[7]==' '.join(words[max(0,k-6):k]) and h[8]==' '.join(words[k:k+6])
                assert (k==0 or lines[k-1]<ln) and (k==len(words) or lines[k]>ln)
            for k,v in d['lead'].items():
                assert leads[int(k)]==v[0] and raw[v[0]-1]==v[1]
            for r in d['rows']:
                j = r[0]-1
                assert words[j]==r[1] and lines[j]==r[12]
                assert bisect_right(d['passageStarts'],j+1)-1==r[13]
            for start,s in d['clips']:
                assert s.split()==words[start-1:start-1+len(s.split())]
        for z in spans:
            if i==z['left']:
                start,lo,hi = z['start'],z['line'],z['end']
            elif i==z['right']:
                start,lo,hi = z['other'],z['otherLine'],z['otherEnd']
            else:
                continue
            a = start-1
            end = a+z['length']
            assert lines[a]==lo and lines[end-1]==hi and ' '.join(words[a:end])==z['text']
            assert not any(t in breaks for t in range(a+1,end))
    print('OK', len(books), 'original files,', count, 'indexed lines,',len(spans), 'matches checked on both sides')

if __name__=='__main__':
    folder = Path(sys.argv[1])
    run(lambda i,w:(folder/w['version']).read_bytes())
