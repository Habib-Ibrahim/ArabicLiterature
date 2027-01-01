# Fifty works from المودّة والخلطة to الكنى والأسماء

[Review the batch](https://habib-ibrahim.github.io/ArabicLiterature/audit50.html) · [Print checks](https://habib-ibrahim.github.io/ArabicLiterature/audit50.html?view=print) · [Parallel passages](https://habib-ibrahim.github.io/ArabicLiterature/audit50.html?view=pairs) · [Individual studies](studies.csv) · [Full register](register.csv.gz)

The register adds proposals to **4.0-phase1+L02.24**. All 2,069,501 positions were screened. The source texts, token IDs, native candidates and published analyses are unchanged. Only gaps and positions with a proposal or individual note have an entry. Absence from the register conveys no judgment on a reading.

## Scope

The sequence continues after BK39. L23.1–L31.1 cover BK40–BK48 of Shamela0010428. L32.1–L47.1 cover the previously unreviewed earlier entries in that set, L48.1–L58.1 the other remaining catalogue entries under al-Jāḥiẓ and L59.1–L72.1 the next fourteen catalogue entries. “Work” here means one catalogue ID. Short Arabic titles are display labels. Source IDs and catalogue attributions remain available in [manifest.json](manifest.json).

| Result | Individual studies | Machine proposals | Unassigned after screening | Total |
| --- | ---: | ---: | ---: | ---: |
| Proposed analysis of a gap | 268 | 11,280 | 0 | 11,548 |
| Proposed split within a gap | 8 | 0 | 0 | 8 |
| Gap still open | 9 | 0 | 27,195 | 27,204 |
| Proposed revision of a selection | 34 | 54,420 | 0 | 54,454 |
| Note retaining a selection | 3 | 0 | 0 | 3 |
| **Total** | **322** | **65,700** | **27,195** | **93,217** |

The 38,760 gaps all lack native candidates. One more native gap, اللائى at position 21,126 in جمهرة نسب قريش, already has a published L02 reading. All 8,503 earlier changes are excluded from this register. Of the 54,454 proposed revisions, 29,743 select an existing candidate and 24,711 propose a triple outside the native pool. Candidate availability says nothing about correctness. No suggestion here is gold data or a measured accuracy gain.

## Evidence

- **print** identifies 181 positions checked in عبد السلام محمد هارون، رسائل الجاحظ، ج ٤, including 152 gaps. Lines count the body and colophon, excluding running heads, section headings and footnotes. The scan is linked from the viewer. This is a targeted collation. The last three gaps of BK48 occur in material after the numbered text. Its first colophon starts at 1,815 and its next at 1,869. The printed year 1294 AH is recorded as a note after 1,848, with no synthetic token.
- **context** identifies 141 individual readings from the digital context or a parallel entry. These include the three later BK48 gaps. Proposed spelling changes remain separate from the source string.
- **auto** covers rules in [rules.py](rules.py). These use word forms, kinship and transmission contexts, recurrent formulas, grammatical cues, medical terminology, lexical lists and earlier reviews. The five-word comparison requires identical spelling of all five tokens, agreement on the middle baseline and a single proposed triple among eligible matches. Passage boundaries and strong punctuation constrain the local windows. Lexical rules may rely on the form or work alone. Check names against homographs, tribal names, nisbas and pronouns in context. A name or loanword can have a lookup key in the root field. Suggested vocalizations are provisional.
- **open** records the other empty positions. Local reviewer decisions can be exported in the viewer. They do not update any server.

## Textual overlap

[comparisons.json.gz](comparisons.json.gz) has one verified example for each of 104 pairs with a shared contiguous sequence of at least 12 surface words. The scan uses rolling 12-word windows and checks the words directly. A representative occurrence is retained per work per window. The examples can contain quotation, hadith formulas, chains of transmission, repeated material and editorial matter. They do not establish authorship, independence or direction of borrowing.

Three additional ordered alignments use Python SequenceMatcher with autojunk disabled, on the reader's word strings without spelling normalization. Each change includes inclusive token ranges and the two readings. A lower endpoint greater than the upper endpoint marks an empty side. Especially in long mismatches the alignment is exploratory. The short and long texts may differ in coverage.

| Works | Ordered matches | Difference blocks |
| --- | ---: | ---: |
| رسالة إلى ابن أبي دؤاد / الفتيا | 1,139 | 18 |
| الضعفاء / الضعفاء الصغير | 4,222 | 678 |
| استحقاق الإمامة / مقالة الزيدية والرافضة | 627 | 92 |

Keep related passages together if deriving a train/test split. Do not treat repeated passages as independent attestations.

## Verification and reuse

Each per-work reader file is gzip-compressed JSON. The manifest records SHA-256 of the decompressed object, the source SHA-256 and exact upstream Git link, the native candidate pack hash and the effective L02.24 selection archive member hash. The Galen text on examining physicians uses the earlier OpenITI revision whose hash matches the reader. Each row has 15 fields in order.

`ordinal, surface, before, proposal, action, type, note, volume4PageHint, printLine, splitParts, evidence, candidateStatus, sourceLine, passageIndex, priorReference`

Use volume and line as a checked print citation only when evidence is `print`. Source lines are one-based, passage indices zero-based and ordinals one-based. The @ delimiter joins morphological segments. CSV files are UTF-8. Review excerpts in the interface show up to eight adjacent tokens on each side inside the passage. The full paragraph is fetched when expanded. The reader verifies the work, version, surface, ordinal, digest and effective earlier analysis before showing a note.

Run from the repository root with Python 3.10 or later. These commands are read-only and use the standard library. The first checks the package, exports and totals. The second also checks every reader token, native selection and original L02.24 change using the repository data. The third replays the machine proposals, keeping the studies separate.

```sh
python -B analysis-batch50/verify.py
python -B analysis-batch50/verify.py --corpus
python -B analysis-batch50/rules.py
```

OpenITI text excerpts retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The manifest credits the precise source versions. Printed scans are referenced externally.
