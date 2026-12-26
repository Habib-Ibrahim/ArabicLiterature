"use strict";
(async()=>{
 const $=id=>document.getElementById(id);
 const base="https://habib-ibrahim.github.io/ArabicLiterature/";
 const el=(tag,text="",cls="")=>{const e=document.createElement(tag);e.className=cls;e.textContent=text;return e};
 const link=(text,url)=>{const a=el("a",text);a.href=url;return a};
 const btn=(text,action)=>{const b=el("button",text);b.type="button";b.onclick=action;return b};
 const num=n=>n.toLocaleString("ar-EG");
 const norm=s=>s.normalize("NFC").replace(/[ً-ٰٟـ]/g,"").replace(/[أإآٱ]/g,"ا").replace(/ى/g,"ي").replace(/\s+/g," ").trim();
 const modes={all:"الكل",proposed:"مرجّح",hold:"للمراجعة",revisited:"من الدفعة السابقة",fresh:"صيغ جديدة",support:"نظائر في اللسان",heading:"عناوين فاصلة",parallel:"شواهد المصحف",multiple:"أكثر من إحالة",resolved:"ترجيحات مستجدّة",newholds:"المعلّق من الجديد",marha:"أوجه مرحى",sawam:"أوجه سواما",stones:"سليمة وسليم",citations:"مقارنة الشواهد",differences:"فروق السجلّ",gloss:"شرح الشاهد",bracket:"بين معقوفين",reading:"حكاية قراءة",review:"فحص الإحالات",rejected:"مستبعد من النقل المباشر"};
 const digit=s=>s.replace(/[٠-٩]/g,x=>String(x.charCodeAt(0)-1632));
 try{
  let bytes;
  if(window.offline326){
   bytes=Uint8Array.from(atob(window.offline326),c=>c.charCodeAt(0));window.offline326=null;
  }else{
   const r=await fetch("./analysis-lisan/L03.26/lookup.json.gz");
   if(!r.ok)throw Error("Unavailable");
   bytes=new Uint8Array(await r.arrayBuffer());
  }
  if(bytes[0]===31&&bytes[1]===139)bytes=new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),x=>x.toString(16).padStart(2,"0")).join("");
  if(digest!=="d61e1db3fb9e3a4b9e6e3ffdf56d7e3d9e7bd49f6cb587ba1dc5bbf0f2a12654")throw Error("Edition mismatch");
  const {summary,work,readings,notes,rows,support}=JSON.parse(new TextDecoder().decode(bytes));
  const forms=new Map(summary.map(x=>[x[0],x]));
  for(const [i,w,,n,,held]of summary)$("rank").add(new Option(i+" · "+w+" ("+num(n)+"، منها "+num(held)+" للمراجعة)",i));
  const params=new URLSearchParams(location.search);
  let mode=Object.hasOwn(modes,params.get("view"))?params.get("view"):"all", page=0,subset=[],variant=params.get("variant")||"";
  $("rank").value=params.get("rank")||"";
  $("q").value=params.get("token")||params.get("q")||"";
  const size=10;
  const setRank=i=>{$("q").value="";$("rank").value=i;mode="all";variant="";run()};
  for(const i of [2401,2402,2403,2404,2405,2415,2427,2442,2453,2459,2461,2468,2479,2481,2489,2494,2496,2500])$("examples").append(btn(forms.get(i)[1],()=>setRank(i)));
  const senses={
   "2405": "هيئة النظر",
   "2405t": "الطول",
   "2406": "الحيوان بلا قرن",
   "2406p": "القرية بلا حصن",
   "2406t": "الأرض",
   "2409n": "أجزاء الليل",
   "2409q": "دُفَع",
   "2411": "البطن",
   "2411a": "الأخمصان",
   "2411f": "العفّة",
   "2412f": "كنه الفضل",
   "2412g": "خيار القوم",
   "2416a": "الأمر الرديء",
   "2416f": "الطعام",
   "2417": "أحوال الزمن",
   "2417a": "الشدة",
   "2417d": "اختلاف الدهور",
   "2417m": "بناء الجمع",
   "2418": "استرخاء البطن",
   "2418g": "انتقال القوم",
   "2422": "الكرم والنسب",
   "2422w": "البياض",
   "2424": "الجبل",
   "2424b": "الغصن",
   "2424e": "ضعف الرأي",
   "2424l": "الكذب",
   "2424n": "جزء الليل",
   "2425": "البروز للشمس",
   "2425a": "الأكل في الضحى",
   "2426": "عُقَد الكرم",
   "2426n": "النبت المتفرق",
   "2428e": "دموع العين",
   "2428m": "ماء المزادة",
   "2429": "الدمع",
   "2429d": "ذيل الثوب والشعر",
   "2431": "اللون",
   "2431t": "الشجرة",
   "2432": "الصدور",
   "2432l": "الليالي",
   "2434": "حدّة الفؤاد",
   "2434r": "الإعجاب",
   "2436": "البراذع",
   "2436l": "ما ادُّخر",
   "2437": "الناس",
   "2437c": "الإبل",
   "2437h": "الخيل",
   "2438": "الثأر",
   "2438d": "المُهلك",
   "2438s": "العطن",
   "2442": "الماشية",
   "2442d": "الأرض",
   "2447": "الحيوان",
   "2447n": "النمّام",
   "2449": "انطلاق الرويّ",
   "2449b": "سعة البلد",
   "2452": "عظما الساعد",
   "2452f": "عودا القدح",
   "2454": "الرجل",
   "2454s": "السيف",
   "2458": "الترك والخذلان",
   "2458b": "تفسير أبسلت",
   "2459": "الحجر",
   "2459a": "البخل",
   "2459h": "التصفيق",
   "2459m": "المنع وعدم الإيراء",
   "2459w": "ارتقاء الوعل",
   "2463": "السوق",
   "2463c": "العير",
   "2463m": "المسك",
   "2463v": "الوعاء",
   "2464": "الكوكب",
   "2464p": "في الشعر",
   "2466": "المعاهدة",
   "2466a": "اليمين",
   "2469": "عنوان",
   "2469d": "التعدية والتكثير",
   "2469m": "مقابلة الوزنين",
   "2471": "الكثافة",
   "2471r": "الثبات",
   "2475": "الضأن",
   "2475a": "الذنب والقرن",
   "2475c": "البقر",
   "2475w": "اللون",
   "2476": "الأرض والتراب",
   "2476s": "صوت الملح",
   "2479a": "الأتان والناقة",
   "2479w": "المرأة",
   "2481": "حوصلة القطاة",
   "2481b": "في بيت ابن أحمر",
   "2481d": "الورم",
   "2481t": "الطلح",
   "2483": "اللبن",
   "2483w": "الماء",
   "2488d": "في وصف الكلب",
   "2488n": "النبات",
   "2492c": "السعال",
   "2492s": "خشونة الساحل",
   "2494": "السحاب",
   "2494f": "زبد اللغام",
   "2494t": "الثياب",
   "2496": "التحبّب",
   "2496b": "بثر الجلد",
   "2496v": "الاتساع",
   "2497": "اللون والإشراق",
   "2497d": "يوم الجمعة"
};
  const citationRanks=new Set([2404,2409,2415,2458,2459,2460,2461,2478]);
  function filter(x,key){
   return key==="all"||(key==="hold"&&!x[13])||(key==="proposed"&&x[13])||(key==="revisited"&&x[1]<=2400)||(key==="fresh"&&x[1]>2400)||(key==="support"&&support[x[0]])||(key==="heading"&&(x[22]||x[23]))||(key==="multiple"&&x[12].includes("|"))||(key==="resolved"&&x[16]&&x[13])||(key==="newholds"&&x[1]>2400&&!x[13])||(key==="marha"&&x[1]===2404)||(key==="sawam"&&x[1]===2489)||(key==="stones"&&(x[0]===2192369||x[0]===2192370))||(key==="differences"&&x[27]==="Different")||(key==="gloss"&&x[19]==="gloss")||(key==="citations"&&(citationRanks.has(x[1])||x[21]))||(key==="bracket"&&x[15].includes("[‹"+forms.get(x[1])[1]+"›]"))||(key==="parallel"&&x[12])||(key==="reading"&&x[19]==="reading")||(key==="rejected"&&x[19]==="excluded")||(key==="review"&&x[21]);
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
    const name=/(ismnsb|ismprs|ismlqb|ismtrb|ismreg)/.test(pos)||["2416r","2468f","2469","2469d","2469m","2495"].includes(reason);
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
     ledger.append(el("p","يتفق المدخل صَلْد والجذر صلد. يبيّن وسم اللسان وزن فَعْل، وأبقينا وسم المصحف كما في سجلّه."));
    }
    box.append(ledger);
   }
   const nav=el("div","","actions");
   nav.append(link("الموضع في القارئ",base+"?work="+work+"&passage="+p+"&token="+work+".w"+String(n).padStart(8,"0")));
   if(earlier)nav.append(link("السجل السابق",base+"lisan-325.html?token="+n));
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
