# Lisān al-ʿArab · L03.26

[Review page](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html) · [Earlier holds with proposals](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?view=resolved) · [New holds](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?view=newholds) · [All open positions](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?view=hold) · [Coverage](coverage.csv) · [Analyses](readings.csv) · [Next 100 spellings](next-100.csv)

This pass revisits all 488 open positions in [L03.25](../L03.25/README.md) and examines the [next 100 spellings](../L03.25/next-100.csv), ranks 2,401–2,500. Each new spelling occurs eight times. The proposals await editorial review. The underlying OpenITI text, AAW2 v4 records, earlier Lisān selections and L02.24 Muṣḥaf ledger remain unchanged.

| Queue | Spellings | Positions | Proposed | Open |
| --- | ---: | ---: | ---: | ---: |
| Earlier holds | 305 | 488 | 9 | 479 |
| New spellings | 100 | 800 | 781 | 19 |
| Total | 405 | 1,288 | 790 | 498 |

The [groups](groups.txt) assign [257 analyses](vocabulary.txt) to occurrences in source order. Proposals cover every occurrence of 85 new and four returning spellings. The [498 open positions](held.csv) cover 316 spellings. Their [notes](holds.txt) explain what remains uncertain. All 27 bracketed positions remain open, including [عجافا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?token=1603349). The reader shows intervening source headings at 104 positions.

Across 26 releases, 79,295 distinct positions have selections. Of these, 135 revise earlier analyses and 79,160 address original gaps. Of the 187,222 original gaps, 108,062 remain across 62,383 spellings, including this batch’s 498 holds.

## The first five spellings

| Spelling | Proposed | Context |
| --- | ---: | --- |
| [الخلصاء](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?rank=2401) | 8 | A place or watering site. Some reports locate it in al-Dahnāʾ. |
| [تلتحصني](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?rank=2402) | 8 | The verb after لم and its object suffix recur in a line of verse and the explanations of that line. |
| [النبوح](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?rank=2403) | 6 | The dictionary discusses groups of people and the noise of a settlement. Two lines leave the referent unclear. |
| [مرحى](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?view=marha) | 8 | Five exclamations of approval, one plural of مَرِح, the name of a she-camel and a place at Basra. |
| [أشوس](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?rank=2405) | 8 | Seven contexts concern a look or bearing. One explains the plural الشوس as tall people. |

## Readings to compare

- [سليمة and وسليم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?view=stones) occur side by side in سلم. The mention of flat stones supports a nominal reading of both, resolving the lexical category of the earlier hold. The proposals leave the vowel patterns unspecified.
- [الديلم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?token=2160807) is provisionally a personal name where the dictionary explicitly prefers that interpretation. The note preserves the disagreement between ابن ناسك and ابن باسل. Three other occurrences of the verse remain open.
- [سواما](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?view=sawam) refers to grazing livestock in six passages, including a comparison. The other occurrences illustrate the dual in سامّ أبرص and the verbal noun of ساوم. The unusual spelling of the dual is preserved.
- [الحبير](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?rank=2494) covers clouds, woven garments and the froth of a camel’s saliva. For the last sense, the note records al-Azharī’s preference for الخبير while preserving the printed ح.

## Quotation boundaries

The [comparison table](citation-contexts.csv) and [reader filter](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?view=citations) include 64 occurrences of مرحى، أفاويق، جلاله، أسلمته، صلدا، ووترا، الأبكم، بعرفة and six returning positions. The [reference review](reference-review.csv) identifies 20 positions for closer examination. The other 50 show uses of the same words for comparison.

| Role | Positions | Interpretation |
| --- | ---: | --- |
| Direct quotation | 3 | [صلدا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?token=579035), [المحتظر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?token=754894) and [تبعا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?token=1370583). The last two remain open. |
| Reported reading | 1 | [عتيا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?token=2729451) follows وقرئ. The spelling alone does not distinguish the readings. |
| Commentary | 1 | [الأبكم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?token=2040654) identifies a person after وهو كل على مولاه. The verse has أبكم without the article at 16:76:6. |
| Excluded from direct quotation | 15 | The target lies outside the quotation or belongs to a different report. For example, [جلاله](https://habib-ibrahim.github.io/ArabicLiterature/lisan-326.html?token=426974) completes the definition of سبحة الله before the quotation from 73:7. |

The phrase فتركه صلدا follows قال الله عز وجل. Its two words match 2:264:26–27. The [ledger comparison](parallels.csv) keeps the shared lemma صَلْد and root صلد alongside the Lisān tag `adjfa3l` and the ledger tag `adjsplmsinplu`. The two references to 14:21 and 40:47 for إنا كنا لكم تبعا represent one occurrence with two possible sources.

## Reproduction

Use Python 3.11 or later from this directory. The first command verifies the data and generates five CSV exports and an offline reader. The remaining commands require [the source edition and original annotation packs](../L03.1/README.md#sources), all earlier Lisān directories, the L02.24 lexical CSV and the [pinned reader files](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff). Use fresh output paths.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.26.html
python collect.py source.mARkdown ../.. source-tables
python publish.py source-tables rebuilt --ledger quran/Lexical-77796.csv
python verify.py --rebuilt rebuilt --ledger quran/Lexical-77796.csv --packs path/to/data/openiti_360f74a2cb9aafbf822916ff
```

The collector checks 258 original analysis packs. The verifier checks 436 fixed examples and all [1,288 witness records](controls.csv). The 979 pinned reader packs contain 31,328 passages and 709,968 tokens. Of those packs, 150 supply supporting passages only. The [2,872 links](support.csv) from 1,206 positions cover every new occurrence and all nine proposals for earlier holds. The table excludes self-references. Links can point to related passages, explanations or evidence of ambiguity.

Ibn Manẓūr, Lisān al-ʿArab, OpenITI Shamela0001687. See the [source and verse-reference credits](../L03.1/README.md#sources) and the [preceding commit](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/21b23fad140a47e4bf10a86323a54dc74af2129d). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

The [next 100 new spellings](next-100.csv) cover 800 positions, beginning with الدوابر، ذبر، بذال، عسيفا، للأرنب. The [unrestricted ranking](remaining-top-100.csv) includes nine positions for صفر already under review. The new list includes الأمقه in its place. With the 498 open positions, the next queue contains 1,298 distinct positions.

