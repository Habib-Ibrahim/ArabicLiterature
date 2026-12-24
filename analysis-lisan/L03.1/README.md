# Lisān al-ʿArab · L03.1

[Search the dictionary](https://habib-ibrahim.github.io/ArabicLiterature/dictionary.html) · [Verse readings](https://habib-ibrahim.github.io/ArabicLiterature/dictionary.html?view=readings) · [Report formulas](https://habib-ibrahim.github.io/ArabicLiterature/dictionary.html?view=hadith) · [Next 100 spellings](next-100.csv)

This first pass covers the structure and annotation coverage of the entire reader edition. It adds 9,601 contextual readings to **Lisān al-ʿArab**. The work lies outside the 333 works of AAW2 v4 Phase I. The original OpenITI text, earlier analysis files, Phase I releases and [Qurʾān L02.24](../../analysis-v4-phase1/L02.24.md) remain unchanged. The reader shows the added reading above the earlier record. No training data or corpus-wide rule was changed.

## What changed in the index

The original 9,155 tags include personal names and other continuations. For instance, five labels عمر belong to quotations. The article [عمر](https://habib-ibrahim.github.io/ArabicLiterature/dictionary.html?line=94569) starts in a paragraph, as do [فتح](https://habib-ibrahim.github.io/ArabicLiterature/dictionary.html?line=47494) and [أجأ](https://habib-ibrahim.github.io/ArabicLiterature/dictionary.html?line=607).

The revised index attaches 91 labels to the surrounding article, restores 275 openings and adds 12 closing sections. That gives **9,339 articles and 12 sections** under 9,343 distinct titles. The list preserves brief stubs and repeated titles. The segmentation remains open to philological revision. See [boundary decisions](boundaries.csv) and [surrounding text](evidence.csv).

Of these 9,351 records, 8,083 have at least one separate reader passage. The remaining 1,268 show the available opening without linking to a neighbouring article. We changed 35 links on retained headings. We display the last source page marker before the heading. In 116 cases this differs from the earlier reader marker, which can reflect the start of the first passage on another page.

Source lines and token ordinals start at 1. Passage numbers start at 0. Line ranges include both endpoints. The 304,003 physical lines yield 132,076 reader passages and 2,908,903 tokens. Of these, 13,364 tokens lie outside the assigned article boundaries. The [coverage table](article-coverage.csv) includes these tokens.

## What the Qurʾān tells us about this dictionary

We examined the 77,796 lexical rows of L02.24, which represent 77,797 reader tokens. The [key table](quran-keys.csv) retains rows with one eligible lexical component and a three- or four-letter Arabic root in the stored analysis. The 50,745 positions supply 1,699 distinct keys.

| Best route to the text | Keys | Positions |
|---|---:|---:|
| Exact title | 1,498 | 45,589 |
| Weak final letter candidate | 140 | 3,152 |
| Spelling candidate | 19 | 926 |
| Editorial spelling | 1 | 1 |
| Pointer to a discussion | 38 | 1,041 |
| Citation only | 3 | 36 |

A lookup helps locate evidence. A spelling match alone cannot establish the root or sense in a particular passage. For instance, [زلزل](https://habib-ibrahim.github.io/ArabicLiterature/dictionary.html?root=زلزل) points into زلل. For [أوي](https://habib-ibrahim.github.io/ArabicLiterature/dictionary.html?root=أوي) the relevant passage depends on whether the question concerns آية or أوى. The [55 reference records](references.csv) give the supporting source lines. The three citation-only keys are وصي, وصى and أيوب.

A separate comparison found 3,799 maximal exact word sequences of five or more words within a single reader passage and a single verse. At each of the 19,376 distinct Lisān positions we compared the longest match or matches with the earlier form reading, falling back to its provisional preference. We found 11,785 identical readings, 5,214 part-of-speech differences, 1,429 lexical-root differences, 565 other differences, 380 blanks and 3 conflicting parallels. These counts describe the earlier layer. Common wording and different analyses can both be legitimate.

We selected 135 positions in 117 passages where a complete verse matched, the longest alignment was unique and the context supported the target reading. They represent 91 verses. The [decision records](decisions.jsonl) preserve the earlier readings, including 63 forms and 72 preferences. The [witness list](witnesses.csv) records the source text and analysis file identities for each token, checked against 100 text packs and 82 analysis packs.

| Form | Positions | Interpretation |
|---|---:|---|
| على | 38 | Preposition without an added first-person pronoun |
| الذين and والذين | 37 | Plural relative pronoun, preserving the conjunction where present |
| إلا | 25 | Exception or restriction |
| كل | 20 | Nominal كُلّ |
| ربك | 15 | رَبّ with the attached pronoun ك |

## How حديث changes the count

Before L03.1 the reader held 1,696,661 form selections, 1,025,020 preferences and 187,222 positions without either. These are counts of coverage, independent of accuracy. The comparison used all [258 original analysis packs](legacy-packs.csv).

The most frequent blank was حديث. In [حدث, source line 32716](https://habib-ibrahim.github.io/ArabicLiterature/dictionary.html?root=حديث), Ibn Manẓūr gives الخبر and the plural أحاديث. We supplied **حَدِيث / حدث / ismtak** at 9,466 positions in 3,216 articles by a contextual rule. The immediate preceding token in the same passage had to be وفي (8,263), ومنه (868) or في (335). We checked that none was followed by عهد, العهد, سن or السن. The rule selected these readings automatically. Individual senses have yet to be reviewed. Each is tied to a specific blank token. See [the retained 351 cases](hadith-review.csv), including حديث السن and حديث عهد.

The 135 verse decisions replace existing selections. Only the 9,466 formula readings reduce the number of blanks. **177,756 remain.** The [initial top 100](first-100.csv) cover 38,758 positions. The [new top 100](next-100.csv) cover 29,292. The next three priorities are الأصمعي (2,671), حنيفة (1,589) and الواو (1,423). The full earlier table groups 64,567 spellings. To recover the current frequencies from it, change only حديث from 9,817 to 351.

### A question for the next Qurʾān revision

In «وهل أتاك حديث موسى» (Q 20:9), حديث names what reached the addressee. The published tag treats it as an adjective. We found [11 such positions](quran-followup-11.csv) where QAC and MASAQ both support a noun. We propose changing the stem tag from `adjkabir` to `ismtak`, keeping the preposition in لحديث (Q 33:53). These proposals emerged after the L02.24 review queue was closed. None is applied to the Qurʾān in L03.1.

## Verify or export

Run from this directory with Python 3.10 or later and the standard library. Use a new directory for the export. Git users should preserve the original line endings.

```sh
python verify.py
python verify.py --export tables
```

The export unpacks the five compressed CSV files, copies the other tables and writes a single `readings-9601.csv` with token identifiers, context, method and before and after readings. The reader uses `decisions.jsonl` and `hadith.json`. The dictionary uses `lookup.json.gz`. All three payloads are checked by the browser. The legacy root index remains available.

## Rebuild from source

Use the [OpenITI 0725AH collection](https://github.com/OpenITI/0725AH), file `0711IbnManzurIfriqi.LisanCarab.Shamela0001687-ara1.mARkdown`, SHA-256 `34fa56710a5b701532a34cb70f8fe440b261e80ae3c40d9667d18b65be7ed86d`. Supply this file as `source.mARkdown`. The code checks the exact source bytes. The base repository at [a98e4f0](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/a98e4f0bbe5a94430b451f5b1ef630ea38ca3092) holds the original index, manifest, analyses and L02.24 ledgers. The text witness identifiers refer to [Volumes 2](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/commit/545b00e3a9d5f04192c3b9f9078647494f1a807b).

The editorial inputs are `boundaries.csv`, `locators.csv` and `witnesses.csv`. The scripts check their positions and regenerate the tables. Rebuilding does not repeat the editorial judgement. Run these commands from this directory in a checkout with the analysis packs available.

```sh
python ../../analysis-v4-phase1/mushaf/L02.24/restore.py quran
python rebuild.py source.mARkdown ../../lisan-root-index.json.gz rebuilt
python compare.py source.mARkdown quran/Lexical-77796.csv ../.. rebuilt
python hadith.py source.mARkdown ../.. rebuilt
python link.py source.mARkdown quran/Lexical-77796.csv rebuilt
python priorities.py quran/All-77797.csv rebuilt
python verify.py --rebuilt rebuilt
```

Rebuilding compares uncompressed content so gzip metadata can vary. The checksums cover the distributed files. The browser selects only the matching edition, stable token identifier, surface and prior record. Removing the additional layer restores the earlier display without changing any source tokens.

## Sources

- [Quranic Arabic Corpus, morphology v0.4](https://corpus.quran.com/), © 2011 Kais Dukes, and [Tanzil](https://tanzil.net/). Original notices follow.
- M. Sawalha and colleagues, [MASAQ dataset](https://doi.org/10.17632/9yvrzxktmr.6), [CC BY-NC 3.0](https://creativecommons.org/licenses/by-nc/3.0/). The comparison used the [CSV transcription](https://github.com/umarcodes/masaq-quran-morphology-csv), Git blob 6ecc5052032dcc6287d069724949c1c695c6c0d4. It groups segments into reader words and cites comparison labels. The transcription was not assumed to be identical to a specific archival revision.
- Reader text and editorial analyses from ArabicLiterature and OpenITI, CC BY-NC-SA 4.0.

```text
# PLEASE DO NOT REMOVE OR CHANGE THIS COPYRIGHT BLOCK
#====================================================================
#
#  Quranic Arabic Corpus (morphology, version 0.4)
#  Copyright (C) 2011 Kais Dukes
#  License: GNU General Public License
#
#  The Quranic Arabic Corpus includes syntactic and morphological
#  annotation of the Quran, and builds on the verified Arabic text
#  distributed by the Tanzil project.
#
#  TERMS OF USE:
#
#  - Permission is granted to copy and distribute verbatim copies
#    of this file, but CHANGING IT IS NOT ALLOWED.
#
#  - This annotation can be used in any website or application,
#    provided its source (the Quranic Arabic Corpus) is clearly
#    indicated, and a link is made to http://corpus.quran.com to enable
#    users to keep track of changes.
#
#  - This copyright notice shall be included in all verbatim copies
#    of the text, and shall be reproduced appropriately in all works
#    derived from or containing substantial portion of this file.
#
#  Please check updates at: http://corpus.quran.com/download

# PLEASE DO NOT REMOVE OR CHANGE THIS COPYRIGHT BLOCK
#====================================================================
#
#  Tanzil Quran Text (Uthmani, version 1.0.2)
#  Copyright (C) 2008-2009 Tanzil.info
#  License: Creative Commons BY-ND 3.0 Unported
#
#  This copy of quran text is carefully produced, highly
#  verified and continuously monitored by a group of specialists
#  at Tanzil project.
#
#  TERMS OF USE:
#
#  - Permission is granted to copy and distribute verbatim copies
#    of this text, but CHANGING IT IS NOT ALLOWED.
#
#  - This quran text can be used in any website or application,
#    provided its source (Tanzil.info) is clearly indicated, and
#    a link is made to http://tanzil.info to enable users to keep
#    track of changes.
#
#  - This copyright notice shall be included in all verbatim copies
#    of the text, and shall be reproduced appropriately in all files
#    derived from or containing substantial portion of this text.
#
#  Please check updates at: http://tanzil.info/updates/
#
#====================================================================


```
