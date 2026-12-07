"use strict";
(() => {
    let manifest;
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
        const index = await (manifest ??= fetchJson("./candidates-manifest.json").catch(error => {
            manifest = undefined;
            throw error;
        }));
        const entry = index.works[work.id];
        if (!entry) return {state: "unpublished"};
        const file = work.id + ".json.gz";
        const route = typeof entry.url === "string" ? entry.url.split("/") : [];
        const onOtherVolume = route.length === 4 && route[0] === ".." &&
            /^ArabicLiterature-Volumes-(?:[2-9]|[1-9][0-9]+)$/.test(route[1]) &&
            route[2] === "analysis-candidates" && route[3] === file;
        if (index.format !== "pages-candidates-v1" || entry.source_sha256 !== work.source_sha256 ||
            (entry.url !== "./analysis-candidates/" + file && !onOtherVolume)) {
            throw Error("Candidate source does not match the published text");
        }
        const prefix = work.id + ".w";
        const ordinal = Number(token.id.slice(prefix.length));
        if (!token.id.startsWith(prefix) || !Number.isSafeInteger(ordinal) || ordinal < 1) {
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
            if (candidates.some(c => !Array.isArray(c))) throw Error("Native candidate table is incomplete");
            const paired = {form: reading(form), contextual: reading(contextual), sha: entry.candidate_sha256};
            if (paired.form === undefined || paired.contextual === undefined) throw Error("Native paired reading is incomplete");
            return {state: options.length ? "available" : "empty", candidates, paired,
                    provenance: entry.provenance, sha: entry.candidate_sha256};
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
                                 sha256: data.sha, value};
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
        title.textContent = "Other AAW2 candidates";
        const status = document.createElement("p");
        status.textContent = "Loading candidates…";
        section.append(title, status);
        panel.append(section);
        try {
            const data = await read(work, token);
            if (!section.isConnected) return;
            if (data.paired) {
                token.publicNativePair = data.paired;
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
                    empty: "AAW2 returned no candidates for this token.",
                }[data.state];
                return;
            }
            status.textContent = data.provenance + ". Choose a reading to open a correction draft.";
            const baseline = token.publicAnalysis.form || token.publicAnalysis.preference;
            for (const reading of data.candidates) {
                if (baseline && reading.every((value, i) => value === (baseline[["lemma", "root", "pos"][i]] ?? null))) continue;
                const button = document.createElement("button");
                button.type = "button";
                button.className = "work";
                const [lemma, root, pos] = reading;
                if (window.aawPublicPos) {
                    window.aawPublicPos.appendReading(button, {lemma, root, pos});
                } else {
                    button.textContent = [lemma, root, pos].filter(Boolean).join(" · ");
                }
                button.addEventListener("click", () => choose(token, reading, data));
                section.append(button);
            }
            if (!section.querySelector("button")) status.textContent = "No alternative to the displayed reading is available.";
        } catch {
            if (section.isConnected) status.textContent = "Candidate data could not be verified or loaded.";
        }
    }

    window.aawCandidatePicker = {read, render, clear};
})();
