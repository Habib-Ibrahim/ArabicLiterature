"use strict";
(async()=>{
 const $=id=>document.getElementById(id);
 const base="https://habib-ibrahim.github.io/ArabicLiterature/";
 const el=(tag,text="",cls="")=>{const e=document.createElement(tag);e.className=cls;e.textContent=text;return e};
 const link=(text,url)=>{const a=el("a",text);a.href=url;return a};
 const btn=(text,action)=>{const b=el("button",text);b.type="button";b.onclick=action;return b};
 const num=n=>n.toLocaleString("ar-EG");
 const norm=s=>s.normalize("NFC").replace(/[ً-ٰٟـ]/g,"").replace(/[أإآٱ]/g,"ا").replace(/ى/g,"ي").replace(/\s+/g," ").trim();
 const modes={all:"الكل",proposed:"مقترح",hold:"للمراجعة",resolved:"اقتراح بعد تعليق",pairs:"تشابه السياق",varianttext:"اختلاف اللفظ",several:"تعدّد النظائر",both:"تطابق واختلاف",affix:"مقارنة اللواصق",entry:"شاهد من المادة",openings:"مقارنة المعلّق",revisited:"من الدفعة السابقة",linked:"مقارنة السوابق",fresh:"صيغ جديدة",support:"نظير في اللسان",heading:"عناوين فاصلة",parallel:"شواهد المصحف",spelling:"مقابلة قراءة محكيّة",multiple:"أكثر من إحالة",form:"الرسم والقسم",mixed:"تعدّد التحليل",newholds:"المعلّق من الجديد",roots:"مراجعة الجذر",repeat:"تكرار الرسم",newnotes:"تعليق خاص", different:"اختلاف الحقول",unsettled:"شواهد معلّقة",gloss:"شرح الشاهد",bracket:"بين معقوفين",reading:"حكاية قراءة",review:"فحص الإحالات",rejected:"مستبعد من النقل المباشر"};
 const digit=s=>s.replace(/[٠-٩]/g,x=>String(x.charCodeAt(0)-1632));
 try{
  let bytes;
  if(window.offline338){
   bytes=Uint8Array.from(atob(window.offline338),c=>c.charCodeAt(0));window.offline338=null;
  }else{
   const pieces=await Promise.all(Array.from({length:7},async (_,i)=>{
    const r=await fetch("./analysis-lisan/L03.38/lookup.json.gz.part"+String(i+1).padStart(2,"0"));
    if(!r.ok)throw Error("Unavailable");
    return r.arrayBuffer();
   }));
   bytes=new Uint8Array(await new Blob(pieces).arrayBuffer());
  }
  if(bytes[0]===31&&bytes[1]===139)bytes=new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),x=>x.toString(16).padStart(2,"0")).join("");
  if(digest!=="d8ab81b34bc5f2540b2b270929abe561b3c1e6f26c281f4cc1bf9767a7744027")throw Error("Edition mismatch");
  const {summary,work,readings,notes,rows,concordance,openings,pairs,alternatives}=JSON.parse(new TextDecoder().decode(bytes));
  const choicesByID=new Map(), different=new Set(), mixedMatches=new Set();
  for(const [key,first] of Object.entries(pairs)){
   const id=Number(key), all=[first,...(alternatives[key]||[])];
   choicesByID.set(id,all);
   if(all.some(t=>!t.same)){
    different.add(id);
    if(all.some(t=>t.same))mixedMatches.add(id);
   }
  }
  const forms=new Map(summary.map(x=>[x[0],x]));
  const byID=new Map(rows.map(r=>[r[0],r])),support={},firstVariant=new Map(),mixed=new Set();
  for(const x of rows){
   const peer=byID.get(x[29]);
   if(peer)support[x[0]]=[{phrase:[peer[7],forms.get(peer[1])[1],peer[8]].join(" ").trim(),reader:"?token="+peer[0],passage_line:peer[3]}];
   if(x[13]){
     if(!firstVariant.has(x[1]))firstVariant.set(x[1],x[13]);
     else if(readings[firstVariant.get(x[1])].slice(1).join()!==readings[x[13]].slice(1).join())mixed.add(x[1]);
   }
  }
  const csv=$("citation-table");
  if(csv.href.startsWith("data:"))csv.href=URL.createObjectURL(await (await fetch(csv.href)).blob());
  for(const [i,w,,n,,held]of summary)$("rank").add(new Option(i+" · "+w+" ("+num(n)+"، منها "+num(held)+" للمراجعة)",i));
  const params=new URLSearchParams(location.search);
  let mode=Object.hasOwn(modes,params.get("view"))?params.get("view"):"all", page=0,subset=[],variant=params.get("variant")||"";
  $("rank").value=params.get("rank")||"";
  $("q").value=params.get("token")||params.get("q")||"";
  const size=10;
  const setRank=i=>{$("q").value="";$("rank").value=i;mode="all";variant="";run()};
  for(const i of [8499,23944,2028,3603,3955,3017,17407,47388,48068,43931,45510,44752,44976,49498,50991,1744])$("examples").append(btn(forms.get(i)[1],()=>setRank(i)));
  const senses={};
  function filter(x,key){
   return key==="all"||(key==="openings"&&!x[13]&&openings[x[1]])||(key==="spelling"&&x[19]==="reported")||(key==="pairs"&&pairs[x[0]])||(key==="varianttext"&&different.has(x[0]))||(key==="several"&&alternatives[x[0]])||(key==="both"&&mixedMatches.has(x[0]))||(key==="affix"&&x[31]&&x[28]!=="linked")||(key==="entry"&&concordance[x[1]])||(key==="resolved"&&x[28]==="recovered")||(key==="linked"&&x[28]==="linked")||(key==="hold"&&!x[13])||(key==="proposed"&&x[13])||(key==="revisited"&&x[1]<=42587)||(key==="fresh"&&x[1]>42587)||(key==="support"&&support[x[0]])||(key==="heading"&&(x[22]||x[23]))||(key==="multiple"&&x[12].includes("|"))||(key==="form"&&x[28]==="form")||(key==="newholds"&&x[1]>42587&&!x[13])||(key==="roots"&&["roots","anchor"].includes(x[28]))||(key==="repeat"&&x[28]==="repeat")||(key==="newnotes"&&x[28]==="local")||(key==="mixed"&&mixed.has(x[1]))||(key==="different"&&x[27]==="Different")||(key==="unsettled"&&x[27]==="Open")||(key==="gloss"&&x[19]==="gloss")||(key==="bracket"&&x[15].includes("[‹"+forms.get(x[1])[1]+"›]"))||(key==="parallel"&&x[12])||(key==="reading"&&x[19]==="reading")||(key==="rejected"&&x[19]==="excluded")||(key==="review"&&x[21]);
  }
  function card(row){
   const [n,i,p,line,marker,article,owner,left,right,prev,next,source,parallel,v,reason,excerpt,earlier,priorEnd,nextStart,basis,rejected,referenceNote]=row;
   const w=forms.get(i)[1],box=el("li","",v?"":"hold");
   box.id="t"+n;
   const title=el("div","","bar");
   title.append(el("h2",w+(article?" · مادة "+article:"")),el("span",v?(row[28]==="recovered"?"اقتراح بعد تعليق":row[28]==="affix"?"مقارنة اللواصق":row[28]==="linked"?"مقارنة السوابق":row[28]==="form"?"الرسم والقسم":"قراءة مقترحة"):"للمراجعة","tag"));
   box.append(title,el("small",(earlier?"من الدفعة السابقة":"صيغة جديدة")+" · "+(marker||"")+" · بداية الفقرة في السطر "+num(line)));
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
     label.textContent=x.same?"تشابه السياق واللفظ":"تشابه السياق واختلاف اللفظ";
     body.replaceChildren(pre,el("strong",x.matched),post);
     jump.href=x.reader;
     jump.textContent=(x.article?"مادة "+x.article:"الفقرة المقابلة")+" · السطر "+num(x.line);
     const span=x.shared_left.split(" ").length+x.shared_right.split(" ").length;
     status.textContent="كلمات السياق المشتركة · "+num(span)+"  |  الموضع · "+num(x.other_ordinal);
    };
    aside.append(label);
    let initial=0;
    if(options.length>1){
     for(const x of options){
      const option=num(x.choice)+" / "+num(options.length)+" · "+x.matched+" · "+(x.article||"فقرة")+" · "+num(x.line);
      picker.add(new Option(option,String(x.choice-1)));
     }
     if(mode==="varianttext"||mode==="both")initial=options.findIndex(x=>!x.same);
     picker.selectedIndex=Math.max(0,initial);
     picker.onchange=()=>show(picker.selectedIndex);
     aside.append(picker);
    }
    show(Math.max(0,initial));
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
    const name=row[28]==="pattern"||/(ismcit|ismnsb|ismprs|ismlqb|ismtrb|ismreg)/.test(pos);
    const code=el("code",pos);code.dir="ltr";
    bar.append(el("bdi",lemma,"word"),el("span",(name?"المفتاح · ":"الجذر · ")+root),code);
    box.append(bar);
   }
   box.append(el("p",notes[reason]));
   if(row[32])box.append(el("p","سبب التعليق السابق · "+row[32],"source"));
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
   if(support[n]&&(!other||other.other_ordinal!==row[29]||mode==="support")){
    const block=el("div","","neighbours support");
    block.append(el("strong","نظائر في لسان العرب"));
    for(const entry of support[n]){
     const a=link("«"+entry.phrase+"»",entry.reader);
     a.title="مقارنة موضع آخر للصيغة نفسها";
     a.append(el("small"," · السطر "+num(Number(entry.passage_line))));
     block.append(a);
    }
    box.append(block);
   }
   if(referenceNote){
    const ref=el("div","","neighbours");
    const caption=basis==="reported"?"مقابلة قراءة محكيّة":basis==="unclear"?"إحالة تحتاج إلى مراجعة":basis==="spelling"?"اختلاف الرسم":basis==="fragment"?"جزء من الآية":basis==="gloss"?"شرح الشاهد":basis==="reading"?"حكاية قراءة":basis==="excluded"?"مستبعد من النقل المباشر":basis==="boundary"?"شاهد عابر لحدّ الفقرة":"موازاة لفظية";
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
   if(earlier)nav.append(link("السجل السابق",base+"lisan-337.html?token="+n));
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
     (searchText.get(x[0])||searchText.set(x[0],norm([forms.get(x[1])[1],x[5],x[7],forms.get(x[1])[1],x[8],x[11],x[12],x[15],x[17],x[18],x[20],x[21],x[22],x[23],x[24],x[25],x[26],concordance[x[1]]?.context,...(choicesByID.get(x[0])||[]).flatMap(t=>[t.context,t.article]),x[32],notes[x[14]],...(support[x[0]]||[]).map(e=>e.phrase),...(readings[x[13]]||[])].join(" "))).get(x[0])).includes(q)));
   $("modes").replaceChildren();
   for(const [key,label]of Object.entries(modes)){
    const count=matched.filter(x=>filter(x,key)).length;
    const b=btn(label+" · "+num(count),()=>{mode=key;variant="";run()});
    b.dataset.mode=key;b.setAttribute("aria-pressed",String(key===mode));$("modes").append(b);
   }
   subset=matched.filter(x=>filter(x,mode));
   $("variants").replaceChildren();
   if(i){
    const choices=[...new Set(subset.map(x=>x[13]).filter(Boolean))];
    if(variant&&!choices.includes(variant))variant="";
    if(choices.length>1){
     for(const k of choices){
      const b=btn(readings[k][1]+" · "+readings[k][3]+" ("+num(subset.filter(x=>x[13]===k).length)+")",()=>{variant=variant===k?"":k;run()});
      if(choices.some(other=>other!==k&&readings[other][1]===readings[k][1]&&readings[other][3]===readings[k][3])){
       b.textContent+=" · "+(senses[k]||readings[k][2]+" · "+k);
       b.title=notes[k];
      }
      b.dataset.variant=k;b.setAttribute("aria-pressed",String(variant===k));$("variants").append(b);
     }
    }
    if(variant)subset=subset.filter(x=>x[13]===variant);
   }else variant="";
   if(q&&!digits&&!i)subset.sort((a,b)=>Number(norm(forms.get(b[1])[1])===q)-Number(norm(forms.get(a[1])[1])===q));
   if(location.protocol.startsWith("http")){
    const u=new URL(location.href);u.search="";
    if(i)u.searchParams.set("rank",i);
    if(q)u.searchParams.set(digits?"token":"q",$("q").value);
    if(mode!=="all")u.searchParams.set("view",mode);
    if(variant)u.searchParams.set("variant",variant);
    history.replaceState(null,"",u.href);
   }
   page=0;draw();
  }
  $("rank").onchange=()=>{variant="";$("q").value="";run()};
  $("filters").onsubmit=e=>{e.preventDefault();variant="";run()};
  $("reset").onclick=()=>setRank("");
  run();
 }catch(e){$("status").textContent="تعذّر تحميل البيانات أو التحقق من نسختها. استخدم متصفّحًا حديثًا.";console.error(e)}
})();
