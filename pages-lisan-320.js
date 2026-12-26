"use strict";
(async()=>{
 const $=id=>document.getElementById(id);
 const base="https://habib-ibrahim.github.io/ArabicLiterature/";
 const el=(tag,text="",cls="")=>{const e=document.createElement(tag);e.className=cls;e.textContent=text;return e};
 const link=(text,url)=>{const a=el("a",text);a.href=url;return a};
 const btn=(text,action)=>{const b=el("button",text);b.type="button";b.onclick=action;return b};
 const num=n=>n.toLocaleString("ar-EG");
 const norm=s=>s.normalize("NFC").replace(/[ً-ٰٟـ]/g,"").replace(/[أإآٱ]/g,"ا").replace(/ى/g,"ي").replace(/\s+/g," ").trim();
 const modes={all:"الكل",proposed:"مرجّح",hold:"للمراجعة",revisited:"من الدفعة السابقة",fresh:"صيغ جديدة",support:"نظائر في اللسان",heading:"عناوين فاصلة",parallel:"شواهد المصحف",different:"اختلاف التحليل",multiple:"أكثر من إحالة",resolved:"ترجيحات مستجدّة",anwa:"النجوم والنوى",taathum:"وجها تأثم",citations:"الشاهد وشرحه",bracket:"بين معقوفين",gloss:"تفسير أو تطبيق",review:"فحص الإحالات",rejected:"مستبعد من النقل المباشر"};
 const digit=s=>s.replace(/[٠-٩]/g,x=>String(x.charCodeAt(0)-1632));
 try{
  let bytes;
  if(window.offline320){
   bytes=Uint8Array.from(atob(window.offline320),c=>c.charCodeAt(0));window.offline320=null;
  }else{
   const r=await fetch("./analysis-lisan/L03.20/lookup.json.gz");
   if(!r.ok)throw Error("Unavailable");
   bytes=new Uint8Array(await r.arrayBuffer());
  }
  if(bytes[0]===31&&bytes[1]===139)bytes=new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),x=>x.toString(16).padStart(2,"0")).join("");
  if(digest!=="5dd99ead8e4e486831627403bb776a094ebcb0c880532edfdeefe16cea91c286")throw Error("Edition mismatch");
  const {summary,work,readings,notes,rows,support}=JSON.parse(new TextDecoder().decode(bytes));
  const forms=new Map(summary.map(x=>[x[0],x]));
  for(const [i,w,,n,,held]of summary)$("rank").add(new Option(i+" · "+w+" ("+num(n)+"، منها "+num(held)+" للمراجعة)",i));
  const params=new URLSearchParams(location.search);
  let mode=Object.hasOwn(modes,params.get("view"))?params.get("view"):"all", page=0,subset=[],variant=params.get("variant")||"";
  $("rank").value=params.get("rank")||"";
  $("q").value=params.get("token")||params.get("q")||"";
  const size=10;
  const setRank=i=>{$("q").value="";$("rank").value=i;mode="all";variant="";run()};
  for(const i of [773,1211,1805,1808,1814,1817,1823,1827,1830,1839,1848,1855,1857,1863,1883,1888,1893,1900])$("examples").append(btn(forms.get(i)[1],()=>setRank(i)));
  const senses={
   "1805": "الثقل",
   "1805c": "الحذق",
   "1805f": "الآفة بالفتح",
   "1806": "الأرض",
   "1806w": "الماء واللبن",
   "1810": "الفناء",
   "1810n": "الأنف",
   "1810s": "الصوت",
   "1817": "وعاء الشراب",
   "1817b": "الدم",
   "1817w": "أول الخمر",
   "1829": "تضاريس الأرض",
   "1829b": "الأعضاء",
   "1829m": "الحساب",
   "1835": "البغض",
   "1835w": "البرد",
   "1839": "الصوت واللفظ",
   "1839d": "الداء",
   "1851l": "عن آخرهم",
   "1851n": "بقية الإبل",
   "1875": "ذمّ الرجل",
   "1875d": "الدعاء",
   "1875w": "الغبار",
   "1877": "الكلمة",
   "1877e": "العين",
   "1879": "العروق",
   "1879w": "المنابع",
   "1880": "الأنف",
   "1880m": "الفم",
   "1885": "الأرض والسحاب",
   "1885t": "الخرقة",
   "1889": "الصنعة والخلط",
   "1889n": "النسب",
   "1893": "الشحم",
   "1893m": "المرآة",
   "1894": "الليلة",
   "1894d": "الرجل",
   "1894h": "المهر",
   "1894p": "الطريق"
};
  const citationRanks=new Set([1827,1831,1846,1855,1876]);
  function filter(x,key){
   return key==="all"||(key==="hold"&&!x[13])||(key==="proposed"&&x[13])||(key==="revisited"&&x[1]<=1800)||(key==="fresh"&&x[1]>1800)||(key==="support"&&support[x[0]])||(key==="heading"&&(x[22]||x[23]))||(key==="different"&&x[27]==="Different")||(key==="multiple"&&x[12].includes("|"))||(key==="resolved"&&x[16]&&x[13])||(key==="anwa"&&x[1]===1848)||(key==="taathum"&&x[1]===1883)||(key==="citations"&&citationRanks.has(x[1]))||(key==="bracket"&&x[15].includes("[‹"+forms.get(x[1])[1]+"›]"))||(key==="parallel"&&x[12])||(key==="gloss"&&x[19]==="gloss")||(key==="rejected"&&x[19]==="excluded")||(key==="review"&&x[21]);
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
    const name=/(ismnsb|ismprs|ismlqb|ismtrb|ismreg)/.test(pos)||["1813","1814","1839","1839d","1839p","1857h","1881h"].includes(reason);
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
    const caption=basis==="gloss"?"تفسير أو تطبيق":basis==="excluded"?"مستبعد من النقل المباشر":basis==="boundary"?"شاهد عابر لحدّ الفقرة":"موازاة لفظية";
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
    }
    box.append(ledger);
   }
   const nav=el("div","","actions");
   nav.append(link("الموضع في القارئ",base+"?work="+work+"&passage="+p+"&token="+work+".w"+String(n).padStart(8,"0")));
   if(earlier)nav.append(link("السجل السابق",base+"lisan-319.html?token="+n));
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
