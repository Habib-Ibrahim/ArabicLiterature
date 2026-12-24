"""Census of the legacy Lisān annotations and exact strings shared with L02.24."""
import argparse
from collections import Counter, defaultdict
from bisect import bisect_right
from rebuild import ARABIC, WORK, SOURCE, ROOT, READER, HERE, check, sha, blob, compact
from rebuild import csv, gzip, json, re, Path, read_csv, write_csv, passages, physical_lines

LEDGER = 'fd8caaa1e0712f977585ae6e68f63e75231303cbaeaed609f6f9da2577b71ca4'
TABLE = '3453af857097ddf904def51c598ff7b87dc8b856'
MANIFEST = 'ddf1dc13cba0bdc01b1356527013c5e8777ae05b'
MINIMUM = 5


def lexical_root(root, tags):
    if not root or not tags:
        return ''
    rs, ts = root.split('@'), tags.split('@')
    if len(rs)!=len(ts):
        return ''
    terms = [v for v,t in zip(rs,ts)
             if t.startswith(('f3l','ism','adj','verb','noun','zrf','rqm','rmq'))
             and t not in ('ismstfh','ismwsl','ismshrt','ismdem','ismexc','ismadah','ismf3l')
             and re.fullmatch('[ء-غف-ي]{3,4}',v)]
    return terms[0] if len(terms)==1 else ''


def quran(path):
    check(sha(path.read_bytes())==LEDGER, 'Expected the L02.24 lexical export')
    rows = list(read_csv(path))
    check(len(rows)==77796, 'Incorrect number of lexical rows')
    return rows


def match_index(rows):
    words = [r['Surface'] for r in rows]
    verses = [r['QAC'].rsplit(':',1)[0] for r in rows]
    starts = defaultdict(list)
    for i in range(len(rows)-MINIMUM+1):
        if verses[i] == verses[i+MINIMUM-1]:
            starts[tuple(words[i:i+MINIMUM])].append(i)
    return words,verses,starts


def matches(tokens, index):
    words,verses,starts=index
    for a in range(len(tokens)-MINIMUM+1):
        for b in starts.get(tuple(tokens[a:a+MINIMUM]), ()):
            if a and b and words[b-1]==tokens[a-1] and verses[b-1]==verses[b]:
                continue
            n=MINIMUM
            while (a+n < len(tokens) and b+n < len(words) and verses[b+n]==verses[b]
                   and tokens[a+n]==words[b+n]):
                n+=1
            yield a,b,n


def legacy(directory):
    manifest = (directory/'analysis-manifest.json').read_bytes()
    check(blob(manifest)==MANIFEST, 'Wrong legacy manifest')
    spec = json.loads(manifest)['works'][WORK]
    check(spec['source_sha256']==SOURCE, 'Other edition')
    base = directory/'analysis'/WORK
    tab = (base/'table.json.gz').read_bytes()
    check(blob(tab)==TABLE, 'Wrong analysis vocabulary')
    table = json.loads(gzip.decompress(tab))
    ids, files = [], []
    for start,end,site in spec['packs']:
        check(site=='ArabicLiterature' and start==len(ids)+1, 'Out-of-order pack')
        raw=(base/f'{start}.json.gz').read_bytes()
        first,values,extras=json.loads(gzip.decompress(raw))
        check(first==start and len(values)==end-start+1 and not extras, f'Unexpected pack {start}')
        files.append([start,end,blob(raw)])
        ids.extend(values)
    check(len(ids)==2908903 and min(ids)>=0 and max(ids)<len(table), 'Token index mismatch')
    return table,ids,files


