# L90.1–L99.1 · Ten works after المعارف

[Open the Arabic audit](https://habib-ibrahim.github.io/ArabicLiterature/audit90.html) · [Studies](https://habib-ibrahim.github.io/ArabicLiterature/audit90.html?view=cases) · [Reader](https://habib-ibrahim.github.io/ArabicLiterature/)

The audit follows catalogue order. All 2,024,231 word positions were screened against their pinned OpenITI versions and the phase 1 v4 candidate data with L02.24 applied. The audit preserves the text, original numbering, selected analyses and 6,245 protected readings. It is a provisional layer for review against the digital texts. No print or manuscript collation is claimed.

| Release | Work | Positions | Initial gaps | Proposed fills | Still open | Studies | Individual readings |
|---|---|---:|---:|---:|---:|---:|---:|
| L90.1 | رسالة الخط والقلم | 2,147 | 62 | 61 | 1 | 26 | 85 |
| L91.1 | الشعر والشعراء | 87,409 | 3,482 | 1,932 | 1,550 | 20 | 77 |
| L92.1 | تأويل مختلف الحديث | 60,822 | 525 | 347 | 178 | 20 | 75 |
| L93.1 | تأويل مشكل القرآن | 56,851 | 671 | 458 | 213 | 20 | 77 |
| L94.1 | المعرفة والتاريخ | 309,825 | 5,221 | 4,153 | 1,068 | 20 | 69 |
| L95.1 | مشيخة يعقوب بن سفيان الفسوي | 15,778 | 268 | 221 | 47 | 22 | 82 |
| L96.1 | جمل من أنساب الأشراف | 1,097,595 | 30,328 | 23,644 | 6,684 | 50 | 210 |
| L97.1 | فتوح البلدان | 115,552 | 3,786 | 2,531 | 1,255 | 32 | 141 |
| L98.1 | التاريخ الكبير لابن أبي خيثمة، السفران الثاني والثالث | 272,788 | 5,258 | 4,411 | 847 | 23 | 84 |
| L99.1 | العلل الصغير | 5,464 | 49 | 49 | 0 | 20 | 77 |
| Total | | 2,024,231 | 49,650 | 37,807 | 11,843 | 253 | 977 |

## Reading the results

The 253 studies group 977 individually discussed positions. These give 497 proposed revisions, 317 proposed fills, 150 confirmations and 13 deferrals. Six deferrals are gaps and seven have an earlier reading. The 158 distinct Lisān paragraphs have been checked against the pinned reader blocks.

- Ibn Qutayba distinguishes forms of the seal in الخيتام and الخاتيام. The study keeps the forms and their separate verse examples together.
- In أنساب الأشراف, the narrative about a measure called القباع occurs with competing identifications. The analysis retains that disagreement.
- In فتوح البلدان, the two explanations for the disliked dirhams give different reasons for the objection. The shared label alone cannot settle the dispute.
- In العلل الصغير, the paired exceptions at the beginning help identify the antecedent of the dual expression later in the passage.

The automatic layer contributes another 37,490 fills and 123,066 revisions. The combined 173,370 register rows also include 11,837 unresolved gaps without an individual study. Counts measure coverage and proposed actions. No accuracy percentage is inferred. Counts for an entire work in the review table include all deferrals under معلّق, while the open column above counts only gaps.

Rules use up to two adjacent words on each side within passage and strong punctuation boundaries, with cuts at source headings and the edges of indexed Qurʾanic matches. Existing selections within matched spans do not receive automatic revisions. Explicit name and kinship patterns, reporting verbs and abbreviations can be ambiguous. A possible expansion of ثنا or نا is recorded only in the analysis. The lexical supplement and Lisān comparisons apply to gaps. A spelling match can cross senses and parts of speech. Some roots of names and loans serve as lookup keys. An unlisted reading has no new assessment in this layer.

## Comparison tools

- The source view preserves 6,633 unnumbered OpenITI lines with their original symbols, including 3,810 rows classified as notices about people, poets or events. These labels describe markup and are not counts of distinct people. The lines do not add words to the reader.
- The Qurʾanic index includes 1,633 runs, of which 60 have multiple locations. It uses exact consecutive reader words, at least six within one work passage and one sura. Starting at the first qualifying word, keep the longest run and all ties, then resume after that run. Repeated wording can also occur without an intentional quotation.
- The 657 selected parallels span 141 pairs. The search compared the ten works with each other and with 17 earlier works. Exact 12-word seeds stop at source headings. The first occurrence of a seed in the left work is indexed. The search extends matches to the right, removes overlaps on either side within a pair and keeps up to twelve per current pair or five per earlier pair. These selections establish shared wording only.

## Files and validation

`manifest.json` records work IDs, versions, original paths, source digests, candidate hashes, previous works and comparison inputs. The reader packs store individual decisions, local contexts and source anchors. Positions and source lines are one-based. Reader paragraph indices are zero-based. `studies.csv` lists individual decisions. `studies.json.gz` groups them into articles. `register.csv.gz` includes the automatic and open rows. The comparison files power the three parallel and source views. Browser decisions stay on the user's device and can be exported.

Use Python 3.10 or later with assertions enabled in this directory.

```sh
python verify.py
python verify.py --corpus
python propose.py
```

The first command checks the package in its site layout. The second requires the repository's reader data, earlier manifests, native candidate packs and L02.24 patch. It also checks the words in both sides of each parallel. The last replays the automatic proposals from the frozen lexical inputs, source cuts, matched spans and individual study exclusions. A full checkout must include the actual data files.

Optional checks use `python verify.py --sources DIR` with the exact upstream bytes named `1.txt` through `10.txt` and the numbered Mushaf named `mu.txt`. Use `python verify.py --dictionary DIR` with the Lisān reader block directory specified by the repository, commit and ID in the manifest.

OpenITI · CC BY-NC-SA 4.0. The edition-specific metadata and attribution links are preserved in the manifest.
