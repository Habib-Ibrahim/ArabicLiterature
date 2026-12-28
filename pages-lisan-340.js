"use strict";
(async()=>{
 const $=id=>document.getElementById(id);
 const base="https://habib-ibrahim.github.io/ArabicLiterature/";
 const el=(tag,text="",cls="")=>{const e=document.createElement(tag);e.className=cls;e.textContent=text;return e};
 const link=(text,url)=>{const a=el("a",text);a.href=url;return a};
 const btn=(text,action)=>{const b=el("button",text);b.type="button";b.onclick=action;return b};
 const num=n=>n.toLocaleString("ar-EG");
 const norm=s=>s.normalize("NFC").replace(/[ً-ٰٟـ]/g,"").replace(/[أإآٱ]/g,"ا").replace(/ى/g,"ي").replace(/\s+/g," ").trim();
 const kinds={identical:"تطابق اللفظ والسياق القريب",passage:"تكرار الشاهد",analogy:"تشابه الشرح",formula:"صيغة متكرّرة"};
 const modes={all:"الكلّ",proposed:"مقترح",hold:"للمراجعة",fresh:"مراجعة أولى",returning:"مراجعة ثانية",resolved:"اقتراح بعد تعليق",prior:"بقي معلّقًا",newholds:"تعليق جديد",peer:"الرسم في فقرة أخرى",article:"أداة التعريف ام",...kinds,pairs:"كلّ المقارنات",several:"تعدّد النظائر",comparable:"مقارنة بتحليل سابق",affix:"مقارنة اللواصق",linked:"مقارنة السوابق",entry:"شاهد من المادة",openings:"مقارنة المعلّق",heading:"عناوين فاصلة",parallel:"شواهد المصحف",spelling:"اختلاف الرسم أو السابقة",form:"الرسم والقسم",roots:"مراجعة الجذر",repeat:"تكرار الرسم",newnotes:"تعليق خاص",different:"اختلاف الحقول",gloss:"شرح الشاهد",reading:"توجيه القراءة",variant:"قراءة مرويّة",grammar:"صيغة مقدّرة أو مفصولة",review:"فحص الإحالات",rejected:"مستبعد من النقل المباشر"};
 const digit=s=>s.replace(/[٠-٩]/g,x=>String(x.charCodeAt(0)-1632));
 try{
  let bytes;
  if(window.offline340){
   bytes=Uint8Array.from(atob(window.offline340),c=>c.charCodeAt(0));window.offline340=null;
  }else{
   const pieces=await Promise.all(Array.from({length:4},async (_,i)=>{
    const r=await fetch("./analysis-lisan/L03.40/lookup.json.gz.part"+String(i+1).padStart(2,"0"));
    if(!r.ok)throw Error("Unavailable");
    return r.arrayBuffer();
   }));
   bytes=new Uint8Array(await new Blob(pieces).arrayBuffer());
  }
  if(bytes[0]===31&&bytes[1]===139)bytes=new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),x=>x.toString(16).padStart(2,"0")).join("");
  if(digest!=="60bfd011c6668d868ecf872afb6e6892b66c94578425e4e5987cf2ab7a11c0b7")throw Error("Edition mismatch");
  const {summary,work,readings,notes,rows,concordance,openings,pairs,alternatives,classified,articleForms,related}=JSON.parse(new TextDecoder().decode(bytes));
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
  const setRank=i=>{$("q").value="";$("rank").value=i;mode="all";run()};
  for(const i of [57412,10497,10498,10499,15966,13513,63989,63990,83,5804,64534,64565,64567])$("examples").append(btn(forms.get(i)[1],()=>setRank(i)));
  function filter(x,key){
   const [id,rank]=x, tier=x[28],basis=x[19];
   return key==="all"||(key==="fresh"&&!x[16])||(key==="returning"&&x[16])||
    (key==="peer"&&x[29])||(key==="resolved"&&tier==="recovered")||(key==="prior"&&tier==="prior")||
    (key==="newholds"&&!x[16]&&!x[13])||(key==="variant"&&basis==="variant")||
    (key==="grammar"&&["hypothesis","split"].includes(basis))||
    (key==="comparable"&&x[31]&&["قورنت «","للرسم نفسه"].some(t=>notes[x[14]].startsWith(t)))||key===classified[id]||(key==="article"&&articleForms[id])||(key==="openings"&&!x[13]&&openings[rank])||
    (key==="spelling"&&["spelling","prefix"].includes(basis))||(key==="pairs"&&pairs[id])||(key==="several"&&alternatives[id])||
    (key==="entry"&&concordance[rank])||(key==="affix"&&x[31]&&notes[x[14]].startsWith("اقتراح آلي بمقابلة"))||(["linked","form","repeat"].includes(key)&&tier===key)||
    (key==="hold"&&!x[13])||(key==="proposed"&&x[13])||(key==="heading"&&(x[22]||x[23]))||(key==="roots"&&["roots","anchor"].includes(tier))||
    (key==="newnotes"&&tier==="local")||(key==="different"&&x[27]==="Different")||(key==="parallel"&&x[12])||
    (key==="gloss"&&basis==="gloss")||(key==="reading"&&basis==="reading")||(key==="rejected"&&basis==="excluded")||(key==="review"&&basis);
  }
  function card(row){
   const [n,i,p,line,marker,article,owner,left,right,prev,next,source,parallel,v,reason,excerpt,earlier,priorEnd,nextStart,basis,rejected,referenceNote]=row;
   const w=forms.get(i)[1],box=el("li","",v?"":"hold");
   box.id="t"+n;
   const title=el("div","","bar");
   title.append(el("h2",w+(article?" · مادة "+article:"")),el("span",v?(row[28]==="recovered"?"اقتراح بعد تعليق":row[28]==="comparable"?"مقارنة بتحليل سابق":row[28]==="affix"?"مقارنة اللواصق":row[28]==="linked"?"مقارنة السوابق":row[28]==="form"?"الرسم والقسم":"قراءة مقترحة"):"للمراجعة","tag"));
   box.append(title,el("small",(earlier?"مراجعة ثانية":"مراجعة أولى")+" · "+(marker||"")+" · بداية الفقرة في السطر "+num(line)));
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
     kind.textContent=k===0?"النظير الأول · "+kinds[classified[n]]:"نظير إضافيّ لم يُصنّف";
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
    const name=row[28]==="recovered"||row[28]==="pattern"||row[28]==="local"||/(ismcit|ismnsb|ismprs|ismlqb|ismtrb|ismreg)/.test(pos);
    const code=el("code",pos);code.dir="ltr";
    bar.append(el("bdi",lemma,"word"),el("span",(name?"الجذر أو المفتاح · ":"الجذر · ")+root),code);
    box.append(bar);
   }
   box.append(el("p",notes[reason]));
   if(row[32])box.append(el("p","سبب التعليق السابق · "+row[32],"source"));
   if(earlier){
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
   if(row[31]){
    const a=link("الصيغة المقارَنة في القارئ",row[31]);
    a.className="earlier-form";box.append(a);
   }
   if(!v&&openings[i]){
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
   if(articleForms[n]){
    const block=el("div","","neighbours article-am"), main=articleForms[n];
    const sample=(node,item,caption)=>{
     const [a,b]=item.context.split("‹"+item.form+"›"),t=el("p","","word");
     t.append(a,el("strong",item.form),b);
     node.append(link(caption+" · "+item.article+" · "+num(item.line),item.reader),t);
    };
    sample(block,main,"الصيغة مع ال");
    const more=el("details");
    more.append(el("summary","شواهد برر وأمم وعمم ومقارنة بفرسك"));
    for(const z of related){
     sample(more,z,z.role==="review"?"للمراجعة خارج الدفعة":"شاهد");
     more.append(el("p",z.note,"fine"));
    }
    block.append(more);box.append(block);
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
   const matched=rows.filter(x=>!i||i===x[1]).filter(x=>!q||(digits?String(x[0])===q:
     (searchText.get(x[0])||searchText.set(x[0],norm([forms.get(x[1])[1],x[5],x[7],forms.get(x[1])[1],x[8],x[11],x[12],x[15],x[17],x[18],x[20],x[21],x[22],x[23],x[24],x[25],x[26],concordance[x[1]]?.context,...(choicesByID.get(x[0])||[]).flatMap(t=>[t.context,t.article]),x[32],notes[x[14]],articleForms[x[0]]?.context,...(readings[x[13]]||[])].join(" "))).get(x[0])).includes(q)));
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
    if(i)u.searchParams.set("rank",i);
    if(q)u.searchParams.set(digits?"token":"q",$("q").value);
    if(mode!=="all")u.searchParams.set("view",mode);
    
    history.replaceState(null,"",u.href);
   }
   page=0;draw();
  }
  $("rank").onchange=()=>{$("q").value="";run()};
  $("filters").onsubmit=e=>{e.preventDefault();run()};
  $("reset").onclick=()=>setRank("");
  run();
 }catch(e){$("status").textContent="تعذّر تحميل البيانات أو التحقق من نسختها. استخدم متصفّحًا حديثًا.";console.error(e)}
})();
