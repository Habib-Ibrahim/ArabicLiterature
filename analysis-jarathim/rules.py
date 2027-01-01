"""Provisional Jarathim readings. All offsets are 1-based word positions."""
from pathlib import Path
import gzip,json,re
from collections import Counter
P=Path(__file__).resolve().parent
def unpack(f):return json.loads(gzip.decompress((P/f).read_bytes()))
entries=unpack('lexical.json.gz')
added=dict(line.split(' ',1)for line in (P/'supplement.txt').read_text('utf8').splitlines() if line)
feet={'فعولن':'فَعُولُنْ','فاعلن':'فَاعِلُنْ','مفعولات':'مَفْعُولَاتُ','مستفعلن':'مُسْتَفْعِلُنْ','مفعولن':'مَفْعُولُنْ','متفاعلن':'مُتَفَاعِلُنْ','مفاعيلن':'مَفَاعِيلُنْ','مفاعيل':'مَفَاعِيلُ','مفاعلتن':'مُفَاعَلَتُنْ','فاعلاتن':'فَاعِلَاتُنْ','مفاعلن':'مَفَاعِلُنْ','مفتعلن':'مُفْتَعِلُنْ','فاعلات':'فَاعِلَاتُ','فعلات':'فَعِلَاتُ','فعلتن':'فَعِلَتُنْ','فعلن':'فَعِلُنْ'}
meters=[];scan={};examples={};named={}
for row in (P/'metres.txt').read_text('utf8').splitlines():
 if not row.strip():continue
 name,*v,note=row.split('|');lo,a,b,c,d,e,f,hi=map(int,v)
 meters.append((name,lo,a,b,c,d,e,f,hi,note))
 if lo not in [55518,55543,55564]:named[lo]=name.split()[0]
 scan.update(dict.fromkeys(range(c,d+1),name))
 examples.update(dict.fromkeys(range(e,f+1),name))
scan.update(dict.fromkeys(range(55371,55375),'شاهد الإشباع'))
metrenames=dict(zip(named,[('طَوِيل','طول'),('مَدِيد','مدد'),('بَسِيط','بسط'),('كَامِل','كمل'),('وَافِر','وفر'),('هَزَج','هزج'),('رَجَز','رجز'),('رَمَل','رمل'),('سَرِيع','سرع'),('مُنْسَرِح','سرح'),('خَفِيف','خفف'),('مُضَارِع','ضرع'),('مُقْتَضَب','قضب'),('مُجْتَثّ','جثث'),('مُتَقَارِب','قرب')]))
def foot(u):return u in feet or u.startswith('و') and u[1:] in feet
def classify(n,s,selected=None):
 if n<55104 or n>55843:return
 u=s[n-1]
 if n in named:
  assert u==named[n]
  v,key=metrenames[n]
  return 'metre','metre',['ال@'+v,'ال@'+key,'ART@noun'],'اسم بحر في ترتيب هذا الباب. تُقرأ اللفظة مصطلحًا في سياق الوزن.'
 if n in (55161,55271,55737):
  return 'foot','foot',None,{55161:'يربط الكلام «فول» بإسقاط التنوين من فعولن. يراجع احتمال سقوط العين.',55271:'يُراجع ترتيب العين والفاء في «وعفلاتن» عند بيان ما يجوز في فاعلاتن.',55737:'ترتيب الألف والياء في «مفعايل» يختلف عن «مفاعيل» الواردة في تقطيع البيت.'}[n]
 if foot(u):
  w=u.removeprefix('و')
  z=[feet[w],w,'noun']
  if w!=u:z=['و@'+z[0],'و@'+z[1],'WAW@noun']
  return 'foot','foot',z,'تفعيلة في تقطيع '+examples[n]+'، وحقل الجذر مفتاح للرسم.' if n in examples else 'اسم تفعيلة أو صورة جائزة منها في شرح الوزن. حقل الجذر مفتاح للرسم.'
 if n in scan:
  return 'scan','scan',None,'جزء من كتابة المنطوق في تقطيع «'+scan[n]+'». قد يعبر المقطع حدّ الكلمة، لذلك يُعلّق التحليل المعجمي هنا.'
 if n in (55498,55598,55629):return 'verse','scan',None,'يراجع رسم البيت ومقابلته بتقطيعه قبل تعيين القراءة.'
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
