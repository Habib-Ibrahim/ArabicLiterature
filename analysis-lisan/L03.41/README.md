# Lisān al-ʿArab · L03.41

[Reader](https://habib-ibrahim.github.io/ArabicLiterature/lisan-341.html) · [Open positions](https://habib-ibrahim.github.io/ArabicLiterature/lisan-341.html?view=hold) · [All targeted notes](https://habib-ibrahim.github.io/ArabicLiterature/lisan-341.html?view=targeted) · [Counts](summary.json)

This pass rechecks **all 14,807 positions in 12,428 spellings** still open after [L03.40](../L03.40/). It adds **2,046 provisional analyses** across 1,682 spellings. **12,761 positions in 10,825 spellings** still require a decision. Every position has an Arabic note, its previous explanation, and links to the passage and earlier audit.

| Scope | Positions | Proposed | Still open |
|---|---:|---:|---:|
| Previous priority queue | 10,000 | 1,596 | 8,404 |
| Remaining positions | 4,807 | 450 | 4,357 |
| Total | 14,807 | 2,046 | 12,761 |

The audit now has a proposal for **174,461 of 187,222 original gaps (93.18%)**. Coverage measures the presence of a proposal. All proposals require editorial review. The 135 earlier revisions outside the gaps bring the total number of selections to 174,596. The source text, AAW2 v4 analysis and Muṣḥaf ledger remain unchanged. The reader displays the audit separately.

## How to read the decisions

The automated screen covered the entire set. A subset of **432 positions** has targeted contextual notes, with 278 proposals and 154 holds. This includes all 200 occurrences of the [first 100 spellings](priority-review.csv.gz) in the previous queue, with 148 proposals, and 232 further occurrences chosen for closer comparison. A note can apply to several citations of the same example.

The **1,768 further proposals** are machine-assisted. In 1,667 cases an earlier provisional analysis supplies a comparison. These include 732 repeated forms with vocalization withheld, 367 definite forms, 205 verbal forms, 193 nominal forms, 61 names or related forms, 60 forms with suffixes and 49 local parallels. The other 101 comprise 39 definite forms supported by the entry, 32 cited entry names after ترجمة and 30 quotations of foreign words. A quoted label can serve as a lookup key without establishing an Arabic root. Of the 2,046 proposals, 1,781 leave the lemma field unvocalized.

The [active list](active-holds.csv.gz) assigns each remaining position one main [reason for review](hold-groups.csv). Other evidence flags may overlap. The notes on the 12,607 holds outside the targeted subset describe the results of screening. All 132 bracketed positions remain open.

## Examples

- [وتين](https://habib-ibrahim.github.io/ArabicLiterature/lisan-341.html?rank=18759) occurs with the fruit in وتين الجميز and with the feminine dual demonstrative in the discussion of تان and تين. Each occurrence receives its own analysis.
- [أكيات](https://habib-ibrahim.github.io/ArabicLiterature/lisan-341.html?rank=4678) retains the final ت in the verse. The explanation in أنس explicitly connects the form to أكياس, supporting كَيِّس.
- [اليتتبع](https://habib-ibrahim.github.io/ArabicLiterature/lisan-341.html?rank=7413) is explained by الذي يتتبع in تبع. The proposed relative use of أل remains local to the quotation. The note records the alternative reading as a citation.
- [رزيدا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-341.html?token=5209) has a parallel with ر زيدا. The imperative and its object require a check of the word boundary before assigning an analysis to the undivided spelling.
- [المحتظر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-341.html?token=754894) remains open. The next paragraph explicitly distinguishes the agent and passive readings. The [reference review](reference-review.csv) preserves all 26 earlier cases, including three direct parallels.

## Comparison evidence

- [All 988 two-sided comparisons](all-matches.csv.gz) concern 541 positions. The search omits the central word and matches at least two words on either side in a different paragraph. Among the first matches, 290 have the same central spelling and 251 differ. There are several matches for 126 positions. Ties in total words shared are settled by the shorter flank, a preference for a different entry, then the earliest occurrence.
- [Edge comparisons](edge-matches.csv.gz) retain the best match for 923 positions with at least five shared words in total and fewer than two on one side. [Word boundaries](boundaries.csv) compare 21 joined forms of four or more letters with two words elsewhere and at least one shared neighbor. Three have proposals and 18 remain open. Such repetitions can derive from the same quotation.
- [Earlier analyses](earlier-forms.csv.gz) are linked at 2,851 positions. For 1,184 the comparison was insufficient for a proposal. [Concordance](concordance.csv.gz) and [entry openings](openings.csv.gz) supply further evidence. None of these matches authorizes a global replacement.

## Verification

Use Python 3.14 in this directory and fresh output paths. The first command verifies the release and produces eight overlapping CSV exports and a standalone reader. Rebuilding requires the 40 earlier releases, [source and annotation packs](../L03.1/README.md#sources), the L02.24 lexical CSV and [reader packs](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff). The rebuild uses the [frozen analysis decisions](decisions.csv.gz) and source links as inputs.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.41.html
python collect.py .. source.mARkdown path/to/ArabicLiterature path/to/Lexical-77796.csv source-tables
python publish.py source-tables .. rebuilt
python verify.py --rebuilt rebuilt
python witness.py .. source.mARkdown path/to/data/openiti_360f74a2cb9aafbf822916ff
```

The census checks the 258 base annotation packs, earlier decisions and spelling order. The witness check compares the 4,128 [reader pack hashes](text-packs.csv), 132,076 passages and 2,908,903 token numbers and spellings with the source. Concatenate the seven lookup parts in numeric order before gzip decompression. The web client verifies the uncompressed digest.

## Following queue

The [next queue](next-queue.csv.gz) contains 10,000 open positions in 8,064 spellings. It starts with possible divisions, variant forms and textual problems, then bracketed examples, verse references and competing analyses. Within each group, the most frequent spellings come first, with ties in source order. The [first 100 spellings](next-100.csv) cover 164 positions, starting with وخمسمئ، خظابظا and دهدرين. The [frequency ranking](remaining-top-100.csv) covers the whole unresolved set without those priorities.

Ibn Manẓūr, Lisān al-ʿArab, OpenITI Shamela0001687. See [source and verse-reference credits](../L03.1/README.md#sources) and the [preceding commit](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/8bdf221507e4fa31c87ef615a8284640b711e220). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

