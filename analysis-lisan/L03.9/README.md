# Lisān al-ʿArab · L03.9

[Search 1,908 occurrences](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html) · [Review the 187 open cases](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?view=hold) · [Counts by spelling](coverage.csv) · [Readings](readings.csv) · [Open cases with context](held.csv)

This pass revisits all 184 positions left open in [L03.8](../L03.8/README.md) and covers every occurrence of [its next 100 spellings](../L03.8/next-100.csv). Each position had an empty analysis and preference in the original reader.

| Queue | Spellings | Positions | Provisional | Open |
| --- | ---: | ---: | ---: | ---: |
| [Earlier holds](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?view=revisited) | 108 | 184 | 20 | 164 |
| [New spellings](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?view=fresh) | 100 | 1,724 | 1,701 | 23 |
| Total | 208 | 1,908 | 1,721 | 187 |

The 274 readings distinguish senses, stems, clitics and some competing interpretations. The lemma is a citation form and may cover several inflections. Many of the **1,721 provisional readings** follow a shared rule for the spelling and still need individual philological review. Nine returning spellings and 88 new ones have a proposal at every position in this batch. The source text, earlier selections, Muṣḥaf ledger and AAW2 v4 records are unchanged.

The nine passes account for 61,548 selections. Of these, 61,413 fill original gaps and 135 revise earlier analyses. Of 187,222 original blanks, 125,809 remain across 63,878 spellings, including the 187 open cases here. [The next 100 new spellings](next-100.csv) cover 1,548 positions, beginning with السيور، العدبس، ثاويا. The [unrestricted ranking](remaining-top-100.csv) gives the same 100 spellings this time.

## Reading across passage boundaries

In [119 contexts](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?view=heading) at least one source heading intervenes between the target passage and a displayed neighbour. The reader skips heading lines, which can include running prose. The audit now records those lines separately in `headings_before` and `headings_after`. Their numbers refer to physical lines in the source file. They do not add words to the reader's token sequence.

- At [العنقاء](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?token=1795243), the comparison with الحلقاء closes the article حلك. The next reader passage begins في الذرة. Line 189017 supplies the missing start of the article حمك. We record a formal comparison and leave the referent of العنقاء unspecified.
- At [شنوءة](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?token=670681), line 70511 introduces Tamāḍur's address to her brother. The sequence فإنه رجل بيذارة عيذان شنوءة and Abū ʿUbayd's explanation of الرجل الشنوءة support an adjectival reading.

[نظائر في اللسان](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?view=support) gathers 178 positions with 196 links to recurrences, interpretations and examples. [support.csv](support.csv) pairs each target ordinal with the first token of the supporting phrase, its passage and the source line where that passage starts. The extracts omit punctuation. Repeated citations in this edition do not provide independent manuscript witnesses.

- For [اللجين](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?rank=719), the entries distinguish لُجَيْن ‘silver’ and لَجِين ‘beaten foliage’. Four uses in the account of the care of a she-camel remain open.
- [بنوه](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?rank=765) has seven instances of ‘his sons’, nine uses of بَنَى in grammatical analysis, and [one account of rebuilding the House](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?token=1700507).
- [شر الروايا روايا الكذب](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?token=2668507) remains open. The passage considers both روية and راوية as singulars of الروايا.

## Qurʾanic references

[parallels.csv](parallels.csv) records 27 positions with direct parallels. Eight were inherited from L03.1. Ten match three or four words, five are two-word quotations and four involve a spelling difference. Four positions with direct parallels still have open lexical questions. Two locations separated by a vertical bar represent alternatives for the same occurrence. Each location identifies the sūra, verse and word.

The [reference review](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?view=review) covers 42 shorter exact candidates and three additional contextual glosses. [reference-review.csv](reference-review.csv) records the 19 direct decisions above, [seven glosses](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?view=gloss) and [19 exclusions](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?view=rejected). Only direct parallels populate `parallel`. The `excluded_reference` column records a related or rejected location for the others. [references.py](references.py) retains the original exact matches before adjudication. This procedure can miss paraphrases or matches across passage boundaries.

- At [four occurrences of الزقوم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?view=spelling) the exact two-word match شجرة الزقوم points to Q 37:62. The full sequence إن شجرة الزقوم طعام الأثيم identifies Q 44:43–44. The lexical ledger has شجرت in Q 44:43. We preserve both spellings and index الزقوم at 44:43:3. Compare the [direct quotation of Q 37:62](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?token=2063442) and [Thaʿlab’s explanation of Q 17:60](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?token=2466000).
- In [al-Farrāʾ’s account](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?token=833858), the mention of al-Ṣafā and al-Marwa introduces a quotation from Q 5:2. Compare the [explicit citation of Q 2:158](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?token=2824205). Other reports mentioning both landmarks do not by themselves establish quotation.
- For [سقيم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-39.html?rank=791), the account of Abraham quotes Q 37:89. The account of Jonah quotes Q 37:145.

## Reproduction and limits

The public reader loads `reader.json.gz`. The search page loads `lookup.json.gz`. Returning spellings retain ranks up to 700. New spellings occupy ranks 701–800. In [groups.txt](groups.txt), `765 765 765v:3,4,9-12,14,15,17 765b:13` assigns the grammatical usage to nine positions, the building sense to occurrence 13 and the noun to the others. Indices start at one within each rank, ordered by token ordinal among this batch's targets. The question mark leaves a position open. [vocabulary.txt](vocabulary.txt) and [holds.txt](holds.txt) explain the analyses and reasons. A checksum fixes the context order. Do not apply these indices to another edition.

The extract includes up to 64 Arabic words on either side for returning cases and 24 for new ones. The viewer can show up to 48 words of an adjacent passage near a boundary. The passage line indicates its start. Use the ordinal or full token identifier for alignment. Earlier hold codes stay in `parent_reason`.

Run the commands below from this directory using Python 3.11 or later and new destinations. The first command checks the release, replays all decisions and generates an offline viewer and five CSV files covering all positions, proposals, open cases, earlier holds and new positions.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.9.html
```

For a full rebuild use the [L03.1 edition, annotation packs and L02.24 lexical export](../L03.1/README.md) and all eight previous release directories. The collector reads 258 legacy analysis packs. [evidence.py](evidence.py) requires exactly one match for each supporting phrase in its specified passage. The verifier compares uncompressed JSON and checks [129 fixed examples](controls.csv). The optional ledger argument replays the shorter reference comparisons and checks each inherited verse reference.

```sh
python collect.py source.mARkdown ../.. source-tables
python publish.py source-tables rebuilt
python verify.py --rebuilt rebuilt --ledger quran/Lexical-77796.csv
```

For the controls and supporting phrases, 140 [reader text packs](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff) were compared with the source, covering 4,480 passages and 105,039 tokens. The control file stores the corresponding Git blob identifier for each fixed example. All 196 supporting links were checked against the reader text packs. Offline verification checks the fixed records without downloading the packs. These are consistency checks. Independent review is needed to assess linguistic accuracy.

## Sources

Ibn Manẓūr, Lisān al-ʿArab, [OpenITI](https://github.com/OpenITI/0725AH), 0711IbnManzurIfriqi.LisanCarab.Shamela0001687-ara1.mARkdown. See the [L03.1 edition and verse-reference notices](../L03.1/README.md#sources) and [L03.8](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/4bf9032adebf9fb50f245cf940966affe2939c04). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
