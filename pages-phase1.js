"use strict";
(() => {
    const base = "./analysis-v4-phase1/";
    const cache = new Map();
    let manifestPromise;
    const checked = async response => {
        if (!response.ok) throw Error("AAW2 v4 release file unavailable");
        return response;
    };
    function manifest() {
        if (!manifestPromise) {
            manifestPromise = fetch(base + "manifest.json").then(checked).then(r => r.json()).then(m => {
                if (m.schema !== "aaw2-selected-context-manifest-v1" ||
                    m.version !== "4.0-phase1" || m.work_count !== 333 ||
                    m.token_count !== 28346234 || m.annotated_tokens !== 27850112 ||
                    !m.works || Object.keys(m.works).length !== m.work_count)
                    throw Error("Unexpected AAW2 v4 release manifest");
                return m;
            }).catch(err => { manifestPromise = undefined; throw err; });
        }
        return manifestPromise;
    }
    function overlay(work, entry) {
        if (cache.has(work.id)) return cache.get(work.id);
        if (cache.size >= 2) cache.delete(cache.keys().next().value);
        const pending = (async () => {
            if (!/^openiti_[a-f0-9]+$/.test(work.id) ||
                entry.file !== work.id + ".json.gz" ||
                entry.source_sha256 !== work.source_sha256 ||
                entry.token_count !== work.token_count)
                throw Error("AAW2 v4 annotation source differs from text");
            const response = await checked(await fetch(base + entry.file));
            const bytes = new Uint8Array(await response.arrayBuffer());
            const sha = Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", bytes)),
                b => b.toString(16).padStart(2,"0")).join("");
            if (sha !== entry.sha256) throw Error("AAW2 v4 annotation checksum mismatch");
            const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"));
            const data = await new Response(stream).json();
            if (data.schema !== "aaw2-selected-context-v1" ||
                data.work_id !== work.id || data.source_sha256 !== work.source_sha256 ||
                data.token_count !== work.token_count ||
                !Array.isArray(data.selected) || data.selected.length !== work.token_count ||
                !Array.isArray(data.analysis_table) || JSON.stringify(data.fields) !== '["lemma","root","pos"]')
                throw Error("AAW2 v4 annotation format or alignment mismatch");
            return data;
        })().catch(error => { cache.delete(work.id); throw error; });
        cache.set(work.id,pending);
        return pending;
    }
    async function read(work, token) {
        const m = await manifest();
        const entry = Object.prototype.hasOwnProperty.call(m.works,work.id) ? m.works[work.id] : null;
        if (!entry) return {state:"not_in_phase1", version:m.version};
        const prefix = work.id + ".w";
        const ordinal = Number(token.id.slice(prefix.length));
        if (!token.id.startsWith(prefix) || !Number.isSafeInteger(ordinal) ||
            ordinal < 1 || ordinal > entry.token_count)
            throw Error("Invalid AAW2 v4 token ID");
        const data = await overlay(work,entry);
        const code = data.selected[ordinal-1];
        if (code === -1) return {state:"unresolved",version:m.version};
        if (!Number.isSafeInteger(code) || code < 0 || code >= data.analysis_table.length)
            throw Error("Invalid AAW2 v4 reading code");
        const triple = data.analysis_table[code];
        if (!Array.isArray(triple) || triple.length !== 3 ||
            triple.some(x => x !== null && typeof x !== "string"))
            throw Error("Invalid AAW2 v4 reading");
        const [lemma,root,pos] = triple;
        return {state:"selected",version:m.version,reading:{lemma,root,pos}};
    }
    window.aawPhase1 = {read};
})();
