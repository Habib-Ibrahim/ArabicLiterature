# Lisān al-ʿArab · L03.43

[Reader](https://habib-ibrahim.github.io/ArabicLiterature/lisan-343.html) · [Targeted notes](https://habib-ibrahim.github.io/ArabicLiterature/lisan-343.html?view=targeted) · [Related spellings](https://habib-ibrahim.github.io/ArabicLiterature/lisan-343.html?view=attested) · [Word boundaries and sound changes](https://habib-ibrahim.github.io/ArabicLiterature/lisan-343.html?view=span) · [Open positions in this batch](https://habib-ibrahim.github.io/ArabicLiterature/lisan-343.html?view=hold) · [Counts](summary.json)

The [L03.42 queue](../L03.42/next-queue.csv.gz) contained **10,000 occurrences of 8,412 spellings**. This pass adds **1,286 provisional analyses** in 1,144 spellings. For 1,131 spellings every occurrence in the batch has a proposal. Each position has an Arabic note, its previous explanation, a link to the passage and a link to the last review of that occurrence.

| Most recent review before this pass | Positions | New proposals | Open |
|---|---:|---:|---:|
| L03.41, outside the L03.42 batch | 2,761 | 659 | 2,102 |
| L03.42, selected again | 7,239 | 627 | 6,612 |
| Batch | 10,000 | 1,286 | 8,714 |
| [Outside this batch](outside.csv.gz), carried forward | 1,180 | 0 | 1,180 |
| All previously open positions | 11,180 | 1,286 | 9,894 |

**177,328 of the original 187,222 gaps (94.72%)** now have a proposal. Including 135 earlier revisions outside those gaps, there are 177,463 selections. The [active list](active-holds.csv.gz) identifies all 9,894 open occurrences in 8,446 spellings and links to their latest notes. Coverage measures how often a proposal is available. The reader displays the provisional layer separately. The source text, AAW2 v4 analysis and Muṣḥaf ledger remain unchanged.

## Decisions and limits

The automated screen covered all 10,000 positions. **386 positions received targeted contextual notes**. The first 100 spellings each occur once, with 73 proposals and 27 holds. A further 286 targeted positions have 181 proposals and 105 holds. Notes on repeated examples can be shared. At 8,582 other holds, the notes identify a comparison or a question for the editor after screening. The [26 review categories](hold-groups.csv) assign one primary reason per hold. Other evidence flags overlap.

The **1,032 machine-assisted proposals** require editorial confirmation. Of these, 798 use a comparison from an earlier Lisān analysis. They cover 220 other nominal comparisons, 196 forms with suffixes, 132 verbal comparisons, 121 endings or changes in number, 73 definite forms, 39 local comparisons and 17 names or related forms. The remaining 234 use a second spelling under a heading that agrees with the proposed key. They include nouns with the article or a possessive suffix, and quoted verbs preceded by ك or ب. The lemma field is unvocalized in 1,134 proposals overall. A key can be a name or cited spelling. It need not identify an Arabic root.

## Readings that depend on the passage

- [يشبياه](https://habib-ibrahim.github.io/ArabicLiterature/lisan-343.html?token=124160) in درب is glossed with يلقيانه. The parallel under شبا is preceded by أشبى زيد عمرا إذا ألقاه في بئر أو فيما يكره. The proposal أَشْبَى@ه separates the object from a verb in the dual.
- [حديثي](https://habib-ibrahim.github.io/ArabicLiterature/lisan-343.html?rank=9398) occurs twice in رجالا حديثي عهد, where the final yāʾ marks the plural in the construct state. In إلى حديثي it refers to the speaker.
- [الموطأ](https://habib-ibrahim.github.io/ArabicLiterature/lisan-343.html?rank=9198) describes a road, glosses الممتحن and names Mālik’s book. The two descriptive occurrences receive a participial tag. The title receives a nominal tag.
- [كلمها](https://habib-ibrahim.github.io/ArabicLiterature/lisan-343.html?rank=16066) in ثم كلمها بكلام is a verb of speaking. In ضربة بالعود لم يدم كلمها the noun كَلْم denotes a wound.
- [نخلتي](https://habib-ibrahim.github.io/ArabicLiterature/lisan-343.html?rank=12628) is a dual in three addresses to palm trees. Each pair is linked to a place by annexation.
- [ملفخر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-343.html?rank=27149) remains open. The explanation أراد من الفخر فحذف النون supplies a reading for comparison. Token boundaries remain as transmitted.
- [المحتظر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-343.html?token=754894) remains open because the following paragraph discusses the agent and passive readings. All three direct parallels among the [21 reference cases](reference-review.csv) stay open.

## Evidence available for checking

- [Related spellings](related.csv.gz) supply 2,414 comparisons from different paragraphs, including 639 under the same heading. The search tests limited removal of affixes and requires the letters of a three- or four-letter heading to occur in order within the shared form. It prefers the same heading, a longer match, the bare spelling and a nearby example. At 86 positions more than one heading fits. The table retains all matching headings and one example. This test can pair unrelated words. The reader displays it separately from the interpretation.
- [Context clues](contexts.csv.gz) link 2,513 positions to a possible gloss, variant, commentary or opening. Of these 891 occur under the same heading. [Earlier analyses](earlier-forms.csv.gz) are linked at 2,107 positions, 1,136 of which stay open.
- [Annotated examples](source-spans.csv) present 60 excerpts with comparison readings, including 29 carried forward for renewed checking and 31 added here. Eleven have proposals and 49 stay open. [All 29 individually bracketed positions](brackets.csv.gz) in this batch stay open. For 25, the same spelling precedes the brackets immediately.
- [Two-sided comparisons](all-matches.csv.gz) supply 672 passages for 399 positions with at least two words on either side outside the original paragraph. The top comparison has an identical centre at 218 positions and a different centre at 181. There are several alternatives at 81 positions. Matches rank by total shared length, shorter flank, a preference for another entry and then source order.
- [Edge comparisons](edge-matches.csv.gz) retain one example at 674 positions with at least five words shared and fewer than two on one side. [Boundary comparisons](boundaries.csv) supply 12 examples of separated spellings with a shared neighbor. See also the [concordance](concordance.csv.gz) and [entry openings](openings.csv.gz). Repeated quotations can be dependent.

## Reproduction

Use Python 3.14 in this directory and fresh output paths. The first command verifies the release and produces ten overlapping CSV exports and a standalone reader. Rebuilding requires the 42 earlier releases, [source and annotation packs](../L03.1/README.md#sources), the L02.24 lexical CSV and [reader packs](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff). The rebuild uses the [frozen analysis decisions](decisions.csv.gz) and source links as inputs.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.43.html
python collect.py .. source.mARkdown path/to/ArabicLiterature path/to/Lexical-77796.csv source-tables
python publish.py source-tables .. rebuilt
python verify.py --rebuilt rebuilt
python witness.py .. source.mARkdown path/to/data/openiti_360f74a2cb9aafbf822916ff
```

The census checks the 258 base annotation packs, earlier decisions and spelling order. The witness check compares the 4,128 [reader pack hashes](text-packs.csv), 132,076 passages and 2,908,903 token numbers and spellings with the source. Concatenate the seven lookup parts in numeric order before gzip decompression. The web client verifies the uncompressed digest.

## Remaining queue

The [following queue](next-queue.csv.gz) now covers **all 9,894 remaining positions**. It starts with the 1,180 occurrences outside this batch, then prioritizes evidence under the same heading and the reason for review. The [first 100 spellings](next-100.csv) cover 115 positions, starting with العضرس, جوالق and الحثرمة. A [separate frequency list](remaining-top-100.csv) ranks the full unresolved set without those priorities.

Ibn Manẓūr, Lisān al-ʿArab, OpenITI Shamela0001687. See [source and verse-reference credits](../L03.1/README.md#sources) and the [preceding commit](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/018fcca76047aa1ef363519477ee3bbc8504c903). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
