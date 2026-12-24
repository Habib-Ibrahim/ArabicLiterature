# Lisān al-ʿArab · L03.4

[Search 4,884 occurrences](https://habib-ibrahim.github.io/ArabicLiterature/lisan-34.html) · [Review 194 open cases](https://habib-ibrahim.github.io/ArabicLiterature/lisan-34.html?view=hold) · [Counts by spelling](coverage.csv) · [Readings](readings.csv) · [Open cases with context](held.csv)

This pass revisits all 449 open positions from [L03.3](../L03.3/README.md) and processes all 100 spellings in [its next queue](../L03.3/next-100.csv). Each target had an empty analysis and preference in the original reader. The added readings apply only to these positions in this edition of Lisān. The text, earlier selections, Muṣḥaf and AAW2 v4 data are unchanged.

| Queue | Spellings | Positions | Provisional | Open |
| --- | ---: | ---: | ---: | ---: |
| [Earlier holds](https://habib-ibrahim.github.io/ArabicLiterature/lisan-34.html?view=revisited) | 58 | 449 | 345 | 104 |
| [New spellings](https://habib-ibrahim.github.io/ArabicLiterature/lisan-34.html?view=fresh) | 100 | 4,435 | 4,345 | 90 |
| Total | 158 | 4,884 | 4,690 | 194 |

The **4,690 provisional readings** combine defaults for a spelling with exceptions for particular occurrences. Evidence includes local definitions, punctuation, surrounding passages, collocations and quotations. Many positions inherit a default. They have not all been checked individually by a philologist. The counts measure coverage. Independent review is needed to assess accuracy.

Across L03.1–L03.4, the reader has 50,123 selections, including 49,988 newly filled positions and 135 revisions of earlier analyses. Of 187,222 original blanks, 137,234 remain across 64,327 spellings. That figure includes the 194 open cases here. [The next 100 new spellings](next-100.csv) account for 3,142 more positions. [The unrestricted ranking](remaining-top-100.csv) also admits previously examined spellings.

## How to read the evidence

- [الظهر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-34.html?token=873827) occurs in فتناول السيف من الظهر. The next passage supplies the gloss الظهر: الإبل التي يحمل عليها ويركب. The proposal follows that explicit identification of camels used for carrying and riding.
- [ميم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-34.html?rank=267) names the letter in 39 occurrences. In [ميم الرجل، فهو مموم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-34.html?token=2289524) and [وقد ميم يمام](https://habib-ibrahim.github.io/ArabicLiterature/lisan-34.html?token=2289531), the local gloss and inflection support the passive مِيمَ from موم.
- [وقرن](https://habib-ibrahim.github.io/ArabicLiterature/lisan-34.html?rank=248) includes several discussions of Q 33:33. Compare the derivation from [وقر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-34.html?token=1025851) with the explicit reference to [القرار](https://habib-ibrahim.github.io/ArabicLiterature/lisan-34.html?token=1025861). The [passage reporting competing explanations](https://habib-ibrahim.github.io/ArabicLiterature/lisan-34.html?token=1025813) remains open. A proposal for a quotation records how it is analysed here. It does not settle the Qurʾanic reading.
- [Fourteen positions with Qurʾanic parallels](parallels.csv) carry the references identified in L03.1. Thirteen have proposals. [الآخرة in Q 79:25](https://habib-ibrahim.github.io/ArabicLiterature/lisan-34.html?token=2496285) remains open because the surrounding discussion involves Pharaoh's two statements.

The reviewer displays adjacent passage text near a boundary. The original source pagination markers sometimes occur inside excerpts. Passage lines identify the start of the passage. Use the ordinal or full token identifier for precise alignment. Earlier hold reasons stay in `parent_reason`.

## Reproduction

The reader loads `reader.json.gz` and the search page loads `lookup.json.gz`. Ranks 1–200 preserve the earlier assignments, with gaps for spellings without holds. Ranks 201–300 cover the new spellings. Each line in [groups.txt](groups.txt) gives the rank and default variant followed by exceptions. For example, `267 267 267v:25,26` assigns the passive verb to occurrences 25 and 26. Indices start at one within each rank, ordered by token ordinal among this batch's targets. A question mark leaves a position open. [vocabulary.txt](vocabulary.txt) and [holds.txt](holds.txt) explain the analyses and reasons. A checksum fixes the context order. Do not apply these indices to another edition.

Run the commands below from this directory using Python 3.11 or later and new destinations. This command checks the release, replays the assignments and generates an offline viewer and five CSV files covering all positions, proposals, open cases, earlier holds and new positions.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.4.html
```

For a full rebuild use the [L03.1 source edition and legacy packs](../L03.1/README.md) and all three previous release directories. The collector reads 258 legacy analysis packs. The verifier compares uncompressed JSON and replays [55 fixed examples](controls.csv). The example text pack hashes refer to [ArabicLiterature-Volumes-2](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff).

```sh
python collect.py source.mARkdown ../.. source-tables
python publish.py source-tables rebuilt
python verify.py --rebuilt rebuilt
```

## Sources

Ibn Manẓūr, Lisān al-ʿArab, [OpenITI](https://github.com/OpenITI/0725AH), 0711IbnManzurIfriqi.LisanCarab.Shamela0001687-ara1.mARkdown. See the [L03.1 edition and verse-reference notices](../L03.1/README.md#sources) and [L03.3](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/4e23c02345862fd258e48b39b8c8d81603bbcf18). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
