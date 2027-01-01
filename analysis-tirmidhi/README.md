# L100.1 · الجامع الصحيح سنن الترمذي

[Arabic audit](https://habib-ibrahim.github.io/ArabicLiterature/tirmidhi.html) · [Report number index](https://habib-ibrahim.github.io/ArabicLiterature/tirmidhi.html?view=reports) · [Individual studies](https://habib-ibrahim.github.io/ArabicLiterature/tirmidhi.html?view=cases) · [Register](https://habib-ibrahim.github.io/ArabicLiterature/tirmidhi.html?work=1)

This provisional layer covers the digital text 0279Tirmidhi.Sunan.JK000140-ara1.completed. All 367,431 positions were checked in order against OpenITI, the phase 1 v4 candidates and the L02.24 overlay. The source text, identifiers, published selections and 1,177 protected readings remain unchanged. No print or manuscript collation is claimed.

## Coverage

| Measure | Count |
|---|---:|
| Positions with multiple native candidates | 340,891 |
| Empty candidate sets | 4,817 |
| Proposed fills | 4,243 |
| Gaps still open | 574 |
| Proposed revisions of existing readings | 37,213 |
| Confirmations | 109 |
| Earlier readings deferred for further study | 1 |
| Distinct positions in the review register | 42,140 |

The 135 articles discuss 602 positions. These include 308 revisions, 181 fills, 109 confirmations and 4 deferrals. The comparisons cite 153 distinct Lisān paragraphs checked against pinned reader blocks.

The register also includes 40,967 automatic suggestions and 571 further unresolved gaps. These figures measure screening and proposal volume. They do not measure accuracy.

## Examples and scope

- The selected reading of حسن is often the noun حُسْن. In حديث حسن the adjective حَسَن is proposed. The index distinguishes the exact sequences حديث حسن صحيح, حديث حسن غريب and longer formulae, including differences of order.
- [The order of عبد الله and عبيد الله](https://habib-ibrahim.github.io/ArabicLiterature/tirmidhi.html?view=cases&work=1&no=65) and [three transmitters called أبو سنان](https://habib-ibrahim.github.io/ArabicLiterature/tirmidhi.html?view=cases&work=1&no=88) illustrate why the same spelling cannot identify a transmitter on its own.
- The letter ح appears at 34 indexed transitions between transmission chains across 32 entries. The index displays the adjoining words and preserves the single-letter spelling. It is not expanded into a new source token.

Source lines and word positions start at 1. Reader paragraphs start at 0. The source index preserves 50 top-level headings, 2,220 second-level headings and 3,976 third-level numbered headings, including those without Arabic words. The additional headings and their 15,188 Arabic words remain outside the word count.

The report index counts numbered headings. Each row extends from the first word after the heading up to the next heading at any level. Material outside those bounds remains available in the reader and the audit. Rows have separate sequence numbers and source line links. There are 3,954 distinct source numbers. Twenty numbers recur, with 2953 and 3799 each appearing three times. The numbers 458 and 2498 are absent from this sequence. A numbering gap by itself cannot establish missing text.

Expressions are counted by occurrence in these intervals. A phrase beginning with حديث consumes the consecutive words in the term list in reports.py. The interface filters entries containing a phrase, so the number of entries may differ from the number of occurrences. The report search covers numbers, headings, the first 18 words and the indexed expressions with local context. An expression can refer to an alternative transmission or quote another speaker. No authenticity ruling is assigned.

## How to verify

Run Python 3.10+ with assertions enabled in this directory.

```sh
python verify.py
python verify.py --corpus
python propose.py
```

The first command checks the package in the site layout. The second requires a checkout with the reader corpus, earlier manifests, native candidate packs and the L02.24 patch. It also reproduces the numbered index and verifies both sides of the selected parallels. The third replays the automatic proposals from the frozen lexical inputs, individual exclusions and source boundaries.

The automatic rules use at most two words on either side within the reader passage and strong punctuation, source heading and Qurʾanic match boundaries. The lexical supplement and Lisān comparisons apply to gaps. For the automatic comparison, lexical evidence was restricted to forms available in the three earlier frozen lookup tables listed under `lexSources` in the manifest. The individual study references use the 99 pinned dictionary blocks. Neither name patterns nor identical spellings settle identity or sense. Roots for loans and proper names can function as lookup keys. Existing selections within indexed Qurʾanic passages receive no automatic revision.

The 437 Qurʾanic passages include 12 with multiple matching locations. Exact runs contain at least six consecutive reader words within a single paragraph and one sura. At the first qualifying start, keep the longest run and all ties, then resume after it. Use `python verify.py --sources DIR` with pinned OpenITI files named `1.txt` and `mu.txt` to reproduce them. For the Lisān comparisons use `python verify.py --dictionary DIR` with the reader block directory specified by repository, commit and ID in manifest.json.

The 605 selected parallels cover 23 earlier works among 27 compared, including 25 passages shared with العلل الصغير. Exact twelve-word seeds stop at source headings. Index the first occurrence of each seed in the present work, extend to the right, and retain long non-overlapping pairs. The cap per earlier work is 100 for comparison IDs 108, 122, 123, 126 and 127 and 18 for the remainder. Shared wording alone establishes neither dependence nor direction.

The manifest records attribution, versions, original paths and checksums. The register, studies, reports and Qurʾanic references are available as CSV or compressed CSV. Browser decisions are local and exportable.

OpenITI · CC BY-NC-SA 4.0
