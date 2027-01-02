"""Compare citations in braces followed by a bracketed number with the pinned digital Mushaf. Keep the written number even when the words identify another verse."""
import re
from collections import Counter,defaultdict
from bisect import bisect_right
from alignment import words,verses
trans=str.maketrans('آأإىؤئ','ااايوي')
def fold(t):return t.translate(trans)
def concordance(root,mu):
    V,S,O,by,names=verses(root,mu)
    ch={fold(u):c for c,u in names.items()}
    for c,u in [(112,'الصمد'),(112,'التوحيد'),(40,'المؤمن'),(41,'حم السجدة'),(76,'الدهر'),(9,'براءة'),(17,'بني اسرائيل'),(94,'الانشراح'),(47,'القتال'),(35,'الملائكة'),(5,'المائده')]:ch[fold(u)]=c
    ch[fold('ن')]=68
    normalized=''.join(fold(u)for u in S)
    ends=[0]
    for u in S:ends.append(ends[-1]+len(u))
    ids={k:j for j,k in enumerate(ends)}
    return V,S,O,by,ch,normalized,ids
pattern=re.compile(r'\{([^{}]+)\}\s*(?:\(\d+\)\s*)?(?:الآية\s*)?\[([^\[\]]{1,48})\]')
def index(i,raw,s,starts,aligned):
    V,S,O,by,ch,src,ids=aligned
    out=[];seq=[];pieces=[];lineids=[];offset=0;pieceStarts=[];pieceLines=[]
    for ln,t in enumerate(raw,1):
        if t.startswith(('#META','##','# #')) and not t.startswith('### ') or t.startswith('#') and not t.startswith(('# ','### ')):continue
        pieceStarts.append(offset);pieceLines.append(ln)
        if t.startswith('### '):pieces.append('|');offset+=2;continue
        v=t[2:] if t.startswith(('# ','~~')) else t;offset+=len(v)+1
        seq+=words.findall(t);lineids.extend([ln]*len(words.findall(t)));pieces.append(v)
    assert seq==s
    whole=' '.join(pieces)
    offsets=[m.start()for m in words.finditer(whole)]
    assert len(offsets)==len(s)
    for m in pattern.finditer(whole):
        a,raw_number=m.groups()
        b=re.sub(r'\b(?:PageV[0-9A-Z]+P[0-9]+|ms[0-9]+)\b',' ',raw_number)
        b=re.sub(r'^\s*سورة\s*:?\s*','',b)
        b=re.sub(r'،?\s*آية\s*رقم\s*:?\s*',': ',b)
        num=list(map(int,re.findall(r'\d+',b)))
        if not num or '|' in m[0]:continue
        q=bisect_right(offsets,m.start(1)-1);end=bisect_right(offsets,m.end(1)-1)
        if q>=end:continue
        text=' '.join(s[q:end]);assert s[q:end]==words.findall(a)
        name=' '.join(words.findall(re.split(r'\d+',b)[0]))
        c=ch.get(fold(name),0)
        ref=[]
        for clause in re.split(r'،(?=\s*[ء-ي][ء-ي ]*\s*:)',b):
            name=' '.join(words.findall(re.split(r'\d+',clause)[0]))
            code=ch.get(fold(name),0)
            ref.extend(by.get((code,int(n))) for n in re.findall(r'\d+',clause))
        assert len(ref)==len(num)
        target=fold(''.join(s[q:end]));hits=[]
        if len(target)>=4:
            off=src.find(target)
            while off>=0:
                x=off if off in ids else off-1 if off-1 in ids and src[off-1] in 'وف' else -1
                y=off+len(target)
                if x>=0 and y in ids:
                    left=ids[x];right=ids[y]-1
                    if V[O[left]][0]==V[O[right]][0]:
                        hits.append([O[left],O[right],left+1,right+1,' '.join(S[left:right+1])])
                off=src.find(target,off+1)
        matched=[]
        for h in hits:
            if any(k is not None and h[0]<=k<=h[1] for k in ref) or (len(ref)==2 and None not in ref and ref[0]<=h[0]<=h[1]<=ref[1]):matched.append(h)
        spelling=[]
        if not matched and len(ref)==1 and ref[0] is not None and end-q>=4:
            # Test only the declared verse and only two attested differences.
            v=ref[0];k=V[v][2]-1
            def equip(x):return fold({'نعمت':'نعمة','أئذا':'أإذا'}.get(x,x))
            z=list(map(equip,s[q:end]))
            for y in range(k,k+V[v][4]-len(z)+1):
                original=S[y:y+len(z)]
                if z==list(map(equip,original)) and any({u,o} in ({'نعمت','نعمة'},{'أئذا','أإذا'})for u,o in zip(original,s[q:end])):
                    spelling=[[v,v,y+1,y+len(z),' '.join(original)]];break
        if spelling:flag='spelling';hits=spelling
        elif matched:flag='match'
        elif not hits:flag='unmatched'
        elif not c or None in ref:flag='number'
        elif len(hits)==1 and len(target)>=15 and end-q>=4:flag='different'
        else:flag='ambiguous'
        if c and None in ref:flag='number'
        if flag!='match' and len(num)==1 and len(hits)==1 and c and V[hits[0][0]][0]==c and hits[0][0]<hits[0][1] and str(num[0])==str(V[hits[0][0]][1])+str(V[hits[0][1]][1]):flag='range'
        p=bisect_right(starts,q+1)-1
        first=pieceLines[bisect_right(pieceStarts,m.start())-1]
        last=pieceLines[bisect_right(pieceStarts,m.end()-1)-1]
        assert first<=lineids[q]<=lineids[end-1]<=last
        out.append(dict(work=i,lo=q+1,hi=end,p=p,line=first,last=last,raw=raw_number,text=text,c=c,nums=num,ref=ref,flag=flag,count=len(hits),hits=(matched or hits)[:8]))
    return out
if __name__=='__main__':
    from shared import get,root,read,raws,write
    al=concordance(root,read('mushaf.json'))
    allrows=[]
    for i in range(1,21):
        d=get(i);allrows+=index(i,raws(i),d['s'],[z[0]for z in d['b']],al)
    print(Counter(x['flag']for x in allrows))
    for x in allrows:
        if x['flag'] in ('different','number') or x['lo']<=5042<=x['hi'] and x['work']==3:print(x['work'],x['lo'],x['raw'],x['text'][:36],x['count'],[al[0][j[0]][:2]for j in x['hits'][:2]])
    write('citations.json',allrows)
