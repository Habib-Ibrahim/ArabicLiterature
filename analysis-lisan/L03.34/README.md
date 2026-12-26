# Lisān al-ʿArab · L03.34

[Browse the 19,999 positions](https://habib-ibrahim.github.io/ArabicLiterature/lisan-334.html) · [Earlier holds with proposals](https://habib-ibrahim.github.io/ArabicLiterature/lisan-334.html?view=resolved) · [Summary](summary.json)

This layer adds provisional, machine-assisted analyses to the public reader. It leaves the transcribed text, earlier releases, AAW2 v4 and the L02.24 Muṣḥaf ledger unchanged. The unit is a single numbered token in a passage. Keep the token ID when comparing tables.

| Origin | Positions | Proposed | Open |
|---|---:|---:|---:|
| All L03.33 holds | 2,129 | 227 | 1,902 |
| New ranks 6,927–12,378 | 17,870 | 16,116 | 1,754 |
| Total | 19,999 | 16,343 | 3,656 |

The batch follows the [published queue](../L03.33/next-queue.csv.gz) exactly. Of the 5,452 new spellings, 1,514 occur four times and 3,938 occur three times. Adding 864 returning spellings gives 6,316. The next whole spelling would have exceeded 20,000. Of the original 187,222 gaps, 117,606 now have proposals and 69,616 remain open. The cumulative total of 117,741 selections includes 135 revisions outside that gap count.

## Reading the evidence

Use [coverage](coverage.csv.gz) for counts by spelling and [readings](readings.csv.gz) for the 5,155 keyed alternatives. The [assignments](groups.txt) give a rank followed by one code per occurrence in source order. Each [vocabulary](vocabulary.txt) entry gives the code, rank, spelling, lemma, root or key, tag, method and note, separated by tabs. The @ sign separates corresponding components. A question mark marks a hold. [All current holds](held.csv.gz) retain their context. Unchanged earlier holds keep their preceding notes. The [227 new proposals for earlier holds](recovered.csv) give both notes and cover 46 spellings.

| Method | Positions | How to interpret it |
|---|---:|---|
| form | 9,008 | Written headword and class only. The article, affixes and root are provisional. |
| morph | 4,014 | A morphological proposal, often from a regular pattern. |
| linked | 2,311 | A previous Lisān proposal for the same written form after removing prefixes. |
| name | 372 | A possible name or affiliation. A name can serve as the key. |
| local | 295 | A note on the use in context. |
| recovered | 227 | A new proposal with a note on a previously open position. |
| ledger | 75 | A proposal informed by the Muṣḥaf comparison. |
| pattern | 41 | A cited word pattern using the pattern itself as key. |

The methods describe how a proposal was obtained. They do not measure certainty. Across all methods, 10,514 proposed lemma fields contain no vowel marks. A marked field can still lack full vocalization. The batch combines rules, comparisons and targeted contextual review. It requires editorial review before acceptance. No bracketed item received a proposal.

[Linked forms](linked-forms.csv) records the source token, shared spelling and reader link for 742 alternatives. Publication checks the earlier source form, lemma, root and tag against the pinned history. Agreement after separating prefixes can hide homographs. A separate peer link in 18,583 rows shows the very same spelling in another passage of this batch. Repetition of one verse of poetry can produce several such rows.

- [ولسانا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-334.html?rank=11436) illustrates the risk of splitting an initial wāw. Two passages give the verbal noun of ولست الناقة تلس. In ولسانًا صيرفيًّا, the conjunction precedes لسان.
- [والرهدن](https://habib-ibrahim.github.io/ArabicLiterature/lisan-334.html?rank=8792) denotes a sparrow twice and a foolish person once.
- [والخمخم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-334.html?rank=5109) includes a plant and a small sea creature attributed to Kurāʿ. The vocalization of the latter remains uncertain.
- [تزغ](https://habib-ibrahim.github.io/ArabicLiterature/lisan-334.html?rank=7013) distinguishes زاغ عن القصد from the transitive أزاغ in لا تزغ قلوبنا.

## Muṣḥaf comparison

The collector finds the longest match of two or more contiguous words in one passage and one verse at 112 positions. Tied addresses remain visible. The 12 returning references overlap five matches, giving [119 reference records](reference-review.csv). The review distinguishes [95 parallels](parallels.csv), five glosses, six reading reports and 13 incidental matches. The 15 two-word parallels warrant particular care.

In 89 parallels the lemma, key and tag agree. [Four differ](https://habib-ibrahim.github.io/ArabicLiterature/lisan-334.html?view=different). Two occurrences of معاذيره at Q 75:15 are explained as curtains, singular مِعْذَار, alongside the ledger entry مَعْذِرَة. The other differences concern the tags of للخبيثين and قليلون. تبعا and المحتظر remain open. The ledger contributed proposals, so these counts cannot estimate independent accuracy.

## Reproduction

Use Python 3.11 or later from this directory. The first command verifies the release, exports seven overlapping CSV tables and builds an offline HTML reader. The remaining commands need all 33 earlier releases, the [source and annotation packs](../L03.1/README.md#sources), the L02.24 lexical CSV and the [reader packs](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff). Use fresh output paths.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.34.html
python collect.py .. source.mARkdown path/to/ArabicLiterature path/to/Lexical-77796.csv source-tables
python publish.py source-tables .. rebuilt
python verify.py --rebuilt rebuilt
python witness.py .. source.mARkdown path/to/data/openiti_360f74a2cb9aafbf822916ff
```

The census checks the 258 base annotation packs, earlier decisions and the spelling order. The witness check compares the 4,128 [reader pack hashes](text-packs.csv), 132,076 passages and 2,908,903 token numbers and spellings with the source. Concatenate the six lookup parts in numeric order before gzip decompression. The web client verifies the uncompressed digest.

## Following queue

The [next 100 spellings](next-100.csv) cover 300 positions beginning with عولة، منوقة، لئاما، الجردق، الجرامقة. The [unrestricted ranking](remaining-top-100.csv) also includes holds. The [next queue](next-queue.csv.gz) gives 7,596 new spellings covering 16,344 positions. Reviewing the 3,656 holds with that queue gives 20,000 positions.

Ibn Manẓūr, Lisān al-ʿArab, OpenITI Shamela0001687. See [source and verse-reference credits](../L03.1/README.md#sources) and the [preceding commit](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/b9406d9b27250d2d590b58232c5d6fea7c30064c). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
