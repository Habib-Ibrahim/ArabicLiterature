"use strict";
(async()=>{
 const $=id=>document.getElementById(id);
 const base="https://habib-ibrahim.github.io/ArabicLiterature/";
 const el=(tag,text="",cls="")=>{const e=document.createElement(tag);e.className=cls;e.textContent=text;return e};
 const link=(text,url)=>{const a=el("a",text);a.href=url;return a};
 const btn=(text,action)=>{const b=el("button",text);b.type="button";b.onclick=action;return b};
 const num=n=>n.toLocaleString("ar-EG");
 const norm=s=>s.normalize("NFC").replace(/[ً-ٰٟـ]/g,"").replace(/[أإآٱ]/g,"ا").replace(/ى/g,"ي").replace(/\s+/g," ").trim();
 const modes={all:"الكل",proposed:"مرجّح",hold:"للمراجعة",revisited:"من الدفعة السابقة",fresh:"صيغ جديدة",support:"نظائر في اللسان",heading:"عناوين فاصلة",parallel:"شواهد المصحف",multiple:"أكثر من إحالة",resolved:"ترجيحات مستجدّة",newholds:"المعلّق من الجديد",sind:"أوجه السند",loads:"روايات الأحفاض",dual:"أوجه ثنته",call:"قراءات التناد",different:"اختلاف الحقول",citations:"مقارنة الشواهد",unsettled:"شواهد معلّقة",gloss:"شرح الشاهد",bracket:"بين معقوفين",reading:"حكاية قراءة",review:"فحص الإحالات",rejected:"مستبعد من النقل المباشر"};
 const digit=s=>s.replace(/[٠-٩]/g,x=>String(x.charCodeAt(0)-1632));
 try{
  let bytes;
  if(window.offline331){
   bytes=Uint8Array.from(atob(window.offline331),c=>c.charCodeAt(0));window.offline331=null;
  }else{
   const r=await fetch("./analysis-lisan/L03.31/lookup.json.gz");
   if(!r.ok)throw Error("Unavailable");
   bytes=new Uint8Array(await r.arrayBuffer());
  }
  if(bytes[0]===31&&bytes[1]===139)bytes=new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),x=>x.toString(16).padStart(2,"0")).join("");
  if(digest!=="175336c3125cd3f84b183bde78aa102454669863847cb72e2055208dc0b635e9")throw Error("Edition mismatch");
  const {summary,work,readings,notes,rows,support}=JSON.parse(new TextDecoder().decode(bytes));
  const forms=new Map(summary.map(x=>[x[0],x]));
  for(const [i,w,,n,,held]of summary)$("rank").add(new Option(i+" · "+w+" ("+num(n)+"، منها "+num(held)+" للمراجعة)",i));
  const params=new URLSearchParams(location.search);
  let mode=Object.hasOwn(modes,params.get("view"))?params.get("view"):"all", page=0,subset=[],variant=params.get("variant")||"";
  $("rank").value=params.get("rank")||"";
  $("q").value=params.get("token")||params.get("q")||"";
  const size=10;
  const setRank=i=>{$("q").value="";$("rank").value=i;mode="all";variant="";run()};
  for(const i of [2901,2902,2903,2904,2905,2909,2930,2947,2952,2959,2963,2968,2983,2985,2986,2991,2994,2997,2998,3000])$("examples").append(btn(forms.get(i)[1],()=>setRank(i)));
  const senses={
   "2901": "العصا",
   "2901t": "صاحب الهراوة",
   "2906": "البشم",
   "2906d": "دقيق التراب",
   "2914": "صغار الإبل",
   "2914k": "الكثير من الإبل",
   "2916s": "زمعة الشاة",
   "2916w": "التلعة",
   "2920": "الناقة",
   "2920m": "الفيء والخراج",
   "2926": "الذهاب والزوال",
   "2926r": "رسوخ الندى",
   "2930b": "هيئة اللباس",
   "2930t": "الثياب",
   "2932": "البعر",
   "2932c": "الانسحاج",
   "2933": "إرسال الكعاب",
   "2933f": "الفخر",
   "2933m": "تغيّر اللحم",
   "2933q": "الانتصاب والقفز",
   "2936b": "الباشق أو الخفاش",
   "2936s": "الحيّة",
   "2939": "الخصب والغزارة",
   "2939p": "وصف الخليل",
   "2939r": "شدّة العدو",
   "2941g": "إهداء العراضة",
   "2941w": "عرض الناقة",
   "2944": "التأهّب",
   "2944s": "التصعّب",
   "2944t": "الصرع والإضجاع",
   "2947m": "الداهية",
   "2947w": "الأثر",
   "2949p": "القسمة",
   "2949s": "المناهدة",
   "2955": "اليد والجهة",
   "2955c": "الخُلُق",
   "2960": "قلّة الشعر",
   "2960g": "المكان",
   "2962": "المحتد",
   "2962h": "السنام",
   "2967": "أبو إدريس",
   "2967m": "أبو مسلم",
   "2970": "المال",
   "2970d": "الداهية",
   "2970p": "النبت",
   "2973": "الشقرة",
   "2973p": "الحمق",
   "2975": "المورد والطُعمة",
   "2975e": "غرض الأكل",
   "2977": "سرعة الرجل",
   "2977d": "سرعة الموت",
   "2977q": "القلّة",
   "2980c": "الشدّة",
   "2980n": "الانكشاف",
   "2983": "الطيب",
   "2983b": "وعاء المسك",
   "2983c": "العير",
   "2983s": "السوق",
   "2985": "الأمتعة",
   "2985c": "الإبل الحاملة",
   "2985y": "صغار الإبل",
   "2994": "رسغ الفرس",
   "2994b": "أسفل البطن",
   "2994k": "الخزامة",
   "2994v": "القرون",
   "2996": "وصف الأتن والإبل",
   "2996f": "الأثاث",
   "2996m": "صانع الفرش",
   "2996p": "المرتفعات",
   "2997": "من النداء",
   "2997l": "تخفيف المضاعف",
   "2998": "نسبة هند بن عمرو",
   "2998c": "أصحاب الجمل"
};
  const citationRanks=new Set([2946,2952,2953,2959,2960,2963,2980,2984,2986,2997]);
  function filter(x,key){
   return key==="all"||(key==="hold"&&!x[13])||(key==="proposed"&&x[13])||(key==="revisited"&&x[1]<=2900)||(key==="fresh"&&x[1]>2900)||(key==="support"&&support[x[0]])||(key==="heading"&&(x[22]||x[23]))||(key==="multiple"&&x[12].includes("|"))||(key==="resolved"&&x[16]&&x[13])||(key==="newholds"&&x[1]>2900&&!x[13])||(key==="sind"&&x[1]===2930)||(key==="loads"&&x[1]===2985)||(key==="dual"&&x[1]===2994)||(key==="call"&&x[1]===2997)||(key==="different"&&x[27]==="Different")||(key==="unsettled"&&x[27]==="Open")||(key==="gloss"&&x[19]==="gloss")||(key==="citations"&&(citationRanks.has(x[1])||x[21]))||(key==="bracket"&&x[15].includes("[‹"+forms.get(x[1])[1]+"›]"))||(key==="parallel"&&x[12])||(key==="reading"&&x[19]==="reading")||(key==="rejected"&&x[19]==="excluded")||(key==="review"&&x[21]);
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
    const name=/(ismnsb|ismprs|ismlqb|ismtrb|ismreg)/.test(pos)||["2964c","2981"].includes(reason);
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
    const caption=basis==="fragment"?"جزء من الآية":basis==="gloss"?"شرح الشاهد":basis==="reading"?"حكاية قراءة":basis==="excluded"?"مستبعد من النقل المباشر":basis==="boundary"?"شاهد عابر لحدّ الفقرة":"موازاة لفظية";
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
   if(earlier)nav.append(link("السجل السابق",base+"lisan-330.html?token="+n));
   if(citationRanks.has(i)||referenceNote){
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
