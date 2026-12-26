# Lisān al-ʿArab · L03.22

[Reader](https://habib-ibrahim.github.io/ArabicLiterature/lisan-322.html) · [Earlier holds with new proposals](https://habib-ibrahim.github.io/ArabicLiterature/lisan-322.html?view=resolved) · [Open positions](https://habib-ibrahim.github.io/ArabicLiterature/lisan-322.html?view=hold) · [Coverage](coverage.csv) · [Analyses](readings.csv) · [Next 100 spellings](next-100.csv)

This pass covers all 388 open positions from [L03.21](../L03.21/README.md) and its [next 100 spellings](../L03.21/next-100.csv), ranks 2,001–2,100. Each new spelling occurs nine times in the queue. The readings are proposals for editorial review.

| Queue | Spellings | Positions | Proposed | Open |
| --- | ---: | ---: | ---: | ---: |
| Earlier holds | 248 | 388 | 8 | 380 |
| New spellings | 100 | 900 | 857 | 43 |
| Total | 348 | 1,288 | 865 | 423 |

The [rules](groups.txt) assign [201 analyses](vocabulary.txt) by occurrence in source order. Every position now has a proposal for 79 new spellings and three returning spellings. The [423 open positions](held.csv) belong to 266 spellings. The [notes](holds.txt) explain what remains uncertain. There are 115 positions with intervening headings. All 21 bracketed repetitions remain open, including the second مرابيع in Labīd’s verse.

Across 22 releases, 76,102 distinct positions have contextual selections. Of these, 135 revise earlier analyses and 75,967 address original gaps. Of the 187,222 original gaps, 111,255 remain across 62,733 spellings. That figure includes the 423 open positions in this pass. The source, earlier selections, Muṣḥaf ledger and AAW2 v4 records remain unchanged.

## Eight proposals for earlier holds

| Spelling | Positions | Evidence and limits |
| --- | ---: | --- |
| [قوادمه](https://habib-ibrahim.github.io/ArabicLiterature/lisan-322.html?rank=1925) | 4 | In حصص the words طائر أحصّ الجناح introduce Taʾabbaṭa Sharran’s verse. The definition of قوادم الطير under قدم supports the front wing feathers. The four occurrences transmit the same verse. The species is uncertain. |
| [خوق](https://habib-ibrahim.github.io/ArabicLiterature/lisan-322.html?rank=1937) | 2 | ونساء خوق supports a plural adjective agreeing with الآمنات. The comments on foolishness in سعفق and mange in خوق leave the precise sense uncertain. |
| [صفرا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-322.html?token=851581) | 1 | In the reported explanation for the month name, صفر الناس منا صفرا follows an account of people left without possessions. The explicit definition of a verbal noun meaning emptiness supports that analysis here. Two other occurrences remain open. |
| [ليجمع](https://habib-ibrahim.github.io/ArabicLiterature/lisan-322.html?token=683748) | 1 | The restriction on entry into Medina and the definition وجمع الناس تجميعا شهدوا الجمعة support a purpose clause referring to Friday prayer. This is a contextual inference. The report does not name the prayer. |

## Quotation, reported readings and ordinary uses

The [nine occurrences of المحتظر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-322.html?view=citations) show why the quotation and the lexical decision need separate records. The [comparison table](citation-contexts.csv) includes the following groups.

- Five occurrences quote all or part of Qurʾan 54:31. One gives the complete eight-word verse, one its last three words and three its last two words. At [the first occurrence](https://habib-ibrahim.github.io/ArabicLiterature/lisan-322.html?token=754894) the commentary explicitly allows both active and passive interpretations. The reference is identifiable and the local analysis remains open.
- Two [single-word reading reports](https://habib-ibrahim.github.io/ArabicLiterature/lisan-322.html?view=reading) follow the complete verse. One refers to the person gathering brushwood and the other explicitly explains the form with fatḥa as a place noun. The two reports are recorded separately from direct quotations.
- The other two occurrences modify الشيء and الشجر in constructions with به. Both have a proposed passive participle.

The attributions in [حظر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-322.html?token=755074) and [هشم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-322.html?token=2306989) read الفراء and العراقي respectively in this edition. Both are preserved. Repetition in different entries does not establish independent testimony.

The [reference review](reference-review.csv) also retains [تبعا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-322.html?token=1370583), which could refer to 14:21 or 40:47, and excludes the narrative use of طه from direct matches. Among [six parallels](parallels.csv), four agree with L02.24 in lemma, root and part of speech. Two have no local selection. Each token counts once even when two verse locations are possible.

## Morphology and sense

- [فذا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-322.html?view=fadha) represents the adjective فذّ in four positions, فـ followed by the demonstrative ذا in two and فـ followed by the accusative of ذو in three.
- [نجوما](https://habib-ibrahim.github.io/ArabicLiterature/lisan-322.html?view=nujum) is the verbal noun of نجم in the description of a tree, the plural of نجم in two references to stars and a term for instalments in six financial contexts.
- The explanations of [السديس](https://habib-ibrahim.github.io/ArabicLiterature/lisan-322.html?rank=2097) distinguish the animal from the tooth. The two passages in حقق and سنن mention different years. The linked text preserves the discrepancy.
- For [شملالي](https://habib-ibrahim.github.io/ArabicLiterature/lisan-322.html?rank=2045), readings follow the local explanation where it explicitly identifies the left hand or the she-camel. The bare quotation alone does not determine the referent.

## Reproduction

Use Python 3.11 or later from this directory. The first command verifies the data and generates five CSV exports and an offline reader. The remaining commands require [the source edition and original annotation packs](../L03.1/README.md#sources), all earlier Lisān directories, the L02.24 lexical CSV and the [pinned reader files](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff). Use fresh output paths.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.22.html
python collect.py source.mARkdown ../.. source-tables
python publish.py source-tables rebuilt --ledger quran/Lexical-77796.csv
python verify.py --rebuilt rebuilt --ledger quran/Lexical-77796.csv --packs path/to/data/openiti_360f74a2cb9aafbf822916ff
```

The collector checks 258 original analysis packs. The verifier checks 326 fixed examples and all [1,288 witness records](controls.csv). The 922 reader packs contain 29,504 passages and 673,457 tokens. Of those packs, 102 supply supporting passages only. The [1,937 links](support.csv) from 1,117 positions each locate a phrase in a specific passage.

Ibn Manẓūr, Lisān al-ʿArab, OpenITI Shamela0001687. See the [source and verse-reference credits](../L03.1/README.md#sources) and the [preceding release](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/25174e573453451b486de606014747b678e9b91b). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

The [next 100 new spellings](next-100.csv) cover 868 positions, beginning with الأرزة، ووجها، كالجوالق، الكمين. The [unrestricted ranking](remaining-top-100.csv) includes صفر, already under review at nine positions. The new list includes والبطين in its place. With 423 earlier holds the next queue contains 1,291 distinct positions.

