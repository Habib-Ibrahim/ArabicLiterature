"""Pair a bracketed word with the nearest equivalent outside its bracketed run."""
def nearby(rows):
    by={t['ordinal']:t for t in rows if t['bracket']}
    result={}
    for n,t in by.items():
        w=t['surface'];a=b=n
        while a-1 in by and by[a-1]['passage']==t['passage'] and by[a-1]['surface']==w:a-=1
        while b+1 in by and by[b+1]['passage']==t['passage'] and by[b+1]['surface']==w:b+=1
        choices=[]
        for side,step,v in [('left',-1,by[a]['left'].split()[-1:]),('right',1,by[b]['right'].split()[:1])]:
            if not v:continue
            k=a-1 if step<0 else b+1
            if k in by:continue
            if v[0]==w:kind='exact'
            elif v[0] in ('و'+w,'ف'+w):kind='prefixed'
            else:continue
            choices.append((kind!='exact',abs(k-n),k,v[0],kind,side))
        d,e,k,v,kind,side=min(choices)if choices else (False,0,'','','unpaired','')
        result[n]=dict(run_start=a,run_end=b,neighbour=k,nearby_form=v,relationship=kind,side=side)
    return result
