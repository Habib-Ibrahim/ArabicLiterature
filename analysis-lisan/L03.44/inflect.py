"""Retrieve earlier analyses by a possible inflected spelling. A match is a comparison only."""
from collect import re,defaultdict,bisect_right,check
def plain(w):return re.sub('[ً-ٰٟـ]','',w)
def parts(w):
    for p in ('','و','ف','ال','وال','فال','ب','ك','ل','لل','بال','كال','وب','فب','ول','فل','وك','وبال','فبال','وكال','فكال','ولل','فلل'):
        if not w.startswith(p):continue
        z=w[len(p):]
        if len(z)<3:continue
        yield p,z,''
        if p.endswith(('ال','لل')):continue
        for h in ('ه','ها','هما','هم','هن','ك','كما','كم','كن','نا','ي','ني'):
            if z.endswith(h) and len(z)>=3+len(h):yield p,z[:-len(h)],h

def nouns(s,h):
    yield s,'base'
    if s.endswith('ة'):
        t=s[:-1]+'ت'
        if h:yield t,'construct'
        yield t+'ان','dual'
        yield t+'ين','dual'
        yield s[:-1]+'ات','plural'
        if h:
            yield t+'ا','dual'
            yield t+'ي','dual'
    else:
        if not h and not s.endswith(('ا','ى','اء')):yield s+'ا','acc'
        for end in ('ان','ين','ات','ون'):yield s+end,'number'
        if h:
            for end in ('ا','ي','و'):yield s+end,'number'
        if len(s)>3:
            yield s+'ة','feminine'
            if h:yield s+'ت','feminine'

def verbs(s,tag,h):
    yield s,'perfect'
    if s[-1] in 'ىا':return
    for end in ('ت','تا','تم','تما','تن','ن','نا','ا','وا' if not h else 'و'):yield s+end,'perfect'
    if tag in ('f3l04','f3l07','f3l08','f3l09','f3l10') and s.startswith(('أ','ا')):t=s[1:]
    elif tag in ('f3l01','f3l02','f3l03','f3l05','f3l06','f3l4rad1','f3l4rad2'):t=s
    else:return
    if len(t)<3:return
    for a in ('أ','ن','ت','ي'):
        yield a+t,'imperfect'
        if a in 'أ ن':continue
        for end in ('ان','ون','ن','ا','و'if h else 'وا'):yield a+t+end,'imperfect'
        if a=='ت':
            for end in ('ين','ي'):yield a+t+end,'imperfect'

def stem(v):
    if not v[2]or len({x.count('@')for x in v})!=1:return
    i=-2 if v[2].endswith('@DMT')else -1
    return tuple(x.split('@')[i]for x in v)

def index(rows,lex):
    # Gather only references that are themselves attested in the text.
    # Exclude the earlier candidate-only layer. Compare full vocalized lemmas
    # after removing combining marks. No changes to consonants or hamza.
    want=defaultdict(list)
    for t in rows:
        for p,z,h in parts(t['surface']):want[z].append((t,p,h))
    by=defaultdict(list)
    for w,vs in lex.items():
        for v,m,source in vs:
            if source not in ('Form','Lisān'):continue
            u=stem(v)
            if not u:continue
            l,k,y=u
            if len(plain(l))<3 or len(k)<3 or not (y.startswith(('ism','adj','f3l'))or y in ('noun','adjective')):continue
            if not re.fullmatch('[ء-ي]+',plain(l)) or not re.fullmatch('[ء-ي]+',k):continue
            by[u].append((m,w,source))
    found=defaultdict(dict)
    for (l,k,y),items in by.items():
        v=y.startswith('f3l')
        if v and y.endswith('pas'):continue
        for suff in (False,True):
            for z,kind in (verbs if v else lambda s,t,h:nouns(s,h))(plain(l),y,suff):
                if z not in want:continue
                for t,p,h in want[z]:
                    if suff!=bool(h)or v and (p not in ('','و','ف')or h=='ي')or not v and h=='ني':continue
                    if not v and kind=='feminine' and not y.startswith(('adj','ismprs')):continue
                    if kind=='acc' and p.endswith(('ال','لل')):continue
                    if kind=='imperfect' and h and h[0]=='ن' and h!='ني':continue
                    n=t['ordinal']
                    for m,w,src in items:
                        if w==t['surface']:continue
                        if len(z)==3 and not (k==t['article']or p.endswith(('ال','لل'))or w=='ال'+z or w==z):continue
                        literal=z in w
                        score=(k==t['article'],len(z),literal,kind in ('base','perfect'),not h,
                               len(p) in (0,2),src=='Form',w==plain(l),l!=plain(l),-abs(n-m),-m)
                        key=(l,k,y,p,h,kind,z)
                        if key not in found[n]or score>found[n][key][0]:found[n][key]=(score,m,w,src)
    return found
def ordered(entries):
    return sorted(entries.items(),key=lambda x:x[1][0],reverse=True)
def compare(rows,lex,full,base,work):
    starts=[r[3]for r in full]
    result={}
    found=index(rows,lex)
    for t in rows:
        n=t['ordinal']
        if n not in found:continue
        alts=ordered(found[n])
        (l,k,y,pre,h,kind,z),(score,m,w,src)=alts[0]
        p=bisect_right(starts,m)-1
        line,_,art,start,txt=full[p];j=m-start;words=txt.split()
        check(w==words[j] and w!=t['surface'] and pre+z+h==t['surface'],n)
        keys=sorted({a[0][1] for a in alts})
        result[str(n)]=dict(ordinal=n,surface=t['surface'],matched=w,other_ordinal=m,passage=p,line=line,article=art,
                   source=src,lemma=l,key=k,pos=y,prefix=pre,base=z,suffix=h,pattern=kind,
                   local=int(k==t['article']),keys=' '.join(keys),options=len(alts),
                   context=' '.join(words[max(0,j-7):j]+['‹'+w+'›']+words[j+1:j+9]),
                   reader=f'{base}?work={work}&passage={p}&token={work}.w{m:08}')
    return result

