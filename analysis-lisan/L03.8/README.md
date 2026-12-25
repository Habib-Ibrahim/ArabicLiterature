# Lisān al-ʿArab · L03.8

[Search 2,073 occurrences](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html) · [Review the 184 open cases](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?view=hold) · [Compare passages](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?view=support) · [Counts by spelling](coverage.csv) · [Readings](readings.csv) · [Open cases with context](held.csv)

This pass revisits all 170 positions left open in [L03.7](../L03.7/README.md) and covers every occurrence of [its next 100 spellings](../L03.7/next-100.csv). Each position had an empty analysis and preference in the original reader.

| Queue | Spellings | Positions | Provisional | Open |
| --- | ---: | ---: | ---: | ---: |
| [Earlier holds](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?view=revisited) | 91 | 170 | 29 | 141 |
| [New spellings](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?view=fresh) | 100 | 1,903 | 1,860 | 43 |
| Total | 191 | 2,073 | 1,889 | 184 |

The 289 variants distinguish senses, stems, clitics and some competing interpretations. The lemma is a citation form and may cover several inflections. Many of the **1,889 provisional readings** follow a shared rule for the spelling and still need individual philological review. Eight returning spellings and 75 new ones have a proposal at every position in this batch. The source text, earlier selections, Muṣḥaf ledger and AAW2 v4 records are unchanged.

The eight passes account for 59,827 selections, of which 59,692 fill original gaps and 135 revise earlier analyses. Of 187,222 original blanks, 127,530 remain across 63,975 spellings, including the 184 open cases here. [The next 100 new spellings](next-100.csv) cover 1,724 positions, beginning with لطرفة، والمروة، العريان. The [unrestricted ranking](remaining-top-100.csv) gives the same 100 spellings this time.

## Comparing the evidence

[نظائر في اللسان](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?view=support) gathers 103 positions with 112 links to recurrences, explanations and competing interpretations. [support.csv](support.csv) pairs each target ordinal with the first token of the supporting phrase, its passage and the source line where that passage starts. The extracts omit punctuation. Follow the links for the full reading. An explanation can occur in the same paragraph or elsewhere in this edition. Repeated citations in the dictionary do not provide independent manuscript witnesses.

- In [the verse on ewers](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=1654676), برق has حنيف and names ʿAdī ibn Zayd. Under خنف the verse has خنيف and the attribution is to Abū Zubayd. The latter passage describes the coarse white linen and explains the comparison. The reading under برق remains open, with links to the gloss and the other citation.
- In the discussion of [الأرنبة](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=144297) and [الأرينة](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=2326376), the names in the question and the response trade places between entries. The proposed analysis identifies a quoted plant name without silently replacing either spelling. The spelling serves as a lookup key.
- [الفرقان](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?rank=678) occurs 18 times. Compare [dawn](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=8238), [pupils](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=232774), [the plural of a measure](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=1756568) and [the sura title](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=2209877). The verse references account for only four occurrences.
- Compare [قعودا as a riding camel](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=617792), [a verbal noun](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=715534) and [a plural describing people sitting](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=1922617). For [الذلق](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?rank=693) the dictionary gives أذلق as the singular in its discussion of consonants. It offers competing analyses of the poetic phrase من سن الذلق, which remains open.

## Verse references

[The 15 direct parallels](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?view=parallel) in [parallels.csv](parallels.csv) comprise seven inherited matches of at least five words and eight shorter quotations of three or four. Eleven have proposed readings. [وقرن](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=1025813), [تبعا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=1370583) and both [الآخرة](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=2496285) and [والأولى](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=2496286) remain open. The numbers identify sura, verse and word. A vertical bar preserves alternative locations where the text cannot distinguish them.

For each other position the comparison with the L02.24 lexical ledger looks for the longest exact span of at least two words containing the target, within one reader passage and one verse. The [reference review](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?view=review) and [reference-review.csv](reference-review.csv) include all 15 such candidates plus two spelling checks. The eight direct quotations, [six explanations or applications](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?view=gloss) and [three excluded matches](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?view=rejected) have Arabic notes. Only direct parallels populate `parallel`. The `excluded_reference` field records the related verse for a gloss or the proposed location of an excluded match. [references.py](references.py) retains the original exact-match candidates separately. This procedure can miss paraphrases or matches across passage boundaries.

