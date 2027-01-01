# L73.1–L82.1 · Ten works after الكنى والأسماء

[Review in Arabic](../audit10.html) · [Individual readings](studies.csv) · [Full register](register.csv.gz) · [Manifest](manifest.json)

These are provisional analyses of ten consecutive catalogue entries, from Muslim's المنفردات والوحدان through Ibn Qutayba's عيون الأخبار. The reader retains the original text, ordinals, candidate pools, selections and all 5,100 previously protected positions. The baseline is AAW2 v4 phase 1 with L02.24 applied. No printed edition was collated for this release.

| Release | Work | Positions | Gaps | Individual readings | Automated proposals |
|---|---|---:|---:|---:|---:|
| L73.1 | المنفردات والوحدان | 1,695 | 44 | 50 | 44 |
| L74.1 | صحيح مسلم | 483,910 | 6,229 | 18 | 35,646 |
| L75.1 | تاريخ المدينة | 227,464 | 3,257 | 13 | 9,553 |
| L76.1 | شرح السنّة | 1,332 | 14 | 18 | 22 |
| L77.1 | أخبار مكة | 251,756 | 3,544 | 13 | 12,617 |
| L78.1 | الورع | 23,405 | 212 | 11 | 438 |
| L79.1 | أدب الكاتب | 66,832 | 2,393 | 16 | 374 |
| L80.1 | الأنواء في مواسم العرب | 24,839 | 703 | 15 | 157 |
| L81.1 | الأشربة والاختلاف فيها | 14,600 | 253 | 14 | 155 |
| L82.1 | عيون الأخبار | 218,433 | 4,116 | 14 | 3,627 |
| Total | | 1,314,266 | 20,765 | 182 | 62,633 |

## Reading the counts

Of 20,766 originally empty pools, one already has a protected reading. The 20,765 remaining gaps all have empty candidate pools. There are 7,907 proposed supplies, one proposed split and 12,857 open gaps. A further 54,900 existing readings have proposed revisions. One existing reading is questioned without proposing a replacement, bringing the total number on hold to 12,858.

The register has 75,666 rows. It includes 182 individually considered digital contexts, 62,633 automatic proposals and 12,851 other open gaps. The individual readings comprise 161 supplies, 13 revisions, one split and seven holds. They include every gap in L73.1 and L76.1. A position absent from the register has no new decision here.

The automated pass limits local rules to the current passage and stops at strong punctuation and source headings. It considers short contexts, lexical patterns and a filtered set of matching five-word windows from L04.2–L22.1. It does not import unreviewed output from L23.1–L72.1 as reference decisions. Recurrent cases include names in chains of transmission, terms for letters in أدب الكاتب and names of lunar mansions in الأنواء. A proper name's middle field can be an index key. All proposed identifications, vocalizations and segmentations remain subject to review.

## Source lines and comparison

The reader's numbered word stream excludes structural lines. The separate index covers all 4,678 Arabic-bearing lines beginning with `### ` in these ten source files. It contains 3,007 title or section lines and 1,671 other lines with 12,593 Arabic word forms. The latter comprise 1,254 lines marked `$` or `$$` in L73.1, 199 lines marked `$` in L74.1 and 218 `$DIC_TOP$` lines in L77.1. The classes identify source conventions. A line may contain only part of an entry. Number-only lines are excluded.

At L73.1 position 1,159, source line 398 ends وخالفه أيوب. The continuation السختياني stands on the following line. The index restores access to this context without introducing new positions. Its fields are source line number, marker, original line, number of preceding reader words, preceding and following zero-based passage indices, Arabic word count, six preceding and six following numbered words, and category. Consecutive lines may share both anchors.

The 122 examples in [comparisons.json.gz](comparisons.json.gz) come from 32 pairs of works. They include 51 matches within this batch and 71 with seven earlier texts. Each starts from a twelve-word seed and has been verified word for word. The search uses the first indexed occurrence, extends matches to the right, and selects long examples without overlap within a pair. It retains up to twelve examples for selected comparisons and up to three for other pairs. Matches stop at structural boundaries. Common formulae, transmitted reports and verse all occur. Neither frequency nor direction of dependence can be inferred from this sample.

## Verification

Run the following checks with Python 3.10 or later and assertions enabled, from this directory in a checkout of the release. They use the standard library and read local files only.

```sh
python verify.py
python verify.py --corpus
python propose.py
python sources.py PATH_TO_SOURCE_FILES
```

The first command verifies the manifest against the review page, the reader configuration, all ten compressed registers, both CSV files, the marker index, the comparison file and the counts. The second also loads the corpus, the L02.24 overlay and native candidates, then checks every baseline, protected ID, gap and comparison text. The third replays the automatic proposals with the shared rules from [the previous release](../analysis-batch50/rules.py), using the 182 study positions as exclusions. The last checks original source hashes, line numbers, excerpts and both sides of the comparison spans. Supply the ten current and seven earlier source files under the exact version filenames listed in the manifest. Each origin URL pins the relevant OpenITI revision.

The manifest uses SHA-256 on decompressed JSON for reader packs, source-line data and comparisons. The candidate file digest covers compressed bytes. The source hash covers the original bytes. The public reader checks the work, version, surface form and baseline before displaying a proposal. Local reviewer notes remain in the browser until exported.

OpenITI source excerpts are attributed per work in [manifest.json](manifest.json) under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The index preserves structural lines and the comparison view extracts reader word sequences.
