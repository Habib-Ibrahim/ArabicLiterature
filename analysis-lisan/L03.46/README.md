# Lisān al-ʿArab · L03.46

[Arabic reader](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html) · [Print collation](collation.csv) · [Analyses](recovered.csv.gz) · [Open decisions](held.csv.gz) · [Further print checks](check-next.csv)

Every one of the **384 positions** has a contextual note. The audit proposes 205 analyses and leaves 179 positions open. Each position keeps its OpenITI spelling, ordinal, passage, earlier decision and link to the full text. The 316 distinct spellings include words with different analyses in different contexts.

## How the groups overlap

| Selection from L03.45 | Positions | Proposed | Open |
|---|---:|---:|---:|
| [Suspected letter errors](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?view=letter) | 17 | 0 | 17 |
| [Possible missing spaces](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?view=space) | 8 | 0 | 8 |
| [Possible variants](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?view=caution) | 13 | 7 | 6 |
| [Differences in parallel passages](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?view=contrast) | 186 | 68 | 118 |
| [First 100 spellings](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?view=priority) | 161 | 131 | 30 |
| Subtract [لسوائكا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?token=1533887), in both of the last two groups | −1 | −1 | 0 |
| **Distinct positions** | **384** | **205** | **179** |

The 224 positions carried forward from [L03.45](../L03.45/README.md) have 256 paired comparisons. Each match has been located again in the source. The [comparison file](comparisons.csv.gz) gives the other ordinal, text, context and number of words shared on each side. Repeated quotations can descend from a single source. A difference between them alone cannot establish a copying error. In [reviewed.csv.gz](reviewed.csv.gz), **tier** counts the overlapping item under contrast. **queue_rank** retains its place in the [priority list](priority.csv.gz).

## What the pages show

The [collation](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?view=scans) covers **73 positions on 55 pages** of the [Dār Ṣādir scan](https://archive.org/details/FP10576). These include the 25 original suspects, the 13 possible variants and 35 further checks. The recorded reading focuses on the relevant letters, word boundary or vocalization. A blank scan field means that the position received no individual print claim in this release.

Of the [25 original suspects](suspected.csv), **15** show a clear letter difference and **7** show a clear word division. These 22 are strong candidates for transcription corrections. Examples include رضس for رضي, برررة for بررة and مذكورفي for مذكور في. Three need separate treatment.

- [قبيص](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?token=523451) appears to have bāʾ in print too. The parallel readings support قنيص. An error may already be present in print.
- [لثعة](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?token=1373580) probably represents لثغة. The dot is faint.
- [رزيدا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?token=5209) calls for an imperative and its object, ر زيدا. The space in the image is very narrow.

Three additional differences appear outside the original 25. Under the possible variants, [نبابيه](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?token=103249) shows a division after نبا. Among the parallel passages, [الرسلف](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?token=924597) corresponds to الرسل followed by a question mark in [vol. 5, p. 27](https://archive.org/details/FP10576/05_10580/page/n26/mode/1up). At [1093222](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?token=1093222), [vol. 6, p. 54](https://archive.org/details/FP10576/06_10581/page/n53/mode/1up) gives حنفس followed by وحفنس, preserving a transposition lost in the electronic text. All three remain open in the annotation layer.

The 73 print checks thus include 17 marked **different** and 8 marked **separate**. This distribution describes the evidence, independently of the original 17 letter flags and 8 spacing flags. A textual correction or a split would require its own editorial decision. No source token has been rewritten or renumbered.

## Examples of contextual analysis

- [تُدْلِجِي](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?token=361609) and [وَتَدَّلِجِي](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?token=361610) reproduce the same order of Forms IV and VIII in [دلج, vol. 2, p. 274](https://archive.org/details/FP10576/02_10577/page/n273/mode/1up) and [دملج, p. 276](https://archive.org/details/FP10576/02_10577/page/n275/mode/1up). The unvocalized text hides the distinction.
- The initial wāw of [وتن](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?token=2349782) is a conjunction before تَنَّ in one passage and part of the verb [وَتَنَ](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?token=2486545) in another.
- [كفأوا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?token=2494694) and [كفؤوا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?token=2544599) retain their respective hamza seats in print. Both have a proposal under كَفَأَ. In [وجيدش](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?token=1191605), the final shīn illustrates kashkasha and carries the function of the feminine second-person suffix.

## Data and next review

The frozen inputs are [review.tsv](review.tsv), [collation.tsv](collation.tsv) and [sources.json](sources.json). In the output, **surface** is the source form, **compare** a reading in a parallel passage and **print_reading** the relevant reading in the scan. **source_line** is one-based. The offset in [source-lines.csv.gz](source-lines.csv.gz) counts Unicode code points from zero. **page** retains the earlier passage reference. **volume** and **page_end** come from the first page marker following the individual word. In this scan the viewer leaf index is one less than the printed page number. Only **scan** records a checked page. **target_scan** provides a suggested destination for a future check.

The [59 new checks](https://habib-ibrahim.github.io/ArabicLiterature/lisan-346.html?view=new-check) form part of the 179 holds. [Active holds](active-holds.csv.gz) also include 8,256 positions outside this batch, bringing the total to **8,435 positions in 7,196 spellings**. The [queue](next-queue.csv.gz) puts spellings reviewed here after the untouched spellings and preserves relative order within both groups. The [next 100 spellings](next-100.csv) cover 168 occurrences. [Frequency order](remaining-top-100.csv) is available separately.

**178,787 of the 187,222 original gaps (95.49%)** now have a provisional analysis. Coverage measures how many original gaps have a proposal. Another 135 earlier revisions lie outside this denominator. The OpenITI text, AAW2 v4 and the Muṣḥaf ledger remain unchanged.

## Reproduction

Use Python 3.14. The first command verifies the saved files and writes the offline reader to a new file. A complete rebuild uses [the L03.45 parent](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/3d2eedba32eb9eec4cc8b1d2b69e20ac2dced436), the prior audit directories, the source text, the original annotation repository, L02.24 lexical CSV and the reader packs described under [L03.44](../L03.44/README.md#reproduction). Run from this directory. The programs check alignments and rebuild the outputs from the editorial decisions. The supplied scan links allow readers to inspect those decisions.

```sh
python verify.py --offline Lisan-Audit-L03.46.html
python collect.py .. source.mARkdown path/to/ArabicLiterature path/to/Lexical-77796.csv source-tables
python witness.py .. source.mARkdown path/to/reader-packs
python publish.py .. source-tables source.mARkdown rebuilt
python verify.py --rebuilt rebuilt --site ../..
```

Ibn Manẓūr, Lisān al-ʿArab, OpenITI Shamela0001687. See [source credits](../L03.1/README.md#sources). Derived tables and extracts retain the [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) licence. The page images remain with the linked archive.