- [وما يستوي الأعمى والبصير](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=2756847) occurs in Q 35:19 and Q 40:58. The continuation with Q 35:20–21 identifies the former. [The explanation that follows](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=2756868) is recorded separately.
- Two uses of للذكر مثل حظ الأنثيين explain شفعا ووترا in a poem, in [طير](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=869838) and [زعم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=2181879). In [كلل](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=2039768) the preceding passage introduces the ruling on siblings in Q 4:176. An exact match alone points to Q 4:11 because Q 4:176 has فللذكر.
- In [the gloss on Q 3:112](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=1879988), أينما appears as one word. The earlier citation and ledger have أين ما. The surrounding text rules out the exact two-word match with Q 33:61. [يوم تأت](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=2537132) remains outside the direct set because Q 11:105 has يوم يأت.
- In [Q 55:6](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=2290259) the local reader uses `ismnbt` for the botanical sense of النجم. The ledger retains its own tag. In [Q 53:1](https://habib-ibrahim.github.io/ArabicLiterature/lisan-38.html?token=2290606) the initial wāw introduces an oath.

## Reproduction and limits

The public reader loads `reader.json.gz`. The search page loads `lookup.json.gz`. Returning spellings retain ranks up to 600 and the new spellings occupy ranks 601–700. In [groups.txt](groups.txt), `694 694 694c:3-6 694m:7-10,12,13` assigns the riding camel to occurrences 3–6, the verbal noun to 7–10, 12 and 13, and the plural to the others. Indices start at one within each rank, ordered by token ordinal among this batch's targets. The question mark leaves a position open. [vocabulary.txt](vocabulary.txt) and [holds.txt](holds.txt) explain the analyses and reasons. A checksum fixes the context order. Do not apply these indices to another edition.

The extract includes up to 54 Arabic words on either side for returning cases and 22 for new ones. The viewer can show an adjacent passage near a boundary, which may belong to a different article. The passage line indicates its start. Use the ordinal or full token identifier for alignment. Earlier hold codes stay in `parent_reason`.

Run the commands below from this directory using Python 3.11 or later and new destinations. The first command checks the release, replays all decisions and generates an offline viewer and five CSV files covering all positions, proposals, open cases, earlier holds and new positions.

```sh
python verify.py --export tables --offline Lisan-Audit-L03.8.html
```

For a full rebuild use the [L03.1 edition, annotation packs and L02.24 lexical export](../L03.1/README.md) and all seven previous release directories. The collector reads 258 legacy analysis packs. [evidence.py](evidence.py) requires exactly one match for each supporting phrase in its specified passage. The verifier compares uncompressed JSON and checks [107 fixed examples](controls.csv). The optional ledger argument replays the shorter reference comparisons and checks each inherited verse reference.

```sh
python collect.py source.mARkdown ../.. source-tables
python publish.py source-tables rebuilt
python verify.py --rebuilt rebuilt --ledger quran/Lexical-77796.csv
```

For the controls and supporting phrases, 110 [reader text packs](https://github.com/Habib-Ibrahim/ArabicLiterature-Volumes-2/tree/545b00e3a9d5f04192c3b9f9078647494f1a807b/data/openiti_360f74a2cb9aafbf822916ff) were compared with the source, covering 3,520 passages and 85,940 tokens. The control file stores the corresponding Git blob identifier for each fixed example. All 112 supporting phrases were checked against the reader text packs. Offline verification checks the fixed records without downloading the packs. These are consistency checks. Independent review is needed to assess linguistic accuracy.

## Sources

Ibn Manẓūr, Lisān al-ʿArab, [OpenITI](https://github.com/OpenITI/0725AH), 0711IbnManzurIfriqi.LisanCarab.Shamela0001687-ara1.mARkdown. See the [L03.1 edition and verse-reference notices](../L03.1/README.md#sources) and [L03.7](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/b0198d46b2d288d0862c031ac7fd127495574b36). The edition, annotated extracts and derived tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
