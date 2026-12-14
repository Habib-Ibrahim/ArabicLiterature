"use strict";
(() => {
    const keys = ["lemma","root","pos"];
    const inputIds = ["aaw-review-lemma","aaw-review-root","aaw-review-pos"];
    const byId = id => document.getElementById(id);
    const normalize = reading => Object.fromEntries(keys.map(k => [k, typeof reading?.[k] === "string" ? reading[k].trim() : ""]));
    function clear() {
        const field = byId("field");
        const option = field?.querySelector('option[value="analysis_review"]');
        if (option) option.disabled = true;
        if (field?.value === "analysis_review") {
            field.value = "text";
            byId("suggestion").value = "";
            byId("reason").value = "";
        }
    }
    function valid(reading) {
        return reading.lemma.length > 0 && reading.pos.length > 0 &&
            keys.every(k => reading[k].length <= 120) &&
            JSON.stringify(reading).length <= 300;
    }
    function choose(token, reading, source) {
        const proposed = normalize(reading);
        if (!valid(proposed)) throw Error("Enter a lemma and grammatical form/POS; keep the full reading under 300 characters.");
        const value = JSON.stringify(proposed);
        token.publicScholarlyReading = {value,reading:proposed,source};
        const field = byId("field");
        field.querySelector('option[value="analysis_review"]').disabled = false;
        field.value = "analysis_review";
        byId("suggestion").value = value;
        byId("correctDetails").open = true;
        byId("correctionstatus").textContent = "Proposed correct reading selected. Add your reasoning and submit for editorial review.";
        byId("reason").focus();
    }
    function render(panel, work, token, data) {
        const block = document.createElement("section");
        block.className = "scholarly-reading";
        const heading = document.createElement("h3");
        heading.textContent = "Scholarly review — choose a correct reading";
        const note = document.createElement("p");
        note.textContent = "Choose a displayed reading or enter a different lemma, root and grammatical form. Your proposal opens a GitHub correction draft; it does not automatically change published annotations.";
        block.append(heading,note);
        const sources = [
            ["AAW2 v4 — Phase I",data.phase1?.reading],
            ["Earlier form-based reading",data.form],
            ["Earlier form-based preference",data.preference],
            ...(data.suggestions || []).map((r,i) => ["Earlier contextual reading "+(i+1),r]),
            ["Earlier heuristic suggestion",data.heuristic]
        ];
        const seen = new Set();
        for (const [label,raw] of sources) {
            const reading = normalize(raw), key = JSON.stringify(reading);
            if (!valid(reading) || seen.has(key)) continue;
            seen.add(key);
            const button = document.createElement("button");
            button.type = "button";
            button.className = "work";
            button.textContent = "Choose "+label+": "+[reading.lemma,reading.root,reading.pos].filter(Boolean).join(" · ");
            button.addEventListener("click", () => choose(token,reading,label));
            block.append(button);
        }
        const details = document.createElement("details");
        const summary = document.createElement("summary");
        summary.textContent = "Enter a different reading";
        details.append(summary);
        const seed = normalize(data.phase1?.reading || data.form || data.preference);
        const fields = keys.map((key,i) => {
            const label = document.createElement("label");
            label.htmlFor = inputIds[i];
            label.textContent = {lemma:"Correct lemma (including vocalization)",root:"Correct root (optional)",pos:"Correct grammatical form / POS (code or description)"}[key];
            const input = document.createElement("input");
            input.id = inputIds[i]; input.type = "text"; input.maxLength = 120; input.value = seed[key];
            if (key !== "pos") input.dir = "rtl";
            input.placeholder = {lemma:"صَلَّى",root:"صلو",pos:"f3l02 or Form II verb"}[key];
            details.append(label,input);
            return input;
        });
        const submit = document.createElement("button");
        submit.type = "button"; submit.className = "primary"; submit.textContent = "Use this corrected reading";
        const status = document.createElement("p"); status.setAttribute("role","status");
        submit.addEventListener("click", () => {
            try {
                choose(token,Object.fromEntries(keys.map((k,i)=>[k,fields[i].value])),"scholar-entered reading");
                status.textContent = "";
            } catch(err) { status.textContent=err.message; }
        });
        details.append(submit,status);
        block.append(details);
        panel.append(block);
    }
    window.aawScholarlyReading = {render,clear,normalize,valid,choose};
})();

