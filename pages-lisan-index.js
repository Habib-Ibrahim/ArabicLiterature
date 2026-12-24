"use strict";
(async () => {
    const $ = id => document.getElementById(id);
    const status = $("lisan-status"), input = $("lisan-query"), results = $("lisan-results");
    const site = "https://habib-ibrahim.github.io/ArabicLiterature/";
    const url = new URL(location.href);
    const params = url.searchParams;
    let data;
    try {
        let bytes;
        if (window.lisanOffline) {
            bytes = Uint8Array.from(atob(window.lisanOffline), s => s.charCodeAt(0));
            window.lisanOffline = null;
        } else {
            const response = await fetch("./analysis-lisan/L03.1/lookup.json.gz");
            if (!response.ok) throw Error("Lookup unavailable");
            bytes = new Uint8Array(await response.arrayBuffer());
        }
        if (bytes[0]===31 && bytes[1]===139)
            bytes = new Uint8Array(await new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).arrayBuffer());
        const hash = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256",bytes)),x=>x.toString(16).padStart(2,"0")).join("");
        if (hash!=="2d56d905bd9634b3b5b93d5af4467f22557362a7a3616d202815f1b377a76c33") throw Error("Checksum mismatch");
        data = JSON.parse(new TextDecoder().decode(bytes));
    } catch (e) {
        status.textContent = "تعذّر فتح الفهرس أو التحقق من نسخته. افتح الصفحة في متصفّح حديث.";
        console.error(e);
        return;
    }
    const num = n=>Number(n).toLocaleString("ar-EG");
    const raw = s=>s.normalize("NFC").replace(/[\u0640\u064B-\u065F\u0670]/g,"").trim();
    const fold = s=>raw(s).replace(/[أإآٱ]/g,"ا").replace(/ى/g,"ي");
    const seat = s=>raw(s).replace(/[أؤئإ]/g,"ء").replace(/ى/g,"ي");
    const byLine = new Map(data.entries.map(row=>[row[1],row]));
    const keys = new Map(data.keys.map(row=>[row[0],row]));
    const modes = {
        all:["المواد والأقسام",data.entries,"ابحث بعنوان المادة أو الجذر. يشير رقم السطر إلى موضعها في ملف المصدر."],
        recovered:["مطالع مستعادة",data.entries.filter(r=>r[7]==="Recover"),"فقرات تحمل مطالع مواد لم يلتقطها الفهرس السابق."],
        attached:["عناوين أُلحقت بسياقها",data.attached,"يظهر النص السابق لكل عنوان مع المادة التي ينتمي إليها."],
        short:["بلا فقرة مستقلة",data.entries.filter(r=>r[2]===null),"يعرض الفهرس النص المتاح. لا توجد فقرة مستقلّة لهذه المادة في القارئ."],
        keys:["مفاتيح المصحف",data.keys,"تدلّ المطابقة على رسم العنوان فقط. وفي الإحالات غير المباشرة راجع الشاهد قبل اعتماد الصلة."],
        readings:["قراءات سياقية",data.decisions,"ستّ صيغ في ٩١ آية. ابحث باللفظ أو برقم السورة والآية، مثل 89:28."],
        hadith:["صيغ رواية الحديث",data.hadith,"مواضع قرأنا فيها «حديث» اسمًا بمعنى الخبر. ابحث في نص الشاهد أو باسم المادة. يُعرض أول الفقرة التالية منفصلًا عند الحاجة."],
    };
    const label = {
        "Exact title":"عنوان مطابق","Weak-final candidate":"اقتراح لمعتلّ الآخر","Spelling candidate":"اقتراح إملائي",
        "Editorial spelling":"إحالة من رسم آخر","Textual pointer":"موضع في النصّ","Citation only":"شاهد فقط",
        "Discussion":"مناقشة لفظ","Name":"ذكر عَلَم","Mention":"شاهد فقط","Fragment":"جزء من مناقشة بلا عنوان مستقل",
        "Attribution":"اسم أو إسناد","Inflection":"تتمّة تصريف","Gloss":"شرح لفظ","Continuation":"تتمّة كلام",
        "Same article":"تتمّة المادة","Section":"قسم مستقلّ","Recover":"مطلع مستعاد","Marked":"عنوان في المصدر","Keep":"رسم المصدر"
    };
    const initial = params.get("view");
    let mode = Object.hasOwn(modes,initial) ? initial : "all";
    let pinned = Number(params.get("line"))||0, chosen=Number(params.get("token"))||0;
    if (pinned) mode="all";
    if (chosen && mode!=="hadith") mode="readings";
    input.value = params.get("root")||params.get("q")||"";
    let subset=[], page=0, term="";
    const size=10;
    function node(tag,text="",cls=""){
        const e=document.createElement(tag);
        if(cls) e.className=cls;
        if(text!=="") e.textContent=text;
        return e;
    }
    function link(title,href){
        const e=node("a",title);
        e.href=href;
        return e;
    }
    const entryLink = (n,text)=>link(text||byLine.get(n)[0],"?line="+n);
    const searchLink = (s,text)=>link(text||s,"?root="+encodeURIComponent(s));
    const jump = (p,id)=>site+"?work="+data.work_id+"&passage="+p+(id?"&token="+id:"");
    function row(title,flag){
        const box=node("li"), h=node("div","","row");
        h.append(title,node("span",flag,"badge"));box.append(h);
        return box;
    }
    function reading(x){
        const box=row(node("strong",x.surface+" · "+x.article,"article-title"),"المصحف "+x.ref);
        box.id="t"+x.ordinal;
        box.append(node("blockquote",x.verse));
        const pair=node("div","","compare");
        for (const [head,reading] of [["قراءة السياق",x.after],[x.layer==="Form"?"التحليل السابق":"الترجيح السابق",x.before]]) {
            const col=node("div"),code=node("bdi",reading[2]);code.dir="ltr";
            col.append(node("small",head),node("p",reading[0]+" · "+reading[1],"arabic"),code);
            pair.append(col);
        }
        const nav=node("div","","actions");
        nav.append(link("الموضع في لسان العرب",jump(x.passage,x.token)),link("المصحف",site+"mushaf-24.html?token="+x.quran_ordinal),
            entryLink(x.article_line,"مادة "+x.article),link("القراءة رقم "+num(x.ordinal),"?token="+x.ordinal));
        box.append(pair,node("p",x.reason),nav);
        return box;
    }
    function report(x){
        const [n,p,cue,owner,left,right,next]=x;
        const box=row(node("strong",cue+" حديث","article-title"),"مادة "+byLine.get(owner)[0]);
        box.id="t"+n;
        const passage=node("blockquote",left+" ");
        passage.append(node("strong","حديث")," "+right);
        box.append(passage);
        if(next)box.append(node("small","بداية الفقرة التالية · "+next));
        box.append(node("p","حَدِيث · حدث · اسم جمعه أحاديث · ismtak","em"));
        const nav=node("div","","actions");
        nav.append(link("افتح الموضع",jump(p,data.work_id+".w"+String(n).padStart(8,"0"))),
          searchLink("حديث","تعريف الحديث"),entryLink(owner,"مادة "+byLine.get(owner)[0]),
          link("رقم "+num(n),"?view=hadith&token="+n));
        box.append(nav);
        return box;
    }
    function attachment(x){
        const [i,s,reason,parent,prev,body]=x;
        const box=row(node("strong",s,"article-title"),label[reason]);
        box.append(node("small","السطر "+num(i)),node("blockquote",prev+" ⟵ "+body),entryLink(parent,"ضمن مادة "+byLine.get(parent)[0]));
        return box;
    }
    function keycard(x){
        const [k,n,kind,lines,examples]=x;
        const box=row(searchLink(k),label[kind]);
        box.append(node("p",num(n)+" موضعًا في العيّنة · "+examples));
        const nav=node("div","","actions");
        for(const i of lines)nav.append(entryLink(i));
        nav.append(searchLink(k,"تفاصيل الإحالة"));box.append(nav);
        return box;
    }
    function article(a){
        const [title,line,p,marker,opening,end,last,kind,aliases,reason]=a;
        const name=entryLink(line,title);name.className="article-title";
        const box=row(name,reason==="Stub"?"مطلع مقتضب في النسخة":label[kind]);
        box.id="l"+line;
        const meta=node("div","","source");
        const bounds=node("bdi",line+"–"+end);bounds.dir="ltr";
        meta.append(node("bdi",marker),node("span","الأسطر"),bounds);
        box.append(meta,node("p",opening,"arabic"));
        if (aliases.length) box.append(node("small","مفاتيح إضافية · "+aliases.join("، ")));
        const cross=keys.get(term);
        if (term && cross && cross[3].includes(line) && title!==term)
            box.append(node("small",label[cross[2]]+" · "+term,"em"));
        const anchors=data.references.filter(r=>r[2]===line && (!term || term===title || raw(r[0])===term))
            .filter((r,i,rows)=>rows.findIndex(s=>s[4]===r[4] && s[1]===r[1] && s[6]===r[6])===i);
        for(const [k,type,, ,i,pass,text] of anchors){
            const detail=node("div","","evidence");
            detail.append(node("small",k+" · "+label[type]+" · السطر "+num(i),"em"),node("p",text,"arabic"));
            if(pass!==null)detail.append(link("اقرأ الشاهد",jump(pass)));
            box.append(detail);
        }
        const nav=node("div","","actions");
        if (p!==null) nav.append(link("افتح النص في القارئ",jump(p)));
        else nav.append(node("small","لا توجد فقرة منفصلة في القارئ."));
        if(last!==null && last>p)nav.append(link("الفقرة الأخيرة",jump(last)));
        const changes=data.decisions.filter(r=>r.article_line===line);
        for(const r of changes)nav.append(link(r.surface+" · "+r.ref,"?token="+r.ordinal));
        box.append(nav);
        return box;
    }
    function controls(where){
        const nav=$(where);nav.replaceChildren();
        if (subset.length<=size) return;
        for(const [t,i] of [["السابق",-1],["التالي",1]]){
            const btn=node("button",t);
            btn.disabled=(page+i)<0||(page+i)*size>=subset.length;
            btn.onclick=()=>{page+=i;draw();$("guide").scrollIntoView()};
            nav.append(btn);
        }
    }
    function draw(){
        const first=page*size, last=Math.min(first+size,subset.length);
        status.replaceChildren();
        if (subset.length){
            status.textContent="النتائج من "+num(first+1)+" إلى "+num(last)+" من "+num(subset.length);
        } else status.textContent="لا نتائج لهذا البحث.";
        if(term||pinned||chosen) {
            const reset=node("button","عرض الكل");
            reset.onclick=()=>select(mode);
            status.append(" ",reset);
        }
        controls("top");controls("bottom");
        const render=mode==="keys"?keycard:mode==="readings"?reading:mode==="attached"?attachment:mode==="hadith"?report:article;
        results.replaceChildren(...subset.slice(first,last).map(render));
    }
    function select(k){
        mode=k;input.value="";pinned=chosen=0;run();
    }
    function run(){
        term=raw(input.value).replace(/\s+/g," ");
        page=0;
        const [title,entries,help]=modes[mode];
        for(const tab of $("tabs").children)tab.setAttribute("aria-pressed",String(tab.dataset.mode===mode));
        input.placeholder=mode==="readings"?"ابحث في الشواهد أو برقم الآية":mode==="hadith"?"ابحث في صيغة الرواية أو باسم المادة":"ابحث عن مادّة أو جذر";
        let info=help;
        const q=fold(term);
        if (pinned) subset=entries.filter(a=>a[1]===pinned);
        else if(chosen)subset=entries.filter(x=>(mode==="hadith"?x[0]:x.ordinal)===chosen);
        else if(!term)subset=entries;
        else if(mode==="hadith")subset=entries.filter(x=>String(x[0])===term||fold([byLine.get(x[3])[0],x[4],"حديث",x[5],x[6]].join(" ")).includes(q));
        else if(mode==="readings")subset=entries.filter(x=>/^\d+(:\d+){0,2}$/.test(term)?
            (x.ref+":").startsWith(term+":")||String(x.ordinal)===term:fold(x.verse+" "+x.article).includes(q))
            .sort((a,b)=>Number(b.surface===term)-Number(a.surface===term));
        else if(mode==="attached")subset=entries.filter(x=>fold(x[1]).includes(q)||String(x[0])===term);
        else if(mode==="keys")subset=entries.filter(x=>fold(x[0]).includes(q)).sort((a,b)=>Number(b[0]===term)-Number(a[0]===term));
        else {
            const refs=new Set([...(keys.get(term)?.[3]||[]),...data.references.filter(r=>raw(r[0])===term).map(r=>r[2])]);
            const scores=entries.map(a=>[a,a[0]===term||String(a[1])===term?0:a[8].includes(term)||refs.has(a[1])?1:
                seat(a[0])===seat(term)?2:fold(a[0])===q?3:fold(a[0]).includes(q)?4:5]);
            subset=scores.filter(t=>t[1]<5).sort((a,b)=>a[1]-b[1]).map(t=>t[0]);
            if (mode==="all" && keys.has(term)) {
                const k=keys.get(term);info=label[k[2]]+" · "+num(k[1])+" من مواضع المصحف المختارة. "+help;
            }
        }
        $("guide").textContent=info;
        if(location.protocol.startsWith("http")){
            const u=new URL(location.href);u.search="";u.hash="";
            if(mode!=="all")u.searchParams.set("view",mode);
            if(pinned)u.searchParams.set("line",pinned);
            if(chosen)u.searchParams.set("token",chosen);
            if(term)u.searchParams.set(mode==="all"?"root":"q",term);
            if(!term&&!pinned&&!chosen&&mode==="all")u.hash=url.hash;
            history.replaceState(null,"",u.href);
        }
        draw();
    }
    for (const [k,[name,list]] of Object.entries(modes)){
        const button=node("button",name);
        button.append(node("span",num(list.length)));button.dataset.mode=k;
        button.onclick=()=>select(k);
        $("tabs").append(button);
    }
    $("lisan-search").onsubmit=e=>{e.preventDefault();pinned=chosen=0;run()};
    run();
    if (["#ktb","#alm","#ayn"].includes(location.hash)) $(location.hash.slice(1)).scrollIntoView();
})();
