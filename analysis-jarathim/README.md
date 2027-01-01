# L87.1 · الجراثيم المنسوب إلى ابن قتيبة

[Arabic review](https://habib-ibrahim.github.io/ArabicLiterature/jarathim.html) · [Studies](studies.csv) · [Glosses](glosses.csv.gz) · [Candidate gaps](gaps.csv.gz) · [Prosody](prosody.csv) · [Muṣḥaf comparison](alignment.csv.gz) · [Register](register.csv.gz) · [Manifest](manifest.json)

The pinned [OpenITI text](https://github.com/OpenITI/0300AH/blob/fd63638f690c1989966d9cc7612145fca19d878b/data/0276IbnQutaybaDinawari/0276IbnQutaybaDinawari.Jarathim/0276IbnQutaybaDinawari.Jarathim.Shamela0009228-ara1.mARkdown) describes the work as attributed to Ibn Qutayba. Its metadata names Muḥammad Jāsim al-Ḥumaydī as editor and the Ministry of Culture in Damascus as publisher. This audit leaves attribution open. The evidence comes from digital texts. No print images were collated.

All 55,858 positions in 5,356 passages match the source word sequence. The 65 heading and divider lines lie outside the numbering. Page references follow the digital markers. Offsets for words and source lines start at one. Reader passage indices start at zero.

## Read the register

The reader retains the AAW2 v4 phase 1 selection with L02.24 applied. All 290 earlier corrections are protected. The audit adds a separate layer of provisional readings. The native candidate lists contain multiple analyses at 46,711 positions and no analysis at 4,765 positions. Each of the 7,025 register rows has one outcome.

| Evidence | Supply | Split | Revise | Keep | Hold | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Individual studies | 99 | 57 | 114 | 85 | 32 | 387 |
| Prosody rules | 104 | 0 | 52 | 0 | 145 | 301 |
| Automatic proposals | 4,091 | 0 | 1,887 | 0 | 0 | 5,978 |
| Other open gaps | 0 | 0 | 0 | 0 | 359 | 359 |
| **Total** | **4,294** | **57** | **2,053** | **85** | **536** | **7,025** |

Among the 4,765 gaps, 4,294 receive a proposed analysis and 57 receive two component readings under the original ID. The remaining 414 await review. A further 122 positions already have an analysis but are held for review. Of the proposed revisions, 1,894 use a native candidate and 159 go beyond that list. These counts measure coverage. They do not measure accuracy.

The 125 studies include 58 with explicit comparisons to 50 distinct passages from *Lisān al-ʿArab*. Select a highlighted word to inspect the original and proposed triples in the register. Decisions stay in the local browser and can be exported as JSON. Each results view also supports CSV export.

## Examples

- [شمراخ and the grape cluster](https://habib-ibrahim.github.io/ArabicLiterature/jarathim.html?view=cases&at=34666). At 32,198 a palm stem bears dates. At 34,666 the author uses that object to explain part of a grape cluster, then expressly qualifies the naming. Compare the mountain at 27,739 and the horse's blaze at 36,985. A 35-word sequence beginning at 36,983 also appears in *Adab al-kātib*.
- [جرثومة النمل](https://habib-ibrahim.github.io/ArabicLiterature/jarathim.html?view=cases&at=51805). The text connects قرية, بلدة and جرثومة with the ants' dwelling. The parallel occurs under جرثم in the dictionary.
- [الإقواء](https://habib-ibrahim.github.io/ArabicLiterature/jarathim.html?view=cases&at=54767). The passage names Abū ʿAmr ibn al-ʿAlāʾ. In the digital *Lisān*, paragraph 127376 gives a related definition under his name. The closer phrasing with the al-Aʿshā example appears under Abū ʿAmr al-Shaybānī in paragraph 127379. Both attributions remain visible.
- [العلقةمضغة](https://habib-ibrahim.github.io/ArabicLiterature/jarathim.html?view=cases&at=106). The proposed division follows the construction in Q 23:14. The fused token interrupts exact matching. The search keeps the original segmentation.

## Scope of the indexes

- The glossary displays 4,127 passages with at least one word before the first colon. It includes introductions to quotations, incomplete explanations and passages with more than one gloss. The separate heading and word index contains 5,242 occurrences of selected spellings.
- The 4,765 gaps represent 4,222 different spellings. The lexical table stores comparison data by spelling, with up to two reader witnesses. All 3,757 witness anchors were checked against the pinned local text index. Each anchor identifies the article where a form occurs. It need not identify the word's own root. A shared spelling can have different senses. Some studies and supplement entries override automatic suggestions. The supplement and lexical table remain tentative, particularly for rare words, ambiguous prefixes and unvocalized forms.
- The prosody index follows 18 examples of 15 metres, including four varieties of rajaz. It shows the verse, sound-based scansion and 97 written feet in these examples. The continuous view preserves the source order even when the feet interrupt the scansion. A foot's root field is a lookup key. Scansion fragments and anomalous spellings can remain on hold. At 55,607 the protected reading of كل remains untouched. Study decisions take precedence over the prosody rules.
- The comparison with all 6,236 verses of the [Muṣḥaf](https://github.com/OpenITI/0025AH/blob/05bfb1cad632ff98d62c925c6a28c0e3b4e67a64/data/0001Quran/0001Quran.Mushaf/0001Quran.Mushaf.QuranAnalysis001-ara1.mARkdown) finds three non-overlapping runs covering 37 words, each with a unique match. It keeps the longest match from the earliest eligible position, requires six consecutive indexed words and respects passage and sura boundaries. Shorter citations such as Q 37:65 at 52,013 can be discussed separately.
- Comparison against 26 earlier works yielded 27 retained parallels in five works. The search requires at least 12 consecutive words, respects headings, limits seed positions and retains at most 12 examples per work. Verbal agreement alone does not establish a direction of transmission.

## Verification

Run the following commands at the repository root with Python 3.10 or later and assertions enabled.

```sh
python analysis-jarathim/verify.py
python analysis-jarathim/verify.py --corpus
python analysis-jarathim/propose.py
```

The first command checks the package. The second requires the corpus reader data, candidate files and L02.24 overlay. The third replays automatic proposals using earlier project rules and fixed editorial inputs. Reader JSON checksums apply after decompression. The candidate checksum applies to the compressed file.

For independent source comparison add `--source /path/to/jarathim` and `--mushaf /path/to/mushaf` with the pinned files to the corpus check. The optional `--lisan` directory contains the dictionary reader blocks listed in the manifest, named by first passage index with a `.json.gz` suffix. The checker verifies their Git blob IDs. The optional `--table` takes the local Lisān `text.gz` matching the manifest checksum. The package includes derived comparison records and omits the full local index.

OpenITI · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) · *Lisān al-ʿArab* · `0711IbnManzurIfriqi.LisanCarab.Shamela0001687-ara1.mARkdown`
