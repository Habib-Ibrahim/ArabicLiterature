# Lisān al-ʿArab · L03.35

[Read the batch](https://habib-ibrahim.github.io/ArabicLiterature/lisan-335.html) · [Earlier holds with proposals](https://habib-ibrahim.github.io/ArabicLiterature/lisan-335.html?view=resolved) · [Compare other passages](https://habib-ibrahim.github.io/ArabicLiterature/lisan-335.html?view=entry) · [Summary](summary.json)

This release examines 20,000 distinct gaps. The reader shows the machine-assisted proposals in a separate layer. The underlying text, AAW2 v4, the L02.24 Muṣḥaf ledger and the preceding releases remain unchanged. The unit of comparison is the numbered occurrence of a word.

| Origin | Positions | Proposed | Open |
|---|---:|---:|---:|
| All L03.34 holds | 3,656 | 324 | 3,332 |
| New ranks 12,379–19,974 | 16,344 | 14,509 | 1,835 |
| Total | 20,000 | 14,833 | 5,167 |

The [published queue](../L03.34/next-queue.csv.gz) supplied 1,152 new spellings occurring three times and 6,444 occurring twice. With 1,481 returning spellings the batch covers 9,077. Of the original 187,222 gaps, 132,439 now have proposals and 54,783 remain open. The cumulative total of 132,574 selections includes 135 revisions outside the original gaps.

## Context and comparison

[The concordance](concordance.csv.gz) supplies a second context for 2,562 spellings across 5,651 positions. It includes 1,436 article openings and 1,126 other passages. The reader displays the comparison beside the batch excerpt. A link leads to the full article or passage. The matching rule requires one proposed key for the spelling and searches under that key. For comparison only, it removes initial وال from words of at least six letters or ال from words of at least five letters. It excludes batch tokens and their passages. A match can involve a homograph or a repeated quotation. The comparison depends on the proposal and cannot establish the root independently. A held position can share a comparison with another occurrence of the same spelling.

- [الكنبار](https://habib-ibrahim.github.io/ArabicLiterature/lisan-335.html?rank=4589) occurs in discussions of ropes and fibre. The entry under كنبر identifies the material as coconut fibre.
- [وعميت](https://habib-ibrahim.github.io/ArabicLiterature/lisan-335.html?rank=15078) describes a twisted rope under عمت. Under عمي the phrase وعميت معنى البيت تعمية illustrates the verb عمّى.
- [أرثد](https://habib-ibrahim.github.io/ArabicLiterature/lisan-335.html?rank=16739) is a verb in أرثد القوم and a place name in بطن أرثد.
- [التحصه](https://habib-ibrahim.github.io/ArabicLiterature/lisan-335.html?rank=19855) contains the root لحص in form VIII. The initial letters belong to the verb. Compare [والتحصت](https://habib-ibrahim.github.io/ArabicLiterature/lisan-335.html?rank=19856) with العين and الإبرة.
- [ثليثون](https://habib-ibrahim.github.io/ArabicLiterature/lisan-335.html?rank=15166) occurs twice in the same discussion of diminutives. The unvocalized spelling hides the distinction. Both positions remain open.

There are two other ways to compare a word. The peer link at 16,686 positions leads to the same spelling in a different passage of this batch. The [linked forms](linked-forms.csv) table gives the earlier source word, shared stem and reader link for 1,321 alternatives matched after prefix separation. Publication checks the earlier source, lemma, key and tag against the pinned history.

## Analyses and limits

Use [coverage](coverage.csv.gz) for counts by spelling and [readings](readings.csv.gz) for the 6,968 keyed alternatives. Each line in [groups](groups.txt) gives the rank and one code per occurrence in source order. The [vocabulary](vocabulary.txt.gz) gives code, rank, spelling, lemma, root or key, tag, method and note in tab-separated fields. The @ sign separates components. A question mark marks a hold.

| Method | Positions | Scope |
|---|---:|---|
| form | 8,567 | Written headword and class only. Affixes and root are provisional. |
| linked | 2,764 | Comparison with an earlier proposal after separating prefixes. |
| morph | 2,658 | Morphological proposal, often based on a regular pattern. |
| recovered | 324 | New proposal for a previously open position. |
| local | 281 | Note on the particular use in context. |
| name | 182 | Possible name or affiliation. A name can serve as the key. |
| pattern | 33 | A cited word pattern used as the key. |
| ledger | 24 | Proposal informed by the Muṣḥaf comparison. |

The batch combines rules, comparisons and targeted contextual review. The method records the basis for the proposal. Every proposal needs editorial review. Across all methods, 10,687 lemma fields have no vowel marks and other fields can be partially vocalized. All 102 bracketed items remain open. The [324 proposals for earlier holds](recovered.csv) give both notes and cover 95 spellings. The open cases are divided into [returning](held-earlier.csv.gz) and [new](held-new.csv.gz) tables. Merge the two by ordinal to reproduce the complete hold list.

## Muṣḥaf comparison

The collector finds the longest match of two or more contiguous tokens in a single passage and verse at 53 positions. The 12 returning references overlap five matches, giving [60 reference records](reference-review.csv). The review distinguishes [42 textual parallels](parallels.csv), two glosses, eight reports of readings and eight incidental matches. Ties remain visible. In [سباتا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-335.html?token=281590) the last four words match Q 25:47 while the opening agrees with Q 78:10. The full wording should be checked against both passages.

Of the parallels, 34 agree in all three fields, [six differ in tag alone](https://habib-ibrahim.github.io/ArabicLiterature/lisan-335.html?view=different), and تبعا and المحتظر remain open. The ledger contributed proposals, so these counts cannot estimate independent accuracy. All three instances of [وبالنجم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-335.html?rank=13081) and the second occurrence of الأذل follow explicit introductions to readings in the preceding passage. They remain open and are listed with reading reports.

## Reproduction

Use Python 3.11 or later in this directory. The first command verifies the release, exports seven overlapping CSV tables and builds an offline HTML reader. The remaining commands need all 34 earlier releases, the [source and annotation packs](../L03.1/README.md#sources), the L02.24 lexical CSV and the [reader packs](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff). Use fresh output paths.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.35.html
python collect.py .. source.mARkdown path/to/ArabicLiterature path/to/Lexical-77796.csv source-tables
python publish.py source-tables .. rebuilt
python verify.py --rebuilt rebuilt
python witness.py .. source.mARkdown path/to/data/openiti_360f74a2cb9aafbf822916ff
```

The census checks the 258 base annotation packs, earlier decisions and the spelling order. The witness check compares the 4,128 [reader pack hashes](text-packs.csv), 132,076 passages and 2,908,903 token numbers and spellings with the source. Concatenate the six lookup parts in numeric order before gzip decompression. The web client verifies the uncompressed digest.

## Following queue

The [next 100 spellings](next-100.csv) cover 200 positions beginning with وارتعضت، كالعيس، رميضة، رياضه، قوافيها. The [unrestricted ranking](remaining-top-100.csv) also includes holds. The [next queue](next-queue.csv.gz) contains 5,023 spellings occurring twice and 4,787 occurring once. Its 14,833 positions and the 5,167 current holds give 20,000 positions.

Ibn Manẓūr, Lisān al-ʿArab, OpenITI Shamela0001687. See [source and verse-reference credits](../L03.1/README.md#sources) and the [preceding commit](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/b701d9b5377f1d1f414511c03801802010011e16). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
