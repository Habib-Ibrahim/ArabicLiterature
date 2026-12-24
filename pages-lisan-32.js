"use strict";
(async()=>{
 const $=id=>document.getElementById(id);
 const base="https://habib-ibrahim.github.io/ArabicLiterature/";
 const el=(tag,text="",cls="")=>{const e=document.createElement(tag);e.className=cls;e.textContent=text;return e};
 const link=(text,url)=>{const a=el("a",text);a.href=url;return a};
 const btn=(text,action)=>{const b=el("button",text);b.type="button";b.onclick=action;return b};
 const num=n=>n.toLocaleString("ar-EG");
 const norm=s=>s.normalize("NFC").replace(/[ً-ٰٟـ]/g,"").replace(/[أإآٱ]/g,"ا").replace(/ى/g,"ي").replace(/\s+/g," ").trim();
 const modes={all:"الكل",proposed:"مرجّح",hold:"للمراجعة",source:"قرينة السطر السابق",parallel:"شواهد المصحف"};
 const digit=s=>s.replace(/[٠-٩]/g,x=>String(x.charCodeAt(0)-1632));
 try{
  let bytes;
  if(window.offline32){
   bytes=Uint8Array.from(atob(window.offline32),c=>c.charCodeAt(0));window.offline32=null;
  }else{
   const r=await fetch("./analysis-lisan/L03.2/lookup.json.gz");
   if(!r.ok)throw Error("Unavailable");
   bytes=new Uint8Array(await r.arrayBuffer());
  }
  if(bytes[0]===31&&bytes[1]===139)bytes=new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
  const digest=Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),x=>x.toString(16).padStart(2,"0")).join("");
  if(digest!=="07f2e79eb5fb06e1c5bf1d37b5336e1b363523318334839ea31ec6b0e9347c5d")throw Error("Edition mismatch");
  const {summary,work,readings,notes,rows}=JSON.parse(new TextDecoder().decode(bytes));
  for(const [i,w,,n,,held]of summary)$("rank").add(new Option(i+" · "+w+" ("+num(n)+"، منها "+num(held)+" للمراجعة)",i));
  const params=new URLSearchParams(location.search);
  let mode=Object.hasOwn(modes,params.get("view"))?params.get("view"):"all", page=0,subset=[],variant=params.get("variant")||"";
  $("rank").value=params.get("rank")||"";
  $("q").value=params.get("token")||params.get("q")||"";
  const size=10;
  const setRank=i=>{$("q").value="";$("rank").value=i;mode="all";variant="";run()};
  for(const i of [2,18,21,28,66,83,89,94])$("examples").append(btn(summary[i-1][1],()=>setRank(i)));
  function filter(x,key){
   return key==="all"||(key==="hold"&&!x[13])||(key==="proposed"&&x[13])||(key==="source"&&x[14].startsWith("Source"))||(key==="parallel"&&x[12]);
  }
  function card(row){
   const [n,i,p,line,marker,article,owner,left,right,prev,next,source,parallel,v,reason]=row;
   const w=summary[i-1][1],box=el("li","",v?"":"hold");
   box.id="t"+n;
   const title=el("div","","bar");
   title.append(el("h2",w+(article?" · مادة "+article:"")),el("span",v?"ترجيح آلي":"للمراجعة","tag"));
   box.append(title,el("small",(marker||"")+" · بداية الفقرة في السطر "+num(line)));
   if(source)box.append(el("p","آخر السطر السابق في المصدر · "+source,"source"));
   if(!left && prev && source!==prev)box.append(el("p","نهاية الفقرة السابقة في القارئ · "+prev,"fine"));
   const ctx=el("blockquote","","context");
   ctx.append(left+" ",el("mark",w)," "+right);box.append(ctx);
   if(next)box.append(el("p","أول الفقرة التالية · "+next,"fine"));
   if(v){
    const [,lemma,root,pos]=readings[v],bar=el("div","","analysis");
    const name=/(ismnsb|ismprs|ismlqb|ismtrb)/.test(pos)||reason==="Letter";
    const code=el("code",pos);code.dir="ltr";
    bar.append(el("bdi",lemma,"word"),el("span",(name?"المفتاح · ":"الجذر · ")+root),code);
    box.append(bar);
   }
   box.append(el("p",notes[reason]));
   const nav=el("div","","actions");
   nav.append(link("الموضع في القارئ",base+"?work="+work+"&passage="+p+"&token="+work+".w"+String(n).padStart(8,"0")));
   if(owner)nav.append(link("المادة",base+"dictionary.html?line="+owner));
   if(parallel)nav.append(el("bdi","شاهد المصحف "+parallel));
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
     norm([summary[x[1]-1][1],x[5],x[7],summary[x[1]-1][1],x[8],x[11],x[12],...(readings[x[13]]||[])].join(" ")).includes(q)));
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
      b.dataset.variant=k;b.setAttribute("aria-pressed",String(variant===k));$("variants").append(b);
     }
    }
    if(variant)subset=subset.filter(x=>x[13]===variant);
   }else variant="";
   if(q&&!digits&&!i)subset.sort((a,b)=>Number(norm(summary[b[1]-1][1])===q)-Number(norm(summary[a[1]-1][1])===q));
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
