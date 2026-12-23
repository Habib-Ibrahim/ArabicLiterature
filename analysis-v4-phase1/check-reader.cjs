const fs=require('fs'), path=require('path'), assert=require('node:assert/strict'), vm=require('vm');
const rel=path.join(__dirname,'..'),cand=rel,source=rel;
const cat=JSON.parse(fs.readFileSync(path.join(source,'catalogue.json')));
const patch=JSON.parse(fs.readFileSync(path.join(rel,'analysis-v4-phase1','l02-v12.json')));
const app={window:{}, Blob,Response,DecompressionStream,crypto,TextDecoder,fetch:async url=>{
const file=url.split('?')[0];const p=[rel].map(f=>path.join(f,file)).find(f=>fs.existsSync(f));return new Response(fs.readFileSync(p));}};
vm.createContext(app);
for(let f of ['pages-phase1.js','pages-candidate-picker.js','pages-pos-labels.js'])vm.runInContext(fs.readFileSync(path.join(rel,f),'utf8'),app);
const m=JSON.parse(fs.readFileSync(path.join(rel,'analysis-v4-phase1','manifest.json')));
async function run(){
 const pos=app.window.aawPublicPos;
 assert.equal(pos.mainSegment(['أَ','ف','لَا'],['أ','ف','لا'],['hrfstf','FA','hrfnaf']).lemma,'لَا');
 let explained=0,kept=0,reviewed=0,same=0,ten=0,still=0,ranks=0,keptRanks=0;
 const tally={works:0,native:0,supplement:0,empty:0,unchanged:0};
 for(const id of Object.keys(m.works)){
 const w=cat.works.find(e=>e.id===id);
 const make=(n,surface)=>({id:id+'.w'+String(n).padStart(8,'0'),surface});
 const groups=patch.works[id]||[];
 const changed=new Set();
 for(const [code, ordinals] of groups){
 const r=patch.changes[code];
 for(const n of ordinals){
 changed.add(n);
 const t=make(n,r.surface);
 const phase1=await app.window.aawPhase1.read(w,t);
 assert.equal(phase1.version,m.effective_version);
 assert.equal(phase1.patch.origin,r.origin);assert.equal(phase1.patch.id,r.layer||'L02.1');
 assert.deepEqual(Object.values(phase1.reading), r.after);
 const sha= r.layer==='L02.12'?m.selection_patch.sha256:m.selection_patch.history[r.layer==='L02.11'?'l02-v11.json':r.layer==='L02.10'?'l02-v10.json':r.layer==='L02.9'?'l02-v9.json':r.layer==='L02.8'?'l02-v8.json':r.layer==='L02.7'?'l02-v7.json':r.layer==='L02.6'?'l02-v6.json':r.layer==='L02.5'?'l02-v5.json':r.layer==='L02.4'?'l02-v4.json':r.layer==='L02.3'?'l02-v3.json':r.layer==='L02.2'?'l02-v2.json':'l02-v1.json'];
 assert.equal(phase1.patch.sha256,sha);
 if(r.layer==='L02.7'){
  const e=phase1.patch.evidence;
  assert.equal(e.matched,id!==cat.works[0].id);
  const a=e.matched?patch.man_verses[id][n]:[n];
  assert.deepEqual([...e.references],a.map(z=>patch.man_review[z][1]));
  assert(e.explanation.length>10);
  assert.equal(e.role,patch.man_review[a[0]][3]);
 }
 if(r.layer==='L02.8'){
  const e=phase1.patch.evidence;
  assert.equal(e.matched,id!==cat.works[0].id);
  const a=e.matched?patch.inna_verses[id][n]:[n];
  assert.deepEqual([...e.references],a.map(z=>patch.inna_review[z][1]));
  for(const z of a){
   const rec=patch.inna_review[z];
   assert.equal(e.role,rec[3]);assert.equal(e.comparison,rec[2]);
   assert.equal(e.explanation,patch.inna_reasons[rec[4]]);
   assert.equal(e.alternative,rec[5]);
  }
 }
 t.publicAnalysis={phase1};
 const data=await app.window.aawCandidatePicker.read(w,t);
 assert.deepEqual(data.paired.contextual,r.before);
 assert.equal(data.candidates.some(t=>JSON.stringify(t)===JSON.stringify(r.after)),r.origin==='native');
 tally[r.origin]++;
 if(!data.candidates.length)tally.empty++;
 }}
 for(const [num,vals] of Object.entries(id===cat.works[0].id?patch.la_review:(patch.la_verses[id]||{}))){
 const n=Number(num), ord=id===cat.works[0].id?[n]:vals;
 const rows=ord.map(o=>patch.la_review[o]);
 const t=make(n,rows[0][0]);
 const phase1=await app.window.aawPhase1.read(w,t);
 assert.equal(phase1.state,"selected");
 const rev=changed.has(n)?phase1.patch:phase1.classification;
 assert.equal(rev.id,"L02.9");
 assert.equal(rev.sha256,m.selection_patch.history["l02-v9.json"]);
 assert.equal(rev.evidence.matched,id!==cat.works[0].id);
 assert.deepEqual([...rev.evidence.references],rows.map(r=>r[1]));
 for(const r of rows){
   assert.equal(rev.evidence.role,r[3]);assert.equal(rev.evidence.reason,r[4]);
   assert.equal(rev.evidence.comparison,r[2]);assert.equal(rev.evidence.alternative,r[5]);
   assert.equal(rev.evidence.explanation,patch.la_reasons[r[4]]);
 }
 assert.equal(phase1.reading.pos.split('@').at(-1),rows[0][3]==='PRO'?'hrfjzm':'hrfnaf');
 if(!changed.has(n)){
   assert.equal(phase1.patch,undefined);
   t.publicAnalysis={phase1};const data=await app.window.aawCandidatePicker.read(w,t);
   assert.deepEqual(data.paired.contextual,Object.values(phase1.reading));kept++;
 }
 explained++;
 }
 for(const [num,vals] of Object.entries(id===cat.works[0].id?patch.idh_review:(patch.idh_verses[id]||{}))){
 const n=Number(num), ord=id===cat.works[0].id?[n]:vals;
 const rows=ord.map(o=>patch.idh_review[o]);
 const t=make(n,rows[0][0]);
 const phase1=await app.window.aawPhase1.read(w,t);
 assert.equal(phase1.state,"selected");
 const rev=changed.has(n)?phase1.patch:phase1.classification;
 assert.equal(rev.id,"L02.10");
 assert.equal(rev.sha256,m.selection_patch.history["l02-v10.json"]);
 assert.equal(rev.evidence.matched,id!==cat.works[0].id);
 assert.deepEqual([...rev.evidence.references],rows.map(r=>r[1]));
 for(const r of rows){
   assert.equal(rev.evidence.role,r[3]);assert.equal(rev.evidence.reason,r[4]);
   assert.equal(rev.evidence.comparison,r[2]);assert.equal(rev.evidence.alternative,r[5]);
   assert.equal(rev.evidence.explanation,patch.idh_reasons[r[4]]);
 }
 assert.equal(phase1.reading.pos.split('@').at(-1),{COND:'ismshrt',IDH:'zrfzam',SUR:'hrfmufj',ANS:'hrfjwb',TIME:'zrfzam'}[rows[0][3]]);
 if(!changed.has(n)){
   assert.equal(phase1.patch,undefined);
   t.publicAnalysis={phase1};const data=await app.window.aawCandidatePicker.read(w,t);
   assert.deepEqual(data.paired.contextual,Object.values(phase1.reading));same++;
 }
 reviewed++;
 }
 for(const [num,vals] of Object.entries(id===cat.works[0].id?patch.ten_review:(patch.ten_verses[id]||{}))){
 const n=Number(num), ord=id===cat.works[0].id?[n]:vals;
 const rows=ord.map(o=>patch.ten_review[o]);
 const t=make(n,rows[0][0]);
 const phase1=await app.window.aawPhase1.read(w,t);
 assert.equal(phase1.state,"selected");
 const rev=changed.has(n)?phase1.patch:phase1.classification;
 assert.equal(rev.id,"L02.11");
 assert.equal(rev.sha256,m.selection_patch.history["l02-v11.json"]);
 assert.equal(rev.evidence.matched,id!==cat.works[0].id);
 assert.deepEqual([...rev.evidence.references],rows.map(r=>r[1]));
 for(const r of rows){
   assert.equal(rev.evidence.role,r[3]);assert.equal(rev.evidence.reason,r[4]);
   assert.equal(rev.evidence.comparison,r[2]);assert.equal(rev.evidence.alternative,r[5]);
   assert.equal(rev.evidence.explanation,patch.ten_reasons[r[4]]);
 }
 assert.equal(rev.evidence.label,patch.ten_labels[rev.evidence.role]);assert.equal(rev.evidence.alternativeLabel,patch.ten_labels[rev.evidence.alternative]);
 if(!changed.has(n)){
   assert.equal(phase1.patch,undefined);
   t.publicAnalysis={phase1};const data=await app.window.aawCandidatePicker.read(w,t);
   assert.deepEqual(data.paired.contextual,Object.values(phase1.reading));still++;
 }
 ten++;
 }
 for(const [num,vals] of Object.entries(id===cat.works[0].id?patch.ranks_review:(patch.ranks_verses[id]||{}))){
 const n=Number(num), ord=id===cat.works[0].id?[n]:vals;
 const rows=ord.map(o=>patch.ranks_review[o]);
 const t=make(n,rows[0][0]);
 const phase1=await app.window.aawPhase1.read(w,t);
 assert.equal(phase1.state,"selected");
 const rev=changed.has(n)?phase1.patch:phase1.classification;
 assert.equal(rev.id,"L02.12");
 assert.equal(rev.sha256,m.selection_patch.sha256);
 assert.equal(rev.evidence.matched,id!==cat.works[0].id);
 assert.deepEqual([...rev.evidence.references],rows.map(r=>r[1]));
 for(const r of rows){
   assert.equal(rev.evidence.role,r[3]);assert.equal(rev.evidence.reason,r[4]);
   assert.equal(rev.evidence.comparison,r[2]);assert.equal(rev.evidence.alternative,r[5]);
   assert.equal(rev.evidence.explanation,patch.ranks_reasons[r[4]]);
 }
 assert.equal(rev.evidence.label,patch.ranks_labels[rev.evidence.role]);assert.equal(rev.evidence.alternativeLabel,patch.ranks_labels[rev.evidence.alternative]);
 if(!changed.has(n)){
   assert.equal(phase1.patch,undefined);
   t.publicAnalysis={phase1};const data=await app.window.aawCandidatePicker.read(w,t);
   assert.deepEqual(data.paired.contextual,Object.values(phase1.reading));keptRanks++;
 }
 ranks++;
 }
 for(const [ver,held]of [["L02.5",patch.haqq_held],["L02.6",patch.tajri_held]])for(const [surface,reason,ns] of held[id]||[]){
   for(const ord of ns) {
     const tok=make(ord,surface), phase1=await app.window.aawPhase1.read(w,tok);
     assert(!changed.has(ord));assert.equal(phase1.patch,undefined);
     assert.equal(phase1.review.id,ver);assert.equal(phase1.review.reason,reason);assert.equal(phase1.review.surface,surface);
     tok.publicAnalysis={phase1};const data=await app.window.aawCandidatePicker.read(w,tok);
     assert.deepEqual(data.paired.contextual,Object.values(phase1.reading));
   }
 }
 let n=1;while(changed.has(n))n++;
 if(n<=w.token_count){
 const t=make(n);
 const phase1=await app.window.aawPhase1.read(w,t);
 assert.equal(phase1.patch,undefined);
 t.publicAnalysis={phase1};const data=await app.window.aawCandidatePicker.read(w,t);
 assert.deepEqual(data.paired.contextual,phase1.reading? Object.values(phase1.reading):null);
 tally.unchanged++;
 }
 tally.works++;
 if(tally.works%100===0) console.log(tally);
 }
 assert.equal(ranks,2747);assert.equal(keptRanks,1737);console.log("New evidence",ranks,keptRanks);assert.equal(ten,2855);assert.equal(still,1208);console.log("Evidence",ten,still);console.log("Evidence",explained,kept,reviewed,same);assert.equal(reviewed,1268);assert.equal(same,318);assert.equal(explained,3361);assert.equal(kept,2463);
 console.log(tally);assert.deepEqual(tally,{works:333,native:134345,supplement:4096,empty:10,unchanged:333});
}
run().catch(e=>{console.error(e);process.exitCode=1;});
