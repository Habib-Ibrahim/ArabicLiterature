"use strict";
(() => {
    let manifest, v4Manifest;
    const files = new Map();
    const fetchJson = async (url, compressed = false, sha = null) => {
        const response = await fetch(url);
        if (!response.ok) throw Error("Candidate data could not be loaded");
        if (!compressed) return response.json();
        const bytes = new Uint8Array(await response.arrayBuffer());
        if (bytes[0] !== 31 || bytes[1] !== 139) throw Error("Expected a compressed candidate file");
        const digest = new Uint8Array(await crypto.subtle.digest("SHA-256", bytes));
        if (Array.from(digest, n => n.toString(16).padStart(2, "0")).join("") !== sha) {
            throw Error("Candidate file checksum mismatch");
        }
        return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).json();
    };

    async function read(work, token) {
        const phase1 = token.publicAnalysis?.phase1;
        const isPhase1 = ["selected","unresolved"].includes(phase1?.state);
        let index, entry;
        if (isPhase1) {
            index = await (v4Manifest ??= fetchJson("./candidates-v4-manifest.json").catch(error => {
                v4Manifest = undefined;
                throw error;
            }));
            if (index.version !== "4.0-phase1" ||
                index.engine_revision !== "b886dfb128fa6e6e40425197127b7bd9cd408904" ||
                index.selected_release_sha256 !== "be434a22e439d774c48821b25bd1a1b16a66e68c0ca75a7f9dcf720b6c5622dc" ||
                index.work_count !== 333 || Object.keys(index.works || {}).length !== 333)
                throw Error("Invalid v4 candidate release manifest");
            entry = index.works[work.id];
            if (!entry || entry.version !== "4.0-phase1" || entry.kind !== "native-paired" ||
                entry.token_count !== work.token_count || entry.url !== "./analysis-candidates-v4/" + work.id + ".json.gz")
                throw Error("V4 candidate release does not match the displayed analysis");
        } else {
            index = await (manifest ??= fetchJson("./candidates-manifest.json").catch(error => {
                manifest = undefined;
                throw error;
            }));
            entry = index.works[work.id];
            if (!entry) return {state: "unpublished"};
        }
        const file = work.id + ".json.gz";
        const route = typeof entry.url === "string" ? entry.url.split("/") : [];
        const onOtherVolume = route.length === 4 && route[0] === ".." &&
            /^ArabicLiterature-Volumes-(?:[2-9]|[1-9][0-9]+)$/.test(route[1]) &&
            route[2] === "analysis-candidates" && route[3] === file;
        if (index.format !== "pages-candidates-v1" || entry.source_sha256 !== work.source_sha256 ||
            (!isPhase1 && entry.url !== "./analysis-candidates/" + file && !onOtherVolume)) {
            throw Error("Candidate source does not match the published text");
        }
        const prefix = work.id + ".w";
        const ordinal = Number(token.id.slice(prefix.length));
        if (!token.id.startsWith(prefix) || !Number.isSafeInteger(ordinal) || ordinal < 1 || ordinal > work.token_count) {
            throw Error("Invalid token ID");
        }
        if (!files.has(entry.url)) {
            if (files.size >= 3) files.delete(files.keys().next().value);
            files.set(entry.url, fetchJson(entry.url, true, entry.candidate_sha256).catch(error => {
                files.delete(entry.url);
                throw error;
            }));
        }
        const payload = await files.get(entry.url);
        if (entry.kind === "native-paired") {
            if (payload.work.id !== work.id || payload.work.source_sha256 !== work.source_sha256 ||
                payload.tokens.length !== work.token_count) throw Error("Native analysis work does not match the text");
            const [pool, form, contextual] = payload.tokens[ordinal - 1] || [];
            const table = payload.analysis_table;
            const options = payload.candidate_pools[pool];
            if (!Array.isArray(options)) throw Error("Native candidate pool is incomplete");
            const reading = id => id === -1 ? null : table[id];
            const candidates = options.map(reading);
            if (candidates.some(c => !Array.isArray(c) || c.length !== 3 ||
                    c.some(v => v !== null && typeof v !== "string")) ||
                    ![form,contextual].every(c => c === -1 || options.includes(c)))
                throw Error("Native candidate table or selections are incomplete");
            const paired = {form: reading(form), contextual: reading(contextual), sha: entry.candidate_sha256};
            if (paired.form === undefined || paired.contextual === undefined) throw Error("Native paired reading is incomplete");
            if (isPhase1) {
                const triple = item => item ? ["lemma","root","pos"].map(k => item[k] ?? null) : null;
                const expected = triple(phase1.patch ? phase1.patch.original : phase1.reading);
                if (JSON.stringify(expected) !== JSON.stringify(paired.contextual))
                    throw Error("V4 candidate contextual selection differs from the published result");
                if (phase1.patch) {
                    const active = JSON.stringify(triple(phase1.reading));
                    const inPool = candidates.some(c => JSON.stringify(c) === active);
                    if (!["L02.1","L02.2","L02.3","L02.4","L02.5","L02.6","L02.7","L02.8","L02.9","L02.10","L02.11","L02.12","L02.13","L02.14","L02.15","L02.16","L02.17","L02.18","L02.19","L02.20","L02.21","L02.22","L02.23","L02.24"].includes(phase1.patch.id) ||
                        phase1.patch.origin !== (inPool ? "native" : "supplement"))
                        throw Error("L02 selection provenance mismatch");
                }
            }
            return {state: options.length ? "available" : "empty", candidates, paired, isPhase1,
                    version: entry.version || null, provenance: entry.provenance, sha: entry.candidate_sha256};
        }
        const [ids, table] = payload;
        if (ids.length !== work.token_count) throw Error("Candidate count differs from the text");
        const id = ids[ordinal - 1];
        if (id === -1) return {state: "unavailable"};
        if (id === -2) return {state: "empty"};
        if (!Array.isArray(table[id])) throw Error("Candidate data is incomplete");
        return {state: "available", candidates: table[id], provenance: entry.provenance, sha: entry.candidate_sha256};
    }

    function clear() {
        const field = document.getElementById("field");
        const option = field.querySelector('option[value="analysis"]');
        const wasCandidate = field.value === "analysis";
        if (option) option.disabled = true;
        if (wasCandidate) {
            field.value = "text";
            document.getElementById("suggestion").value = "";
        }
    }

    function choose(token, reading, data) {
        const [lemma, root, pos] = reading;
        const value = JSON.stringify({lemma, root, pos});
        token.publicCandidate = {reading: {lemma, root, pos}, source: data.provenance,
                                 sha256: data.sha, value, version: data.version || null};
        const field = document.getElementById("field");
        field.querySelector('option[value="analysis"]').disabled = false;
        field.value = "analysis";
        document.getElementById("suggestion").value = value;
        document.getElementById("correctDetails").open = true;
        document.getElementById("correctionstatus").textContent = "Candidate selected for the correction draft.";
        document.getElementById("reason").focus();
    }

    async function render(panel, work, token) {
        const section = document.createElement("details");
        const title = document.createElement("summary");
        const isPhase1 = ["selected","unresolved"].includes(token.publicAnalysis?.phase1?.state);
        title.textContent = isPhase1 ? "AAW2 v4 alternatives — choose the correct reading" : "Other AAW2 candidates";
        const status = document.createElement("p");
        status.textContent = "Loading candidates…";
        section.append(title, status);
        const v4 = isPhase1 ? panel.querySelector(".phase1-analysis") : null;
        if (v4 && v4.parentElement === panel) panel.insertBefore(section, v4.nextSibling);
        else panel.append(section);
        if (isPhase1) section.open = true;
        try {
            const data = await read(work, token);
            if (!section.isConnected) return;
            if (data.paired) token.publicNativePair = data.paired;
            if (data.paired && !data.isPhase1) {
                if (!token.publicAnalysis.suggestions?.length) panel.querySelector(".contextual-analysis-status")?.remove();
                const paired = document.createElement("section");
                for (const [label, reading] of [
                    ["Native AAW2 rerun: form-based", data.paired.form],
                    ["Native AAW2 rerun: contextual (experimental)", data.paired.contextual],
                ]) {
                    const heading = document.createElement("h3");
                    heading.textContent = label;
                    const detail = document.createElement("div");
                    if (reading && window.aawPublicPos) {
                        const [lemma, root, pos] = reading;
                        window.aawPublicPos.appendReading(detail, {lemma, root, pos});
                    } else {
                        detail.textContent = reading ? reading.filter(Boolean).join(" · ") : "No reading selected.";
                    }
                    paired.append(heading, detail);
                }
                panel.insertBefore(paired, section);
            }
            if (data.state !== "available") {
                status.textContent = {
                    unpublished: "Candidate lists are not published for this work.",
                    unavailable: "The original candidate pool was not retained for this token.",
                    empty: token.publicAnalysis.phase1?.patch?.origin === "supplement"
                        ? "The native pool is empty. " + token.publicAnalysis.phase1.patch.id + " supplies the reading shown above."
                        : "AAW2 returned no candidates for this token.",
                }[data.state];
                return;
            }
            status.textContent = data.isPhase1
                ? data.candidates.length + " native AAW2 v4 candidate(s) returned for this token. Choose the correct reading for editorial review. The current automatic selection is marked."
                : data.provenance + ". Choose a reading to open a correction draft.";
            if (data.isPhase1 && token.publicAnalysis.phase1.patch?.origin === "supplement") {
                status.textContent = data.candidates.length +
                    " native alternatives. " + token.publicAnalysis.phase1.patch.id + " supplies the current reading separately.";
            }
            const joint = token.publicAnalysis?.phase1?.classification?.span;
            if (joint) status.textContent = "The candidates below apply only to this written part. L02.24 reads إل ياسين as one name.";
            const baseline = data.isPhase1 ? token.publicAnalysis.phase1.reading :
                (token.publicAnalysis.form || token.publicAnalysis.preference);
            for (const reading of data.candidates) {
                const current = baseline && reading.every((value, i) => value === (baseline[["lemma", "root", "pos"][i]] ?? null));
                if (!data.isPhase1 && current) continue;
                const button = document.createElement("button");
                button.type = "button";
                button.className = "work";
                const [lemma, root, pos] = reading;
                if (window.aawPublicPos) {
                    window.aawPublicPos.appendReading(button, {lemma, root, pos});
                } else {
                    button.textContent = [lemma, root, pos].filter(Boolean).join(" · ");
                }
                if (data.isPhase1 && current) {
                    const mark = document.createElement("small");
                    mark.textContent = joint ? " — original token selection" : " — current v4 selection";
                    button.append(mark);
                }
                button.addEventListener("click", () => choose(token, reading, data));
                section.append(button);
            }
            if (!section.querySelector("button")) status.textContent = "No alternative to the displayed reading is available.";
        } catch {
            if (section.isConnected) status.textContent = isPhase1
                ? "V4 candidate data could not be verified or loaded. You can still enter a scholarly reading below."
                : "Candidate data could not be verified or loaded.";
        }
    }

    window.aawCandidatePicker = {read, render, clear};
})();
