"""Reproduce L164.1–L173.1 automatic proposals in a checkout with the published earlier layers.
Manual cases, the protected overlay and source breaks are fixed inputs.
"""
from pathlib import Path
import gzip, json, re, sys, importlib.util
from rules import resolve,extra,parse
import notation
from verify import P, SITE, read, checked, checked_compressed

def replay(root=SITE, candidates=None, delta=None):
    m = read(P / 'manifest.json')
    patch = checked(delta or root / 'analysis-v4-phase1/l02-v24.json.gz', m['patch'])
    allspans=checked(P/'alignment.json.gz',m['alignmentHash'])['spans']
    total = 0
    for i, w in enumerate(m['works'], 1):
        import rules
        rules.active_work=i
        symbols=notation.lookup(checked(P/"notation.json.gz",m["notationHash"])) if i==5 else {}
        al=[x for x in allspans if x['work']==i]
        quoted={n for x in al for n in range(x["lo"],x["hi"]+1)}
        limits={k for x in al for k in (x["lo"]-1,x["hi"])}
        wid = w['id']
        src = candidates(i) if candidates else root / 'analysis-candidates-v4' / (wid + '.json.gz')
        native = checked_compressed(src, w['candidate']['sha256'])
        a = [entry[2] for entry in native['tokens']]
        t = native['analysis_table']
        pack = checked(P / w['file'], w['hash'])
        observed = pack['rows']
        locked = {n for _, ns in patch['works'].get(wid, []) for n in ns}
        studies = {r[0] for r in observed if r[5] == 'study'}
        expected = {r[0]: (r[3], r[5], r[6], r[14]) for r in observed if r[10] == 'auto'}
        s = []
        pars = []
        d = {'b': []}
        for first in range(0, w['parcount'], 32):
            for r in json.loads(gzip.decompress((root / 'data' / wid / (str(first) + '.json.gz')).read_bytes())):
                start = len(s) + 1
                s.extend((u for n, u in r['tokens']))
                pars.append(r['passage']['text'])
                d['b'].append((start, len(s), None))
        assert len(s) == len(a) == w['counts']['positions']
        indices={r[0]:r for r in observed if r[10]=='index'}
        actual = {}
        cuts = set(pack['breaks'])|limits
        mismatch = 0
        for j, (lo, hi, _) in enumerate(d['b']):
            cuts.add(lo - 1)
            if lo > hi:
                continue
            matches = list(re.finditer('[ء-يٮپگچژڤیک]+', pars[j]))
            if [m[0] for m in matches] != s[lo - 1:hi]:
                mismatch += 1
                cuts.update(range(lo - 1, hi))
                continue
            for x in range(1, len(matches)):
                if re.search('[.؟!؛…\\n]', pars[j][matches[x - 1].end():matches[x].start()]):
                    cuts.add(lo - 1 + x)
        cuts.add(len(s))
        a2 = ['', ''] + s + ['', '']
        for k, u in enumerate(s):
            n = k + 1
            if n in locked or any(lo<=n<=hi for lo,hi in pack['endNotes']):
                continue
            b = t[a[k]] if a[k] >= 0 else []
            if n not in studies:
                if k in cuts:
                    ll = l = ''
                else:
                    l = a2[k + 1]
                    ll = a2[k] if k - 1 not in cuts else ''
                if k + 1 in cuts:
                    rr = r = ''
                else:
                    r = a2[k + 3]
                    rr = a2[k + 4] if k + 2 not in cuts else ''
                res=notation.suggest(symbols[n],u,b) if n in symbols else resolve(n,u,parse,l,r,ll,rr) if not b else None if n in quoted else extra(u,l,r,ll,rr,b,parse)
                if res:
                    z, note, typ, ref = res
                    if not z:continue
                    if b and (z == b or (typ=='name' and b[2]==z[2] and b[2].endswith('ismprs')) or (b[2] == z[2] and b[1] == z[1]) or (typ == 'kunya' and b[2].endswith('ismtak') and b[1].endswith('أبو'))):
                        continue
                    actual[n] = (z, typ, 'اقتراح آليّ. ' + note, ref)
        assert not indices and not mismatch and actual == expected, w['release']
        total += len(actual)
    assert total == m['total']['auto']
    print('Replayed', total, 'suggestions across', len(m['works']), 'works')
if __name__ == '__main__':
    replay()
