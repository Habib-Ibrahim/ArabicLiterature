"use strict";
(async()=>{
 const $=id=>document.getElementById(id);
 const base="https://habib-ibrahim.github.io/ArabicLiterature/";
 const el=(tag,text="",cls="")=>{const e=document.createElement(tag);e.className=cls;e.textContent=text;return e};
 const link=(text,url)=>{const a=el("a",text);a.href=url;return a};
 const btn=(text,action)=>{const b=el("button",text);b.type="button";b.onclick=action;return b};
 const num=n=>n.toLocaleString("ar-EG");
 const norm=s=>s.normalize("NFC").replace(/[ً-ٰٟـ]/g,"").replace(/[أإآٱ]/g,"ا").replace(/ى/g,"ي").replace(/\s+/g," ").trim();
 const reasons={boundary:"فصل في نظير",division:"حدود الكلمة",variant:"اختلاف اللفظ",text:"نقد النص",bracket:"المعقوفات",verse:"الإحالة القرآنية",choice:"اختيار بين أوجه",following:"شرح في الفقرة التالية",variants:"الضبط والرواية",grammar:"البناء وحكاية اللفظ",citation:"حدود المنقول",name:"العلم والوصف",number:"المفرد والجمع",repeat:"تكرار الرسم",edge:"سياق مشترك جزئي",earlier:"مقارنة بتحليل سابق",parallel:"شاهد مكرّر",entry:"في صدر المادة",other_entry:"في صدر مادة أخرى",definition:"اللفظ وشرحه",morphology:"تعيين البنية",siblings:"استعمالات متعدّدة",poetry:"رواية الشعر",prefix:"أوّل الكلمة",ending:"آخر الكلمة",context:"تعيين الوظيفة والمدخل"};
 const modes={all:"الكلّ",proposed:"مقترح",hold:"للمراجعة",span:"حدود الكلمات",cue:"سياق للمقارنة",near:"في المادة نفسها",pattern:"أسماء الأوزان",assumed:"أصول مقدّرة",attested:"رسم ذو صلة",attlocal:"رسم من المادة نفسها",multiple:"تعدّد المواد",affix:"مقارنة اللواصق",transfer:"من تحليل سابق",priority:"أوّل مئة رسم",targeted:"ملاحظات على الشواهد",assisted:"مقترح بالمقارنة الآلية",intro:"مقدّمة الكتاب",boundary:"مقارنة الفصل",bracket:"بين معقوفين",br_before:"تكرار قبل المعقوفين",br_separate:"بلا تكرار ملاصق",pairs:"السياق في الجانبين",changes:"اختلاف اللفظ المقابَل",several:"تعدّد النظائر",edge:"تطابق الطرف",next:"شرح تالٍ محتمل",comment:"أمثلة من الشرح",linked:"تحليل سابق للمقارنة",peer:"الرسم في فقرة أخرى",entry:"شاهد من المادة",openings:"صدور الموادّ",repeat:"تكرار متجاور",foreign:"نقل عن لغة أخرى",heading:"إحالة إلى ترجمة",review:"الإحالات القرآنية"};
 const digit=s=>s.replace(/[٠-٩]/g,x=>String(x.charCodeAt(0)-1632));
 try{
  let bytes;
  if(window.offline343){
   bytes=Uint8Array.from(atob(window.offline343),c=>c.charCodeAt(0));window.offline343=null;
  }else{
   const pieces=await Promise.all(Array.from({length:7},async (_,i)=>{
    const r=await fetch("./analysis-lisan/L03.43/lookup.json.gz.part"+String(i+1).padStart(2,"0"));
    if(!r.ok)throw Error("Unavailable");
    return r.arrayBuffer();
   }));
   bytes=new Uint8Array(await new Blob(pieces).arrayBuffer());
  }
  if(bytes[0]===31&&bytes[1]===139)bytes=new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),x=>x.toString(16).padStart(2,"0")).join("");
  if(digest!=="89969a33b04e12051f3f2e49ed686300d5e5f171fe5eb3455e5019fc544afc0b")throw Error("Edition mismatch");
  const {summary,work,readings,notes,rows,concordance,openings,pairs,alternatives,edges,boundaries,lexical,cues,spans,related}=JSON.parse(new TextDecoder().decode(bytes));
  const choicesByID=new Map();
  for(const [key,first] of Object.entries(pairs))choicesByID.set(Number(key),[first,...(alternatives[key]||[])]);
  const forms=new Map(summary.map(x=>[x[0],x]));
  const records=new Map(rows.map(r=>[r[0],r]));
  const csv=$("citation-table");
  if(csv.href.startsWith("data:"))csv.href=URL.createObjectURL(await (await fetch(csv.href)).blob());
  for(const [i,w,,n,,held]of summary)$("rank").add(new Option(i+" · "+w+(held?" · للمراجعة":""),i));
  const params=new URLSearchParams(location.search);
  let mode=Object.hasOwn(modes,params.get("view"))?params.get("view"):"all", page=0,subset=[];
  $("rank").value=params.get("rank")||"";
  $("q").value=params.get("token")||params.get("q")||"";
  const size=10;
  const counts={};
  for(const x of rows)counts[x[33]]=(counts[x[33]]||0)+1;
  for(const [key,label]of Object.entries(reasons))if(counts[key])$("focus").add(new Option(label+" · "+num(counts[key]),key));
  $("focus").value=Object.hasOwn(reasons,params.get("focus"))?params.get("focus"):"";
  const setRank=i=>{$("focus").value="";$("q").value="";$("rank").value=i;mode="all";run()};
  for(const i of [9398,9198,8450,25220,25247,26742,27149,10161,10078,12628,8423,10737,10517,29754,2087])$("examples").append(btn(forms.get(i)[1],()=>setRank(i)));
  const flags=new Map(rows.map(x=>[x[0],new Set(x[34].split(" "))]));
  function filter(x,key){
   const [id,rank]=x, tier=x[28];
   return key==="all"||(key==="priority"&&tier==="priority")||
    (key==="peer"&&x[29])||(key==="assisted"&&x[13]&&!x[34].includes("targeted"))||
    (key==="pairs"&&pairs[id])||(key==="changes"&&pairs[id]&&!pairs[id].same)||(key==="several"&&alternatives[id])||
    (key==="entry"&&concordance[rank])||(key==="openings"&&openings[rank])||(key==="linked"&&lexical[id])||
    (key==="hold"&&!x[13])||(key==="proposed"&&x[13])||(key==="review"&&x[19])||(["span","cue","near","pattern","assumed","affix","attested","attlocal","multiple","transfer","br_before","br_separate","targeted","intro","boundary","bracket","edge","next","comment","repeat","foreign","heading"].includes(key)&&flags.get(id).has(key));
  }
  function card(row){
   const [n,i,p,line,marker,article,owner,left,right,prev,next,source,parallel,v,reason,excerpt,earlier,priorEnd,nextStart,basis,rejected,referenceNote]=row;
   const w=forms.get(i)[1],box=el("li","",v?"":"hold");
   box.id="t"+n;
   const title=el("div","","bar");
   const targeted=row[34].split(" ").includes("targeted");
   title.append(el("h2",w+(article?" · مادة "+article:"")),el("span",v?(targeted?"قراءة مقترحة":"اقتراح آليّ"):"للمراجعة · "+reasons[row[33]],"tag"));
   box.append(title,el("small","الموضع "+num(n)+" · "+(marker||"")+" · بداية الفقرة في السطر "+num(line)));
   if(source)box.append(el("p","آخر السطر السابق في المصدر · "+source,"source"));
   if(!left && prev && source!==prev)box.append(el("p","نهاية الفقرة السابقة في القارئ · "+prev,"fine"));
   function headings(value,label){
    if(!value)return;
    for(const entry of value.split(" ⟡ ")){
     const paragraph=el("p",label+" · ","source");
     paragraph.append(el("bdi",entry.replace(/^(\d+) ### [^ ]+ /,"السطر $1 · ")));
     box.append(paragraph);
    }
   }
   headings(row[22],"عنوان سابق في المصدر");
   const ctx=el("blockquote","","context");
   const [before,after]=excerpt.split("‹"+w+"›");
   ctx.append(before,el("mark",w),after);
   const other=pairs[n];
   if(other){
    const grid=el("div","","pair-grid"),aside=el("aside","","parallel-passage");
    const options=choicesByID.get(n), label=el("strong"), body=el("p"), jump=link("","#"), status=el("small");
    const picker=el("select");
    picker.setAttribute("aria-label","اختيار النظير لكلمة "+w+" في الموضع "+num(n));
    const show=k=>{
     const x=options[k];
     const [pre,post]=x.context.split("‹"+x.matched+"›");
     kind.textContent=k===0?"النظير الأوّل":"نظير إضافيّ";
     label.textContent=x.same?"تشابه السياق واللفظ":"تشابه السياق واختلاف اللفظ";
     body.replaceChildren(pre,el("strong",x.matched),post);
     jump.href=x.reader;
     jump.textContent=(x.article?"مادة "+x.article:"الفقرة المقابلة")+" · السطر "+num(x.line);
     const span=x.shared_left.split(" ").length+x.shared_right.split(" ").length;
     status.textContent="كلمات السياق المشتركة · "+num(span)+"  |  الموضع · "+num(x.other_ordinal);
    };
    aside.append(label);
    const kind=el("small","","pair-kind");aside.prepend(kind);
    if(options.length>1){
     for(const x of options){
      const option=num(x.choice)+" / "+num(options.length)+" · "+x.matched+" · "+(x.article||"فقرة")+" · "+num(x.line);
      picker.add(new Option(option,String(x.choice-1)));
     }
     picker.onchange=()=>show(picker.selectedIndex);
     aside.append(picker);
    }
    show(0);
    aside.append(body,jump,status);
    grid.append(ctx,aside);box.append(grid);
   }else box.append(ctx);
   headings(row[23],"عنوان لاحق في المصدر");
   if(priorEnd||nextStart){
    const more=el("details","","neighbours");
    more.append(el("summary","السياق المجاور"));
    if(priorEnd)more.append(el("p",(row[22]?"قبل العنوان · ":"نهاية الفقرة السابقة · ")+priorEnd));
    if(nextStart)more.append(el("p",(row[23]?"بعد العنوان · ":"بداية الفقرة التالية · ")+nextStart));
    box.append(more);
   }
   if(v){
    const [,lemma,root,pos]=readings[v],bar=el("div","","analysis");
    const name=true;
    const code=el("code",pos);code.dir="ltr";
    bar.append(el("bdi",lemma,"word"),el("span",(name?"الجذر أو المفتاح · ":"الجذر · ")+root),code);
    box.append(bar);
   }
   if(spans[n]){
    const rec=spans[n], block=el("section","","reading"),title={split:"فصل مقترح",join:"وصل مقترح",speech:"تفسير للأداء",check:"قراءة تحتاج إلى تحقيق",compound:"تفسير العدد",echo:"إتباع",saying:"حكاية المثل",name:"اسم موضع",quote:"لفظ محكيّ",pattern:"ميزان الشاهد",segment:"تحليل الأجزاء",origin:"من الأصل المقدّر إلى اللفظ"};
    block.append(el("small",title[rec.kind]+" · "+(rec.start===rec.end?"الموضع "+num(rec.start):"من "+num(rec.start)+" إلى "+num(rec.end))));
    const line=el("p","رسم المصدر · ");line.append(el("bdi",rec.source));block.append(line);
    const line2=el("p","للمقارنة · ");line2.append(el("bdi",rec.reading));block.append(line2);box.append(block);
   }
   box.append(el("p",notes[reason]));
   if(row[32])box.append(el("p","سبب التعليق السابق · "+row[32],"source note-before"));
   if(row[37]){
    const follow=el("details","","neighbours following");
    follow.append(el("summary","أول الفقرة التالية"),el("p",row[37],"word"),link("قراءة الفقرة",base+"?work="+work+"&passage="+(p+1)));
    follow.open=["next","comment"].includes(mode)||row[33]==="following";
    box.append(follow);
   }
   function compare(item,cap,typ,open){
    if(!item)return;
    const block=el("details","","neighbours "+typ),[pre,post]=item.context.split("‹"+item.matched+"›"),t=el("p","","word");
    t.append(pre,el("strong",item.matched),post);
    block.append(el("summary",cap+" · "+item.matched),t);
    if(typ==="lexical"){
     const bar=el("div","","analysis"),tag=el("code",item.earlier_pos);tag.dir="ltr";
     bar.append(el("bdi",item.earlier_lemma,"word"),el("span",item.earlier_key),tag);block.append(bar);
    }else if(typ==="attested"){
     block.append(el("small","الرسم المشترك «"+item.shared+"» · "+(item.headings.includes(" ")?"المواد المحتملة · "+item.headings:"المادة · "+item.article)),el("br"),
        el("small","هذه مقارنة للحروف، وقد يختلف المعنى أو الجذر."),el("br"));
    }else if(typ==="cue"){
     const role={gloss:"قبل عبارة تفسير",quote:"بعد «قوله»",singular:"الواحد",plural:"الجمع",label:"بعد فعل قول أو تسمية",start:"صدر فقرة",interpret:"في عبارة تفسير",version:"في نقل رواية",description:"قبل لفظ للتصنيف",vocalism:"إشارة إلى الضبط"};
     block.append(el("small",role[item.cue]+" · الرسم المشترك «"+item.shared+"»"),el("br"));
    }else block.append(el("small","عدد الكلمات المطابقة قبل اللفظ "+num(item.left)+" وبعده "+num(item.right)),el("br"));
    block.append(link((item.article?"مادة "+item.article+" · ":"")+"الموضع "+num(item.other_ordinal),item.reader));
    block.open=open;box.append(block);
   }
   compare(boundaries[n],"نظير مفصول","division",true);
   compare(edges[n],"سياق مشترك عند الطرف","edge",mode==="edge");
   compare(related[n],"رسم ذو صلة","attested",["attested","attlocal","multiple","affix"].includes(mode));
   compare(cues[n],cues[n]?.local?"سياق في المادة نفسها":"سياق للمقارنة","cue",mode==="cue"||mode==="near");
   compare(lexical[n],"مقارنة سابقة للجزء المشترك","lexical",mode==="linked");
   if(forms.get(i)[3]>1){
    const peer=records.get(row[29]),block=el("details","","neighbours peer-card");
    block.append(el("summary","مواضع الرسم في الدفعة · "+num(forms.get(i)[3])));
    if(peer){
     const text=el("p"),[a,b]=peer[15].split("‹"+w+"›");
     text.append(a,el("strong",w),b);
     block.append(el("bdi",(peer[5]?"مادة "+peer[5]+" · ":"")+"الموضع "+num(peer[0])),text);
     block.append(link("النظير في القارئ",base+"?work="+work+"&passage="+peer[2]+"&token="+work+".w"+String(peer[0]).padStart(8,"0")),el("br"));
    }
    block.append(btn("جميع مواضع الرسم",()=>setRank(i)));
    block.open=mode==="peer";
    box.append(block);
   }
   if(openings[i]){
    const matches=openings[i],panel=el("details","","neighbours open-comparisons");
    const header=el("summary","الرسم في صدور الموادّ · "+num(matches.length));
    const list=el("div"),more=btn("عرض المزيد",appendRows);
    let offset=0;
    function appendRows(){
     for(const z of matches.slice(offset,offset+6)){
      const text=el("p","","word");
      const [leading,trailing]=z.context.split("‹"+z.matched+"›");
      text.append(link(z.article+" · "+num(z.line),z.url)," — ",leading,el("strong",z.matched),trailing);
      list.append(text);offset++;
     }
     more.hidden=offset>=matches.length;
    }
    appendRows();
    panel.append(header,el("p","للمقارنة بحسب الرسم وحده. قد يكون اللفظ من كلام الشارح أو من شاهد آخر.","fine"),list,more);
    if(mode==="openings")panel.open=true;
    box.append(panel);
   }
   const witness=concordance[i];
   if(witness){
    const block=el("div","","neighbours concordance");
    block.append(el("strong","شاهد من مادة "+witness.article));
    block.append(el("p",witness.context,"word"));
    const caption=witness.kind==="opening"?"صدر المادة":"فقرة أخرى";
    block.append(link(caption+" · السطر "+num(witness.line),witness.url));
    box.append(block);
   }
   if(referenceNote){
    const ref=el("div","","neighbours");
    const caption=basis==="variant"?"قراءة مرويّة":basis==="hypothesis"?"صيغة مقدّرة أو منفيّة":basis==="split"?"اختلاف حدود الكلمة":basis==="prefix"?"اختلاف السابقة":basis==="unclear"?"إحالة تحتاج إلى مراجعة":basis==="spelling"?"اختلاف الرسم":basis==="fragment"?"جزء من الآية":basis==="gloss"?"شرح الشاهد":basis==="reading"?"حكاية قراءة":basis==="excluded"?"مستبعد من النقل المباشر":basis==="boundary"?"شاهد عابر لحدّ الفقرة":"موازاة لفظية";
    const loc=el("bdi",parallel||rejected,"locations");loc.dir="ltr";
    ref.append(el("strong",caption+" · "),loc,el("p",referenceNote));
    if(parallel&&rejected){const alt=el("bdi",rejected,"locations");alt.dir="ltr";ref.append(el("small","تطابق لفظي آخر · "),alt)}
    if((parallel||rejected).includes("|"))ref.append(el("small","إحالات محتملة للموضع نفسه · "+num((parallel||rejected).split("|").length)));
    box.append(ref);
   }
   if(row[27]){
    const state={Open:"لم نرجّح قراءة في اللسان",Same:"تطابق الحقول الثلاثة",Canonical:"اختلاف ترتيب الحركات في الترميز فقط",Different:"اختلاف التحليل"}[row[27]];
    const ledger=el("div","","ledger "+row[27].toLowerCase());
    const bar=el("div","","analysis"),code=el("code",row[26]);code.dir="ltr";
    bar.append(el("bdi",row[24],"word"),el("span","الجذر أو المفتاح · "+(row[25]||"خانة فارغة")),code);
    ledger.append(el("strong","تحليل المصحف · "+state),bar);
    if(row[27]==="Different"){
     const local=readings[v].slice(1);
     const fields=["المدخل","الجذر أو المفتاح","القسم"].filter((_,j)=>local[j]!==row[24+j]);
     ledger.append(el("small","موضع الاختلاف · "+fields.join("، ")));
     ledger.append(el("p","تُعرض حقول السجلّين للمقارنة، ويظلّ تحليل كلّ نصّ مستقلاً."));
    }
    box.append(ledger);
   }
   const nav=el("div","","actions");
   nav.append(link("الموضع في القارئ",base+"?work="+work+"&passage="+p+"&token="+work+".w"+String(n).padStart(8,"0")));
   if(referenceNote){
    const a=$("citation-table").cloneNode(true);a.removeAttribute("id");nav.append(a);
   }
   nav.append(link("المراجعة السابقة",row[35]));
   if(owner)nav.append(link("المادة",base+"dictionary.html?line="+owner));
   if(parallel&&!referenceNote){
    const loc=el("bdi",parallel);loc.dir="ltr";
    nav.append(el("span","شاهد المصحف"),loc);
   }
   nav.append(link("#"+n,"?token="+n));box.append(nav);
   return box;
  }
  function draw(){
   const first=page*size,last=Math.min(first+size,subset.length);
   $("status").textContent=last?"النتائج من "+num(first+1)+" إلى "+num(last)+" من "+num(subset.length):"لا نتائج. جرّب صيغة أخرى أو امسح البحث.";
   $("results").replaceChildren(...subset.slice(first,last).map(card));
   for(const id of ["p1","p2"]){
    const nav=$(id);nav.replaceChildren();
    if(subset.length<=size)continue;
    for(const [label,step]of [["السابق",-1],["التالي",1]]){
     const b=btn(label,()=>{page+=step;draw();$("start").scrollIntoView()});
     b.disabled=(page+step)<0||(page+step)*size>=subset.length;nav.append(b);
    }
   }
  }
  const searchText=new Map();
  function run(){
   const i=Number($("rank").value),q=digit(norm($("q").value)),digits=/^\d+$/.test(q);
   const focus=$("focus").value;
   const matched=rows.filter(x=>!focus||x[33]===focus).filter(x=>!i||i===x[1]).filter(x=>!q||(digits?String(x[0])===q:
     (searchText.get(x[0])||searchText.set(x[0],norm([forms.get(x[1])[1],x[5],x[7],forms.get(x[1])[1],x[8],x[11],x[12],x[15],x[17],x[18],x[20],x[21],x[22],x[23],x[24],x[25],x[26],concordance[x[1]]?.context,...(choicesByID.get(x[0])||[]).flatMap(t=>[t.context,t.article]),x[32],notes[x[14]],edges[x[0]]?.context,boundaries[x[0]]?.context,lexical[x[0]]?.context,cues[x[0]]?.context,related[x[0]]?.context,related[x[0]]?.headings,spans[x[0]]?.reading,x[37],...(readings[x[13]]||[])].join(" "))).get(x[0])).includes(q)));
   $("modes").replaceChildren();
   for(const [key,label]of Object.entries(modes)){
    const count=matched.filter(x=>filter(x,key)).length;
    const b=btn(label+" · "+num(count),()=>{mode=key;run()});
    b.dataset.mode=key;b.setAttribute("aria-pressed",String(key===mode));$("modes").append(b);
   }
   subset=matched.filter(x=>filter(x,mode));
   $("variants").replaceChildren();
   if(q&&!digits&&!i)subset.sort((a,b)=>Number(norm(forms.get(b[1])[1])===q)-Number(norm(forms.get(a[1])[1])===q));
   if(location.protocol.startsWith("http")){
    const u=new URL(location.href);u.search="";
    if(focus)u.searchParams.set("focus",focus);
    if(i)u.searchParams.set("rank",i);
    if(q)u.searchParams.set(digits?"token":"q",$("q").value);
    if(mode!=="all")u.searchParams.set("view",mode);
    
    history.replaceState(null,"",u.href);
   }
   page=0;draw();
  }
  $("focus").onchange=()=>{mode="all";$("q").value="";$("rank").value="";run()};
  $("rank").onchange=()=>{$("q").value="";run()};
  $("filters").onsubmit=e=>{e.preventDefault();run()};
  $("reset").onclick=()=>setRank("");
  run();
 }catch(e){$("status").textContent="تعذّر تحميل البيانات أو التحقق من نسختها. استخدم متصفّحًا حديثًا.";console.error(e)}
})();
