# Lisān al-ʿArab · L03.21

[Reader](https://habib-ibrahim.github.io/ArabicLiterature/lisan-321.html) · [Open positions](https://habib-ibrahim.github.io/ArabicLiterature/lisan-321.html?view=hold) · [Seven proposals for earlier holds](https://habib-ibrahim.github.io/ArabicLiterature/lisan-321.html?view=resolved) · [Coverage](coverage.csv) · [Analyses](readings.csv) · [Next 100 spellings](next-100.csv)

This pass revisits all 354 open positions from [L03.20](../L03.20/README.md) and reviews the [next 100 spellings](../L03.20/next-100.csv), ranks 1,901–2,000. Each new spelling occurs nine times in the queue. Every proposed reading awaits editorial review.

| Queue | Spellings | Positions | Proposed | Open |
| --- | ---: | ---: | ---: | ---: |
| Earlier holds | 227 | 354 | 7 | 347 |
| New spellings | 100 | 900 | 859 | 41 |
| Total | 327 | 1,254 | 866 | 388 |

The [rules](groups.txt) assign [206 analyses](vocabulary.txt) by occurrence in source order. Every position now has a proposal for 78 new spellings and one returning spelling. The [remaining 388 positions](held.csv) belong to 248 spellings. The [notes](holds.txt) explain what remains uncertain. In 105 contexts a heading intervenes between passages. All 20 bracketed repetitions remain open.

Across 21 releases, 75,237 positions have provisional selections. Of these, 135 revise earlier analyses and 75,102 address original gaps. Of the 187,222 original gaps, 112,120 remain across 62,815 spellings, including this pass’s 388 open positions. The source, earlier selections, Muṣḥaf ledger and AAW2 v4 records are unchanged.

## Earlier questions

- In the two occurrences of [وسحق سراويل وجرد شليل](https://habib-ibrahim.github.io/ArabicLiterature/lisan-321.html?rank=1842), the parallel with سراويل suggests a garment. The entries جرد and سحق describe worn clothing. The entry شلل places the garment either above or below the armour. The verse does not settle that detail. Both occurrences transmit the same verse.
- The reports under رمي and عمي have [في عمية في رميا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-321.html?rank=1812). The explicit vocalization of العميا in the commentary supports عِمِّيَّا in those reports. The text retains عمية. A third occurrence remains open.
- In [وحبض](https://habib-ibrahim.github.io/ArabicLiterature/lisan-321.html?token=1245915) a parallel verbal construction with السهم supports a past tense. For [علجن](https://habib-ibrahim.github.io/ArabicLiterature/lisan-321.html?token=2426600) the pairing with خلبن links a morphological example to the description of a she-camel. In [الأجناس المذكورة في عنبر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-321.html?token=908198), عنبر names the dictionary entry. The question أي عنبر عنى remains open.

## Word division and sense

- [فردت](https://habib-ibrahim.github.io/ArabicLiterature/lisan-321.html?view=faradat) has four passive and four active instances of ردّ preceded by فـ. In فردت بهذا الأمر the initial ف belongs to the root فرد.
- [للعرض](https://habib-ibrahim.github.io/ArabicLiterature/lisan-321.html?view=ard) includes عِرْض in the context of honour, عَرَض as an accident in contrast with a substance, and عَرْض in the grammatical discussion of ألا.
- In [جمعنا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-321.html?rank=1978) the final نا is the subject of seven verbs, the object in الحمد لله الذي جمعنا من شتّ, and a possessive suffix in من جمعنا.

## Quotation and commentary

The [comparison table](citation-contexts.csv) follows the 36 occurrences of رغبا، ذواتا، عفريت، عبثا. It includes six quotations, four glosses, one excluded match and 25 other uses. All 36 are already in the position count.

- The three occurrences of [ذواتا أفنان](https://habib-ibrahim.github.io/ArabicLiterature/lisan-321.html?view=verse) each quote the whole of Qurʾan 55:48. The two interpretations ذواتا أغصان and ذواتا ألوان are [glosses](https://habib-ibrahim.github.io/ArabicLiterature/lisan-321.html?view=gloss).
- The text introduces [يدعوننا رغبا ورهبا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-321.html?token=139679) as scripture. The corresponding verb in the ledger for 21:90 begins with و. A following explanation allows another vocalization and explicitly disclaims knowledge of anyone reading it that way.
- Compare [قال عفريت من الجن](https://habib-ibrahim.github.io/ArabicLiterature/lisan-321.html?token=898677) with [ومن قال عفريت فجمعه عفاريت](https://habib-ibrahim.github.io/ArabicLiterature/lisan-321.html?token=898736), which discusses the singular and plural. The commentary on the case of عبثا follows its quotation from 23:115.

The [12 reference decisions](reference-review.csv) include three complete verses, one fragment, two short quotations, four glosses and two exclusions. Together with one longer match, the [seven parallels](parallels.csv) agree with the L02.24 ledger in lemma, root and part of speech at six positions. In [إنا كنا لكم تبعا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-321.html?token=1370583), both 14:21 and 40:47 fit. The dictionary allows a collective noun and a verbal noun. The analysis remains open.

## Reproduction

Use Python 3.11 or later from this directory. The first command checks the release, exports five CSV tables and builds an offline reader. The remaining commands require [the source edition, original annotation packs](../L03.1/README.md#sources), all earlier Lisān directories, the L02.24 lexical CSV and the [numbered reader files](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff). Use fresh output paths.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.21.html
python collect.py source.mARkdown ../.. source-tables
python publish.py source-tables rebuilt --ledger quran/Lexical-77796.csv
python verify.py --rebuilt rebuilt --ledger quran/Lexical-77796.csv --packs path/to/data/openiti_360f74a2cb9aafbf822916ff
```

The collector checks 258 original analysis packs. The verifier checks 301 fixed examples and all [1,254 witness records](controls.csv). The 915 reader packs contain 29,280 passages and 658,587 tokens. Of these packs, 85 supply supporting passages only. The [1,874 links](support.csv) from 1,067 positions each locate a phrase in a specific passage. Repeated passages may transmit the same evidence.

Ibn Manẓūr, Lisān al-ʿArab, OpenITI Shamela0001687. See the [source and verse-reference credits](../L03.1/README.md#sources) and the [preceding release](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/3690d1bc2b0dff78268281438e9aa7bf72bd326d). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

The [next 100 new spellings](next-100.csv) cover 900 occurrences, beginning with ثمامة، ذال، شنة، شبوة. The [unrestricted ranking](remaining-top-100.csv) includes صفر, already under review at nine positions. The new list includes والصفراء in its place. With the 388 open positions, the next queue contains 1,288 distinct positions.

