"""Locate explicit Dīwān metre rubrics, independently of page and line wrapping."""
import re
from bisect import bisect_right
from collections import Counter
ar=re.compile('[ء-يٮپگچژڤیک]+')
def extract(lines,s):
    loc=[]
    for ln,line in enumerate(lines,1):
        if line.startswith(('##','# #')) or line.startswith('#') and not line.startswith('# '):continue
        for m in ar.finditer(line):loc.append((m[0],ln,m.start()))
    assert [x[0]for x in loc]==s
    tags=[]
    for j,(u,ln,k)in enumerate(loc):
        if u!='البحر':continue
        a=lines[ln-1][k:];h=ln
        while h<len(lines)and lines[h].startswith('~~')and not re.search(r'\b1\b',a):
            a+=' '+lines[h][2:];h+=1
        a=re.sub(r'ms\d+|PageV\w+P\d+','',a).strip()
        m=re.match(r'البحر\s*:\s*([^0-9%]*)\s+1\b',a)
        if not m:
            assert not re.match(r'البحر\s*:',a),(ln,a)
            continue
        label=' '.join(m[1].split())
        words=ar.findall(label)
        assert s[j+1:j+1+len(words)]==words
        tags.append([j+1,j+1+len(words),ln,h,label,m[0]])
    return tags
def lookup(tags):
    return {n:(lo,hi,label)for lo,hi,_,_,label,_ in tags for n in range(lo,hi+1)}
def suggest(sym,u,b):
    lo,hi,label=sym
    a={'مجتث':['مُجْتَثّ','جثث','adj8pas'],'مخلع':['مُخَلَّع','خلع','adj2pas'],'هزج':['هَزَج','هزج','ismori'],'تام':['تَامّ','تمم','adj1act'],'أحذ':['أَحَذّ','حذذ','adjasuad'],'متقارب':['مُتَقَارِب','قرب','adj6act']}.get(u)
    if a:return a,'يَرِد اللفظ ضمن عبارة «البحر '+label+'» في ملفّ الديوان قبل المتن. يخصّ الاقتراح التسمية العروضية.','metre',None
if __name__=='__main__':
    from shared import get,raws,write
    s=get(2)['s'];tags=extract(raws(2),s)
    write('metrics.json',tags)
    print(len(tags),Counter(r[4]for r in tags),len(lookup(tags)))
