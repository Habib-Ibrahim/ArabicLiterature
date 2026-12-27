# Lisān al-ʿArab · L03.38

[Reader](https://habib-ibrahim.github.io/ArabicLiterature/lisan-338.html) · [Multiple matches](https://habib-ibrahim.github.io/ArabicLiterature/lisan-338.html?view=several) · [Mixed evidence](https://habib-ibrahim.github.io/ArabicLiterature/lisan-338.html?view=both) · [Earlier holds with proposals](https://habib-ibrahim.github.io/ArabicLiterature/lisan-338.html?view=resolved) · [Reference review](reference-review.csv) · [Counts](summary.json)

This batch examines 20,000 distinct word positions across 17,117 spellings. The machine-assisted proposals need editorial review. The dictionary, AAW2 v4 analysis, L02.24 Muṣḥaf ledger and earlier releases remain unchanged.

| Origin | Positions | Proposals | Open |
|---|---:|---:|---:|
| All L03.37 holds | 10,176 | 462 | 9,714 |
| New ranks 42,588–52,411 | 9,824 | 7,258 | 2,566 |
| Total | 20,000 | 7,720 | 12,280 |

The new spellings occur once each in the [preceding queue](../L03.37/next-queue.csv.gz). Proposals now cover 162,786 of 187,222 original gaps (86.95%). Of the 24,436 gaps still open, 12,280 have been examined and 12,156 await a first pass. Another 135 revisions outside the original gaps bring the total selections to 162,921.

## Comparing all matching passages

[All matches](all-matches.csv.gz) preserves 1,234 comparisons for 656 target positions. Join on ordinal and use choice for the order within each target. [Passage pairs](passage-pairs.csv.gz) retains the first choice per target for compatibility. The reader offers a selector for the 172 positions with several matches. The 578 extra comparisons matter because the highest-ranked match sometimes conceals a different spelling. At 318 positions the first match shows a different central word. Considering all matches brings this count to 336. At 26 positions both identical and different forms occur. The two filters for differences initially select the first contrasting example.

The search leaves out the central word. Each match shares two or more consecutive tokens on **each** side within another passage. It extends comparisons up to ten tokens per side. Candidates rank by total shared length, then length of the shorter side, preference for another article and earliest ordinal. Reciprocal matches can occur. Repeated quotations and set phrases can share this context. Each comparison is a lead for review. The edition retains both source spellings.

- [تئذن](https://habib-ibrahim.github.io/ArabicLiterature/lisan-338.html?token=19365&view=both) has four matches. The first repeats the spelling. The second, [تيذن](https://habib-ibrahim.github.io/ArabicLiterature/lisan-338.html?token=2324334), appears in the verse addressed to the gatekeeper. The discussion in تا explicitly supplies the omitted lām in لتيذن. Both receive the proposed lemma أَذِنَ.
- [والتتفل](https://habib-ibrahim.github.io/ArabicLiterature/lisan-338.html?rank=2028) occurs five times in a list of words for a fox or its cub. The sixth occurrence introduces a green plant. The two classes stay separate. The order of vocalizations in the first five remains open.

## Decisions and evidence

[Groups](groups.txt) assign codes in source order within each rank. [Vocabulary](vocabulary.txt.gz) gives lemma, key, tag, method and note for each proposal. A question mark introduces a hold reason. [Individual hold notes](holds.txt) supplement the standard reasons. The exports retain previous hold notes alongside new proposals. Search normalizes Arabic. Token addresses and stored spellings are preserved.

| Method | Positions | Scope |
|---|---:|---|
| form | 4,265 | Written headword and broad class inferred from form, article and context. Sense and vocalization need review. |
| linked | 1,787 | Earlier proposed analysis after prefix separation. |
| morph | 829 | Morphological pattern with proposed vocalization. |
| recovered | 462 | Proposals for 355 previously held spellings. Affix comparisons support 341 positions and individual notes cover 121. |
| local | 293 | New readings with context notes including reference decisions. |
| affix | 83 | New positions linked to earlier proposals through affix comparison. |
| name | 1 | Provisional nisba الميداني without a claim about the identity of the bearer. |

Across these methods 6,119 proposed lemma fields lack vowel marks. Earlier proposals may themselves require revision. The [prefix links](linked-forms.csv) and [affix links](affix-forms.csv) supply reader addresses for 2,211 positions. The latter covers 400 codes and 424 positions. The build checks source spelling and the earlier proposed stem, key and tag.

The [article concordance](concordance.csv.gz) supplies comparisons for 2,169 spellings covering 2,232 positions. [Opening matches](openings.csv.gz) supply 4,124 comparisons for 1,628 unresolved spellings covering 2,307 positions. The latter search uses the spelling without a proposed root. Both searches allow initial ال and وال where word length permits. The peer field identifies another occurrence of the same spelling in this batch.

## Muṣḥaf comparison

The [review table](reference-review.csv) covers 56 positions, 24 previously held. The exact search returned 21 matches of two or more tokens. Thirteen qualify as textual parallels. Two additional parallels preserve readings explicitly introduced in the dictionary. Their exact match length stays zero.

| Lisān | Ledger | Target | Treatment |
|---|---|---|---|
| ومن شر غاسف إذا وقب | ومن شر غاسق إذا وقب | 113:3:3 | The report after وقرأ بعضهم has ف. Keep the local lemma and root. |
| عادا الأؤلى | عادا الأولى | 53:50:4 | Preserve the second hamza. The analysis fields agree. |

Among [15 textual parallels](parallels.csv), ten agree in lemma, key and tag. Two differ, in the tag of سفيهنا and the lemma and root of غاسف. المحتظر، تبعا، سلسبيلا remain open. The repeated phrases with مترفوها and ثقفتموهم retain both possible verse addresses each. The other 41 reviews cover 16 reading discussions, 18 glosses, six exclusions and one uncertain case. These comparisons do not provide an independent accuracy estimate.

## Verification and rebuilding

Use Python 3.14 in this directory and fresh output paths. The first command verifies the release and produces the seven overlapping exports and a standalone reader. Rebuilding requires the 37 earlier releases, [source and annotation packs](../L03.1/README.md#sources), L02.24 lexical CSV and [reader packs](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff). The rebuild uses the frozen analysis decisions, including the source links, as inputs.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.38.html
python collect.py .. source.mARkdown path/to/ArabicLiterature path/to/Lexical-77796.csv source-tables
python publish.py source-tables .. rebuilt
python verify.py --rebuilt rebuilt
python witness.py .. source.mARkdown path/to/data/openiti_360f74a2cb9aafbf822916ff
```

The census checks the 258 base annotation packs, earlier decisions and spelling order. The witness check compares the 4,128 [reader pack hashes](text-packs.csv), 132,076 passages and 2,908,903 token numbers and spellings with the source. Concatenate the seven lookup parts in numeric order before gzip decompression. The web client verifies the uncompressed digest.

## Following queue

The [next 100 spellings](next-100.csv) begin with التطخ، واضبأكت، واضمأكت، مضبئك، ضباركا. The [unrestricted ranking](remaining-top-100.csv) includes holds. The [next queue](next-queue.csv.gz) contains 7,720 single occurrences. Combined with the 12,280 open positions above, they give 20,000 distinct positions.

Ibn Manẓūr, Lisān al-ʿArab, OpenITI Shamela0001687. See [source and verse-reference credits](../L03.1/README.md#sources) and the [preceding commit](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/468d21bc8ff2656333571cab984b0bdcc71a99c6). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
