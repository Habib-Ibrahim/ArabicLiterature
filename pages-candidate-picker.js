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
        if (index.format !== "pages-candidates-v1" || entry.source_sha256 !== work.source_sha256 ||
            entry.url !== "./analysis-candidates/" + work.id + ".json.gz") {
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
        const [ids, table] = await files.get(entry.url);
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
        const section = document.createElement("section");
        const title = document.createElement("h3");
        title.textContent = "Other AAW2 candidates";
        const status = document.createElement("p");
        status.textContent = "Loading candidates…";
        section.append(title, status);
        panel.append(section);
        try {
            const data = await read(work, token);
            if (!section.isConnected) return;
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
                const word = document.createElement("bdi");
                word.textContent = reading[0];
                const details = document.createElement("small");
                details.textContent = reading[1] || "";
                if (reading[2] && window.aawPublicPos) {
                    if (details.textContent) details.append(" · ");
                    window.aawPublicPos.append(details, reading[2]);
                } else if (reading[2]) {
                    if (details.textContent) details.append(" · ");
                    details.append(reading[2]);
                }
                button.append(word, details);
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
