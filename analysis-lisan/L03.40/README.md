# Lisān al-ʿArab · L03.40

[Reader](https://habib-ibrahim.github.io/ArabicLiterature/lisan-340.html) · [Earlier holds revisited](https://habib-ibrahim.github.io/ArabicLiterature/lisan-340.html?view=returning) · [All outstanding positions](active-holds.csv.gz) · [Counts](summary.json)

This batch closes the first pass through the **187,222 original gaps**. There are provisional analyses at **172,415 positions (92.09%)**. Another **14,807 positions in 12,428 spellings** still need a decision. Coverage measures the presence of a proposal. All machine-assisted analyses remain subject to editorial review. The 135 earlier revisions outside the gaps bring the total number of selections to 172,550.

| Selection | Positions | Spellings | Proposed | Still open |
|---|---:|---:|---:|---:|
| Last positions awaiting a first pass | 7,156 | 7,156 | 5,013 | 2,143 |
| Earlier holds revisited | 2,844 | 1,077 | 559 | 2,285 |
| Total | 10,000 | 8,233 | 5,572 | 4,428 |

The first set is the complete [unseen list from L03.39](../L03.39/unseen.csv.gz), including its 5,000 queued items. Original ranks 57,412–64,567 run from بنبحة (ordinal 2,203,550) to يويت (2,908,729). These are positions in the gap list. Other words intervene in the text.

For the other 2,844 positions, spellings were ranked by number of active holds, then by earliest outstanding ordinal. Each spelling was taken in full when it fit. The [return table](revisit-review.csv.gz) preserves earlier notes, contexts and links. At 2,453 positions it also gives an example of the same spelling from another paragraph in the batch. The [559 new proposals on earlier holds](recovered.csv.gz) cover 204 spellings. Earlier files, AAW2 v4, the source text and the L02.24 Muṣḥaf ledger remain unchanged. The full reader shows the most recent decision for each ordinal.

## Decisions in context

* [The article ام](https://habib-ibrahim.github.io/ArabicLiterature/lisan-340.html?view=article) occurs nine times across three citations of «ليس من امبر امصيام في امسفر» in برر، أمم and عمم. The first two articles restate the sentence with البر، الصيام and السفر. The [nine links](article-forms.csv) identify each corresponding word. For عمم the comparison comes from أمم. In [املاسه](https://habib-ibrahim.github.io/ArabicLiterature/lisan-340.html?q=املاسه), «على املاسه واستواء أجزائه» supports retaining the initial letters with the stem under ملس.
* Of nine outstanding instances of [صفر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-340.html?rank=83), six in the expression «لا صفر» receive a written noun analysis only. Three poetic examples describing المرخ remain open.
* [أفتمرونه](https://habib-ibrahim.github.io/ArabicLiterature/lisan-340.html?token=2824978) is reported three times for Q 53:12. The dictionary distinguishes مَرَى, glossed أفتجحدونه, from مَارَى in أفتمارونه, glossed أفتجادلونه. The explanations have their own records. [بمصرخيني](https://habib-ibrahim.github.io/ArabicLiterature/lisan-340.html?token=2908579) and the last gap [يويت](https://habib-ibrahim.github.io/ArabicLiterature/lisan-340.html?token=2908729) are forms reconstructed in grammatical argument. The notes flag their status.
* Possible joined words such as تثيرالنقع and زهيرفي remain on hold. The audit preserves word boundaries and source spellings throughout.

## Evidence and limits

Of 5,572 proposals, 2,831 give a written lemma and broad class on the basis of form. Across all methods, 4,302 lemma fields have no vowel marks. Earlier proposals used for comparison can themselves require correction. The links document [prefixes](linked-forms.csv), [affixes](affix-forms.csv) and [other earlier analyses](earlier-forms.csv). These tables are keyed by analysis variant. A variant may apply to several positions.

The [article concordance](concordance.csv.gz) supplies examples for 1,350 positions. [Opening matches](openings.csv.gz) compare 681 held positions against article openings. A word can occur incidentally in a definition. These links alone cannot establish its root.

For 325 positions the [passage search](all-matches.csv.gz) found 701 directed matches outside the original paragraph. It requires two identical words on each side, extending to ten on each side. Matches are ordered by total shared length, then the shorter flank, a different article, and earliest ordinal. The [first comparisons](comparison-review.csv) include 186 identical centres, 74 repeated passages with differing centres, 27 analogous explanations and 38 recurring formulas. Of 94 positions with alternatives, five have both matching and differing centres.

The [57 verse checks](reference-review.csv) distinguish quotations, reports of readings, glosses and grammatical examples. Of 27 positions with contiguous matches, 21 were retained. Seven variant readings, one spelling difference and one prefix difference bring the [selected parallels](parallels.csv) to 30. At 23 positions all three analysis fields agree with the ledger and at seven they differ. These comparisons cannot independently measure accuracy. [أوعجبتم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-340.html?token=2906217) retains both Q 7:63 and 7:69. The poetic setting of [أثيم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-340.html?token=2805936) weighs against assigning a verse from «أفاك أثيم» alone.

## Verification and rebuilding

Use Python 3.14 in this directory and fresh output paths. The first command verifies the release and produces eight overlapping CSV exports and a standalone reader. Rebuilding requires the 39 earlier releases, [source and annotation packs](../L03.1/README.md#sources), the L02.24 lexical CSV and [reader packs](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff). The rebuild uses the frozen analysis decisions and source links as inputs.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.40.html
python collect.py .. source.mARkdown path/to/ArabicLiterature path/to/Lexical-77796.csv source-tables
python publish.py source-tables .. rebuilt
python verify.py --rebuilt rebuilt
python witness.py .. source.mARkdown path/to/data/openiti_360f74a2cb9aafbf822916ff
```

The census checks the 258 base annotation packs, earlier decisions and spelling order. The witness check compares the 4,128 [reader pack hashes](text-packs.csv), 132,076 passages and 2,908,903 token numbers and spellings with the source. Concatenate the four lookup parts in numeric order before gzip decompression. The web client verifies the uncompressed digest.

## Following queue

The [active index](active-holds.csv.gz) covers 10,379 earlier holds outside this pass, [2,285 continuing holds](held-revisited.csv.gz) and [2,143 new holds](held-new.csv.gz). Each ordinal links to its latest note. The [next queue](next-queue.csv.gz) prioritizes 10,000 of the 10,379 older positions, grouped under 9,004 spellings. The [first 100 spellings](next-100.csv) account for 200 positions, starting with واعتررته، بسفوان and وحذله. The [unrestricted ranking](remaining-top-100.csv) includes this batch’s holds as well.

Ibn Manẓūr, Lisān al-ʿArab, OpenITI Shamela0001687. See [source and verse-reference credits](../L03.1/README.md#sources) and the [preceding commit](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/c6e9867530c51337dc1871627313332560121383). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

