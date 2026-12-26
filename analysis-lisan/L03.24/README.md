# Lisān al-ʿArab · L03.24

[Review page](https://habib-ibrahim.github.io/ArabicLiterature/lisan-324.html) · [Earlier holds with proposals](https://habib-ibrahim.github.io/ArabicLiterature/lisan-324.html?view=resolved) · [Open positions](https://habib-ibrahim.github.io/ArabicLiterature/lisan-324.html?view=hold) · [Coverage](coverage.csv) · [Analyses](readings.csv) · [Next 100 spellings](next-100.csv)

This pass revisits all 464 open positions from [L03.23](../L03.23/README.md) and covers the [next 100 spellings](../L03.23/next-100.csv), ranks 2,201–2,300. Each new spelling occurs eight times in the queue. All proposed readings await editorial review.

| Queue | Spellings | Positions | Proposed | Open |
| --- | ---: | ---: | ---: | ---: |
| Earlier holds | 279 | 464 | 5 | 459 |
| New spellings | 100 | 800 | 779 | 21 |
| Total | 379 | 1,264 | 784 | 480 |

The [groups](groups.txt) assign [186 analyses](vocabulary.txt) by occurrence in source order. All eight positions receive a proposal for 85 of the 100 new spellings. The [480 open positions](held.csv) cover 294 spellings, with [reasons for leaving them open](holds.txt). They include all 25 bracketed repetitions, among them two instances of خزية. In 131 contexts the reader shows source headings between adjacent passages.

Across 24 releases, 77,713 distinct positions have selections. Of these, 135 revise earlier analyses and 77,578 address original gaps. Of the 187,222 original gaps, 109,644 remain across 62,561 spellings. The 480 holds above are included in that count. This layer preserves the OpenITI text, AAW2 v4 records, earlier Lisān selections and L02.24 Muṣḥaf ledger.

## Five proposals for earlier holds

| Spelling | Positions | Evidence and limits |
| --- | ---: | --- |
| [الأرنبة](https://habib-ibrahim.github.io/ArabicLiterature/lisan-324.html?token=2326362) | 1 | In أرن, the main quotation has الأرينة with yāʾ, followed by a definition of the plant and the introduction وقد روي هذا الحديث. We index the reported variant الأرنبة exactly as written. The [other occurrence](https://habib-ibrahim.github.io/ArabicLiterature/lisan-324.html?token=144213) in the body of the report in رنب stays open. |
| [الخازباز](https://habib-ibrahim.github.io/ArabicLiterature/lisan-324.html?token=1905578) | 1 | The identification والخيطل الخازباز follows a definition of الخيطل as a cat. The separate gloss والخازباز السنور عن ابن الأعرابي in خوز supports that identification. Three occurrences of the verse وجن الخازباز remain open between flies and vegetation. |
| [خصيف](https://habib-ibrahim.github.io/ArabicLiterature/lisan-324.html?rank=1946) | 2 | In قرب the example كنيبة خصيف illustrates فعيل without a feminine ending. We retain the spelling كنيبة. In خصف, كتيبة خصيف can refer to the colour of iron or to a formation backed by horses. The explicit explanation of the missing ending and the separate colour example كتيبة خصيفة favour the latter interpretation for the unmarked form. The third occurrence in ذو ثمان خصيف stays open. |
| [موجح](https://habib-ibrahim.github.io/ArabicLiterature/lisan-324.html?token=481680) | 1 | The line محشوة في موجح is followed by a gloss identifying a smooth hide and its ticks. We propose a nominal use, leaving the vowel of the jīm unspecified. |

## Quotation and commentary

The [eight occurrences of وكلم](citation-contexts.csv) divide into five nominal examples of كَلِم and three verbs. Two verbs occur in accounts of speaking to the leaders of Banū Shaybān. Only [وكلم الله موسى تكليما](https://habib-ibrahim.github.io/ArabicLiterature/lisan-324.html?token=2273585) matches Qurʾān 4:164, words 11–14. The following commentary discusses the emphatic verbal noun. The proposed analysis of وكلم agrees with the L02.24 ledger in lemma, segmented root and part of speech.

The [five reference decisions](reference-review.csv) include [three direct parallels](parallels.csv). The two older matches تبعا and المحتظر remain open. The wording إنا كنا لكم تبعا fits both 14:21 and 40:47 and counts as one dictionary position. The reported reading عتيا after وقرئ and the narrative gloss of طه remain outside the direct quotations.

## Other distinctions

- [والكتد](https://habib-ibrahim.github.io/ArabicLiterature/lisan-324.html?rank=2207) occurs in a definition of a star and three copies of a verse about the stars of Leo. Four other passages concern the area between the shoulders.
- [بريرة](https://habib-ibrahim.github.io/ArabicLiterature/lisan-324.html?rank=2284) names a woman in six hadith contexts. In برر the word designates a single fruit of the arak tree. The verse وشق بريرة remains open.
- [بقرن](https://habib-ibrahim.github.io/ArabicLiterature/lisan-324.html?view=horn) includes both a horn and an opponent. The two versions of the cupping report remain open because قرن allows a place name and a bull’s horn used as a cupping vessel.
- [الخازباز and والخازباز](https://habib-ibrahim.github.io/ArabicLiterature/lisan-324.html?view=cat) are searchable together. The same animal label covers flies and a cat. The variant buttons distinguish the two senses. The reader also brings together [الأرينة and الأرنبة](https://habib-ibrahim.github.io/ArabicLiterature/lisan-324.html?view=arina) without changing either spelling.

## Reproduction

Use Python 3.11 or later from this directory. The first command verifies the data and generates five CSV exports and an offline reader. The remaining commands require [the source edition and original annotation packs](../L03.1/README.md#sources), all earlier Lisān directories, the L02.24 lexical CSV and the [pinned reader files](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff). Use fresh output paths.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.24.html
python collect.py source.mARkdown ../.. source-tables
python publish.py source-tables rebuilt --ledger quran/Lexical-77796.csv
python verify.py --rebuilt rebuilt --ledger quran/Lexical-77796.csv --packs path/to/data/openiti_360f74a2cb9aafbf822916ff
```

The collector checks 258 original analysis packs. The verifier checks 313 fixed examples and all [1,264 witness records](controls.csv). The 921 pinned reader packs contain 29,472 passages and 667,366 tokens. Of those packs, 100 supply supporting passages only. The [2,328 links](support.csv) from 1,152 positions cover all five proposals for earlier holds and 799 new occurrences. The remaining [tribal name جشيب](https://habib-ibrahim.github.io/ArabicLiterature/lisan-324.html?token=89227) is defined within its line by وبنو جشيب بطن. The table excludes self-references. Repeated lines need not be independent witnesses.

Ibn Manẓūr, Lisān al-ʿArab, OpenITI Shamela0001687. See the [source and verse-reference credits](../L03.1/README.md#sources) and the [preceding commit](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/13244707b3ab69ed535da944e797acd07cad04bd). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

The [next 100 new spellings](next-100.csv) cover 800 positions, beginning with ظأب، الفسج، العطامسا، الأغلاث، مغافير. The [unrestricted ranking](remaining-top-100.csv) includes nine positions for صفر already under review. The new list includes الرأل in its place. With the 480 open positions, the next queue contains 1,280 distinct positions.
