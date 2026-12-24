"""Verify the L03.1 files, optionally unpack them or compare a fresh build. Python 3.10+."""
import argparse
import csv
import gzip
import json
import lzma
from collections import Counter
from rebuild import HERE, SOURCE, WORK, Path, check, sha, compact, write_csv


def verify(export=None, rebuilt=None):
    files = json.loads((HERE/'checksums.json').read_bytes())
    for name, digest in files.items():
        check(Path(name).name == name and sha((HERE/name).read_bytes()) == digest, f'Checksum mismatch for {name}')
    if export:
        export.mkdir(parents=True, exist_ok=False)
    for name in files:
        dest = name.removesuffix('.xz')
        raw = (HERE/name).read_bytes()
        if name.endswith('.xz'):
            raw = lzma.decompress(raw)
        if export and (dest.endswith('.csv') or dest.endswith('.jsonl')):
            (export/dest).write_bytes(raw)
        if rebuilt and not (name.endswith('.py') or name in ('boundaries.csv','locators.csv','witnesses.csv')):
            other = (rebuilt/dest).read_bytes()
            if name.endswith('.gz'):
                other,raw = gzip.decompress(other),gzip.decompress(raw)
            check(other==raw,f'Rebuilt output differs in {dest}')

    def rows(name):
        p = HERE/(name+'.csv')
        opener = (p.open('rt',encoding='utf-8-sig',newline='') if p.exists() else
                  lzma.open(p.with_suffix('.csv.xz'),'rt',encoding='utf-8-sig',newline=''))
        with opener as f:
            yield from csv.DictReader(f)

    lookup = json.loads(gzip.decompress((HERE/'lookup.json.gz').read_bytes()))
    stats = json.loads((HERE/'summary.json').read_bytes())
    check(lookup['work_id']==WORK and lookup['source_sha256']==SOURCE, 'Different edition')
    base = {k:lookup[k] for k in ('work_id','source_version','source_sha256','license','release','entries')}
    check(sha(compact(base))==stats['articles_json_sha256'],'Index mismatch')
    art = {r[1]:r for r in lookup['entries']}
    check(len(art)==len(lookup['entries'])==9351 and len({r[0] for r in art.values()})==9343,'Article counts')
    check(Counter(a[7] for a in art.values())==stats['statuses'] and len(lookup['attached'])==91,'Boundaries')
    prev = last = 0
    for a,r in zip(art.values(),rows('articles'),strict=True):
        title,line,p,page,opening,end,q,kind,keys,reason = a
        check(prev<line<=end and opening and int(r['line'])==line and title==r['headword']
              and int(r['end_line'])==end and r['opening']==opening and r['source_page']==page, f'Article {line}')
        prev=end
        if p is None:
            check(q is None and not r['reader'], f'Spurious link {line}')
        else:
            check(last<p<=q<132076 and int(r['first_passage'])==p and int(r['last_passage'])==q, f'Link {line}')
            last=q
    check(sum(r[2] is None for r in art.values())==1268,'Missing links')
    for line,_,_,owner,*_ in lookup['attached']:
        check(owner<line<=art[owner][5] and line not in art, f'Heading {line}')
    check(len(lookup['keys'])==1699 and sum(r[1] for r in lookup['keys'])==50745,'Key totals')
    for key,r in zip(lookup['keys'],rows('quran-keys'),strict=True):
        check(key[0]==r['key'] and key[1]==int(r['positions']) and key[2]==r['best_locator']
              and key[3]==list(map(int,r['article_lines'].split('|'))) and all(k in art for k in key[3]),key[0])
    check(len(lookup['references'])==55 and all(i<=j<=art[i][5] for _,_,i,_,j,*_ in lookup['references']),'References')
    check(sum(int(r['reader_tokens']) for r in rows('article-coverage'))==2908903,'Census')
    levels=Counter()
    for r in rows('legacy-status'):
        levels[r['layer']]+=int(r['positions'])
    check(levels==dict(Form=1696661,Preference=1025020,Blank=187222),'Legacy counts')
    packs={int(r['start']):r for r in rows('legacy-packs')}
    end=0
    for first,r in packs.items():
        check(first==end+1 and len(r['git_blob'])==40,'Analysis coverage')
        end=int(r['end'])
    check(end==2908903 and len(packs)==258,'Analysis files')
    parallels=list(rows('parallels'))
    check(len(parallels)==3799 and all(5<=int(r['words'])==int(r['last'])-int(r['first'])+1 for r in parallels),'Runs')
    comp={int(r['ordinal']):r for r in rows('comparison')}
    check(len(comp)==19376 and sum(r['comparison']=='Identical' for r in comp.values())==11785,'Comparisons')
    ds=[json.loads(line) for line in (HERE/'decisions.jsonl').read_bytes().splitlines()]
    witnesses={int(r['ordinal']):r for r in rows('witnesses')}
    ids={d['ordinal'] for d in ds}
    check(ids==set(witnesses) and ds==lookup['decisions'] and len(ids)==len(ds)==135,'Quotation set')
    check(len({d['ref'].rsplit(':',1)[0] for d in ds})==91,'Verse count')
    export_rows=[]
    for d in ds:
        n=d['ordinal']
        w,r=witnesses[n],comp[n]
        pack=packs[int(w['analysis_pack'])]
        check(int(w['analysis_pack'])<=n<=int(pack['end']) and w['analysis_blob']==pack['git_blob']
              and len(w['text_blob'])==40 and int(w['passage'])==d['passage'],'Witness '+str(n))
        check(d['token']==WORK+f'.w{n:08d}' and r['match']==d['verse'] and r['reference']==d['ref']
              and d['layer']==r['layer'] and d['surface']==r['surface'] and r['longest_matches']=='1'
              and d['before']!=d['after'] and d['article_line'] in art, f'Quotation {n}')
        for k,src in (('before','old'),('after','quran')):
            check(d[k]==[r[src+'_'+f] for f in ('lemma','root','pos')],f'Reading {n}')
        export_rows.append([n,d['token'],d['surface'],d['article'],d['passage'],'Verse',d['ref'],d['layer'],
                            *d['before'],*d['after'],d['verse'],r['reader']])
    reports=json.loads((HERE/'hadith.json').read_bytes())
    check(reports['work']==WORK and reports['source']==SOURCE and reports['reading']==['حَدِيث','حدث','ismtak'],'Report metadata')
    selected=set()
    for item,idx,r in zip(reports['examples'],lookup['hadith'],rows('hadith'),strict=True):
        n,p,cue,owner=item
        check(item==idx[:4] and item==[int(r['ordinal']),int(r['passage']),r['cue'],int(r['article_line'])]
              and owner in art and art[owner][2]<=p<=art[owner][6] and r['left'].split()[-1]==cue
              and r['word']=='حديث' and r['before_status']=='unresolved_candidate' and n not in selected
              and [r[k] for k in ('lemma','root','POS')]==reports['reading'],f'Report {n}')
        selected.add(n)
        export_rows.append([n,WORK+f'.w{n:08d}',r['word'],r['article'],p,'Formula',cue+' حديث','Blank',
                            '','','',*reports['reading'],(r['left']+' ‹حديث› '+r['right']).strip(),r['reader']])
    check(len(selected)==9466 and not selected.intersection(comp) and
          Counter(r[2] for r in reports['examples'])=={'في':335,'وفي':8263,'ومنه':868},'Formula counts')
    held={int(r['ordinal']) for r in rows('hadith-review')}
    check(len(held)==351 and {224348,314025}<=held and held.isdisjoint(selected|ids),'Held positions')
    blanks={r['surface']:int(r['frequency']) for r in rows('blank-forms')}
    check(len(blanks)==64567 and blanks['حديث']==9817 and sum(blanks.values())==levels['Blank'],'Original queue')
    blanks['حديث']-=len(selected)
    top=list(rows('next-100'))
    check(len(top)==100 and all(blanks[r['surface']]==int(r['frequency']) for r in top)
          and sorted(blanks.values(),reverse=True)[:100]==[int(r['frequency']) for r in top]
          and sum(blanks.values())==177756,'New queue')
    props=list(rows('quran-followup-11'))
    check(len({r['Ordinal'] for r in props})==11 and all(r['Status']=='Proposed only'
          and r['Proposed POS']==r['L02.24 POS'].replace('adjkabir','ismtak') for r in props),'Follow-up')
    if export:
        write_csv(export/'readings-9601.csv',['Ordinal','Token','Surface','Article','Passage','Method','Evidence',
                  'Prior layer','Prior lemma','Prior root','Prior POS','Lemma','Root','POS','Context','Reader'],sorted(export_rows))
    print('Verified 9,351 entries and sections, 2,908,903 positions, 1,699 keys, 135 verse readings,')
    print('9,466 formula readings, 351 held cases, 177,756 remaining blanks and 11 proposals.')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--export',type=Path,help='New folder for CSV files and the combined reading list')
    ap.add_argument('--rebuilt',type=Path,help='Compare the complete output of a fresh build')
    opts=ap.parse_args()
    verify(opts.export,opts.rebuilt)
