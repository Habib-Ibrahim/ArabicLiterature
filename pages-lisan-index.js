"use strict";
(() => {
    const form = document.getElementById("lisan-search");
    const query = document.getElementById("lisan-query");
    const status = document.getElementById("lisan-status");
    const results = document.getElementById("lisan-results");
    let catalogue;
    let sequence = 0;
    const key = value => value.normalize("NFC").replace(/[\u0640\u064B-\u065F\u0670]/g, "")
        .replace(/[أإآٱ]/g, "ا").replace(/ى/g, "ي").trim();

    async function read() {
        if (!catalogue) {
            catalogue = fetch("./lisan-root-index.json.gz").then(async response => {
                if (!response.ok) throw Error("Lisān index unavailable");
                const bytes = new Uint8Array(await response.arrayBuffer());
                if (bytes[0] !== 31 || bytes[1] !== 139) return JSON.parse(new TextDecoder().decode(bytes));
                return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream("gzip"))).json();
            }).catch(error => { catalogue = undefined; throw error; });
        }
        return catalogue;
    }

    async function search() {
        const request = ++sequence;
        const term = key(query.value);
        results.replaceChildren();
        if (!term) {
            status.textContent = "أدخل مادّة أو جذراً، مثل كتب أو عين.";
            return;
        }
        status.textContent = "جارٍ البحث…";
        try {
            const data = await read();
            if (request !== sequence) return;
            const exact = [], partial = [];
            for (const entry of data.entries) {
                const title = key(entry[0]);
                if (title === term) exact.push(entry);
                else if (title.includes(term)) partial.push(entry);
            }
            const matches = exact.concat(partial);
            status.textContent = matches.length > 50
                ? "عدد النتائج: " + matches.length + "؛ يعرض الفهرس أول ٥٠ نتيجة."
                : "عدد النتائج: " + matches.length;
            for (const [title, sourceLine, passage, marker, opening] of matches.slice(0, 50)) {
                const row = document.createElement("li"), heading = document.createElement("strong");
                heading.textContent = title;
                row.append(heading);
                if (opening) row.append(" — ", opening);
                const citation = document.createElement("small");
                citation.textContent = "السطر " + sourceLine + (marker ? " · " + marker : "");
                row.append(citation);
                if (passage !== null) {
                    const link = document.createElement("a");
                    link.href = "./?work=" + encodeURIComponent(data.work_id) + "&passage=" + passage;
                    link.textContent = "اقرأ المادة في لسان العرب";
                    row.append(link);
                }
                results.append(row);
            }
        } catch {
            if (request === sequence) status.textContent = "تعذّر تحميل فهرس لسان العرب.";
        }
    }

    form.addEventListener("submit", event => { event.preventDefault(); search(); });
    const root = new URLSearchParams(location.search).get("root");
    if (root) { query.value = root; search(); }
})();