def compare(args):
    folder=args.out
    rows=quran(args.lexical)
    index=match_index(rows)
    table,ids,files=legacy(args.site)
    write_csv(folder/'legacy-packs.csv',['start','end','git_blob'],files)
    articles=list(read_csv(folder/'articles.csv'))
    lines=[int(r['line']) for r in articles]
    counts=Counter()
    roots=Counter()
    tab_status=[]
    for row in table:
        mode = 'Form' if row[0] else 'Preference' if row[5] else 'Blank'
        val = row[:3] if row[0] else row[5:8]
        tab_status.append((mode,row[3],tuple(val),lexical_root(val[1],val[2])))
    for code,n in Counter(ids).items():
        mode,status,_,key=tab_status[code]
        counts[mode,status]+=n
        if key:
            roots[key,mode]+=n
    write_csv(folder/'legacy-status.csv',['layer','legacy_status','positions'],
              [[m,s,n] for (m,s),n in sorted(counts.items())])
    write_csv(folder/'legacy-roots.csv',['key','layer','positions'],
              [[k,m,n] for (k,m),n in sorted(roots.items())])
    links,targets=[],[]
    seen={}
    totals=Counter()
    blanks={}
    n=0
    for p,(line,page,text) in enumerate(passages(physical_lines(args.source))):
        tokens=ARABIC.findall(text)
        i=bisect_right(lines,line)-1
        art=articles[i] if i>=0 and int(articles[i]['end_line'])>=line else None
        artline=art['line'] if art else ''
        head=art['headword'] if art else ''
        totals[artline]+=len(tokens)
        for offset,word in enumerate(tokens):
            mode,status,_,_=tab_status[ids[n+offset]]
            if mode!='Blank':
                continue
            k=(word,status)
            if k not in blanks:
                context=' '.join(tokens[max(0,offset-5):offset]+['‹'+word+'›']+tokens[offset+1:offset+6])
                blanks[k]=[0,n+offset+1,p,line,head,artline,context]
            blanks[k][0]+=1
        for a,b,width in matches(tokens,index):
            f=n+a+1
            material=' '.join(tokens[a:a+width])
            one=rows[b]
            links.append([f,f+width-1,p,line,page,head,artline,one['QAC'],one['First ordinal'],width,
                          int(width==len(tokens)),material,
                          READER+'?work='+WORK+'&passage='+str(p)+'&token='+WORK+f'.w{f:08d}',
                          READER+'mushaf-24.html?token='+one['First ordinal']])
            for j in range(width):
                ordinal=f+j
                q=rows[b+j]
                mode,status,old,root=tab_status[ids[ordinal-1]]
                new=[q[s] for s in ('Lemma','Root','POS')]
                group=seen.setdefault(ordinal,[])
                group.append([width,b+j,mode,status,old,root,new,head,artline,p,line,material])
        n+=len(tokens)
    check(n==len(ids) and p+1==132076, 'Retokenization differs')
    missing=[]
    for (word,status),v in sorted(blanks.items(),key=lambda item:(-item[1][0],item[1][1])):
        freq,first,p,line,head,owner,context=v
        missing.append([word,status,freq,first,p,line,head,owner,context,
                        READER+'?work='+WORK+'&passage='+str(p)+'&token='+WORK+f'.w{first:08d}'])
    check(sum(v[2] for v in missing)==sum(n for (m,s),n in counts.items() if m=='Blank'), 'Unreconciled blanks')
    columns=['surface','legacy_status','frequency','first_ordinal','passage','passage_source_line',
             'article','article_line','example','reader']
    write_csv(folder/'blank-forms.csv',columns,missing)
    write_csv(folder/'first-100.csv',columns,missing[:100])
    print('Blank form/status pairs',len(missing),'top 100',sum(v[2]for v in missing[:100]))
    write_csv(folder/'parallels.csv',['first','last','passage','source_line','page','headword','article_line',
              'first_reference','quran_start','words','full_passage','exact_string','reader','quran'],links)
    for n,vals in sorted(seen.items()):
        maxlen=max(v[0] for v in vals)
        best=[v for v in vals if v[0]==maxlen]
        _,pos,mode,status,old,oldroot,new,head,artline,p,line,material=best[0]
        stable=len({tuple(v[6]) for v in best})==1
        newroot=lexical_root(new[1],new[2])
        flag=('Conflicting parallels' if not stable else 'No prior reading' if not old[0] else
              'Identical' if tuple(new)==old else 'Root differs' if newroot and oldroot and newroot!=oldroot else
              'POS differs' if new[2]!=old[2] else 'Other difference')
        targets.append([n,p,line,head,artline,rows[pos]['Surface'],maxlen,len(best),
                        '|'.join(rows[v[1]]['QAC'] for v in best),flag,mode,status,*old,
                        *(new if stable else ['','','']),material,READER+'?work='+WORK+'&passage='+str(p)+
                        '&token='+WORK+f'.w{n:08d}',READER+'mushaf-24.html?token='+rows[pos]['First ordinal']])
    write_csv(folder/'comparison.csv',['ordinal','passage','source_line','article','article_line','surface',
              'words','longest_matches','reference','comparison','layer','status',
              'old_lemma','old_root','old_pos','quran_lemma','quran_root','quran_pos','match','reader','quran'],targets)
    check(sum(totals.values())==2908903, 'Census mismatch')
    write_csv(folder/'article-coverage.csv',['article_line','title','reader_tokens'],
              [['','Outside article boundaries',totals['']]]+[[r['line'],r['headword'],totals[r['line']]] for r in articles])
    print(counts)
    print('Exact matches',len(links),'unique positions',len(targets),'outside article boundaries',totals[''])
    print(Counter(r[9] for r in targets))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('source','lexical','site','out'):
        ap.add_argument(name,type=Path)
    compare(ap.parse_args())
