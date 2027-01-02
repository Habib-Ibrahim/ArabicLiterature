"""Source lists with their continuation lines. Compare each @QB@ span, including headings, independently of passage numbering."""
import re
from collections import Counter
from citations import fold
from alignment import words
from bisect import bisect_right
def addenda(i,lines,con):
    V,S,O,_,_,_,_=con
    names=[];quotes=[]
    for j,x in enumerate(lines):
        if not x.startswith('### $'):continue
        end=j
        while end+1<len(lines) and lines[end+1].startswith('~~'):end+=1
        sec={1:'ذكر المدلسين',2:'الضعفاء والمتروكون',15:'تسمية المشايخ' if j+1<475 else 'القضاة في الملحق'}[i]
        raw=' '.join([x]+[line[2:]for line in lines[j+1:end+1]])
        m=re.match(r'^### \$+\s*\(?(\d+)\s*[.)-]?\s*(.*)',raw)
        text=re.sub(r'\b(?:PageV\d+P\d+|ms\d+)\b','',m[2] if m else raw)
        names.append([i,j+1,end+1,sec,int(m[1])if m else None,' '.join(text.split()),raw])
    src='\n'.join(lines)
    starts=[a.start()+1 for a in re.finditer('\n',src)]
    assert src.count('@QB@')==src.count('@QE@')
    def key(u):return fold(u)
    if '@QB@' in src:
        ix={}
        for j,t in enumerate(S):ix.setdefault(key(t),[]).append(j)
    for m in re.finditer(r'@QB@(.*?)@QE@',src,re.S):
        a=bisect_right(starts,m.start());b=bisect_right(starts,m.end()-1)
        w=words.findall(m[1]);k=len(w);z=list(map(key,w));hits=[];status='unmatched'
        if k:
            for j in ix.get(z[0],[]):
                if j+k>len(S) or V[O[j]][0]!=V[O[j+k-1]][0]:continue
                if list(map(key,S[j:j+k]))!=z:continue
                hits.append([O[j],O[j+k-1],j+1,' '.join(S[j:j+k]),int(w==S[j:j+k])])
            if hits:
                status='short' if k<3 else 'many' if len(hits)>1 else 'exact' if hits[0][-1] else 'fold'
        quotes.append([i,a+1,b+1,int(lines[a].startswith('### ')),' '.join(w),status,len(hits),hits[:6],m[1].strip()])
    assert len(quotes)==src.count('@QB@')
    # Each non-matching case has been checked against the verses below.
    verified={
       (3,1149):(92,1,3,'نصّ خبر علقمة «والذكر والأنثى»، وفي المصحف «وما خلق الذكر والأنثى». السؤال عن كيفية القراءة صريح، فيحفظ لفظ الرواية.'),
       (3,1198):(59,10,10,'رسم الهمزة في «جاؤوا» و«جاءوا».'),
       (10,5381):(108,1,3,'يدخل الراوي البسملة في أول النقل. يبدأ ترقيم الكوثر هنا من إنا أعطيناك.'),
       (10,59889):(2,260,260,'فصلت «أو لم» في الخبر، وكتبت «أولم» في المصحف المقارن.'),
       (10,61420):(14,28,29,'وردت «نعمة» بالتاء المربوطة، وفي المصحف «نعمت».'),
       (10,62186):(5,24,24,'وردت «ها هنا» كلمتين و«هاهنا» موصولة في المصحف.'),
       (10,63839):(56,89,89,'رسم «جنة» في الخبر و«جنت» في المصحف. الحركات غير ممثلة هنا.'),
       (10,63884):(58,8,8,'رسم الهمزة في «جاؤوك» و«جاءوك».'),
       (11,22132):(59,9,9,'قارن رسم «تبوؤوا» برسم «تبوءوا».'),
       (18,18029):(81,15,16,'يفتتح النقل بلا، ومطلع الآية «فلا». لا يزاد حرف في نصّ الخبر.')}
    for k,j in [((10,61335),(10,59889)),((11,4811),(10,5381)),((18,8288),(11,22132))]:verified[k]=verified[j]
    loc={(v[0],v[1]):j for j,v in enumerate(V)}
    for row in quotes:
        if row[5]!='unmatched':continue
        ref=(i,row[1])
        if ref==(11,22132) and 'جاؤوا' in row[4]:ref=(3,1198)
        c,f,t,note=verified[ref]
        a=loc[c,f];b=loc[c,t]
        start=V[a][2];last=V[b][2]+V[b][4]
        row.append([a,b,' '.join(S[start-1:last-1]),note])
    return names,quotes
if __name__=='__main__':
    from shared import raws,root,write,read
    from citations import concordance
    co=concordance(root,read('mushaf.json'));nn=[];qq=[]
    for i in range(1,21):
        a,b=addenda(i,raws(i),co)
        nn+=a;qq+=b
    print(len(nn),Counter(x[3]for x in nn),sum(x[1]!=x[2]for x in nn),sum(x[4] is None for x in nn))
    print(len(qq),Counter(x[5]for x in qq),sum(x[3]for x in qq))
    write('additional.json',dict(names=nn,quotes=qq))