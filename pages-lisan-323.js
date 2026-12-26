"use strict";
(async()=>{
 const $=id=>document.getElementById(id);
 const base="https://habib-ibrahim.github.io/ArabicLiterature/";
 const el=(tag,text="",cls="")=>{const e=document.createElement(tag);e.className=cls;e.textContent=text;return e};
 const link=(text,url)=>{const a=el("a",text);a.href=url;return a};
 const btn=(text,action)=>{const b=el("button",text);b.type="button";b.onclick=action;return b};
 const num=n=>n.toLocaleString("ar-EG");
 const norm=s=>s.normalize("NFC").replace(/[ً-ٰٟـ]/g,"").replace(/[أإآٱ]/g,"ا").replace(/ى/g,"ي").replace(/\s+/g," ").trim();
 const modes={all:"الكل",proposed:"مرجّح",hold:"للمراجعة",revisited:"من الدفعة السابقة",fresh:"صيغ جديدة",support:"نظائر في اللسان",heading:"عناوين فاصلة",parallel:"شواهد المصحف",verse:"آية كاملة",multiple:"أكثر من إحالة",resolved:"ترجيحات مستجدّة",kumm:"أوجه الكمين",qurana:"أوجه قرناء",differences:"فروق السجلّ",citations:"الشاهد وشرحه",bracket:"بين معقوفين",gloss:"شرح الشاهد",reading:"حكاية قراءة",review:"فحص الإحالات",rejected:"مستبعد من النقل المباشر"};
 const digit=s=>s.replace(/[٠-٩]/g,x=>String(x.charCodeAt(0)-1632));
 try{
  let bytes;
  if(window.offline323){
   bytes=Uint8Array.from(atob(window.offline323),c=>c.charCodeAt(0));window.offline323=null;
  }else{
   const r=await fetch("./analysis-lisan/L03.23/lookup.json.gz");
   if(!r.ok)throw Error("Unavailable");
   bytes=new Uint8Array(await r.arrayBuffer());
  }
  if(bytes[0]===31&&bytes[1]===139)bytes=new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),x=>x.toString(16).padStart(2,"0")).join("");
  if(digest!=="7e43e844f1393552ba287bac2c9a90d2dded956d71c3a8392bf6643487758f05")throw Error("Edition mismatch");
  const {summary,work,readings,notes,rows,support}=JSON.parse(new TextDecoder().decode(bytes));
  const forms=new Map(summary.map(x=>[x[0],x]));
  for(const [i,w,,n,,held]of summary)$("rank").add(new Option(i+" · "+w+" ("+num(n)+"، منها "+num(held)+" للمراجعة)",i));
  const params=new URLSearchParams(location.search);
  let mode=Object.hasOwn(modes,params.get("view"))?params.get("view"):"all", page=0,subset=[],variant=params.get("variant")||"";
  $("rank").value=params.get("rank")||"";
  $("q").value=params.get("token")||params.get("q")||"";
  const size=10;
  const setRank=i=>{$("q").value="";$("rank").value=i;mode="all";variant="";run()};
  for(const i of [1634,1934,2063,2074,2101,2104,2108,2119,2137,2138,2140,2157,2165,2170,2171,2182,2197,2200])$("examples").append(btn(forms.get(i)[1],()=>setRank(i)));
  const senses={
   "2102": "المفرد المنصوب",
   "2102d": "المثنّى المضاف",
   "2105": "اللون",
   "2105j": "الجهل",
   "2113": "عطسة الحوت",
   "2113d": "الدرع",
   "2113s": "منزل القمر",
   "2116": "بقية اللبن",
   "2116m": "الترك والأخذ",
   "2119c": "الكثير",
   "2119f": "المرتقية في الجبل",
   "2135h": "الحصون",
   "2135q": "القرون",
   "2137": "المتاع",
   "2137b": "البعير",
   "2137j": "الوعاء",
   "2139": "المفرد",
   "2139p": "الجمع",
   "2151": "السعة والبعد",
   "2151n": "الجرب",
   "2154": "الضخم والعظيم",
   "2154j": "الجُمّة",
   "2158a": "الرجل المقتر",
   "2158c": "البعير",
   "2159": "الحلس",
   "2159d": "الدرع والغلالة",
   "2159s": "الظهر والوادي",
   "2163": "السهم والقدح",
   "2163b": "أعضاء الجسم",
   "2167": "الصوت",
   "2167d": "الدبر",
   "2167s": "علامة الحجارة",
   "2168": "الكناسة",
   "2168q": "القماش",
   "2171n": "الالتواء",
   "2171p": "العرجون",
   "2177": "النكاح",
   "2177h": "المنزل",
   "2200d": "البعيد",
   "2200t": "صاحب البطن"
};
  const citationRanks=new Set([2108,2138,2140,2165,2171,2182]);
  function filter(x,key){
   return key==="all"||(key==="hold"&&!x[13])||(key==="proposed"&&x[13])||(key==="revisited"&&x[1]<=2100)||(key==="fresh"&&x[1]>2100)||(key==="support"&&support[x[0]])||(key==="heading"&&(x[22]||x[23]))||(key==="verse"&&x[19]==="verse")||(key==="multiple"&&x[12].includes("|"))||(key==="resolved"&&x[16]&&x[13])||(key==="kumm"&&x[1]===2104)||(key==="qurana"&&x[1]===2138)||(key==="differences"&&x[27]==="Different")||(key==="citations"&&citationRanks.has(x[1]))||(key==="bracket"&&x[15].includes("[‹"+forms.get(x[1])[1]+"›]"))||(key==="parallel"&&x[12])||(key==="gloss"&&x[19]==="gloss")||(key==="reading"&&x[19]==="reading")||(key==="rejected"&&x[19]==="excluded")||(key==="review"&&x[21]);
  }
  function card(row){
   const [n,i,p,line,marker,article,owner,left,right,prev,next,source,parallel,v,reason,excerpt,earlier,priorEnd,nextStart,basis,rejected,referenceNote]=row;
   const w=forms.get(i)[1],box=el("li","",v?"":"hold");
   box.id="t"+n;
   const title=el("div","","bar");
   title.append(el("h2",w+(article?" · مادة "+article:"")),el("span",v?"قراءة مرجّحة":"للمراجعة","tag"));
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
   ctx.append(before,el("mark",w),after);box.append(ctx);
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
    const name=/(ismnsb|ismprs|ismlqb|ismtrb|ismreg)/.test(pos)||["2147h","2155","2171q","2171h","2200h"].includes(reason);
    const code=el("code",pos);code.dir="ltr";
    bar.append(el("bdi",lemma,"word"),el("span",(name?"المفتاح · ":"الجذر · ")+root),code);
    box.append(bar);
   }
   box.append(el("p",notes[reason]));
   if(support[n]){
    const block=el("div","","neighbours support");
    block.append(el("strong","نظائر في لسان العرب"));
    for(const entry of support[n]){
     const a=link("«"+entry.phrase+"»",entry.reader);
     a.append(el("small"," · السطر "+num(Number(entry.passage_line))));
     block.append(a);
    }
    box.append(block);
   }
   if(referenceNote){
    const ref=el("div","","neighbours");
    const caption=basis==="verse"?"آية كاملة":basis==="fragment"?"جزء من الآية":basis==="gloss"?"شرح الشاهد":basis==="reading"?"حكاية قراءة":basis==="excluded"?"مستبعد من النقل المباشر":basis==="boundary"?"شاهد عابر لحدّ الفقرة":"موازاة لفظية";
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
      ledger.append(el("p",i===2171?"حروف افتتاح السورة. وضعنا رسمها مفتاحًا للبحث، وخانة الجذر في سجلّ المصحف فارغة.":"اتّفق المدخل والجذر. استعملنا وسم فعيل في اللسان، وأبقينا وسم المصحف كما ورد في سجلّه."));
    }
    box.append(ledger);
   }
   const nav=el("div","","actions");
   nav.append(link("الموضع في القارئ",base+"?work="+work+"&passage="+p+"&token="+work+".w"+String(n).padStart(8,"0")));
   if(earlier)nav.append(link("السجل السابق",base+"lisan-322.html?token="+n));
   if(citationRanks.has(i)){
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
  function run(){
   const i=Number($("rank").value),q=digit(norm($("q").value)),digits=/^\d+$/.test(q);
   const matched=rows.filter(x=>!i||i===x[1]).filter(x=>!q||(digits?String(x[0])===q:
     norm([forms.get(x[1])[1],x[5],x[7],forms.get(x[1])[1],x[8],x[11],x[12],x[15],x[17],x[18],x[20],x[21],x[22],x[23],x[24],x[25],x[26],notes[x[14]],...(support[x[0]]||[]).map(e=>e.phrase),...(readings[x[13]]||[])].join(" ")).includes(q)));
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
       b.textContent+=" · "+(senses[k]||k);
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
