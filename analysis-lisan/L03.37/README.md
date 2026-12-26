# Lisān al-ʿArab · L03.37

[Reader](https://habib-ibrahim.github.io/ArabicLiterature/lisan-337.html) · [Different words in matching contexts](https://habib-ibrahim.github.io/ArabicLiterature/lisan-337.html?view=varianttext) · [Earlier holds with proposals](https://habib-ibrahim.github.io/ArabicLiterature/lisan-337.html?view=resolved) · [Reference review](reference-review.csv) · [Counts](summary.json)

This release examines 20,000 distinct word positions across 16,704 spellings. All proposals are machine-assisted and require editorial review. The dictionary text, underlying AAW2 v4 analysis, L02.24 Muṣḥaf ledger and earlier releases are unchanged.

| Origin | Positions | Proposals | Open |
|---|---:|---:|---:|
| All L03.36 holds | 7,197 | 709 | 6,488 |
| New ranks 29,785–42,587 | 12,803 | 9,115 | 3,688 |
| Total | 20,000 | 9,824 | 10,176 |

Every new spelling in the [preceding queue](../L03.36/next-queue.csv.gz) occurs once. Of 187,222 original gaps, 155,066 (82.8%) have proposals and 32,156 remain open, including this batch’s holds. The cumulative total of 155,201 selections includes 135 revisions outside the initial gaps.

## Comparing passages

[Passage pairs](passage-pairs.csv.gz) are indexed by target ordinal. The search omits the central word and requires at least two consecutive identical tokens on each side within a different passage. It extends both flanks up to ten tokens each. Where several matches qualify, it ranks by total shared length, then length of the shorter flank, preference for another article and earliest ordinal. The candidates column counts qualifying positions. Each row represents one target and its best match. Reciprocal matches can occur.

Of 699 targets with a match, 409 have identical central words and 290 differ (189 new, 101 returning). Repeated quotations and formulaic examples occur throughout the dictionary. Similar wording by itself establishes neither a correction nor an independent witness. The source spellings remain visible.

- [ارتهس](https://habib-ibrahim.github.io/ArabicLiterature/lisan-337.html?token=1109953) and [ارتهش](https://habib-ibrahim.github.io/ArabicLiterature/lisan-337.html?token=1179768) occur in closely matching explanations about war. Their proposed keys remain رهس and رهش.
- [الصنيبر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-337.html?token=691612) and [الصنيبير](https://habib-ibrahim.github.io/ArabicLiterature/lisan-337.html?token=853818) preserve the different spellings in بتر and صنبر.
- [الثمين](https://habib-ibrahim.github.io/ArabicLiterature/lisan-337.html?rank=5221) designates an eighth in four passages. It denotes value in the discussion of الهين. [غطمش](https://habib-ibrahim.github.io/ArabicLiterature/lisan-337.html?q=غطمش) describes weak eyesight and then names a poet.

## Decisions and evidence

[Groups](groups.txt) assign codes to occurrences in source order within each rank. [Vocabulary](vocabulary.txt.gz) records lemma, key, tag, method and note for each proposal. A question mark introduces a hold reason. [Custom hold notes](holds.txt) supplement the standard reasons. The exports preserve earlier hold notes alongside new proposals. Search uses normalized Arabic. Stored spellings and token addresses stay intact.

| Method | Positions | Evidence or limitation |
|---|---:|---|
| form | 5,667 | Written headword and broad class inferred from form, article and context. Vocalization and sense require review. |
| linked | 2,077 | Same stem after prefix separation with an earlier proposal. |
| morph | 945 | Morphological pattern and suggested vocalization. |
| recovered | 709 | New proposals on 330 earlier spellings. Of these positions 552 use an earlier proposed analysis with affix comparison, and 157 carry contextual notes. |
| local | 263 | New readings with context notes including naming formulas and individual reference decisions. |
| affix | 150 | New positions matched to an earlier proposed analysis after affix separation. |
| ledger | 13 | Analysis assisted directly by the Muṣḥaf ledger. |

Across these methods 7,939 proposed lemma fields have no vowel marks. Earlier analyses may themselves be provisional. The [prefix links](linked-forms.csv) and [affix links](affix-forms.csv) give the supporting reader address for each linked analysis. The latter covers 439 analysis codes and 702 positions. The build checks both source spelling and the earlier proposed stem, key and tag. A shared written form can still have multiple senses.

The [article concordance](concordance.csv.gz) supplies comparison passages for 2,671 spellings covering 2,886 positions. [Opening matches](openings.csv.gz) contain 3,741 comparisons for 1,357 unresolved spellings covering 2,068 held positions. The latter search runs without a proposed root. Both searches allow initial ال and وال where word length permits. The peer field identifies another occurrence of the same spelling in this batch.

## Muṣḥaf comparison

The [review table](reference-review.csv) contains 56 positions, including 23 previous holds. The [24 textual parallels](parallels.csv) comprise 22 exact phrase matches and two separately checked alignments. The other 32 records cover 13 reading discussions, 12 glosses, six incidental matches and one uncertain address. The 31 exact search hits include overlaps outside direct quotation. At 895592 the phrase كأنه قال introduces وأنزلنا بالمعصرات as an explanation of 78:14. At 585101 the author reports an objection to وعابدو الطاغوت.

| Lisān | Ledger | Target | Treatment |
|---|---|---|---|
| يا بشراي هذا غلام | يا بشرى هذا غلام | 12:19:8 | Keep the local possessive analysis |
| ناكسوا رؤسهم عند ربهم | ناكسو رءوسهم عند ربهم | 32:12:5 | Two orthographic differences |

In both alignments the exact-match length stays zero. At 965170 and 1148626 the wording diverges after the exact match. The local and ledger fields agree in 18 parallels and differ in ويتيما، بشراي، ورهبانا. المحتظر، تبعا، سلسبيلا remain open. The ledger informed some proposals, so these counts cannot measure independent accuracy.

## Verification and rebuilding

Use Python 3.14 in this directory and fresh output paths. The first command verifies the release and produces the seven overlapping exports and a standalone reader. Rebuilding requires the 36 earlier releases, [source and annotation packs](../L03.1/README.md#sources), L02.24 lexical CSV and [reader packs](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff). The rebuild uses the frozen analysis decisions, including the source links, as inputs.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.37.html
python collect.py .. source.mARkdown path/to/ArabicLiterature path/to/Lexical-77796.csv source-tables
python publish.py source-tables .. rebuilt
python verify.py --rebuilt rebuilt
python witness.py .. source.mARkdown path/to/data/openiti_360f74a2cb9aafbf822916ff
```

The census checks the 258 base annotation packs, earlier decisions and spelling order. The witness check compares the 4,128 [reader pack hashes](text-packs.csv), 132,076 passages and 2,908,903 token numbers and spellings with the source. Concatenate the seven lookup parts in numeric order before gzip decompression. The web client verifies the uncompressed digest.

## Following queue

The [next 100 spellings](next-100.csv) begin with الهوشة، وأتيشة، وهنمة، صوكة، وصوكة. The [unrestricted ranking](remaining-top-100.csv) includes holds. The [next queue](next-queue.csv.gz) contains 9,824 single occurrences. Combined with the 10,176 open positions above, they give 20,000 distinct positions.

Ibn Manẓūr, Lisān al-ʿArab, OpenITI Shamela0001687. See [source and verse-reference credits](../L03.1/README.md#sources) and the [preceding commit](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/e48e46643662afdae9acb1e9e36fe28762f42c96). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
