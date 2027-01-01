"""Check L89.1 offline with Python 3.10+ and the standard library.

Run from any directory. --corpus additionally checks every published position
using the repository's data, native candidate packs and L02.24 overlay.
"""
from pathlib import Path
from collections import Counter
import csv, sys, json, gzip, hashlib, re
P=Path(__file__).resolve().parent
SITE=P.parent
if not __debug__:
    raise RuntimeError("Run with Python assertions enabled")
def sha(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(Path(p).read_bytes())
def checked(p,h):
    data=gzip.decompress(Path(p).read_bytes())
    assert sha(data)==h,p
    return json.loads(data)
def check_corpus(w,d,root,candidates,patch):
    wid=w['id']
    c=checked_compressed(candidates,w['candidate']['sha256'])
    assert c['work']['id']==wid and c['work']['source_sha256']==w['source']
    s=[];b=[];seq=[]
    for start in range(0,w['parcount'],32):
        rows=json.loads(gzip.decompress((root/'data'/wid/(str(start)+'.json.gz')).read_bytes()))
        for row in rows:
            p=row['passage']['index']
            assert p==len(b)
            b.append(len(s)+1)
            for n,u in row['tokens']:
                assert n==len(s)+1
                s.append(u);seq.append(p)
    assert b==d['passageStarts'] and len(s)==len(c['tokens'])==d['counts']['positions']
    observed={r[0]:r for r in d['rows']}
    locked={}
    for k,ns in patch['works'].get(wid,[]):
        ch=patch['changes'][k]
        for n in ns:
            assert n not in locked and n not in observed and ch['surface']==s[n-1]
            locked[n]=ch
    assert len(locked)==d['counts']['locked']
    empty=multi=gaps=0
    for n,(ix,form,sel) in enumerate(c['tokens'],1):
        pool=c['candidate_pools'][ix]
        assert (sel in pool and form in pool) or (not pool and form==sel==-1)
        empty+=not pool;multi+=len(pool)>1
        v=c['analysis_table'][sel] if sel!=-1 else []
        if n in locked:
            assert v==(locked[n]['before'] or [])
            v=locked[n]['after']
        if not v:
            gaps+=1
            assert n in observed and not pool
        if n in observed:
            r=observed[n]
            assert r[1]==s[n-1] and r[2]==v and r[13]==seq[n-1]
            source='empty' if not pool else 'deferred' if r[4]=='hold' else 'selected' if r[4]=='keep' else 'present' if any(r[3]==c['analysis_table'][k] for k in pool) else 'outside'
            assert source==r[11]
    assert (empty,multi,gaps)==tuple(w['candidate'][k]for k in ('empty','alternatives','gaps'))
    for lo,clip in d['clips']:
        words=clip.split(' ')
        assert s[lo-1:lo-1+len(words)]==words
    return s
def checked_compressed(p,h):
    b=Path(p).read_bytes();assert sha(b)==h,p
    return json.loads(gzip.decompress(b))
def verify(root=None,candidates=None,delta=None,source=None,lex_dir=None,mushaf=None,table=None):
    m=read(P/'manifest.json')
    assert sha((P/'manifest.json').read_bytes()) in (SITE/'maarif.html').read_text('utf-8')
    cfg=json.loads(re.search(r'const auditWorks = (.*);',(SITE/'pages-analysis-panel.js').read_text('utf-8'))[1])
    W=m['works'];tot=Counter();seen=set();seq={}
    assert len(W)==len({w['id'] for w in W})==1
    book=checked(P/'studies.json.gz',m['casesHash'])
    guide=checked(P/'guide.json.gz',m['guideHash'])
    assert len(book['articles'])==m['studies'] and len(book['lexicon'])==m['citations']
    cases={}
    for j,g in enumerate(book['articles'],1):
        assert j==g['number'] and g['lo']<=g['hi'] and len(g['text'].split())==g['hi']-g['lo']+1
        for n in g['ns']:
            assert n not in cases and g['lo']<=n<=g['hi']
            cases[n]=g
    assert {str(k) for g in book['articles'] for k in g['refs']}==set(book['lexicon'])
    assert sum(bool(g['refs']) for g in book['articles'])==m['cited']
    assert len(guide['heads'])==m['markers'] and len(guide['hits'])==m['cues']
    stops={}
    if root:patch=checked(delta or root/'analysis-v4-phase1/l02-v24.json.gz',m['patch'])
    with gzip.open(P/'register.csv.gz','rt',encoding='utf-8-sig',newline='') as f,open(P/'studies.csv',encoding='utf-8-sig',newline='') as h:
        allrows=csv.DictReader(f);studies=csv.DictReader(h)
        for i,w in enumerate(W,1):
            wid=w['id'];d=checked(P/w['file'],w['hash']);t=Counter();kinds=Counter()
            assert d['release']==w['release']=='L89.1' and d['work']==wid and d['source']==w['source']
            assert d['version']==m['version'] and cfg[wid]['sha']==w['hash'] and cfg[wid]['file']=='maarif.html?view=register'
            assert d['counts']==w['counts'] and len(d['passageStarts'])==w['parcount']
            if root:
                cs=candidates(i) if candidates else root/'analysis-candidates-v4'/(wid+'.json.gz')
                seq[i]=check_corpus(w,d,root,cs,patch)
            assert d['breaks']==sorted(set(d['breaks']))
            stops[i]=set(d['breaks'])
            assert stops[i]<={w['counts']['positions']}|{y-1 for y in d['passageStarts']}
            head={str(k):[ln,raw,'title'] for ln,raw,k,p in guide['heads']}
            assert all(head[k]==v for k,v in d['lead'].items())
            assert all(k in stops[i] and raw.startswith('### ') for ln,raw,k,p in guide['heads'])
            if root:
                words=seq[1]
                for g in book['articles']:
                    assert g['text'].split()==words[g['lo']-1:g['hi']]
                    assert g['between']==[[k,raw,ln]for ln,raw,k,p in guide['heads']if g['lo']<=k<g['hi']]
                forms=set(guide['forms'])
                assert [(n,u)for n,u in enumerate(words,1)if u in forms]==[(h[0],h[1]) for h in guide['hits']]
                for n,u,p,ln,snippet in guide['hits']:
                    start=d['passageStarts'][p];end=(d['passageStarts']+[len(words)+1])[p+1]-1
                    assert snippet.split()==words[max(n-9,start-1):n-1]+['‹'+u+'›']+words[n:min(n+8,end)]
            if source:
                line_map=match_source(source,w,d,guide,book,seq.get(1))
            if lex_dir:
                check_dictionary(lex_dir,m['lisan'],book['lexicon'])
            old=0;ci=0;clips=[(lo,v.split()) for lo,v in d['clips']]
            for n,u,b,a,st,ty,note,pg,line,parts,ev,src,ln,p,ref in d['rows']:
                assert old<n<=w['counts']['positions'] and ln>0;old=n
                while ci+1<len(clips) and clips[ci+1][0]<=n:ci+=1
                lo,words=clips[ci];assert n>=lo and words[n-lo]==u
                assert d['passageStarts'][p]<=n and (p+1==w['parcount'] or n<d['passageStarts'][p+1])
                assert (not b)==(src=='empty') and (st=='split')==bool(parts)
                assert (st=='hold' and not a or st=='split' and not a and not b or
                    st=='supply' and not b and a or st=='revise' and b and a and b!=a or st=='keep' and a and a==b)
                assert line==0 and pg is None and ev in ('open','context','auto','index')
                assert (ev=='context')==(ty=='study')
                if ev=='auto':assert not any(lo<=n<=hi for lo,hi in d['endNotes'])
                assert (ev=='auto')==note.startswith('اقتراح آليّ.')
                for z in ([a] if a else [])+(parts or []):
                    assert len(z)==3 and all(z) and len({x.count('@') for x in z})==1
                row=next(allrows)
                assert row['token_id']==wid+'.w'+str(n).zfill(8) and row['surface']==u
                assert int(row['source_line'])==ln and int(row['passage_index'])==p and row['candidate']==src
                assert (json.loads(row['prior_reference']) if row['prior_reference'] else None)==ref
                assert row['note']==note and row['decision']==st and row['evidence']==ev
                for val,suffix in [(b,'v4'),(a,'proposed')]:
                    assert [row[name+'_'+suffix] for name in ('lemma','root','pos')]==([v or '' for v in val] if val else ['']*3)
                assert (json.loads(row['split']) if row['split'] else None)==parts
                if ev=='index':t['index'+st.capitalize()]+=1
                if ty=='study':
                    example=next(studies)
                    case=cases.pop(n)
                    assert int(example['case'])==case['number'] and example['case_note']==case['note']
                    assert example['category']==case['category'] and example['case_title']==case['title']
                    assert case['text'].split()[n-case['lo']]==u
                    assert example['lisan_passages']=='|'.join(map(str,case['refs']))
                    assert int(example['work'])==i and int(example['position'])==n and example['note']==note
                    assert example['surface']==u and example['old']==' / '.join(v or '' for v in b) and example['proposed']==' / '.join(a)
                    assert example['source']==w['origin']+'#L'+str(ln) and example['token_id']==row['token_id']
                t['gaps']+=not b;t['rows']+=1;t[st]+=1;t[ev]+=1;t['pool_'+src]+=1;kinds[ty]+=1
                t['gapHold']+=st=='hold' and not b
                t['priorHold']+=st=='hold' and bool(b)
                t['studiedGaps']+=ev=='context' and not b
                if ev=='auto':t['autoRevised' if b else 'autoSupplied']+=1
                if ty=='study':t['study'+st.capitalize()]+=1
            assert w['kinds']==kinds
            for k,v in w['counts'].items():
                if k in ('positions','locked'):t[k]=v
                else:assert t[k]==v,(w['release'],k,t[k],v)
            t['alternatives']=w['candidate']['alternatives'];t['nativeEmpty']=w['candidate']['empty']
            tot.update(t)
        assert next(allrows,None) is None and next(studies,None) is None
    assert tot==Counter(m['total'])
    assert not cases
    verify_verses(root,m,book,guide,d,source,mushaf,patch if root else None)
    import rules
    for key,h in m['files'].items():assert sha((P/key).read_bytes())==h,key
    ents=checked(P/'lexical.json.gz',m['lexicalHash'])
    G=checked(P/'notices.json.gz',m['noticeHash'])
    V=checked(P/'reports.json.gz',m['reportHash'])
    cuts=read(P/'boundaries.json')
    assert len(V)==m['reports'] and sum(bool(v[7])for v in V)==m['withSignals']
    assert len(G)==m['notices']==867 and Counter(v[3]for v in G)==m['noticeKinds']
    assert Counter(k for v in V for k in v[7])==m['reportKinds']
    assert sum(x[5]<x[4] for x in G)==m['noText']
    assert len([r for r in G if r[3]==chr(36)])==563
    assert [i for lo,hi,*_ in V for i in range(lo,hi+1)]==list(range(1,93133))
    assert [i for v in G for i in range(v[4],v[5]+1)]==list(range(1,93133))
    if source:assert all(line_map[lo-1]==first and line_map[hi-1]==last for lo,hi,_,_,first,last,*_ in V)
    pos={r[0]:r for r in d['rows']};gs=[r for r in d['rows']if not r[2]]
    assert len({r[1]for r in gs})==m['gapForms']
    assert set(ents)=={r[1] for r in gs}
    assert set(cuts)=={str(r[0]) for r in gs if r[4]=='split'}
    assert all(len(val)==len(pos[int(k)][9])==2 and ''.join(val)==pos[int(k)][1] for k,val in cuts.items())
    with gzip.open(P/'gaps.csv.gz','rt',encoding='utf-8-sig',newline='')as f:
        rows=list(csv.DictReader(f));assert len(rows)==len(gs)
        for rec,r in zip(rows,gs):
            assert [int(rec['ordinal']),rec['surface'],rec['decision']]==[r[0],r[1],r[4]]
    if root:
        words=seq[1];assert len(words)==93132
        pars=[];bounds=[]
        for start in range(0,w['parcount'],32):
            for r in json.loads(gzip.decompress((root/'data'/w['id']/(str(start)+'.json.gz')).read_bytes())):
                pars.append(r['passage']['text']);ts=r['tokens'];bounds.append((ts[0][0],ts[-1][0])if ts else((bounds[-1][1]+1,bounds[-1][1]) if bounds else (1,0)))
        line_info=[first if n==lo else last for lo,hi,_,_,first,last,*_ in V for n in range(lo,hi+1)]
        hds,ex=rules.build_index(pars,bounds,guide['heads'],line_info,pos,book['articles'])
        assert G==hds and V==ex
        for lo,hi,p,section,first,last,txt,tags,review,case in V:
            assert words[lo-1:hi]==re.findall('[ء-يٮپگچژڤی]+',txt)
            assert G[section][4]<=lo<=hi<=G[section][5]
            assert all(words[n-1] in rules.groups[k] for k,ns in tags.items() for n in ns)
    if table:
        assert sha(table.read_bytes())==m['lookupPins']['text.gz']
        rows=json.loads(gzip.decompress(table.read_bytes()));refs=0
        for form,(z,mode,ref,clue,other) in ents.items():
            for record in (ref,other):
                if not record:continue
                u,j,n,head,line,pg,clip=record
                ln,page,key,start,para=rows[j];ws=para.split();o=n-start
                assert (ln,page,key)==(line,pg,head)and 0<=o<len(ws) and ws[o]==u
                assert clip.split()==ws[max(0,o-5):o]+['‹'+u+'›']+ws[o+1:o+6]
                refs+=1
        print('Matched',refs,'dictionary concordance anchors')
    print('Checked',len(V),'paragraphs,',len(G),'headings and',len(cuts),'boundaries')
    pair=checked(P/'comparisons.json.gz',m['parallelHash'])
    assert len(pair['spans'])==m['spans']
    assert len(pair['works'])==m['pairs'] and set(pair['works'])=={z['other'] for z in pair['spans']}
    for release,w in pair['works'].items():
        if root:
            words=[]
            for start in range(0,w['parcount'],32):
                data=json.loads(gzip.decompress((root/'data'/w['id']/(str(start)+'.json.gz')).read_bytes()))
                words.extend(u for row in data for ordinal,u in row['tokens'])
        seen=[]
        for z in (z for z in pair['spans'] if z['other']==release):
            x,y,n=z['start'],z['pos'],z['end']-z['start']+1
            assert n==z['stop']-y+1==len(z['text'].split()) and n>=12 and min(x,y)>0
            assert not any(v in stops[1] for v in range(x,x+n-1))
            assert not any(x<a+t and a<x+n or y<b+t and b<y+n for a,b,t in seen)
            seen.append((x,y,n))
            if root:assert seq[1][x-1:x-1+n]==words[y-1:y-1+n]==z['text'].split()
        assert 1<=len(seen)<=12
    print('OK',tot['positions'],'positions',tot['rows'],'register rows',tot['context'],'readings',m['studies'],'cases',m['cues'],'matches',m['spans'],'parallels','corpus checked' if root else 'package checked')
def match_source(path,w,d,guide,book,words):
    raw=Path(path).read_bytes()
    assert sha(raw)==w['source']
    lines=raw.decode('utf-8-sig').splitlines()
    pages=[];ls=[];u=[];until=0;heads=[];cuts=set()
    for ln,l in enumerate(lines,1):
        if l.startswith('###'):cuts.add(len(u))
        if l.startswith('### '):heads.append([ln,l,len(u)])
        if l.startswith(('#META','##','# #')) or (l.startswith('#') and not l.startswith('# ')):continue
        for x in re.finditer(r'PageV([A-Z0-9]+)P(\d+)|[ء-يٮپگچژڤی]+',l):
            if x[1]:
                if len(u)>until:pages.append([until+1,len(u),x[1],x[2]])
                until=len(u)
            else:ls.append(ln);u.append(x[0])
    if len(u)>until:pages.append([until+1,len(u),None,None])
    assert words is None or u==words
    assert pages==d['pages'] and sorted(cuts)==d['breaks'] and heads==[v[:3]for v in guide['heads']]
    assert all(ls[r[0]-1]==r[12] and u[r[0]-1]==r[1]for r in d['rows'])
    assert all(ls[n-1]==ln and u[n-1]==word for n,word,p,ln,c in guide['hits'])
    assert all(g['ln']==ls[g['lo']-1] and g['last']==ls[g['hi']-1] and u[g['lo']-1:g['hi']]==g['text'].split() for g in book['articles'])
    print('OpenITI source verified',len(u),len(heads),'headings and dividers')
    return ls
def check_dictionary(root,lex,passages):
    found=set()
    for k,h in lex['git'].items():
        b=(root/(k+'.json.gz')).read_bytes()
        assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==h
        for r in json.loads(gzip.decompress(b)):
            p=r['passage'];key=str(p['index'])
            if key not in passages:continue
            v=passages[key];tokens=r['tokens']
            assert v['st']==tokens[0][0] and v['ln']==p['source_line']
            assert v['t'].split()==[u for _,u in tokens] and v['p']==p['index']
            found.add(key)
    assert found==set(passages)
    print('Checked',len(found),'dictionary passages')
def verify_verses(root,m,book,guide,d,source,mushaf,patch):
    from alignment import compute,verses
    mu=m['mushaf']
    Y=checked(P/'alignment.json.gz',m['alignmentHash'])

    V=Y['verses'];spans=Y['spans']
    assert [v[:4] for v in Y['heads']]==guide['heads']
    assert len(V)==6236 and len(Y['names'])==m['markers']==867 and len(spans)==23
    assert Counter(x['scope']for x in spans)==mu['scopes']
    assert Counter(x['reason']for x in spans if x.get('reason'))==mu['reasons']
    if root:
        mbytes=mushaf.read_bytes() if mushaf else None
        if source:
            y,q=compute(root,m['works'][0],mu,source.read_bytes(),mbytes)
            assert json.loads(json.dumps(y))==Y
        else:
            vv,q,*_=verses(root,mu,mbytes)
            assert vv==V
    marked={}
    with gzip.open(P/'alignment.csv.gz','rt',encoding='utf-8-sig',newline='') as f:
        rows=csv.DictReader(f)
        for j,x in enumerate(spans,1):
            z=next(rows)
            assert x['no']==j==int(z['excerpt']) and x['text']==z['text'] and x['scope']==z['scope']
            assert x.get('note','')==z['note'] and len(x['hits'])==int(z['matches'])
            words=x['text'].split()
            assert x['hi']-x['lo']+1==len(words)
            for n in range(x['lo'],x['hi']+1):
                assert n not in marked
                marked[n]=x
            for pp,o,last in x['hits']:
                assert V[pp][2]<=o<V[pp][2]+V[pp][4] and V[pp][0]==V[last][0]
                if root:assert q[o-1:o-1+len(words)]==words
            for pp,vs in x.get('witnesses',[]):
                if root:assert vs.split()==q[V[pp][2]-1:V[pp][2]-1+V[pp][4]]
        assert next(rows,None) is None
    assert len(marked)==mu['tokens']
    assert sum(not r[2] and r[0] in marked for r in d['rows'])==mu['gaps']
    assert sum(not r[2] and r[0] in marked and r[4]=='hold' for r in d['rows'])==mu['unresolved']
    assert Counter(r[4]for r in d['rows']if r[5]=='mushaf')==mu['quotedProposals']
    for r in d['rows']:
        if r[10]!='auto':continue
        n=r[0]
        assert (n not in marked or not r[2]) and r[5]!='mushaf'
    for g in book['articles']:
        assert sorted({marked[k]['no']for k in range(g['lo'],g['hi']+1)if k in marked})==g['excerpts']
    print('Checked',len(spans),'wording matches,',len(marked),'words and',len(V),'Muṣḥaf verses')
if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('--corpus',action='store_true')
    parser.add_argument('--source',type=Path,help='Exact OpenITI file, see manifest')
    parser.add_argument('--lisan',type=Path,help='Directory containing the pinned Lisan reader blocks')
    parser.add_argument('--mushaf',type=Path,help='Exact OpenITI Mushaf file')
    parser.add_argument('--table',type=Path,help='Pinned Lisān text.gz index for the full concordance')
    args=parser.parse_args()
    verify(SITE if args.corpus else None,source=args.source,lex_dir=args.lisan,mushaf=args.mushaf,table=args.table)
