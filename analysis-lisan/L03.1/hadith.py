"""Audit bare حديث in the Lisān, using adjacent words within the same passage."""
from compare import *
from rebuild import clean

READING=['حَدِيث','حدث','ismtak']
CUES=('في','وفي','ومنه')


def audit(args):
    folder=args.out
    table,ids,_=legacy(args.site)
    articles=list(read_csv(folder/'articles.csv'))
    lines=[int(r['line']) for r in articles]
    source=physical_lines(args.source)
    check('الحديث: الخبر' in source[32716] and 'أحاديث' in source[32716], 'Missing lexical evidence')
    pp=list(passages(source))
    n=0
    applied,rest,examined=[],[],[]
    for p,(i,page,body) in enumerate(pp):
        words=ARABIC.findall(body)
        for j,s in enumerate(words):
            if s!='حديث':
                continue
            ordinal=n+j+1
            old=table[ids[ordinal-1]]
            check(not old[0] and not old[5] and old[3]=='unresolved_candidate', f'Nonblank at {ordinal}')
            k=bisect_right(lines,i)-1
            art=articles[k] if k>=0 and int(articles[k]['end_line'])>=i else None
            before=words[j-1] if j else ''
            left=' '.join(words[max(0,j-6):j])
            right=' '.join(words[j+1:j+9])
            continuation=''
            if not right and p+1<len(pp):
                continuation=' '.join(ARABIC.findall(pp[p+1][2])[:8])
            # The next passage provides inspection context only. A cue never crosses a passage.
            context=[ordinal,p,i,page,art['headword'] if art else '',art['line'] if art else '',
                     before,left,s,right,continuation,old[3]]
            reader=READER+'?work='+WORK+'&passage='+str(p)+'&token='+WORK+f'.w{ordinal:08d}'
            if before in CUES:
                first=(right or continuation).split()
                check(not first or first[0] not in ('عهد','العهد','سن','السن'),f'Check possible adjective {ordinal}')
                applied.append(context+READING+[reader])
                examined.append([ordinal,p,before,int(art['line']) if art else None])
            else:
                rest.append(context+['','','',reader])
        n+=len(words)
    check(n==2908903 and len(examined)+len(rest)==9817,'Coverage changed')
    check(Counter(a[2] for a in examined)=={'في':335,'وفي':8263,'ومنه':868},'Unexpected context counts')
    cols=['ordinal','passage','passage_source_line','page','article','article_line','cue','left','word',
          'right','next_passage_if_needed','before_status','lemma','root','POS','reader']
    write_csv(folder/'hadith.csv',cols,applied)
    write_csv(folder/'hadith-review.csv',cols,rest)
    data=dict(work=WORK,source=SOURCE,reading=READING,lexicon_line=32716,examples=examined)
    (folder/'hadith.json').write_bytes(compact(data)+b'\n')
    print('Applied',len(examined),'held',len(rest),'articles',len({e[-1] for e in examined}),'no article',sum(not e[-1] for e in examined))
    print('Digest',sha((folder/'hadith.json').read_bytes()))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('source','site','out'):
        ap.add_argument(name,type=Path)
    audit(ap.parse_args())
