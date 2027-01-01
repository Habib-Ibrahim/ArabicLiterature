"""Provisional al-Maani al-kabir readings. All offsets are 1-based word positions."""
from pathlib import Path
import gzip,json,re
from collections import Counter,defaultdict
P=Path(__file__).resolve().parent
def unpack(f):return json.loads(gzip.decompress((P/f).read_bytes()))
entries=unpack('lexical.json.gz')
added=dict(line.split(' ',1)for line in (P/'supplement.txt').read_text('utf8').splitlines() if line)
joins={int(k):v for k,v in json.loads((P/'joins.json').read_text('utf8')).items()}
scan={n:k for k in joins for n in (k,k+1)}
def classify(n,s,selected=None):
 if n in scan:
  k=scan[n];form=joins[k]
  assert ''.join(s[k-1:k+1])==form
  return 'join','join',None,'يُقترح وصل «'+s[k-1]+'» و«'+s[k]+'» في «'+form+'» عبر فاصل الشطرين. يُعلّق إعراب الجزأين منفردين ويبقى كل معرّف محفوظًا.'
def resolve(n,u,parse):
 if u in added:
  l,r,t=added[u].split();v=parse(l,r,t)
  return v,'من الملحق الصرفي لهذا الكتاب. ضبط المدخل والجذر مقترحان وتلزم مراجعة سياق الاستعمال.','supplement',None
 if u not in entries:return None,'يُراجع الرسم في سياقه قبل التحليل.','gap',None
 v,mode,ref,clue,other=entries[u]
 if v:
  note='مطابقة الرسم في فهرس اللسان.' if mode=='exact' else 'مقارنة مع «'+ref[0]+'» في اللسان بعد تمييز السوابق.'
  note+=' لا يقتضي الاتفاق اتحاد المعنى. تُراجع المادة والضبط.'
  return v,note,'dictionary' if mode=='exact' else 'prefix',None
 return None,{'amb':'تعددت الاحتمالات أو احتاج تعيين نوع الكلمة إلى شاهد أوضح.','attested':'يوجد نظير لفظي في اللسان دون تحليل قابل للنقل بثقة.','none':'لم تكفِ المطابقة المعجمية. تُراجع الكلمة والفواصل في المصدر.'}[mode],'gap',None
def extra(u,l,r,ll,rr,b,parse):
 if u in ('يروى','ويروى','فيروى','وتروى','تروى') and (r or l) and not l in ('أن','لم','لا','حتى','ما','لن') and not r in ('من','بها','بالماء','عطشه','به'):
  return parse((u[0]+'@' if u.startswith(('ف','و'))else '')+'رُوِيَ','روي','f3l01pas'),'يُحتمل نقل رواية أخرى بلفظ مبني للمجهول. يُراجع احتمال معنى الرّيّ.','variant',None
 if u in ('أنشدني','وأنشدني','فأنشدني','أنشدنا','وأنشدنا') and (r in ('أبو','أبي','ابن','بعض','بعضهم','أعرابي','عنه') or r.startswith('ال')):
  return parse(('و@' if u.startswith('و')else 'ف@' if u.startswith('ف')else '')+'أَنْشَدَ@'+u[-2:],'نشد','f3l04'),'أداء الشعر في خبر يتلوه اسم من رواه أو وصفه.','chain',None
 if l in ('قال','وقال','أنشد','وأنشد','قول','كقول','لقول','يقول','ذكر','وذكر','شعر','أنشدني','لأن') and u in poet:
  v,k=poet[u]
  return parse(v,k,'ismprs'),'اسم شاعر في سياق رواية أو استشهاد، ويُراجع ضبط الاسم.','poet',None
 if u=='فإذا' and r:
  return parse('ف@إِذَا','إذا','ismshrt'),'يقدم الشرط أو الظرف مرحلة في وصف الشيء، كقولهم «فإذا» ثم بيان حالته. يراجع احتمال المفاجأة.','syntax',None
 if u in ('يقال','ويقال','فيقال','قيل','فقيل','وقيل') and not l in ('بن','ابن','يا','عن','جمع','بنو','أبو','أبي'):
  return parse((u[0]+'@' if u.startswith(('ف','و'))else '')+'قِيلَ','قول','f3l01pas'),'صيغة حكاية أو تسمية بالمبني للمجهول. المدخل ماض ولو كان الرسم مضارعًا.','voice',None
 if u in ('الكسائي','الأصمعي','الفراء','السجستاني','الطائفي','الأموي','اللحياني','الأنباري','الرياشي','المبرد') and (l in ('عن','قال','وقال','أنشد','روى','زعم','قول','خالف','حكى','أنكر','حكاها','قاله') or r in ('قال','يقول','يروي','عن','ينشد','والأصمعي','والكسائي')):
  key,stem={'الكسائي':('كِسَائِيّ','كساء'),'الأصمعي':('أَصْمَعِيّ','صمع'),'الفراء':('فَرَّاء','فرو'),'السجستاني':('سِجِسْتَانِيّ','سجستان'),'الطائفي':('طَائِفِيّ','طائف'),'الأموي':('أُمَوِيّ','أمية'),'اللحياني':('لِحْيَانِيّ','لحيان'),'الأنباري':('أَنْبَارِيّ','أنبار'),'الرياشي':('رِيَاشِيّ','رياش'),'المبرد':('مُبَرِّد','برد')}[u]
  return parse('ال@'+key,stem,'ismnsb' if key.endswith('يّ')else 'ismprs'),'اسم أو نسبة لمن يُحكى عنه قول لغوي.','nisba',None
