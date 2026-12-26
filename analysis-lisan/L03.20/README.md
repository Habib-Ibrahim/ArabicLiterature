# Lisān al-ʿArab · L03.20

[Reader](https://habib-ibrahim.github.io/ArabicLiterature/lisan-320.html) · [Open cases](https://habib-ibrahim.github.io/ArabicLiterature/lisan-320.html?view=hold) · [Seven new proposals for earlier holds](https://habib-ibrahim.github.io/ArabicLiterature/lisan-320.html?view=resolved) · [Coverage](coverage.csv) · [Analyses](readings.csv) · [Open positions](held.csv)

This pass covers every open position from [L03.19](../L03.19/README.md) and its [next 100 spellings](../L03.19/next-100.csv), ranks 1,801–1,900. The first 12 spellings occur ten times each and the other 88 occur nine times each.

| Queue | Spellings | Positions | Proposed | Open |
| --- | ---: | ---: | ---: | ---: |
| Earlier holds | 211 | 325 | 7 | 318 |
| New spellings | 100 | 912 | 876 | 36 |
| Total | 311 | 1,237 | 883 | 354 |

The [rules](groups.txt) assign [185 analyses](vocabulary.txt) with exceptions by occurrence in source order. All positions have a proposal for 79 new and five returning spellings. The [hold notes](holds.txt) explain the remaining questions under 227 spellings. Each assignment is provisional and needs editorial review.

The 20 releases have 74,371 distinct selections. Of these, 135 revise earlier analyses and 74,236 address gaps. Of the 187,222 original gaps, 112,986 remain across 62,894 spellings, including the 354 open positions in this pass. The source, earlier selections, Muṣḥaf ledger and AAW2 v4 records are unchanged.

## Earlier questions

- In the two occurrences of [عكرشة](https://habib-ibrahim.github.io/ArabicLiterature/lisan-320.html?rank=1211), the same verse describes the prey in the wolf’s throat. The entry نعق introduces an image of hares, سعع identifies the wolf, and عكرش defines the female hare. The two citations share a poetic source.
- In [عصل](https://habib-ibrahim.github.io/ArabicLiterature/lisan-320.html?token=2581046), the juxtaposition with ناب supports an adjective describing a sword. The separate use involving a dog remains open. [غضف](https://habib-ibrahim.github.io/ArabicLiterature/lisan-320.html?token=1614972) probably describes the group’s hair, though the excerpt is short.
- The explanation of عرنة and the comparison with عرك suggest the intensive [صِرِّيع](https://habib-ibrahim.github.io/ArabicLiterature/lisan-320.html?token=2425845), a person who repeatedly throws opponents. For [قوادم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-320.html?token=949085) the analysis follows the transmitted account of wing feathers while retaining Ibn Barrī’s objection to the wording. The comparison with saffron and the following line support a passive sense for [عليل](https://habib-ibrahim.github.io/ArabicLiterature/lisan-320.html?token=1694132).

## Context and word division

Compare [أنواء](https://habib-ibrahim.github.io/ArabicLiterature/lisan-320.html?view=anwa) in references to stars and rain with the two examples of أنواء الرضيخ, where the noun refers to date stones. In [تأثم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-320.html?view=taathum), the distinction is between تَأَثَّمَ, avoiding sin, and تَأْثَمُ, incurring it. [خازباز](https://habib-ibrahim.github.io/ArabicLiterature/lisan-320.html?rank=1839) can represent a sound, a throat ailment or a plant.

In the entry هيد, [ذ](https://habib-ibrahim.github.io/ArabicLiterature/lisan-320.html?token=648716) occupies a separate paragraph between آ and نت. It remains open. The reader preserves the paragraph boundaries. Adjacent passages and intervening headings help explain such divisions. There are 115 positions with intervening headings and 20 bracketed repetitions, all of the latter open.

## Quotations and explanations

The [comparison table](citation-contexts.csv) follows all 45 occurrences of توارت، ثقالا، ائتوني، مآب، يتيما in this batch. It distinguishes 13 direct parallels, one gloss, six exclusions and 25 other uses. All are already included in the position count.

- The entry طيب quotes طوبى لهم وحسن مآب and then repeats the last two words when discussing case. The surrounding quotation identifies the two fragments with Qurʾan 13:29. Compare [مآب as a place name](https://habib-ibrahim.github.io/ArabicLiterature/lisan-320.html?token=74416) in the verse of Ibn Rawāḥa.
- [ائتوني بقطر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-320.html?token=58625) explains the construction in 18:96. In a report about prayer, حين توارت بالحجاب precedes the explicit quotation حتى توارت بالحجاب. The [reference review](reference-review.csv) distinguishes the two.
- The 18 decisions comprise eight short quotations, two identified fragments, one gloss and seven exclusions. With four longer matches, the [14 parallels](parallels.csv) agree with the L02.24 ledger in lemma, root and POS at 11 positions. The two instances of يتيما in 90:15 differ in POS label (`adjfaiil` here and `adjsplmsinplu` in the ledger). The difference alone does not establish an error. [تبعا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-320.html?token=1370583) remains open, with two possible verse locations.

## Reproduction

Use Python 3.11 or later from this directory. The first command verifies the release, generates five CSV exports and builds an offline reader. The remaining commands require [the source edition, original annotation packs](../L03.1/README.md#sources), all earlier Lisān directories, the L02.24 lexical CSV and the [numbered reader files](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff). Use fresh output paths.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.20.html
python collect.py source.mARkdown ../.. source-tables
python publish.py source-tables rebuilt --ledger quran/Lexical-77796.csv
python verify.py --rebuilt rebuilt --ledger quran/Lexical-77796.csv --packs path/to/data/openiti_360f74a2cb9aafbf822916ff
```

The collector checks 258 original analysis packs. The verifier checks 262 fixed examples and all [1,237 witness records](controls.csv). The 909 reader packs contain 29,088 passages and 665,010 tokens. Of those packs, 87 supply supporting passages only. The [1,622 links](support.csv) from 1,040 positions each locate a phrase in a specific passage. Repeated passages may transmit the same evidence.

Ibn Manẓūr, Lisān al-ʿArab, OpenITI Shamela0001687. See the [source and verse-reference credits](../L03.1/README.md#sources) and the [preceding release](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/d5c20c4ba10c466560223c7410d4676ff363aa41). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

The [next 100 spellings](next-100.csv) cover 900 occurrences, beginning with رغبا، رقيبها، جوارس، مراضيع. The [unrestricted ranking](remaining-top-100.csv) is identical. With 354 earlier holds, the next queue contains 1,254 positions.
