# Lisān al-ʿArab · L03.2

[Search the 29,292 occurrences](https://habib-ibrahim.github.io/ArabicLiterature/lisan-32.html) · [Open questions](https://habib-ibrahim.github.io/ArabicLiterature/lisan-32.html?view=hold) · [Coverage by spelling](coverage.csv) · [Readings and evidence](readings.csv)

This release processes every occurrence in [the 100-spelling L03.1 queue](../L03.1/next-100.csv). Each entry in that queue lacked both a selected form and a provisional preference. L03.2 adds a separate **provisional** analysis at 27,370 positions. It leaves 1,922 positions blank with reasons for review.

The readings were generated from spelling classes, context rules and position-specific decisions. They have not all been checked individually. The counts measure coverage. They do not measure accuracy. Some broad rules, particularly for nisbas, adjectives and letter names, can still include exceptions.

## Reading the evidence

| Example | Finding |
|---|---|
| [الأصمعي](https://habib-ibrahim.github.io/ArabicLiterature/lisan-32.html?rank=1) | All 2,671 occurrences receive a nisba reading. A name tag does not identify a unique person. |
| [حنيفة](https://habib-ibrahim.github.io/ArabicLiterature/lisan-32.html?rank=2) | The evidence distinguishes 1,563 personal-name uses, 24 tribal uses and two mentions of the spelling in discussions of the nisba حنفي. The two mentions share the proper-name key. |
| [الواو](https://habib-ibrahim.github.io/ArabicLiterature/lisan-32.html?rank=3) | We read 1,423 occurrences as the name of the letter. Together ten spellings of letter names account for 3,558 positions. |
| [الفرزدق](https://habib-ibrahim.github.io/ArabicLiterature/lisan-32.html?rank=18&variant=18b) | In the article فرزدق, the dictionary glosses the common noun with الرغيف and فتات الخبز. It also explains how the poet acquired the [same epithet](https://habib-ibrahim.github.io/ArabicLiterature/lisan-32.html?token=1756848). |
| [حديث](https://habib-ibrahim.github.io/ArabicLiterature/lisan-32.html?rank=21) | Of 351 held in L03.1, 97 now receive the noun reading and 18 the adjective. The other 236 remain open. Compare [حديث السن](https://habib-ibrahim.github.io/ArabicLiterature/lisan-32.html?token=314025) with [حديث ضيف إبراهيم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-32.html?token=1594758). |
| [تأكل](https://habib-ibrahim.github.io/ArabicLiterature/lisan-32.html?token=455132) | The explanation of damage to teeth or trees uses the verbal noun تَأَكُّل before يقع. Most other examples support the verb أَكَلَ. |
| [تأبط](https://habib-ibrahim.github.io/ArabicLiterature/lisan-32.html?rank=94) | In 86 cases, the first word of the quoted name تأبّط شرًّا retains its verbal morphology and a separate title marker. Seven are ordinary verbs and four remain open. No neighbouring token was changed. |

### A source line can change the analysis

At [word 44414](https://habib-ibrahim.github.io/ArabicLiterature/lisan-32.html?token=44414) the reader passage opens with حنيفة. The preceding physical line of the source ends وقال أبو. The previous reader passage ends differently. We preserve these two contexts separately. [118 decisions](source-links.csv) use the preceding source line, including 87 names and 31 report formulas. The evidence records the last Arabic tokens on that line. It does not silently merge the passages.

Token ordinals and physical lines start at 1. Reader passages start at 0. The line number is the start of the passage. Context windows show up to eight words on each side inside that passage. Separate fields show the end of the preceding reader passage or start of the next one at a boundary. The source and reader remain unchanged.

### Scope and conventions

The fixed key for an analysis is the edition, token identifier, surface and previous status. The previous status is ambiguous at 6,401 provisional positions and unresolved_candidate at 20,969. The compact reader file also records holds. A hold provides an explanation without selecting a lemma. The reader keeps the earlier record visible.

The [vocabulary](vocabulary.txt) uses the reader's existing part-of-speech codes. The @ character separates segments. In the root_or_key column, an unvocalized proper name or letter name can serve as a lookup key. These keys make no claim about etymology. We leave بزرج unvocalized. Generic noun tags avoid choosing a gender or plural paradigm for a letter name. The morphological lemma of a feminine adjective can be masculine. The displayed source spelling is preserved separately.

The global baseline contains 2,908,903 tokens and 187,222 blanks. L03.1 filled 9,466 blanks and revised 135 earlier readings. L03.2 fills 27,370 additional blanks. There are now **150,386 blanks across 64,518 spellings**, including the 1,922 held here. Together L03.1 and L03.2 cover 36,971 distinct changed or supplied readings. All 49 fully covered spellings in this pass remain subject to review.

The [40 parallel positions](parallels.csv) come from the earlier exact-string comparison. They provide references for comparison. No rule automatically copies a Qurʾānic analysis. One example in Q 79:25 remains open. The [11 Qurʾān proposals](../L03.1/quran-followup-11.csv) are unchanged. This work remains outside the 333 works of AAW2 v4 Phase I. There is no change to the model, the Qurʾān or other corpus works.

## What to examine next

- [Highest remaining frequencies](remaining-top-100.csv) covers 7,912 blanks, including الظهر (268), حديث (236) and تجمع (194). These require finer distinctions of sense and voice.
- [Next 100 new spellings](next-100.csv) covers 6,989 positions, beginning with قرنه, الغليظة and عرفة. This list excludes the spellings processed in L03.2. The two lists overlap and their totals must not be added.

## Verify and export

Use Python 3.10 or later with the standard library from this directory. Preserve file bytes and line endings. Choose new destinations. The viewer command uses the two L03.2 page files from the repository root.

```sh
python verify.py
python verify.py --export tables --offline Lisan-Audit-L03.2.html
```

The export creates all-29292.csv, provisional-27370.csv and held-1922.csv. The program regenerates the source-context digest from the compact lookup file, replays all rules and checks the reader payload, counts and [38 controls](controls.csv). The controls include the first three priorities and examples of contrasting interpretations. They link each occurrence to the exact Git blob of its published text pack. The publication check compared 32 text packs, comprising 1,024 passages and 27,529 tokens, with [Volumes 2](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/commit/545b00e3a9d5f04192c3b9f9078647494f1a807b). This comparison tests text and token alignment.

### Rebuild from source

Use [the exact L03.1 edition](../L03.1/README.md) of 0711IbnManzurIfriqi.LisanCarab.Shamela0001687-ara1.mARkdown as source.mARkdown. The script checks its SHA-256, the parent queue, the manifest, the analysis vocabulary and all 258 original analysis packs. It uses the parent scripts and index in the adjacent L03.1 directory. The controls are fixed witnesses and are checked separately from the rebuilt tables.

```sh
python collect.py source.mARkdown ../.. source-tables
python publish.py source-tables rebuilt
python verify.py --rebuilt rebuilt
```

The rebuild compares uncompressed JSON so that gzip header differences are immaterial. The [rule file](rules.py) contains the explicit exceptions. The complete decision list and context windows are stored losslessly in lookup.json.gz. The main reader checks reader.json.gz before showing an analysis. The browser search checks lookup.json.gz before displaying examples.

## Sources

Ibn Manẓūr, Lisān al-ʿArab, [OpenITI](https://github.com/OpenITI/0725AH), Shamela0001687, and [ArabicLiterature L03.1](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/345c8eef698ddbba5179aaa5afd147c1e66159a2). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The earlier [L03.1 source notices](../L03.1/README.md#sources) document the reference data for the verse numbers.
