# Lisān al-ʿArab · L03.42

[Reader](https://habib-ibrahim.github.io/ArabicLiterature/lisan-342.html) · [Targeted notes](https://habib-ibrahim.github.io/ArabicLiterature/lisan-342.html?view=targeted) · [Word boundaries and pronunciation](https://habib-ibrahim.github.io/ArabicLiterature/lisan-342.html?view=span) · [Open positions in the batch](https://habib-ibrahim.github.io/ArabicLiterature/lisan-342.html?view=hold) · [Counts](summary.json)

This pass covers all **10,000 open positions in 8,064 spellings** in the [L03.41 queue](../L03.41/next-queue.csv.gz). It adds **1,581 provisional analyses** in 1,282 spellings. At 1,248 spellings, all occurrences in this batch have a proposal. Each position retains its spelling, Arabic note, earlier explanation, source link and link to the previous audit.

| Scope | Positions | Proposed | Open |
|---|---:|---:|---:|
| [First 100 spellings](priority-review.csv.gz), targeted | 164 | 101 | 63 |
| Other targeted occurrences | 213 | 164 | 49 |
| Other positions screened by rule | 9,623 | 1,316 | 8,307 |
| Batch | 10,000 | 1,581 | 8,419 |
| [Outside this batch](outside.csv.gz), carried forward | 2,761 | 0 | 2,761 |
| All previously open positions | 12,761 | 1,581 | 11,180 |

**176,042 of the 187,222 original gaps (94.03%)** now have a proposal. The 135 earlier revisions outside those gaps bring the total number of selections to 176,177. The [active list](active-holds.csv.gz) records 11,180 open positions in 9,577 spellings and links each to its latest review. All selections remain provisional. The reader shows these analyses separately. The source text, AAW2 v4 analysis and Muṣḥaf ledger remain unchanged.

## How to read the decisions

The automated screen covered the whole batch. **377 positions** received targeted contextual notes, including 265 proposals and 112 holds. A note can cover repeated instances of the same example. The other **1,316 proposals** are machine-assisted. In 1,115 cases an earlier provisional analysis supplies a comparison. These include 315 definite forms, 230 number or ending comparisons, 178 forms with suffixes, 121 verbal matches, 121 other nominal matches, 107 same-entry comparisons and 43 names or related forms. A further 201 proposals compare verbal patterns with the head of the entry. The lemma field remains unvocalized in 1,447 proposals.

The [24 reasons for review](hold-groups.csv) partition the 8,419 holds in this batch. Other evidence flags can overlap. Notes on the 8,307 holds outside the targeted subset describe the results of screening. All [132 bracketed positions](brackets.csv.gz) remain open. The same spelling immediately precedes 78, follows 7 and is absent on both sides for 47.

## Examples

- [عثعث](https://habib-ibrahim.github.io/ArabicLiterature/lisan-342.html?rank=3576) denotes difficult sandy terrain in one explanation. In وبالمدينة جبل يقال له عثعث the same spelling names a mountain at Medina.
- [أسقبا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-342.html?rank=14403) occurs twice in the passage that specifies فعل ماض لا نعت لفحل. Both proposals use أَسْقَبَ under سقب.
- [فتستد](https://habib-ibrahim.github.io/ArabicLiterature/lisan-342.html?rank=14399) is read under سدد as form VIII in both instances. The entry distinguishes انسدّ from استدّ.
- [وثهلان](https://habib-ibrahim.github.io/ArabicLiterature/lisan-342.html?token=1865156) receives a place-name proposal on the evidence of وثهلان أيضا موضع بالبادية. An earlier personal-name analysis would obscure this identification.
- [غلاميبيك](https://habib-ibrahim.github.io/ArabicLiterature/lisan-342.html?rank=13544) represents connected pronunciation. The note shows غلامي أبيك to clarify the construction. The written example remains intact and open.
- [المحتظر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-342.html?token=754894) remains open because the passage discusses both agent and passive readings. The [reference review](reference-review.csv) preserves 24 earlier cases including three direct parallels, all three open.

## Comparison evidence

- The [34 annotated spans](source-spans.csv) preserve the words from the source alongside a possible reading. They include 11 divisions, 6 joins and 8 representations of connected speech. Five positions have proposals and 29 remain open. The separate [boundary search](boundaries.csv) found 18 comparisons with a shared neighbor.
- [Context clues](contexts.csv.gz) link 2,933 positions to a possible gloss, number form, variant, vocalization or paragraph opening. In 1,174 cases the heading is the same. The search compares spellings after limited removal of affixes and keeps one match, preferring the same entry and explicit clues. The reader lets the editor check each comparison at its source.
- [Earlier analyses](earlier-forms.csv.gz) are linked at 2,731 positions. These include 1,115 proposals based on earlier forms, 37 targeted proposals and 14 proposals based on verbal patterns. The remaining 1,565 positions are open. The [concordance](concordance.csv.gz) and [entry openings](openings.csv.gz) provide further comparisons.
- [All 952 two-sided comparisons](all-matches.csv.gz) concern 512 positions. The search omits the central word and matches at least two words on either side in a different paragraph. Among the first matches, 270 have the same central spelling and 242 differ. There are several matches for 122 positions. Ties in total words shared are settled by the shorter flank, a preference for a different entry, then the earliest occurrence.
- [Edge comparisons](edge-matches.csv.gz) retain one match at 803 positions with at least five words shared in total and fewer than two on one side. Repeated quotations can be dependent. No comparison licenses a global replacement.

## Reproduction

Use Python 3.14 in this directory and fresh output paths. The first command verifies the release and produces ten overlapping CSV exports and a standalone reader. Rebuilding requires the 41 earlier releases, [source and annotation packs](../L03.1/README.md#sources), the L02.24 lexical CSV and [reader packs](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff). The rebuild uses the [frozen analysis decisions](decisions.csv.gz) and source links as inputs.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.42.html
python collect.py .. source.mARkdown path/to/ArabicLiterature path/to/Lexical-77796.csv source-tables
python publish.py source-tables .. rebuilt
python verify.py --rebuilt rebuilt
python witness.py .. source.mARkdown path/to/data/openiti_360f74a2cb9aafbf822916ff
```

The census checks the 258 base annotation packs, earlier decisions and spelling order. The witness check compares the 4,128 [reader pack hashes](text-packs.csv), 132,076 passages and 2,908,903 token numbers and spellings with the source. Concatenate the six lookup parts in numeric order before gzip decompression. The web client verifies the uncompressed digest.

## Following queue

The [next queue](next-queue.csv.gz) contains 10,000 open positions in 8,412 spellings. It starts with the 2,761 positions outside this batch, then prioritizes contextual evidence and reasons for review among the continuing holds. The [first 100 spellings](next-100.csv) cover 100 positions beginning with سرسور, خجأها and قفدته. The [frequency ranking](remaining-top-100.csv) covers the whole unresolved set without those priorities.

Ibn Manẓūr, Lisān al-ʿArab, OpenITI Shamela0001687. See [source and verse-reference credits](../L03.1/README.md#sources) and the [preceding commit](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/3cf1806c2db562ac499481d147ba456c38e801c4). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
