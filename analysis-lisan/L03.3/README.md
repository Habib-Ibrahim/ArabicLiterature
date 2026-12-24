# Lisān al-ʿArab · L03.3

[Search the 8,911 occurrences](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html) · [Open cases](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html?view=hold) · [Counts by spelling](coverage.csv) · [Readings](readings.csv) · [Open cases with context](held.csv)

L03.3 revisits every open position from [L03.2](../L03.2/README.md) and processes all entries in [its next queue](../L03.2/next-100.csv). Each occurrence had an empty analysis and preference in the original reader. Every position with an existing L03.1 or L03.2 selection remains intact.

| Queue | Spellings | Positions | Provisional | Open |
| --- | ---: | ---: | ---: | ---: |
| [Earlier holds](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html?view=revisited) | 51 | 1,922 | 1,667 | 255 |
| [New spellings](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html?view=fresh) | 100 | 6,989 | 6,795 | 194 |
| Total | 151 | 8,911 | 8,462 | 449 |

The readings are **provisional**. They combine spelling-level defaults with occurrence-specific decisions based on local context, punctuation, collocations, quoted verse and definitions. Many occurrences share a default, particularly names, nisbas and adjectives. They have not all been checked individually by a philologist. Counts measure coverage only. No proposal here is a general correction for other works. The reader displays the extra layer for the matching Lisān edition alone. The underlying text, old analyses, Muṣḥaf and AAW2 v4 data are unchanged.

## Examples

| Spelling | Proposed | Open | What to compare |
| --- | ---: | ---: | --- |
| [الظهر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html?rank=22) | 256 | 12 | [الظَّهْر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html?token=393996), [الظُّهْر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html?token=86276), [riding or pack animals](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html?token=873830) |
| [حديث](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html?rank=21) | 231 | 5 | Report or discourse compared with recent or new |
| [تجمع](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html?rank=35) | 176 | 18 | تَجْمَع، تُجْمَع، تَجَمَّع، تَجَمُّع |
| [الميت](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html?rank=47) | 165 | 5 | Substantive and attributive uses. The lemma need not distinguish light and heavy pronunciations. |
| [الجدي](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html?rank=148) | 68 | 3 | The kid, the pole star and the zodiacal sign. [The star](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html?token=2585515) and [the sign](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html?token=2585526) occur in the same explanation. |
| [القعود](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html?rank=187) | 54 | 3 | [Sitting](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html?token=617456) and [the riding camel](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html?token=618199) |

There are 29 positions with a [verse parallel](parallels.csv) from L03.1. A match supplies a reference, never an automatic selection. [Q 79:25](https://habib-ibrahim.github.io/ArabicLiterature/lisan-33.html?token=2496285) remains open. A name tag is a lexical proposal and does not identify a unique person. For proper names and letters the root column can hold a lookup key. The @ sign separates components. Lemmas represent dictionary entries, including past-tense citation forms for verbs, and may omit inflectional distinctions.

## Coverage and priorities

The original 187,222 empty positions decreased by 9,466 in L03.1, 27,370 in L03.2 and 8,462 here. This leaves **141,924** across 64,425 spellings. The cumulative 45,433 changes include 135 L03.1 revisions of existing entries. This release adds no readings to already filled positions. The 449 open cases are included in the remaining total. Of these, عم, قرن and صفر account for 38, 37 and 31 respectively.

[Remaining top 100](remaining-top-100.csv) ranks every spelling still open by frequency and then first occurrence. [Next 100](next-100.csv) excludes the first 200 spellings and contains 4,435 positions. Earlier open positions are listed separately in [held.csv](held.csv).

## Evidence and reproduction

The release fixes the source, legacy analyses, context order and predecessor by checksum. The public reader uses reader.json.gz. The searchable page uses lookup.json.gz, which includes the original punctuation, preceding source and adjacent reader context when relevant, parent hold codes, and position identifiers. A source line refers to the start of the passage. Source pagination markers can occur in an extract. Ranks 1–100 retain the earlier numbers, with gaps for spellings that had no holds. New spellings have ranks 101–200.

Each line of [groups.txt](groups.txt) gives the rank and default reading, followed by overrides such as `22n:11,34,94-96`. The numbers after the variant key are **one-based within that rank**, ordered by ascending token ordinal among this batch's targets. The question mark leaves a position blank. Use [vocabulary.txt](vocabulary.txt) and [holds.txt](holds.txt) for the corresponding analyses and reasons. Changes to the target order invalidate the context checksum. Never transfer group numbers to a different edition.

Run the commands below from this folder with Python 3.11 or later and new destinations. The first command verifies the package, replays all assignments and creates five CSV tables and a standalone HTML viewer. The export directory contains all positions, selections, holds, revisited positions and new positions.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.3.html
```

For a full rebuild use the [L03.1 source edition and legacy packs](../L03.1/README.md) and both adjacent releases. The collector reads all 258 original analysis packs. The verifier compares uncompressed JSON, checks both previous selections and replays 46 fixed examples in [controls.csv](controls.csv). The example text pack hashes refer to [ArabicLiterature-Volumes-2](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff). These checks establish file and position consistency. Assessing linguistic accuracy requires independent review.

```sh
python collect.py source.mARkdown ../.. source-tables
python publish.py source-tables rebuilt
python verify.py --rebuilt rebuilt
```

## Sources

Ibn Manẓūr, Lisān al-ʿArab, [OpenITI](https://github.com/OpenITI/0725AH), 0711IbnManzurIfriqi.LisanCarab.Shamela0001687-ara1.mARkdown. [L03.1 source and verse-reference notices](../L03.1/README.md#sources) and [L03.2](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/67f1d7704b35681b8beb1640ac31830d1603cc67). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
