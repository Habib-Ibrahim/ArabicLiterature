"""Connect the L02.24 lexical export to Lisān and publish the reviewed quotation list."""
from compare import *
from rebuild import clean, title_of
import unicodedata


def key(s):
    return unicodedata.normalize('NFC', s).translate(str.maketrans('أؤئإى','ءءءءي'))


def weak(s):
    s=key(s)
    return s[:-1] if s[-1] in 'اوي' else None


def references(source, pp, arts, folder):
    starts=[int(r['line']) for r in arts]
    passage_lines=[p[0] for p in pp]
    refs=[]
    for row in read_csv(HERE/'locators.csv'):
        i=int(row['line'])
        check(row['contains'] in source[i], f'Missing witness {i}')
        owner=arts[bisect_right(starts,i)-1]
        check(i<=int(owner['end_line']), f'Unassigned line {i}')
        a=bisect_right(passage_lines,i)-1
        if row['contains'] not in pp[a][2] or int(owner['line'])>pp[a][0]:
            a=None
        through=i+1 if i in (120381,160075,268343,121589,126485,204264) else i
        excerpt=' '.join(clean(s) for s in source[i:through+1])
        refs.append([row['key'],row['relation'],int(owner['line']),owner['headword'],i,a,excerpt])
    write_csv(folder/'references.csv',['key','relation','article_line','headword','evidence_line','passage','text'],refs)
    return refs


def crosswalk(arts,refs,q,folder):
    exact=defaultdict(list)
    variant=defaultdict(list)
    loose=defaultdict(list)
    aliases=defaultdict(list)
    pointers=defaultdict(list)
    for r in arts:
        t,i=r['headword'],int(r['line'])
        exact[t].append(i)
        variant[key(t)].append(i)
        if weak(t) and 266140<i<301383:
            loose[weak(t)].append(i)
        for k in filter(None,r['extra_keys'].split('|')):
            aliases[k].append(i)
    for term,kind,owner,*_ in refs:
        pointers[term].append((owner,kind))
    counts=Counter()
    examples=defaultdict(list)
    for r in q:
        k=lexical_root(r['Root'],r['POS'])
        if k:
            counts[k]+=1
            if len(examples[k])<3:
                examples[k].append(r['Surface']+' ('+r['QAC']+')')
    results=[]
    by_line={int(r['line']):r for r in arts}
    for term,n in counts.most_common():
        notes=pointers.get(term,[])
        if term in exact:
            hits,kind=exact[term],'Exact title'
        elif term in aliases:
            hits,kind=aliases[term],'Editorial spelling'
        elif key(term) in variant:
            hits,kind=variant[key(term)],'Spelling candidate'
        elif notes:
            hits=[i for i,k in notes if k!='Fragment']
            kind='Citation only' if notes[0][1]=='Mention' else 'Textual pointer'
        elif weak(term) in loose:
            hits,kind=loose[weak(term)],'Weak-final candidate'
        else:
            hits,kind=[],'No locator'
        proposals=list(dict.fromkeys(hits+[i for i,k in notes if k!='Fragment']))
        link=READER+'dictionary.html?root='+term
        results.append([term,n,kind,'|'.join(by_line[i]['headword'] for i in proposals),
                        '|'.join(map(str,proposals)),len(notes),' · '.join(examples[term]),link])
    write_csv(folder/'quran-keys.csv',['key','positions','best_locator','titles','article_lines','witnesses','examples','lookup'],results)
    stats=Counter(r[2] for r in results)
    coverage=Counter()
    for r in results:
        coverage[r[2]]+=r[1]
    print('Keys',len(results),stats,coverage,'Unmatched',[(r[0],r[1]) for r in results if not r[3]])
    return results


def decisions(rows,folder):
    verses=defaultdict(list)
    for r in rows:
        verses[r['QAC'].rsplit(':',1)[0]].append(r)
    wanted={int(r['ordinal']):r for r in read_csv(HERE/'witnesses.csv')}
    selected=[]
    reasons={
       'الذين':'اسم موصول لجمع المذكّر، وصلته ما بعده.',
       'والذين':'الواو متصلة بالاسم الموصول، وتليهما صلة الموصول.',
       'على':'حرف جرّ دخل على اسم أو مصدر مؤوّل. لا ياء متكلّم في هذا الموضع.',
       'إلا':'أداة الاستثناء أو الحصر. يدل السياق على قراءة إِلَّا كلمةً واحدة.',
       'كل':'اسم يدلّ على الشمول، مضاف إلى ما بعده أو منوّن عند حذف المضاف إليه.',
       'ربك':'رَبّ اسم مضاف والكاف ضمير متّصل في محل جرّ بالإضافة.'}
    for r in read_csv(folder/'comparison.csv'):
        n=int(r['ordinal'])
        if n not in wanted:
            continue
        verse=r['reference'].rsplit(':',1)[0]
        v=verses[verse]
        text=' '.join(t['Surface'] for t in v)
        check(len(v)==int(r['words'])>=5 and text==r['match'] and r['longest_matches']=='1', f'Incomplete verse {n}')
        check(r['passage']==wanted[n]['passage'], f'Different locator at {n}')
        targets=[t for t in v if t['QAC']==r['reference']]
        check(len(targets)==1 and targets[0]['Surface']==r['surface'], f'Uncertain token at {n}')
        after=[targets[0][k]for k in ('Lemma','Root','POS')]
        before=[r['old_'+k] for k in ('lemma','root','pos')]
        check(after!=before and r['surface'] in reasons, f'Unexpected decision at {n}')
        selected.append(dict(ordinal=n,token=WORK+f'.w{n:08d}',passage=int(r['passage']),source_line=int(r['source_line']),
                  article=r['article'],article_line=int(r['article_line']) if r['article_line'] else None,
                  surface=r['surface'],layer=r['layer'],before=before,after=after,ref=r['reference'],
                  quran_ordinal=int(targets[0]['First ordinal']),verse=text,reason=reasons[r['surface']]))
    check(len(selected)==len(wanted)==135, 'Expected exactly 135 reviewed positions')
    (folder/'decisions.jsonl').write_bytes(b''.join(compact(r)+b'\n' for r in selected))
    print('Readings',Counter(t['surface']for t in selected))
    return selected


def main(args):
    folder=args.out
    rows=quran(args.lexical)
    source=physical_lines(args.source)
    pp=list(passages(source))
    art=list(read_csv(folder/'articles.csv'))
    refs=references(source,pp,art,folder)
    keys=crosswalk(art,refs,rows,folder)
    choices=decisions(rows,folder)
    data=json.loads(gzip.decompress((folder/'articles.json.gz').read_bytes()))
    data['references']=refs
    data['keys']=[v[:3]+[list(map(int,v[4].split('|'))),v[6]] for v in keys]
    data['attached']=[[int(r['line']),r['source_label'],r['reason'],int(r['article_line']),
                       r['before'],r['source_text']] for r in read_csv(folder/'evidence.csv')
                      if r['decision']=='Attach']
    data['decisions']=choices
    data['hadith']=[[int(r['ordinal']),int(r['passage']),r['cue'],int(r['article_line']),
                    r['left'],r['right'],r['next_passage_if_needed']] for r in read_csv(folder/'hadith.csv')]
    (folder/'lookup.json.gz').write_bytes(gzip.compress(compact(data),compresslevel=7,mtime=0))
    print('Lookup SHA-256',sha(compact(data)))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    for name in ('source','lexical','out'):
        ap.add_argument(name,type=Path)
    main(ap.parse_args())
