# الجاحظ · فصل من كتاب التربيع والتدوير · L05.2

[Arabic reader](https://habib-ibrahim.github.io/ArabicLiterature/jahiz-502.html?view=new) · [For review](https://habib-ibrahim.github.io/ArabicLiterature/jahiz-502.html?view=priority) · [New records](new.csv) · [Cumulative register](review.csv) · [Earlier review](../L05.1/README.md)

رسائل الجاحظ، تحقيق عبد السلام محمد هارون، ج ٣، ص ٥٥–١٠٩، فصل من كتاب التربيع والتدوير.

## Second pass

This release adds 1,062 contextual reviews to the 453 in L05.1. Of 6,596 positions in this extract, 1,515 now have a review record and 5,081 await review. The earlier records, word IDs, source text and AAW2 v4 Phase I + L02.24 baseline are preserved. Proposals are separate from the base layer. A retained analysis records a contextual decision, never a personal sign-off by the reader.

| Main focus | New positions | Proposed revisions | Retained | Open |
| --- | ---: | ---: | ---: | ---: |
| [مِن، مَن، مَنَّ](man.csv) | 247 | 40 | 207 | 0 |
| [ما and compounds](ma.csv) | 178 | 160 | 18 | 0 |
| Particles and pronouns | 254 | 64 | 190 | 0 |
| الجدّ والمزاح and related passages | 123 | 95 | 28 | 0 |
| Elatives and words with the same spelling | 129 | 119 | 10 | 0 |
| Local syntax and lexical readings | 105 | 98 | 7 | 0 |
| العجب and related forms | 26 | 11 | 14 | 1 |
| **Total** | **1,062** | **587** | **474** | **1** |

Each position has a single primary focus. Revisions include grammatical disambiguation, vocalization, lemma, root and segmentation changes. For example, many uses of the general MA tag now have a specific syntactic analysis. The review count is not a count of misprints. The **للمراجعة** view collects 14 tentative judgments, one conjecture and one open analysis from this batch.

## Reading the evidence

- [p. 65](https://archive.org/download/2508091123FP/03_RasayilAljahiz.pdf#page=65) · **وفما** at 1236 agrees with the image. **وفيما** supplies a yāʾ by conjecture in parallel with في المصنوع and دون ما خُلّي. The conjecture is flagged separately.
- [p. 69, note 6](https://archive.org/download/2508091123FP/03_RasayilAljahiz.pdf#page=69) · At 1715 Hārūn explains **وأقما** as a form of **وأقمأ**. The lemma restores the hamza while the transcription retains the printed form.
- [p. 79](https://archive.org/download/2508091123FP/03_RasayilAljahiz.pdf#page=79) · In **جاد بالصفح ومَنَّ بالعفو** the second verb at 3056 has the root منن. The 247 new records together with five earlier records cover the 252 spellings matching من، ومن، فمن، لمن، ممن، كمن in the reader.
- [p. 96](https://archive.org/download/2508091123FP/03_RasayilAljahiz.pdf#page=96) · At 5071 **مُزاح** names the act. At 5074 **مَزَّاح** describes a habitual joker. Both belong to مزح. The vowel on the first noun is also used as a lexical convention where other occurrences lack full vocalization.
- [p. 97, note 3](https://archive.org/download/2508091123FP/03_RasayilAljahiz.pdf#page=97) · **إنْ تروني إلّا** has negative إنْ at 5135 and a verb of seeing at 5136. The editor discusses the spelling with one nūn.
- [p. 107](https://archive.org/download/2508091123FP/03_RasayilAljahiz.pdf#page=107) · The reader preserves **بأجملها** at 6325. The parallel with كلّها suggests totality. The lemma remains open.

## Data and checks

[OpenITI text at the audited revision](https://github.com/OpenITI/0275AH/blob/47dfd28db9e158c7101c7df1162d4dc99bb70303/data/0255Jahiz/0255Jahiz.TarbicWaTadwir/0255Jahiz.TarbicWaTadwir.Shamela0010428BK22-ara1.mARkdown) · [Hārūn, vol. 3](https://archive.org/download/2508091123FP/03_RasayilAljahiz.pdf#page=55) · [Sources](sources.json) · [Totals](summary.json) · [Checksums](SHA256SUMS)

The review uses concordances in context and targeted inspection of the printed pages and apparatus. The print and PDF page numbers coincide for this extract. The source remains in 239 passages including one trailing marker. The reader links to the scans. No scans are bundled.

`new.csv` contains only the additional decisions. In `review.csv`, filter `batch` to distinguish L05.1 from L05.2, and `role` for the subdivisions of مِن / مَن, ما and particles. The two concordance files cover the new records only. The entire register includes 933 revisions, 42 gap proposals, 534 retentions, two spans covering four IDs, one split and one open record. [Gap records](gaps.csv), [earlier gaps](older-gaps.csv), [لَمْ and لِمَ](lam.csv) and [reading and segmentation notes](textual-notes.csv) remain separately accessible.

The smaller `reader.json.gz` serves the corpus panel. The detailed `audit.json.gz` drives the Arabic review. Candidate matching uses the same [comparison categories](../L05.1/README.md) as the previous batch. Candidate agreement alone does not establish a reading. L05.1 keeps its own reading file. The new reader can import a matching JSON export, marking earlier notes with their release and preserving local decisions on conflicts. Choices remain local until exported.

Run `python verify.py` with Python 3.9 or newer. It checks hashes, word IDs, passage coverage, segmentation, both readers, the new subset and specific readings. When L05.1 is present alongside this folder, it compares every prior word and decision with the pinned file. Two unchanged older analyses at 4358 and 4430 retain raw POS codes outside the display glossary.

Arabic source and derived annotations shared under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) with attribution to OpenITI and the exact source identified above.
