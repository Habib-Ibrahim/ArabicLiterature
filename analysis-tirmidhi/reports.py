"""Index source headings and exact expressions within a numbered unit."""
from collections import Counter
import re
def index(s,heads):
    units=[];books=[];flags=Counter()
    for j,h in enumerate(heads):
        line,code,raw,k,p1,p2,n,before,after,kind=h
        label=re.sub(r'\bms\d+\b','',raw.split(code,1)[-1]).strip(' ()')
        if kind=='book':
            book=len(books)+1;books.append([line,' '.join(label.split())]);chapter='';ch=0
        elif kind=='chapter':
            chapter=' '.join(label.split());ch=line
        elif kind=='report':
            num=int(label);hi=heads[j+1][3] if j+1<len(heads) else len(s)
            assert hi>k and p2 is not None
            units.append([num,k+1,hi,line,book,ch,chapter,p2,' '.join(s[k:k+min(18,hi-k)]),[],[]])
        else:raise ValueError(code)
    freq=Counter(z[0]for z in units)
    missing=sorted(set(range(1,max(freq)+1))-set(freq))
    dupes={str(k):v for k,v in sorted(freq.items())if v>1}
    formulas={'حسن','صحيح','غريب','ضعيف','مرسل','جيد'}
    signals=['قال أبو عيسى','وفي الباب','والعمل على','لا نعرفه','لا أعرفه','سمعت محمدا','قال محمد','أصح من','هذا أصح','واختلف','لم يسمع','لا يصح','أحسن شيء','ح وحدثنا','ح قال وحدثنا','ح قال وأخبرنا','ح قال محمد بن هشام وحدثنا']
    byword={}
    for x in signals:byword.setdefault(x.split()[0],[]).append(x.split())
    for z in units:
        num,lo,hi,*_=z;u=s[lo-1:hi]
        if freq[num]>1:z[-1].append('duplicate')
        if num-1 in missing:z[-1].append('jump')
        for k,x in enumerate(u):
            found=[]
            if x=='حديث' and k+1<len(u) and u[k+1] in formulas:
                j=k+2
                while j<len(u) and u[j] in formulas:j+=1
                found.append(('term',u[k:j]))
            for a in byword.get(x,()):
                if a==u[k:k+len(a)]:found.append(('transition' if a[0]=='ح' else 'signal',a))
            for kind,ww in found:
                text=' '.join(ww)
                z[-2].append([kind,lo+k,text,' '.join(u[max(0,k-4):k]),' '.join(u[k+len(ww):k+len(ww)+6])])
                flags[text]+=1
    return dict(books=books,units=units,counts=dict(flags.most_common()),missing=missing,repeated=dupes)
