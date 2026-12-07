"use strict";
(() => {
    let index, request = 0;
    async function navigation(work, token, jump) {
        const serial = ++request;
        const nav = document.getElementById("disagreements");
        nav.hidden = true;
        if (!work) return;
        try {
            index ??= fetch("./disagreements.json").then(response => {
                if (!response.ok) throw Error("Disagreement index unavailable");
                return response.json();
            }).catch(error => { index = undefined; throw error; });
            const item = (await index)[work.id];
            if (request !== serial || !item || item.source_sha256 !== work.source_sha256) return;
            const cases = item.cases;
            if (!cases.length) return;
            const ordinal = token ? Number(token.id.split(".w").at(-1)) : 0;
            const next = cases.find(row => row[0] > ordinal);
            const prev = cases.findLast(row => row[0] < ordinal);
            const position = cases.findIndex(row => row[0] === ordinal);
            for (const [id, entry] of [["prevDisagreement", prev], ["nextDisagreement", next]]) {
                const button = document.getElementById(id);
                button.disabled = !entry;
                button.onclick = entry ? () => jump(entry) : null;
            }
            document.getElementById("disagreementStatus").textContent =
                position < 0 ? cases.length + " indexed disagreements" :
                    "Disagreement " + (position + 1) + " of " + cases.length;
            nav.hidden = false;
        } catch { /* Passage reading works if the optional index is unavailable. */ }
    }
    const reviewed = {كتب: "ktb", علم: "alm", عين: "ayn"};
    const explanations = {
        each_one: "The following word means “one”; the cue favors the distributive reading.",
        name_after_ibn_abi: "The preceding patronymic supports a proper-name reading.",
    };
    function render(panel, work, token, data) {
        const details = document.createElement("details");
        const heading = document.createElement("summary");
        heading.textContent = "Evidence and citation";
        details.append(heading);
        const line = text => {
            const p = document.createElement("p");
            p.textContent = text;
            details.append(p);
        };
        line(work.source_version);
        const location = [token.page_marker, token.source_line ? "source line " + token.source_line : null].filter(Boolean);
        if (location.length) line(location.join(" · "));
        const url = new URL(locationHref());
        for (const [key, value] of [["work", work.id], ["passage", token.passage_index], ["token", token.id]]) url.searchParams.set(key, value);
        const link = document.createElement("a");
        link.href = url.href;
        link.textContent = "Permalink to this word";
        details.append(link);
        const rules = new Set(data.suggestions.map(choice => choice.rule).filter(Boolean));
        for (const rule of rules) line(explanations[rule] || "Recorded contextual cue: " + rule);
        const groups = [data.form || data.preference, ...data.suggestions];
        const shown = new Set();
        for (const reading of groups) {
            if (!reading) continue;
            const tags = reading.pos?.split("@") || [];
            const lemmas = reading.lemma?.split("@") || [];
            const roots = reading.root?.split("@") || [];
            const stem = tags.length > 1 ? window.aawPublicPos?.mainSegment(lemmas, roots, tags) : reading;
            const root = stem?.root;
            if (!root || shown.has(root) || !Object.hasOwn(reviewed, root)) continue;
            shown.add(root);
            const example = document.createElement("a");
            example.href = "./dictionary.html#" + reviewed[root];
            example.textContent = "Reviewed example for root " + root;
            const p = document.createElement("p");
            p.append(example);
            details.append(p);
        }
        panel.append(details);
    }
    const locationHref = () => window.location.origin + window.location.pathname;
    window.aawEvidence = {navigation, render};
})();
