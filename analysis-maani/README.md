# L88.1 · المعاني الكبير في أبيات المعاني · ابن قتيبة

[Arabic review](https://habib-ibrahim.github.io/ArabicLiterature/maani.html) · [Studies](studies.csv) · [Poetry](poetry.csv.gz) · [Glosses](glosses.csv.gz) · [Candidate gaps](gaps.csv.gz) · [Muṣḥaf comparison](alignment.csv.gz) · [Register](register.csv.gz) · [Manifest](manifest.json)

The pinned [OpenITI text](https://github.com/OpenITI/0300AH/blob/fd63638f690c1989966d9cc7612145fca19d878b/data/0276IbnQutaybaDinawari/0276IbnQutaybaDinawari.MacaniKabir/0276IbnQutaybaDinawari.MacaniKabir.Shamela0025837-ara1.mARkdown) names Sālim al-Karnakawī and ʿAbd al-Raḥmān ibn Yaḥyā al-Yamānī as editors of the three-volume Hyderabad edition printed by Maṭbaʿat Dāʾirat al-Maʿārif al-ʿUthmāniyya. The evidence here comes from digital texts. No print images were collated.

All 165,845 positions in 12,680 passages match the source word sequence. The 150 headings and dividers lie outside the numbering. Page references follow the digital markers. Word positions and source lines start at one. Reader passage indices start at zero.

## Three passages to compare

- [سلبتها جريا لها](https://habib-ibrahim.github.io/ArabicLiterature/maani.html?view=cases&at=55432) in al-Aʿshā’s verse. At positions 55,432–55,433 the proposal reads جريالها as one word. *Lisān al-ʿArab* quotes the verse with this form under عتق and جرل. Both original positions remain on hold. Ibn Qutayba explains الجريال here as [the colour](https://habib-ibrahim.github.io/ArabicLiterature/maani.html?view=cases&at=55464). In his discussion of Ibn Muqbil he specifies [الخمرة هاهنا](https://habib-ibrahim.github.io/ArabicLiterature/maani.html?view=cases&at=57151).
- [بنات ع ... م المرشقات](https://habib-ibrahim.github.io/ArabicLiterature/maani.html?view=poetry&at=40). The prose explanation brings عم together again and explains the relationship between the wild cattle and the gazelles. Compare the [study](https://habib-ibrahim.github.io/ArabicLiterature/maani.html?view=cases&at=42) and *Lisān* paragraph 75917.
- [في فيه](https://habib-ibrahim.github.io/ArabicLiterature/maani.html?view=cases&at=14883). The first في is a preposition. The following فيه names the horse’s mouth with a possessive suffix. A 46-word run beginning at 14,852 also occurs in *Adab al-kātib*.

## Read the register

The reader preserves the AAW2 v4 phase 1 selection with L02.24 applied, including all 510 earlier corrections. The proposals form a separate layer. The native lists contain multiple candidates at 145,861 positions and none at 8,118 positions covering 5,253 forms. Each register row has one outcome.

| Evidence | Supply | Split | Revise | Keep | Hold | Total |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Individual studies | 247 | 81 | 348 | 59 | 22 | 757 |
| Possible joins across verse breaks | 0 | 0 | 0 | 0 | 518 | 518 |
| Automatic proposals | 6,297 | 0 | 2,823 | 0 | 0 | 9,120 |
| Other open gaps | 0 | 0 | 0 | 0 | 1,430 | 1,430 |
| **Total** | **6,544** | **81** | **3,171** | **59** | **1,970** | **11,825** |

Of the 8,118 gaps, 6,544 receive a provisional analysis and 81 receive two component readings under one original ID. The remaining 1,493 await review. A further 477 positions with prior analyses remain on hold. Of the proposed revisions, 1,901 use native candidates and 1,270 go beyond the candidate lists. These counts measure coverage. Accuracy remains to be evaluated.

The 244 studies include 69 with explicit references to 89 distinct *Lisān* passages. Use a highlighted word to inspect the previous and proposed analyses. Review decisions stay in the local browser and can be exported as JSON. The results views support CSV export.

## How to use the indexes

- The [poetry index](https://habib-ibrahim.github.io/ArabicLiterature/maani.html?view=poetry) retains 5,456 passages with words on both sides of a separator of at least three dots. Eight empty dotted lines were excluded. The pattern also catches some prose and lacunae. It cannot certify complete verses. Identical indexed word sequences recur 427 times across 212 groups. Punctuation is ignored and the original segmentation is retained.
- For each passage, nearby unmarked paragraphs within eight paragraphs and under the same heading provide possible introductions and commentary. Proximity alone cannot establish attribution. The 259 possible joins across the separator leave both original positions intact. These include uncertain or damaged forms. They are counted separately from the 81 proposed splits.
- The [gloss index](https://habib-ibrahim.github.io/ArabicLiterature/maani.html?view=glosses) uses the first colon in each of 4,574 passages. In 3,706 cases it falls at the end. When an indexed verse follows immediately the page shows the verse and a link. Some entries introduce quotations. The [heading and word index](https://habib-ibrahim.github.io/ArabicLiterature/maani.html?view=guide) lists 15,121 occurrences of selected words.
- The lexical comparison checks 4,520 dictionary anchors against the local L03 index. A matching form does not establish a sense in context. Automated readings draw on project rules, lexical evidence and the provisional [supplement](supplement.txt). Individual studies take precedence.
- Comparison with all 6,236 verses of the [Muṣḥaf](https://github.com/OpenITI/0025AH/blob/05bfb1cad632ff98d62c925c6a28c0e3b4e67a64/data/0001Quran/0001Quran.Mushaf/0001Quran.Mushaf.QuranAnalysis001-ara1.mARkdown) finds 12 matching runs covering 94 words. Ten have unique matches and two have multiple locations. The search requires six consecutive indexed words, selects the longest match at the earliest eligible position and respects passage and sura boundaries.
- Comparison with 27 earlier works retains 66 parallels in eight works. The search requires at least 12 consecutive words, respects headings, limits seed locations and keeps at most 12 examples per work. Verbal agreement alone does not establish a direction of transmission.

## Verification

Run the following commands at the repository root with Python 3.10 or later and assertions enabled.

```sh
python analysis-maani/verify.py
python analysis-maani/verify.py --corpus
python analysis-maani/propose.py
```

The first command checks the package. The second requires the corpus reader data, candidate files and L02.24 overlay. The third replays automatic proposals using earlier project rules and fixed editorial inputs. Reader JSON checksums apply after decompression. The candidate checksum applies to the compressed file.

For independent source comparison add `--source /path/to/maani` and `--mushaf /path/to/mushaf` with the pinned files to the corpus check. The optional `--lisan` directory contains the dictionary reader blocks listed in the manifest, named by first passage index with a `.json.gz` suffix. The checker verifies their Git blob IDs. The optional `--table` takes the local Lisān `text.gz` matching the manifest checksum. The package includes derived comparison records and omits the full local index.

OpenITI · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) · *Lisān al-ʿArab* · `0711IbnManzurIfriqi.LisanCarab.Shamela0001687-ara1.mARkdown`
