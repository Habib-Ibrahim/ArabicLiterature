# L85.1 · الاختلاف في اللفظ والرد على الجهمية والمشبهة لابن قتيبة

[Arabic review](https://habib-ibrahim.github.io/ArabicLiterature/ikhtilaf.html) · [Speakers and arguments](https://habib-ibrahim.github.io/ArabicLiterature/ikhtilaf.html?view=voices) · [Individual readings](studies.csv) · [Speakers](voices.csv) · [Muṣḥaf comparison](alignment.csv.gz) · [Register](register.csv.gz) · [Manifest](manifest.json)

The pinned OpenITI text names ʿUmar ibn Maḥmūd Abū ʿUmar as editor and Dār al-Rāya as publisher of the first edition (1412 AH / 1991). The audit matches all 7,941 positions in 251 reader passages against that digital source and the v4 phase 1 selection with L02.24 applied. Page markers cover pp. 17–68. No print images were collated. The original words, identifiers, candidate pools, selection and 83 earlier corrections remain intact.

## Reading the evidence

The 94 studies cover 401 individual positions. These include all 58 positions with empty candidate pools and the occurrences of لفظ, الألفاظ and قراءة with attached particles or pronouns. The reader shows the source passage, the selected and proposed triples and the reason for each decision. All proposals await review.

| Decision | Contextual reading | Automatic suggestion | Total |
|---|---:|---:|---:|
| Supply a missing analysis | 53 | 0 | 53 |
| Revise the selection | 166 | 40 | 206 |
| Retain the selection | 165 | 0 | 165 |
| Defer a decision | 17 | 0 | 17 |
| Total | 401 | 40 | 441 |

Five empty positions remain open, at 1655 ذرأت, 2569 حصيبا, 3251 فحعلناها, 4757 يكرسيء and 4767 ويكرسيء. Twelve further decisions are deferred with the selected analysis intact. In 109 of the 166 individual revisions the proposed triple occurs in the native pool. The other 57 merit attention for candidate generation. Across the whole book 7,468 positions have multiple candidates. This targeted sample cannot estimate an error rate for the book.

## The closing argument

The [speaker sequence](voices.csv) segments positions 5998–7941 into 79 consecutive units. Speaker and role labels are editorial. They distinguish attributed reports, hypothetical objections, examples, argument and rejoinder. An embedded quotation can remain inside a unit. Follow the source links to assess proposed boundaries.

- At [6356–6393](https://habib-ibrahim.github.io/ArabicLiterature/ikhtilaf.html?view=voices&at=6378) the author rejects the attribution to Aḥmad before quoting the report.
- At [7492 and 7498](https://habib-ibrahim.github.io/ArabicLiterature/ikhtilaf.html?view=cases&at=7492) the same surface لفظ first denotes a noun in the construct state, then a past tense verb.
- At [7831–7832](https://habib-ibrahim.github.io/ArabicLiterature/ikhtilaf.html?view=voices&at=7832) the answer قال مخلوق belongs to the interlocutor. The quotation at 7846–7852 matches the end of Q 9:14. The [verse attributed to Diʿbil](https://habib-ibrahim.github.io/ArabicLiterature/ikhtilaf.html?view=cases&at=7885) repeats six words, then has مؤمنينا in rhyme. The final alif is retained.

## Source comparisons

All 107 brace-delimited passages (616 words) were compared with the ordered words of the 6,236 verses in the project Muṣḥaf. The search compares consecutive words in a single sura and preserves letters, hamza and attached particles. It uses unvocalized tokens. One extract at 1952–1979 crosses a reader paragraph boundary. There are 85 unique exact matches, 12 with multiple possible locations and [10 annotated differences](differences.txt). The unbracketed poetic reprise falls outside the 107. A match provides a comparison, without automatic transfer of a Muṣḥaf selection.

The 42 studies drawing on Lisān al-ʿArab link to 31 distinct dictionary passages. The [parallel passages](https://habib-ibrahim.github.io/ArabicLiterature/ikhtilaf.html?view=pairs) include five exact runs from five of fifteen comparison works. The threshold is twelve consecutive tokens with no intervening heading. Longer overlapping runs take precedence within a pair. Three runs contain Qurʾānic quotations. The other two link the Uthmān verse and gloss to Gharīb al-Qurʾān at 3717 and the shepherd's verse to Gharīb al-ḥadīth at 59212. Shared wording alone does not establish a direction of borrowing.

## Verification

Run the following commands at the repository root with Python 3.10 or later.

```sh
python analysis-lafz/verify.py
python analysis-lafz/verify.py --corpus
python analysis-lafz/propose.py
```

For full independent alignment add `--source /path/to/ikhtilaf` and `--mushaf /path/to/mushaf` to the corpus check, using the exact files linked below. The optional `--lisan` directory contains the dictionary reader blocks named by first passage index in the manifest, with a `.json.gz` suffix. The checker verifies their Git blob IDs. Proposal replay uses earlier project rules and the fixed set of individual reviews. It excludes protected positions and every token inside braces.

The manifest records the source versions and hashes. Reader JSON checksums apply after decompression, and the candidate checksum applies to the compressed file. The register gives token ID, ordinal, surface, old and proposed triples, decision, evidence, candidate status, note, source line and paragraph. The guide indexes 21 source headings and 413 occurrences of selected spellings. Reviewer decisions stay in local browser storage and can be exported as JSON.

OpenITI · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) · [Ikhtilāf fī al-lafẓ](https://github.com/OpenITI/0300AH/blob/fd63638f690c1989966d9cc7612145fca19d878b/data/0276IbnQutaybaDinawari/0276IbnQutaybaDinawari.IkhtilafFiLafz/0276IbnQutaybaDinawari.IkhtilafFiLafz.Shamela0026460-ara1.mARkdown) · [Muṣḥaf](https://github.com/OpenITI/0025AH/blob/05bfb1cad632ff98d62c925c6a28c0e3b4e67a64/data/0001Quran/0001Quran.Mushaf/0001Quran.Mushaf.QuranAnalysis001-ara1.mARkdown)
