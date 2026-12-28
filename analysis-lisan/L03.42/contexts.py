"""Trace related forms in the article and in lexicographical definitions throughout the dictionary."""
import re
from collections import defaultdict, Counter

def variants(w):
    # Candidate forms for retrieving contexts, never an analysis on their own.
    prefixes=['','و','ف','ب','ل','ك','وب','فب','ول','فل','وال','ال','لل','بال','كال','وال','وبال','فال','ولل']
    for pre in dict.fromkeys(prefixes):
        if not w.startswith(pre):continue
        a=w[len(pre):]
        if len(a)<3:continue
        yield a,pre,''
        if pre.endswith(('ال','لل')):continue
        for suff in ['ها','هما','هم','هن','ه','ك','نا','ي','ا','ات','ون','ين','ان']:
            if not a.endswith(suff):continue
            base=a[:-len(suff)]
            if len(base)<3:continue
            if suff=='ات':yield base+'ة',pre,suff
            if base.endswith('ت')and suff not in ('ا','ات','ون','ين','ان'):yield base[:-1]+'ة',pre,suff
            yield base,pre,suff

def define(rows,full,base,work):
    """Retrieve matches at a definition, plural statement, variant or other direct mention.
    Exact full spelling or overlap after limited affix removal. Show original prepositions and letters."""
    target=defaultdict(list)
    for t in rows:
        for stem,p,h in variants(t['surface']):
            target[stem].append((t,p,h))
    tags={'الجمع':'plural','والجمع':'plural','وجمعه':'plural','وجمعها':'plural','جمعه':'plural','جمعها':'plural',
          'واحده':'singular','واحدها':'singular','وواحده':'singular','وواحدها':'singular','الواحد':'singular',
          'قوله':'quote','وقوله':'quote','يريد':'interpret','أراد':'interpret','يعني':'interpret','أي':'interpret',
          'يروى':'version','ويروى':'version','وروي':'version','ورواية':'version'}
    best={};counts=Counter()
    for p,(line,page,article,start,body)in enumerate(full):
        words=body.split()
        for j,z in enumerate(words):
            before=words[j-1]if j else ''
            after=words[j+1] if j+1<len(words)else ''
            kind=tags.get(before)
            if not kind:
                if after in ('أي','يعني','معناه','معناها','يريد','أراد','هو','هي'):kind='gloss'
                elif after in ('بالفتح','بالكسر','بالضم','بالتشديد','بالتخفيف'):kind='vocalism'
                elif j<2 and len(words)>3:kind='start'
                elif before in ('يقال','ويقال','تقول','يسمى','تسمى'):kind='label'
                elif after in ('جمع','واحد','واحده','واحدها','وجمعها','وجمعه','مصدر','اسم','موضع','ضرب','لغة','نبت','رجل','صفة'):kind='description'
                else:continue
            for prefix in ('','و','ال','وال','فال'):
                if not z.startswith(prefix):continue
                stem=z[len(prefix):]
                for t,pre,suf in target.get(stem,()):
                    n=t['ordinal'];m=start+j
                    if m==n:continue
                    local=bool(article) and article==t['article'] and t['article_line']<=line
                    if not local and (len(stem)<4 or kind=='start' and j>0):continue
                    if len(stem)==3 and suf and pre and z!=t['surface']:continue
                    distance=abs(p-t['passage'])
                    if kind=='start' and z==t['surface'] and not local:continue
                    same=z==t['surface']
                    score=(local,kind!='start',len(stem),same,not suf,distance<=2,-abs(n-m),-m)
                    counts[n]+=1
                    if n in best and best[n][0]>=score:continue
                    best[n]=(score,dict(ordinal=n,surface=t['surface'],matched=z,shared=stem,prefix=pre,suffix=suf,cue=kind,
                        local=int(local),other_ordinal=m,passage=p,line=line,article=article,
                        context=' '.join(words[max(0,j-6):j]+['‹'+z+'›']+words[j+1:j+15]),
                        reader=f'{base}?work={work}&passage={p}&token={work}.w{m:08}'))
    return {str(k):best[k][1] for k in sorted(best)}

