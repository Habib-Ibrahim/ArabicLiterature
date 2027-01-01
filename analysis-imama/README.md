# L86.1 · الإمامة والسياسة المنسوب إلى ابن قتيبة

[Arabic review](https://habib-ibrahim.github.io/ArabicLiterature/imama.html) · [Studies](studies.csv) · [Names](names.csv) · [Letters and documents](voices.csv) · [Muṣḥaf parallels](alignment.csv.gz) · [Register](register.csv.gz) · [Manifest](manifest.json)

The pinned OpenITI file attributes the work to Ibn Qutayba. Its metadata names Khalīl al-Manṣūr as editor and Dār al-Kutub al-ʿIlmiyya, Beirut, as publisher (1418 AH / 1997). This digital audit leaves authorship and the historical authenticity of the accounts open. No print images were collated.

All 121,540 word positions across 3,543 passages match the source sequence. The 369 headings are outside the numbered text. The guide indexes those headings and 6,763 occurrences of selected spellings. The base selection is AAW2 v4 phase 1 with L02.24 applied. All 556 earlier corrections, original words, identifiers, candidate pools and selections remain intact. Proposed readings require review.

## Decisions at 5,490 distinct positions

| Evidence | Supply | Revise | Retain | Defer | Positions |
|---|---:|---:|---:|---:|---:|
| Individual contextual studies | 33 | 115 | 101 | 16 | 265 |
| Name index outside the studies | 0 | 1,211 | 211 | 3 | 1,425 |
| Automatic proposals | 1,036 | 2,716 | 0 | 0 | 3,752 |
| Other unresolved gaps | 0 | 0 | 0 | 48 | 48 |
| Total | 1,069 | 4,042 | 312 | 67 | 5,490 |

All 1,123 empty pools are recorded. The [lexical table](gap-forms.txt) covers 702 distinct surface forms. It assigns a tentative triple or gives a reason for deferral. In foreign names, the root field can serve as an index key. Of 67 deferrals, 54 have no existing analysis and 13 retain a previous selection. Of the 4,042 proposed revisions, 2,075 reproduce a triple in the native candidate pool. The other 1,967 include new segmentations, lemmas, root conventions and diacritic differences. That count does not measure missing lexical entries.

The [87 studies](https://habib-ibrahim.github.io/ArabicLiterature/imama.html?view=cases) explain 265 positions in their immediate context. Thirty-one studies draw on 13 passages in Lisān al-ʿArab. The [name index](https://habib-ibrahim.github.io/ArabicLiterature/imama.html?view=names) covers 1,484 positions including 59 in the studies. It tracks selected clitic combinations of علي and يزيد, including عليا, and standalone عمر and بكر. The rules use a default interpretation for each family and occurrence-specific exceptions. A shared spelling or kunya does not establish personal identity.

## Recurrent readings

- [فلما](https://habib-ibrahim.github.io/ArabicLiterature/imama.html?view=register&surface=فلما) was selected as فِلْم at all 545 positions. The review proposes temporal فَلَمَّا at 543. Positions 29041 and 55897 remain open.
- [كتب](https://habib-ibrahim.github.io/ArabicLiterature/imama.html?view=register&surface=كتب) has 91 occurrences. The proposals distinguish 82 active verbs, two passives and seven plurals of كِتَاب. At 90735 the passive is also plausible.
- [وقدم علي جرير بن عبد الله في بيعة علي](https://habib-ibrahim.github.io/ArabicLiterature/imama.html?view=cases&at=27592) contrasts the letter writer’s first-person pronoun with a personal name. At [38616](https://habib-ibrahim.github.io/ArabicLiterature/imama.html?view=cases&at=38616), علي عليا puts the two uses side by side.
- The [60 entries for correspondence and documents](https://habib-ibrahim.github.io/ArabicLiterature/imama.html?view=voices) record attributed senders and recipients, the local heading, a narrative anchor and a sample of at most 50 words. These are selected openings and reports about documents. The numerical disagreement in the [letters about the fifth](https://habib-ibrahim.github.io/ArabicLiterature/imama.html?view=voices&at=79239) illustrates how a report, a query and a reply can present different readings.
- The [Muṣḥaf comparison](https://habib-ibrahim.github.io/ArabicLiterature/imama.html?view=verses) finds 88 runs covering 784 positions. It selects the longest exact match of at least six indexed words at the first qualifying token of a passage, then resumes after that run. It respects paragraph and sura boundaries. There are 78 single matches and 10 runs with multiple equally long matches. They are wording parallels. No source quotation boundaries were assumed. Automatic revisions of existing selections skip matched runs. The empty slot وثقالا at 43998 receives a lexical proposal.
- The [cross-work comparison](https://habib-ibrahim.github.io/ArabicLiterature/imama.html?view=pairs) retains 45 matches of at least 12 consecutive words across nine of 25 works screened. Searches respect headings. The index admits up to 24 positions per seed, favours the longest non-overlapping spans within a pair and retains at most 12 examples per comparison work. Verbal agreement alone does not establish dependence.

## Verification

Run the following commands at the repository root with Python 3.10 or later.

```sh
python analysis-imama/verify.py
python analysis-imama/verify.py --corpus
python analysis-imama/propose.py
```

For source alignment add `--source /path/to/imama` and `--mushaf /path/to/mushaf` to the corpus check with the pinned files linked below. The optional `--lisan` directory holds the reader blocks listed in the manifest, named by first passage index with a `.json.gz` suffix. The checker validates their Git blob IDs. Proposal replay uses earlier project rules and treats the contextual studies, lexical table and name exceptions as fixed inputs.

Reader JSON hashes apply after decompression. The candidate checksum applies to the compressed file. Each register record identifies the word, original and proposed triples, decision, evidence, candidate status, rationale, source line and reader passage. Reviewer decisions stay in local browser storage and can be exported as JSON.

OpenITI · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) · [Al-Imāma wa-l-siyāsa](https://github.com/OpenITI/0300AH/blob/fd63638f690c1989966d9cc7612145fca19d878b/data/0276IbnQutaybaDinawari/0276IbnQutaybaDinawari.ImamaWaSiyasa/0276IbnQutaybaDinawari.ImamaWaSiyasa.JK001030-ara1.completed) · [Muṣḥaf](https://github.com/OpenITI/0025AH/blob/05bfb1cad632ff98d62c925c6a28c0e3b4e67a64/data/0001Quran/0001Quran.Mushaf/0001Quran.Mushaf.QuranAnalysis001-ara1.mARkdown)
