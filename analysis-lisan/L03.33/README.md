# Lisān al-ʿArab · L03.33

[Review in Arabic](https://habib-ibrahim.github.io/ArabicLiterature/lisan-333.html) · [New holds](https://habib-ibrahim.github.io/ArabicLiterature/lisan-333.html?view=newholds) · [Form only](https://habib-ibrahim.github.io/ArabicLiterature/lisan-333.html?view=form) · [Compare readings](https://habib-ibrahim.github.io/ArabicLiterature/lisan-333.html?view=mixed) · [References](reference-review.csv) · [Coverage](coverage.csv) · [Analyses](readings.csv)

This machine-assisted pass covers **20,000 distinct gaps** across 4,208 spellings. The new spellings are ranks 3,101–6,926. The batch includes every outstanding occurrence of each spelling. The first 100 agree with the [preceding queue](../L03.32/next-100.csv). We then extended the frequency ranking, breaking ties by first occurrence. Of the 3,826 new spellings, 185 occur seven times, 999 six times, 1,553 five times and 1,089 four times.

| Group | Spellings | Positions | Proposed | Open |
| --- | ---: | ---: | ---: | ---: |
| Returning | 382 | 590 | 0 | 590 |
| New | 3,826 | 19,410 | 17,871 | 1,539 |
| Total | 4,208 | 20,000 | 17,871 | 2,129 |

For 3,344 spellings every occurrence now has a proposal. The [open table](held.csv.gz) covers 864 spellings, including 482 new ones. Previous holds retain their earlier reasons. The 2,129 holds are included in the 85,959 remaining gaps.

The 33 layers contain 101,398 distinct selections, including 135 revisions and 101,263 proposals for original gaps. This gives **54.09% provisional coverage** of 187,222 original gaps. The remaining 85,959 positions span 58,505 spellings. Coverage measures the presence of a proposed analysis. The readings require philological review. The underlying OpenITI text, AAW2 v4 records, earlier selections and L02.24 Muṣḥaf ledger remain unchanged.

## Scope of the proposals

The [vocabulary](vocabulary.txt) contains 3,727 keyed analyses, including context-specific notes. The [assignment file](groups.txt) lists one code per occurrence in source order for each new spelling. Both files are editorial inputs to the reproducible build. The tier field describes the type of proposal.

| Tier | Positions | Interpretation |
| --- | ---: | --- |
| form | 9,347 | A written lemma, proposed root or key and grammatical class. Vocalization and individual senses remain to be established. |
| morph | 7,417 | A morphological proposal, often with a vocalized lemma or a change of inflection. |
| name | 869 | A possible name, epithet, place, tribal name or nisba. The key does not identify a unique person. |
| local | 153 | A specific contextual note on the reading. |
| pattern | 85 | A cited morphological template keyed by its own form. |

Forms were grouped by spelling. Proposed roots were informed by the headings of the articles in which the word occurs, morphology and comparison of related forms. Some occurrences have their own reading or note. A shared proposal can miss homographs. This larger batch uses substantially more grouping than the preceding hundred-spelling reviews. A large proportion of proposals are deliberately unvocalized. The 19,483 links to occurrences in other passages are comparison aids. A different sense or a repeated line of poetry can occur in a linked passage.

Among the 1,539 new holds, 851 lack adequate support for a proposed key in the relevant articles, 347 repeat a spelling in close proximity, 226 need contextual adjudication, 66 have competing root candidates, 29 require evidence of a name and 20 are bracketed. All 58 bracketed positions, including 38 earlier ones, remain open. See [specific notes](holds.txt) and the [root review](https://habib-ibrahim.github.io/ArabicLiterature/lisan-333.html?view=roots).

## Examples

- [كفورا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-333.html?rank=3108) has the verbal noun كُفُور in «فأبى الظالمون إلا كفورا» (Q 17:99) and the adjective كَفُور in «إما شاكرا وإما كفورا» (Q 76:3).
- [لهدمت](https://habib-ibrahim.github.io/ArabicLiterature/lisan-333.html?rank=6397) is active with a first-person subject in «لهدمت الكعبة وبنيتها». The citation of Q 22:40 uses a passive. Two explanatory occurrences remain open.
- [بالأساود](https://habib-ibrahim.github.io/ArabicLiterature/lisan-333.html?rank=6839) has two different explanations in سود. One speaks of visible shapes, the other explicitly gives الحيات جمع أسود. The poetic occurrence remains open.
- [ربيون](https://habib-ibrahim.github.io/ArabicLiterature/lisan-333.html?rank=6101) has separate reported readings with ḍamma and fatḥa. Where the source gives two vowels for the same written form, the position remains open.
- [المخانة](https://habib-ibrahim.github.io/ArabicLiterature/lisan-333.html?rank=6585) is explicitly traced to الخيانة in three passages reporting that derivation. The choice between two explanations in [Labīd’s line](https://habib-ibrahim.github.io/ArabicLiterature/lisan-333.html?rank=3018) remains open.

## Muṣḥaf parallels

The collector finds the longest match of two or more contiguous tokens within one passage and one verse at 189 positions. It retains tied addresses. Seven additional returning reference notes make 196 [reference records](reference-review.csv). The review distinguishes 146 [textual parallels](parallels.csv), 25 glosses, 14 reading reports and 11 incidental matches. At [العليم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-333.html?token=2233463), «وهو» in the preceding source heading favors Q 36:81 over Q 15:86.

For 121 parallels, all three fields coincide. The [23 differences](https://habib-ibrahim.github.io/ArabicLiterature/lisan-333.html?view=different) comprise 17 changes of tag alone, three cases of العليم with a different spelling of the vocalized lemma and tag, and three cases of الر with a local key where the ledger root is empty. تبعا and المحتظر remain open. The ledger supplied some candidate readings, so agreement is not an independent accuracy measure.

## Reproduction

Use Python 3.11 or later from this directory. The first command checks the release, exports six overlapping CSV files and makes a self-contained HTML reader. The remaining commands need all 32 earlier releases, the [source and annotation packs](../L03.1/README.md#sources), the L02.24 lexical CSV and the [reader packs](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff). Use fresh output paths.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.33.html
python collect.py .. source.mARkdown path/to/ArabicLiterature path/to/Lexical-77796.csv source-tables
python publish.py source-tables .. rebuilt
python verify.py --rebuilt rebuilt
python witness.py .. source.mARkdown path/to/data/openiti_360f74a2cb9aafbf822916ff
```

The census checks the 258 base annotation packs, the prior decisions and the spelling order. The independent witness check compares all 4,128 [reader pack hashes](text-packs.csv), 132,076 passages and 2,908,903 token numbers and spellings with the source. The lookup payload is split into five consecutive binary parts. Concatenate in number order before gzip decompression. The web client verifies the uncompressed digest.

## Following queue

The [next 100 new spellings](next-100.csv) cover 400 positions, starting with يلندد، اللغانين، لكدا، ويمؤود، تميرات. The [unrestricted ranking](remaining-top-100.csv) includes outstanding holds. The [larger queue](next-queue.csv.gz) lists 5,452 new spellings for 17,870 further positions. With all 2,129 holds that makes 19,999 positions, the largest unbroken prefix of the frequency order within a 20,000-position limit.

Ibn Manẓūr, Lisān al-ʿArab, OpenITI Shamela0001687. See [source and verse-reference credits](../L03.1/README.md#sources) and the [preceding commit](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/644c8750531df730a564ad4a24490a63e8fbe69b). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