def openings(pars,bounds):
 # One record for the first colon of each passage, including introductions and prose.
 out=[]
 for p,(txt,(start,end,*_)) in enumerate(zip(pars,bounds)):
  if ':' not in txt:continue
  left,_,right=txt.partition(':')
  tokens=re.findall('[ء-يٮپگچژڤی]+',left)
  if not tokens or start>end:continue
  n=start+len(tokens)-1
  if tokens[-1] in ('قال','يقال','ويقال','وقال','فيقال','قيل','فقيل','وقيل','يقول','ويقول','تقول','وتقول','قلت','أنشد','وأنشد','ينشد','أي','يعني','معناه','مثل','مثله','نحو','منه','ومنه','كقوله','كقول','تقطيعه','بيته','وبيته') or tokens[0] in ('قال','وقال','عن','أنشد','وأنشد','يقال','ويقال','فقال','وقيل','قيل','تقول','وتقول','قلت','فقلت','فإذا','إذا'):kind='cue'
  elif len(tokens)==1:kind='single'
  elif len(tokens)<=3:kind='short'
  else:kind='phrase'
  if not right.strip():kind='end'
  out.append([start,n,p,kind,left.strip(),right.strip()])
 return out
poet={x.split(':')[0]:x.split(':')[1:] for x in 'جرير:جَرِير:جرر زهير:زُهَيْر:زهر الأعشى:ال@أَعْشَى:عشو الأخطل:ال@أَخْطَل:خطل النابغة:ال@نَابِغَة:نبغ عنترة:عَنْتَرَة:عنتر لبيد:لَبِيد:لبد رؤبة:رُؤْبَة:رأب العجاج:ال@عَجَّاج:عجج الحطيئة:ال@حُطَيْئَة:حطأ الراعي:ال@رَاعِي:رعي طرفة:طَرَفَة:طرف الشماخ:ال@شَمَّاخ:شمخ حسان:حَسَّان:حسن حميد:حُمَيْد:حمد بشر:بِشْر:بشر أوس:أَوْس:أوس الكميت:ال@كُمَيْت:كمت جميل:جَمِيل:جمل'.split()}
def poems(pars,bounds,heads):
 from bisect import bisect_right
 prev=[k for ln,raw,k,p in heads];z=[];sets=defaultdict(list)
 for p,raw in enumerate(pars):
  if '...' not in raw:continue
  left,right=[r.strip() for r in re.split(r'\.{3,}',raw)]
  words=lambda s:re.findall('[ء-يٮپگچژڤی]+',s)
  a,b=words(left),words(right);lo,hi=bounds[p][:2]
  if not a or not b:continue
  mid=lo+len(a)-1;assert hi==mid+len(b)
  section=bisect_right(prev,lo-1)
  def adjacent(step):
   for j in range(p+step,p+step*9,step):
    if not 0<=j<len(pars) or bisect_right(prev,bounds[j][0]-1)!=section:break
    if '...' in pars[j]:continue
    tokens=words(pars[j])
    if not tokens:continue
    if step==1 and re.match(r'^(?:و?قال|أنشد|وقال|وأنشد|ولـ?)[^:]{0,40}:$',pars[j]) and len(tokens)<8:break
    return [j,bounds[j][0],' '.join(tokens[-18:] if step==-1 else tokens[:38]),abs(j-p)]
  v=[lo,mid,hi,p,section,left,right,joins.get(mid,''),adjacent(-1),adjacent(1)]
  z.append(v);sets[' '.join(a+b)].append(lo)
 for v in z:
  v.append(sets[' '.join(words(v[5])+words(v[6]))])
 return z
