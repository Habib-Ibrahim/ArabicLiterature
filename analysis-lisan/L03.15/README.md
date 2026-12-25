# Lisān al-ʿArab · L03.15

[Search 1,369 positions](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html) · [Review 254 open cases](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?view=hold) · [Compare citations and glosses](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?view=citations) · [Counts by spelling](coverage.csv) · [Proposed analyses](readings.csv) · [Open cases in context](held.csv)

This pass covers the 247 open positions in [L03.14](../L03.14/README.md) and its [next 100 spellings](../L03.14/next-100.csv), ranks 1,301–1,400. The first 22 new spellings occur twelve times each, the other 78 eleven times each. The original reader had no selected analysis for any of the 1,369 positions.

| Queue | Spellings | Positions | Provisional | Open |
| --- | ---: | ---: | ---: | ---: |
| [Earlier holds](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?view=revisited) | 156 | 247 | 5 | 242 |
| [New spellings](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?view=fresh) | 100 | 1,122 | 1,110 | 12 |
| Total | 256 | 1,369 | 1,115 | 254 |

The [rules](groups.txt) assign 187 provisional analyses. They use group defaults with exceptions for individual positions. These proposals need editorial review. All occurrences have proposals for 88 new spellings and five returning spellings. The [hold notes](holds.txt) explain why each of the other 163 spellings has one or more open positions.

The first fifteen releases now contain 69,428 selections, comprising 69,293 proposed readings for original gaps and 135 revisions. Of 187,222 original gaps, 117,929 remain across 63,330 spellings, including this batch’s 254 open positions. This review preserves the original text, earlier selections, the Muṣḥaf ledger and the AAW2 v4 records.

## Five returning positions

| Word | Basis for the proposal | Limit |
| --- | --- | --- |
| [الظهر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?token=875492) | The explanation of ظهري turns to ظهر الكوفة and ظهر. Read ظَهْر. | The identity of أهل الظهر remains uncertain. |
| [الكراض](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?token=1279625) | The first occurrence names the disputed expression before the passage sets out both senses. | This mention leaves open whether the referent is the stallion or its semen. |
| [يزعب](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?token=1608968) | ثواب denotes bees in the parallel under ثوب. The gloss زعب النحل يزعب زعبا صوت supports a verb of sound. | The parallel reads يرعب with rāʾ. Both spellings remain as transmitted. |
| [خوصاء](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?token=268197) | The hollow in the simile and the gloss الغائرة العينين support the feminine of أخوص. | The omitted noun remains unspecified. |
| [سنق](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?token=759010) | The complement من أكل الشعير and the parallel explanation وقيل تغيرت رائحة فيه favour a verb. | The nearby فهو حمر also allows an adjectival interpretation. |

## Quotation, interpretation and title

A match within a verse needs at least two words in the ordinary search. That misses [طه](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?rank=1351), the entire first verse of Sūra 20. The [six direct occurrences](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?view=opening) include a reading followed by [all five words of Q 20:2](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?token=66024). The others cite the opening as letters or report a recitation. The reader and Ibn Masʿūd each say the word in one exchange. These two tokens represent a single report. The verification code tests the six positions against their local wording and the L02.24 verse boundaries.

Three more instances introduce interpretations such as يا رجل. The account about Moses with أي اطمئن remains open, and رب طه السورة uses the title in an explanation of a poetic line. The [44-row comparison](citation-contexts.csv) includes every instance of طه، ركابا، ركبانا، حديدا in the batch. Its eight direct parallels, seven glosses, two exclusions and 27 other uses are already counted in the audit. Compare فرجالا أو ركبانا with the gloss فصلوا ركبانا. Similarly, خيلا ولا ركابا paraphrases من خيل ولا ركاب.

The [34 contextual decisions](reference-review.csv) include 15 direct parallels, 13 glosses and six exclusions. Two short verbal matches use just two words. One of them, [مس سقر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?token=817966), illustrates a dialectal pronunciation and has no explicit attribution. With two longer matches carried forward, the [17 parallel positions](parallels.csv) point to twelve distinct word locations in L02.24. Both occurrences of قل هاتوا برهانكم retain three possible references. [تبعًا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?token=1370583) retains two references and remains open between collective and verbal noun.

Nine positions agree in lemma, root or key, and POS. Of the [seven differences](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?view=different), six agree on طه and INL but use طه as a local lookup key where the ledger leaves the root empty. The sole part-of-speech difference is [حديدا in Q 17:50](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?token=963763). Its coordination with حجارة supports the noun for iron here. The ledger has adjkabir. The new group also distinguishes the adjectival use of حديد for sharpness, and leaves one poetic instance open.

## Reproducing the audit

Excerpts include up to 72 Arabic words on either side for returning positions and 28 for new ones. Adjacent passages may supply up to 48 further words. [116 positions](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?view=heading) have intervening source headings with physical line numbers. All [14 bracketed repetitions](https://habib-ibrahim.github.io/ArabicLiterature/lisan-315.html?view=bracket) remain open, including the second tokens of نهاوند and القطنة. Align by ordinal or full token identifier. The parent_reason column preserves the earlier reason code.

Use Python 3.11 or later from this directory with new output paths to verify the release and generate five CSV exports and a searchable offline reader.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.15.html
```

A full rebuild uses the [L03.1 source edition and annotation packs](../L03.1/README.md), all fourteen earlier release directories, and the L02.24 lexical export. The collector reads 258 legacy analysis packs. The verifier checks the uncompressed JSON, the 44 comparison rows, the ledger comparisons and [235 fixed examples](controls.csv), including at least one of every proposed analysis.

```sh
python collect.py source.mARkdown ../.. source-tables
python publish.py source-tables rebuilt --ledger quran/Lexical-77796.csv
python verify.py --rebuilt rebuilt --ledger quran/Lexical-77796.csv
```

For the controls and evidence, 324 [reader packs](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff) were compared with the source, covering 10,368 passages and 241,342 tokens. The controls record the Git blob identifier for each fixed example. All [2,040 links](support.csv) from 1,180 positions were checked against those packs. The support phrases omit punctuation and each must match once in its specified passage. Repeated verse lines can share one source tradition. Offline verification checks the fixed records without downloading the packs.

## Sources

Ibn Manẓūr, Lisān al-ʿArab, [OpenITI](https://github.com/OpenITI/0725AH), 0711IbnManzurIfriqi.LisanCarab.Shamela0001687-ara1.mARkdown. See the [edition and verse-reference notices](../L03.1/README.md#sources) and [L03.14](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/23cee15f85d9f2aa2eae061caaaaccec4106a234). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

[The next 100 spellings](next-100.csv) cover 1,100 positions, beginning with بج، وراحت، عتود، الخناعي. The [unrestricted ranking](remaining-top-100.csv) gives the same order. Together with the 254 open cases, the next pass covers 1,354 positions.
