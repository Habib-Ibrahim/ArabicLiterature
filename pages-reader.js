/* Static adapter included only in Pages exports. */
"use strict";
(() => {
    let catalogue, approved, overview;
    const chunks = new Map();
    const load = async url => {
        const response = await fetch(url);
        if (!response.ok) throw Error("Reader file unavailable: " + response.status);
        return response.json();
    };
    const loadGzip = async url => {
        const response = await fetch(url);
        if (!response.ok) throw Error("Passage unavailable: " + response.status);
        const bytes = new Uint8Array(await response.arrayBuffer());
        if (bytes[0] !== 31 || bytes[1] !== 139) return JSON.parse(new TextDecoder().decode(bytes));
        const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"));
        return new Response(stream).json();
    };
    const index = () => catalogue ??= load("./catalogue.json");
    const corrections = () => approved ??= load("./approved-corrections.json").then(rows => {
        const byToken = new Map();
        for (const row of rows) {
            if (!byToken.has(row.token_id)) byToken.set(row.token_id, []);
            byToken.get(row.token_id).push(row);
        }
        return byToken;
    });

    async function read(path) {
        const {searchParams: query, pathname: route} = new URL(path, location.origin);
        const config = await index();
        if (route === "/api/works") {
            const needle = (query.get("query") || "").normalize("NFC").toLowerCase();
            const century = query.get("century"), genre = query.get("genre");
            const matching = config.works.filter(work =>
                (!century || String(work.century_ah) === century) &&
                (!genre || work.genre === genre) &&
                (!needle || (work.title + " " + work.author + " " + work.source_version)
                    .normalize("NFC").toLowerCase().includes(needle)));
            const offset = Number(query.get("offset") || 0), limit = Number(query.get("limit") || 50);
            // Keep the overview independent of the current search and page.
            overview ??= {
                works: config.works.length,
                passages: config.works.reduce((sum, w) => sum + w.passage_count, 0),
                tokens: config.works.reduce((sum, w) => sum + w.token_count, 0),
                centuries: [...new Set(config.works.map(w => w.century_ah).filter(Boolean))].sort((a,b) => a-b)
            };
            return {works: matching.slice(offset, offset + limit), total: matching.length, overview,
                genres: [...new Set(config.works.map(work => work.genre).filter(Boolean))].sort(),
                analysis_published: config.include_analysis};
        }
        if (route !== "/api/passages") throw Error("Unsupported static reader route");
        const work = config.works.find(entry => entry.id === query.get("work"));
        if (!work) throw Error("Work is not in this release");
        const start = Number(query.get("start") || 0), limit = Number(query.get("limit") || 8);
        if (!Number.isSafeInteger(start) || start < 0 || !Number.isSafeInteger(limit) || limit < 1 || limit > 32) {
            throw Error("Invalid passage range");
        }
        const end = Math.min(start + limit, work.passage_count), data = [];
        for (let cursor = Math.floor(start / config.chunk_size) * config.chunk_size; cursor < end; cursor += config.chunk_size) {
            const path = work.id + "/" + cursor + ".json";
            if (!chunks.has(path)) {
                if (chunks.size >= 24) chunks.delete(chunks.keys().next().value);
                const range = work.passage_routes.find(([first, last]) => first <= cursor && cursor <= last);
                if (!range) throw Error("No site assigned to this passage");
                const url = new URL(path + ".gz", new URL(range[2], document.baseURI));
                const pending = loadGzip(url).catch(error => { chunks.delete(path); throw error; });
                chunks.set(path, pending);
            }
            data.push(...await chunks.get(path));
        }
        const edits = await corrections();
        const items = data.filter(row => row.passage.index >= start && row.passage.index < end).map(row => ({
            passage: row.passage,
            tokens: row.tokens.map(([ordinal,surface,lemma,root,pos,status,analysis_scope]) => {
                const id = work.id + ".w" + String(ordinal).padStart(8, "0");
                const token = {id, surface, lemma, root, pos, status: status || "source_text",
                    analysis_scope, passage_index: row.passage.index, page_marker: row.passage.page_marker,
                    source_line: row.passage.source_line, analysis_published: config.include_analysis};
                token.approved_corrections = (edits.get(id) || []).filter(edit =>
                    edit.source_version === work.source_version && edit.source_sha256 === work.source_sha256 &&
                    edit.surface === surface && ["lemma","root","pos"].includes(edit.field) &&
                    edit.original === token[edit.field]);
                return token;
            }),
        }));
        return {work, items, passage_count: work.passage_count, next_start: end < work.passage_count ? end : null,
            analysis_published: config.include_analysis};
    }

    async function issue(work, token, field, proposed, reason) {
        const {issues_repo: repo} = await index();
        if (!work || !/^[\w.-]+\/[\w.-]+$/.test(repo)) throw Error("GitHub issue repository unavailable");
        const permalink = new URL(location.pathname, location.origin);
        permalink.searchParams.set("work", work.id);
        if (token) {
            permalink.searchParams.set("passage", token.passage_index);
            permalink.searchParams.set("token", token.id);
        }
        const source = {source_version: work.source_version, source_sha256: work.source_sha256,
            token_id: token?.id ?? null, surface: token?.surface ?? null, field,
            original: token && ["lemma","root","pos"].includes(field) ? token[field] ?? null : null};
        if (token?.publicAnalysis) {
            const review = token.publicAnalysis;
            source.original = (review.form || review.preference)?.[field] ?? null;
            source.predictions_sha256 = review.predictionBundle;
            source.form_reading = review.form;
            source.form_preference = review.preference;
            source.context_state = review.contextState;
            source.contextual_suggestions = review.suggestions;
            source.heuristic_suggestion = review.heuristic;
            if (review.phase1) {
                source.analysis_version = review.phase1.version || "4.0-phase1";
                source.phase1_context_state = review.phase1.state;
                source.phase1_reading = review.phase1.reading || null;
                if (review.phase1.patch) source.phase1_patch = review.phase1.patch;
            }
        }
        if (token?.publicNativePair) {
            const pair = token.publicNativePair;
            source.native_pair_sha256 = pair.sha;
            const decode = row => row ? {lemma: row[0], root: row[1], pos: row[2]} : null;
            source.native_form_reading = decode(pair.form);
            source.native_contextual_reading = decode(pair.contextual);
        }
        if (field === "analysis") {
            const choice = token?.publicCandidate;
            if (!choice || choice.value !== proposed) throw Error("Choose an analysis from the candidate list again.");
            source.selected_candidate = choice.reading;
            source.candidate_source = choice.source;
            source.candidate_bundle_sha256 = choice.sha256;
            if (choice.version === "4.0-phase1") {
                source.candidate_version = choice.version;
                source.original = token.publicAnalysis?.phase1?.reading || null;
                source.review_kind = "scholarly-selection-from-native-v4-alternatives";
            }
        }
        if (field === "analysis_review") {
            const choice = token?.publicScholarlyReading;
            if (!choice || choice.value !== proposed) throw Error("Choose or enter a corrected reading again.");
            const reading = choice.reading;
            if (!reading || !["lemma","root","pos"].every(k => typeof reading[k] === "string") ||
                !reading.lemma || !reading.pos || JSON.stringify(reading) !== proposed)
                throw Error("Corrected reading is incomplete.");
            const review = token.publicAnalysis;
            source.original = review?.phase1?.reading || review?.form || review?.preference || null;
            source.corrected_reading = reading;
            source.review_origin = choice.source;
            source.review_kind = "scholarly-proposal-not-native-candidate-claim";
        }
        const draft = new URL("https://github.com/" + repo + "/issues/new");
        draft.searchParams.set("title", "Correction (" + field + "): " + (token?.surface || work.title));
        const tick = String.fromCharCode(96);
        const fence = tick.repeat(3);
        const metadata = JSON.stringify(source, null, 2).replaceAll(tick, "\\u0060");
        draft.searchParams.set("body", permalink.href + "\n\n" + fence + "json\n" + metadata +
            "\n" + fence + "\n\nProposed change\n" + proposed + "\n\nEvidence\n" + reason);
        location.assign(draft);
    }
    window.aawPages = {read, issue};
})();
