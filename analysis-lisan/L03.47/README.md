# Lisān al-ʿArab · L03.47

[صور الأسطر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-347.html?view=scans) · [Print comparison](collation.csv) · [Differences](differences.csv) · [Uncertain readings](uncertain.csv) · [Contextual analyses](recovered.csv.gz)

The review covers **227 positions in 159 spellings**. Each position carries an Arabic note and a link to the earlier decision. The [59 suspects from L03.46](../L03.46/check-next.csv) and [168 priority positions](priority.csv.gz) have no overlap. All 59 suspects remain open for textual review. The priority review adds **140 provisional analyses** in 90 spellings and leaves 28 open. Every OpenITI token retains its spelling and ordinal.

## Reviewing the printed lines

[Review readings and propose corrections](https://habib-ibrahim.github.io/ArabicLiterature/lisan-347-review.html?view=review) opens the six uncertain readings. Use **صور الأسطر** to see all 58 scans. Choose **اقتراح قراءة أخرى** to transcribe a line or propose an editorial correction. You can confirm agreement with the print and propose an emendation at the same time. Notes are optional. **استيراد قراراتي** loads a local L03.47 confirmations or decisions CSV. **تصدير قراراتي** saves your work. The tool keeps decisions in the current browser and does not send them to the repository. The original report and release checksums are unchanged.


Open [صور الأسطر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-347.html?view=scans) to compare a highlighted digital occurrence with its printed line. Select the image or **تكبير** to enlarge it. Select **حفظ السطر** to save an individual image with volume, page and ordinal in its name. **صورة الصفحة** opens the full leaf. The standalone reader embeds all 58 images and the comparison CSV for offline review.

| Evidence for the 59 suspects | Positions | Interpretation |
|---|---:|---|
| Print agrees with the parallel reading | 12 | Likely transcription differences |
| Print offers a third reading | 1 | Check the division between half-lines |
| [Print agrees with the digital spelling](retained.csv) | 39 | The spelling may still require an editorial note |
| Indistinct dots | 6 | The proposed reading is tentative |
| Requested page absent from the scan sequence | 1 | No line image or print reading assigned |

The [13 differences](https://habib-ibrahim.github.io/ArabicLiterature/lisan-347.html?view=changes) include [قائص / قانص](lines/1168373.png), [الضعلوك / الصعلوك](lines/1441196.png) and [الكنائي / الكناني](lines/2157229.png). In [vol. 7, p. 140](https://habib-ibrahim.github.io/ArabicLiterature/lisan-347.html?token=1248570) the verse divides الخـ and ـلة at the caesura. The joined word reads الخلة. OpenITI gives الخلمة and the other occurrence gives الخللة. In contrast, [مظؤه](lines/522868.png) also appears in print. The parallel مظمؤه calls for textual criticism.

For [غولة](https://habib-ibrahim.github.io/ArabicLiterature/lisan-347.html?token=1766854), the closing marker points to vol. 10, p. 335. The sequence at [leaf 334](https://archive.org/details/FP10576/10_10585/page/n334/mode/1up), [335](https://archive.org/details/FP10576/10_10585/page/n335/mode/1up) and [336](https://archive.org/details/FP10576/10_10585/page/n336/mode/1up) shows printed pages 313, 314 and 337. The parallel under تأق supports عولة. This remains a conjecture for the missing page. The anomalous link is stored only in **target_scan**.

## Data and method

[review.tsv](review.tsv) holds the editorial decisions. [collation.tsv](collation.tsv) records the print observations, filenames, source JPEG and crop SHA-256 digests, image dimensions and crop rectangles. Each [PNG](lines/) is an unretouched rectangular extract from the corresponding [Dār Ṣādir scan](https://archive.org/details/FP10576). The x and y coordinates count pixels from the top left of the recorded JPEG. The viewer can serve several resolutions. Use the saved dimensions and hash to identify the exact rendition. The archive index begins at zero. The relevant page marker follows the token. No page is inferred from a missing scan.

In [collation.csv](collation.csv), **surface** identifies the digital form, **compare** the parallel and **print_reading** the relevant letters in the image. For **faint** rows the latter is a tentative reading. **crop_file** is relative to this directory or the extracted ZIP and **line_image** is the online link. The [78 comparisons](comparisons.csv.gz) preserve individual matches. Repeated quotations need not be independent witnesses.

The [complete review](reviewed.csv.gz) and [source lines](source-lines.csv.gz) join on **ordinal**. Lines use one-based numbering and offsets count Unicode code points from zero. [External references](sources.json) supplement the local text, particularly for vocalization. For example, [وسدوس](https://habib-ibrahim.github.io/ArabicLiterature/lisan-347.html?q=وسدوس) occurs in the discussion of green cloth, a personal name and two tribal names. The three adjacent spellings [والترية](https://habib-ibrahim.github.io/ArabicLiterature/lisan-347.html?q=والترية) in رأي receive separate readings. The occurrence in وري preserves the local derivation. No rule is applied to every matching spelling.

## Coverage and next work

[Open positions](active-holds.csv.gz) comprise **8,295 occurrences in 7,113 spellings**, including 87 [open decisions](held.csv.gz) from this batch and 8,208 outside it. The [queue](next-queue.csv.gz) preserves relative order within untouched and revisited groups. The [next 100 spellings](next-100.csv) cover 249 positions. A [frequency ranking](remaining-top-100.csv) is available separately.

Provisional coverage is **178,927 of 187,222 original gaps (95.57%)**. Another 135 earlier revisions lie outside this denominator. The base OpenITI text, AAW2 v4 and the Muṣḥaf ledger remain unchanged.

## Reproduction

Use Python 3.14 in this directory. The first command checks the published files and produces a new offline HTML. For a full rebuild use the [L03.46 parent](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/1ac4ee7ff3df44c1be50397ee29dfd833665f2ce), the preceding audit directories, the frozen reviews and line images, and the inputs listed under [L03.44](../L03.44/README.md#reproduction).

```sh
python verify.py --offline Lisan-Audit-L03.47.html
python collect.py .. source.mARkdown path/to/ArabicLiterature path/to/Lexical-77796.csv source-tables
python witness.py .. source.mARkdown path/to/reader-packs
python publish.py .. source-tables source.mARkdown rebuilt
python verify.py --rebuilt rebuilt --site ../..
```

Ibn Manẓūr, Lisān al-ʿArab, OpenITI Shamela0001687. See [source credits](../L03.1/README.md#sources). Derived text and tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The print excerpts are credited separately to the linked Dār Ṣādir scan.
