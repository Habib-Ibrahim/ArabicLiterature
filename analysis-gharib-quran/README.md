# L84.1 · غريب القرآن لابن قتيبة

[Arabic review](https://habib-ibrahim.github.io/ArabicLiterature/gharib-quran.html) · [Muṣḥaf comparison](https://habib-ibrahim.github.io/ArabicLiterature/gharib-quran.html?view=verses) · [Individual readings](studies.csv) · [Comparison data](alignment.csv.gz) · [Register](register.csv.gz) · [Manifest](manifest.json)

The numbered text comprises 56,332 positions in 4,893 reader passages. The source metadata names Aḥmad Ṣaqr as editor. The pinned OpenITI file has the designation `inProgress`. All surface forms were matched to that file and checked against the AAW2 v4 phase 1 selection with L02.24 applied. All 595 earlier corrections, source readings, candidate lists, selections and identifiers remain in place. The audit is a provisional layer based on the digital texts. No printed page or manuscript image was collated.

## Evidence and decisions

| Evidence | Revise | Fill gap | Split | Retain | Defer | Positions |
|---|---:|---:|---:|---:|---:|---:|
| Individual readings in 154 studies | 79 | 166 | 1 | 68 | 15 | 329 |
| Automatic comparison with L02.24 Muṣḥaf selections | 3,415 | 105 | 0 | 0 | 0 | 3,520 |
| Other automatic proposals | 1,217 | 57 | 0 | 0 | 0 | 1,274 |
| Other gaps without a proposal | 0 | 0 | 0 | 0 | 278 | 278 |
| Register | 4,711 | 328 | 1 | 68 | 293 | 5,401 |

The baseline includes 614 gaps, each with an empty native pool. Seven individually deferred readings are gaps. Eight have an existing analysis. After the 328 proposed completions and one proposed split of «ماوراءها», 285 gaps remain unresolved. The split preserves the original identifier. Of 4,711 proposed revisions, 3,455 use a triple in the native pool and 1,256 fall outside it. A position absent from the register has no finding in this release.

The 329 individual decisions use their surrounding passages, the author's explanations and selected parallels. Thirty-five studies cite 42 distinct passages from Lisān al-ʿArab. The 4,794 automatic proposals require review. The analyst should check the reading in context before accepting a suggested transfer, especially where the same consonantal form can represent more than one reading.

## Comparing the witnesses

The index records every balanced pair of braces in this OpenITI text. It covers 13,090 positions in 3,756 excerpts. Expressions in ordinary parentheses, between quotation marks and outside delimiters may also quote scripture. The comparison treats each brace span separately and preserves the numbering of the commentary.

| Outcome | Excerpts |
|---|---:|
| One exact match starting in the verse or range from the current heading | 3,387 |
| One exact match elsewhere in the same sura | 77 |
| One exact match elsewhere in the Muṣḥaf, including introductory citations | 208 |
| Several exact matches in the preferred scope | 52 |
| Individually documented differences | 31 |
| Closing formula «تم الكتاب بحمد الله تعالى» | 1 |

Matching uses contiguous numbered surface tokens without character folding or clitic splitting. It allows verse boundaries within the same sura. The search prioritizes the numbered verse range, then its sura, then the whole Muṣḥaf. For a single word outside the expected range, multiple matches remain open even if one lies in the same sura. An exact match establishes the word sequence only. A heading can govern several citations, and an isolated word may match a passage other than the one the author is discussing.

Of the 156 native gaps within braces, 50 have individual proposals and 105 have proposals from the Muṣḥaf alignment. The second «أفتمارونه» remains open at position 46886. Automatic transfers require a unique match in the numbered range and an actual decision at the corresponding Muṣḥaf position. No automatic transfer is made from the other matching categories. Earlier protected decisions and individually studied words take priority. Other automatic rules use short patterns in the commentary and stop at brace, passage, heading and strong punctuation boundaries. The closing passage is excluded from automation.

The file has 112 sura headings. It passes from al-Kawthar at line 9555 to al-Lahab at line 9574 without separate headings for al-Kāfirūn and al-Naṣr. The index respects this sequence and retains the names found in the commentary. It makes no claim about the cause of the omission or the state of any print or manuscript.

### Examples

- [المحتظر](https://habib-ibrahim.github.io/ArabicLiterature/gharib-quran.html?view=cases&at=47539) can name the enclosure or its maker. The commentary explicitly mentions fatḥ on the ẓāʾ for one reading.
- [يصدر الرعاء](https://habib-ibrahim.github.io/ArabicLiterature/gharib-quran.html?view=cases&at=36847) illustrates the difference between returning and bringing animals back.
- [فأجمعوا أمركم](https://habib-ibrahim.github.io/ArabicLiterature/gharib-quran.html?view=verses&no=1248) is interrupted after the conjunction by «ادعوا», a supplied verb in the explanation.
- [الذين and اللذين](https://habib-ibrahim.github.io/ArabicLiterature/gharib-quran.html?view=verses&no=2778) differ in the two digital witnesses. «أضلانا» and «نجعلهما» support a dual referent. The existing relative-pronoun record is protected.
- [Other parallels](https://habib-ibrahim.github.io/ArabicLiterature/gharib-quran.html?view=pairs) include 23 exact runs in eight books, twelve from Gharīb al-ḥadīth. The search examined L29.1, L48.1, L54.1, L61.1, L62.1, L74.1, L75.1 and L77.1–L83.1. It used the first 24 starts of each 12-token sequence in this work, extended matches without crossing source headings and retained at most 12 non-overlapping examples per pair, longest first. Shared scripture or poetry may account for the match. The comparison establishes no direction of borrowing.

## Reproduction

The Python programs use the standard library. Run with Python 3.10 or later and assertions enabled from the repository root.

```sh
python analysis-gharib-quran/verify.py
python analysis-gharib-quran/verify.py --corpus
python analysis-gharib-quran/propose.py
```

The first command checks the package. The second uses the underlying reader data, candidate file, overlay, Muṣḥaf and parallel texts. The third reproduces the automatic proposals using the earlier published layers and individual decisions as inputs. With the corpus check, pass `--source PATH` for the pinned commentary to recompute the full alignment. Supply `--mushaf PATH` for the exact Muṣḥaf file and `--lisan DIRECTORY` for the dictionary blocks in the separate volume repository recorded in the manifest. Each block is named by its starting passage index followed by `.json.gz`.

- Token ordinals, excerpt numbers and source lines start at 1. Reader passage indices start at 0. Both endpoints of each interval are inclusive.
- `alignment.py` reproduces the textual matches. `differences.txt` records the separately checked comparisons. `alignment.json.gz` stores ordered excerpt records and a Muṣḥaf verse index. Its hits give the first verse index, starting ordinal and last verse index. For a different reading, the comparison link opens the verse at its first token. The 31 differing spans include four around explanatory insertions. An insertion can affect more than one span.
- `L84.1/reader.json.gz` contains register rows, contexts, source boundaries, digital page spans and passage starts. Rows contain ordinal, surface, previous triple, proposed triple, decision, type, note, print page, print line, proposed parts, evidence, candidate status, source line, passage and optional reference. Print fields are empty. Digital page labels follow PageV markers.
- `studies.json.gz` contains the studies and the referenced dictionary excerpts. `guide.json.gz` lists 2,496 unnumbered headings and 4,806 occurrences of selected spellings. `comparisons.json.gz` records both locations of each parallel. CSVs use UTF-8 with a BOM. Browser decisions are private to the current browser and can be exported as JSON.
- `manifest.json` pins the underlying corpus, overlay, source versions, earlier revision and reader payloads. The JSON payload hashes apply after decompression. The candidate hash applies to the compressed file.

OpenITI · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) · [Gharīb al-Qurʾān](https://github.com/OpenITI/0300AH/blob/fd63638f690c1989966d9cc7612145fca19d878b/data/0276IbnQutaybaDinawari/0276IbnQutaybaDinawari.GharibQuran/0276IbnQutaybaDinawari.GharibQuran.Shamela0003259-ara1.inProgress) · [Muṣḥaf](https://github.com/OpenITI/0025AH/blob/05bfb1cad632ff98d62c925c6a28c0e3b4e67a64/data/0001Quran/0001Quran.Mushaf/0001Quran.Mushaf.QuranAnalysis001-ara1.mARkdown). The manifest identifies other corpus texts and their versions.
