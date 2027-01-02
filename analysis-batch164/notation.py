"""Index the literal table cells and marked diagram labels in the Tunis 7116 transcription."""
from collections import Counter
import re
letters='ألف باء جيم دال هاء زاي حاء طاء كاف لام ميم نون سين عين فاء راء قاف شين تاء ثاء خاء ذال صاد ضاد ظاء غين واو'.split()
rx=re.compile('[ء-يٮپگچژڤیک]+')
def value(u):
    # Require at most one sign in each place and descending ranks.
    m=re.fullmatch('(غ?)([قرشتثخذضظ]?)([يكلمنسعفص]?)([ابجدهوزحط]?)',u)
    if not m or not u:return None
    return sum((digits.index(x)+1)*unit for digits,x,unit in zip(['غ','قرشتثخذضظ','يكلمنسعفص','ابجدهوزحط'],m.groups(),[1000,100,10,1])if x)
def extract(raw,s):
    data=[];geo=[];n=0;last='';group=0;first=0
    for j,l in enumerate(raw,1):
        if l.startswith(('#META','##','# #')) or (l.startswith('#') and not l.startswith('# ')):last='';continue
        row=l.startswith('|') and l.count('|')>=4
        if row:
            if j==1 or not raw[j-2].startswith('|'):group+=1;first=j
            # Header rows include signs mixed into prose. Keep them out of the numeral rule.
            offset=j-first
            body=offset>=({1:3,2:3,3:3,4:3,5:3,6:4,7:4,15:3,16:3}.get(group,4))
            if 8<=group<=14 and not any(l.startswith('| '+x) for x in ('انتصاف','ج ','د ','ه ','و ','ب ','ز ')):body=False
            cells=[]
        for m in rx.finditer(l):
            u=m[0];n+=1
            assert s[n-1]==u,(j,n,u,s[n-1])
            if row:
                col=l[:m.start()].count('|')
                num=value(u) if body and not (group in (6,7)and col==1) else None
                cells.append([n,u,col,num])
            elif u in letters and re.search(r'@NUM@(?:\s|~)*$',last+' '+l[:m.start()]):
                geo.append([n,u,j])
        if row:data.append([group,j,l,cells])
        last=l.rstrip()
    assert n==len(s) and group==16
    return dict(tables=data,diagram=geo)
def lookup(z):
    x={n:('number',v) for g,j,l,cells in z['tables']for n,u,c,v in cells if v is not None}
    x.update({n:('letter',u) for n,u,j in z['diagram']})
    return x
def suggest(k,u,b):
    if k[0]=='number':
        return [u,u,'rqmcard'],'رمز في خانة عددية من الجدول. بحساب الجمّل المشرقي مجموع حروفه '+str(k[1])+'، وهو تقدير للرسم وحده دون تعيين مرتبة الكسر أو تصحيح الجدول.','number',None
    if b and b[2] in ('ismorf','ismori','noun')and u not in ('ألف','دال','باء','كاف','هاء','لام','نون','سين'):return
    return [u,u,'noun'],'اسم حرف يسبقه وسم @NUM@ في نصّ المجسطي. يدلّ في هذا السياق على علامة هندسية.','letter',None
if __name__=='__main__':
    from shared import get,raws,write
    s=get(5)['s'];z=extract(raws(5),s);write('notation.json',z)
    print(len(z['tables']),len(z['diagram']),len(lookup(z)))
    print(Counter(u for g,j,l,c in z['tables'] for n,u,col,v in c if v is not None).most_common(24))
    print([(g,j,l[:15])for g,j,l,c in z['tables']if g in range(8,15)and len(c)>22 and not any(a[3]!=None for a in c)])
