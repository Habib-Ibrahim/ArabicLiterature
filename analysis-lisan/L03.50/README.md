# Lisān al-ʿArab · L03.50

[Open the audit](https://habib-ibrahim.github.io/ArabicLiterature/lisan-350.html) · [Review the three print questions](https://habib-ibrahim.github.io/ArabicLiterature/lisan-350.html?view=review) · [See the 23 open analyses](https://habib-ibrahim.github.io/ArabicLiterature/lisan-350.html?view=open)

قابلنا أوّل مئتي رسم من قائمة الدفعة السابقة على ١٨٠ صفحة من طبعة دار صادر. وافق الرسم المطبوع في ١٩٧ موضعًا. اختلف النقل في موضعين وبقيت كلمة مبتورة في المصوّرة. اقترحنا تحليلًا لـ١٧٧ موضعًا، وأبقينا ٢٣ موضعًا للمراجعة. بقي نصّ المصدر وترقيمه على حالهما.

## Scope and evidence

This batch takes rows 1–200 of the [L03.49 queue](../L03.49/next-queue.csv.gz) in order. Each spelling had one outstanding occurrence. Each of the 200 positions has a [line image](lines/), a [print comparison](collation.csv) and an [Arabic note](review.tsv). The 200 linked images represent 188 distinct extracts from 180 pages in volumes 1–11. A line containing two targets can serve both.

The [image ledger](collation.tsv) records the print page, zero-based Archive leaf, source image digest, dimensions, pixel rectangle and PNG digest. Page numbers follow the closing OpenITI marker. The reader's passage marker can precede that page. In volume 10, [printed page 314](https://archive.org/details/FP10576/10_10585/page/n335/mode/1up) is at leaf 335. The displaced leaf was checked against the heading فهق and the phrase [كأفهقه](https://habib-ibrahim.github.io/ArabicLiterature/lisan-350.html?token=1759276).

| Comparison with print | Proposed analysis | Open | Total |
| --- | ---: | ---: | ---: |
| Spelling agrees | 177 | 20 | 197 |
| [Different spelling or word division](differences.csv) | 0 | 2 | 2 |
| [End of word cut off](uncertain.csv) | 0 | 1 | 1 |
| Total | 177 | 23 | 200 |

Agreement refers to the consonantal text at the selected ordinal, disregarding short vowels. Existing boundaries for separate particles are respected. In [حزرتي](https://habib-ibrahim.github.io/ArabicLiterature/lisan-350.html?token=748369) the preceding وا has its own ordinal. In فتأثلو ا the detached final alif has no independent function. Lemmas, vocalizations and segmentation remain provisional. The [295 identical spellings elsewhere](comparisons.csv.gz) cover 31 targets across the complete work. The [288 contextual comparisons](parallels.csv.gz) link related examples and candidates mentioned in earlier reviews. Use the context of each occurrence to judge relevance. The [reference links](sources.json) supplement the printed lines.

## Findings

- In زور, volume 4, page 334, the first [تزوار](https://habib-ibrahim.github.io/ArabicLiterature/lisan-350.html?token=804072) reads **تزاور** in print and is explained by تتزاور. The next [وتزوار](https://habib-ibrahim.github.io/ArabicLiterature/lisan-350.html?token=804078) agrees with print. The two forms must be examined separately.
- In أثل, volume 11, page 9, the verse has [فتأثّلوا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-350.html?token=1833760). The digital source splits فتأثلو and ا at positions 1833760 and 1833761. The first carries the finding. The second is recorded as its continuation.
- In عسر, volume 4, page 565, the scan cuts off the end of [وعيسراني](https://habib-ibrahim.github.io/ArabicLiterature/lisan-350.html?token=891020). The ellipsis in the comparison indicates the limit of legibility. The item stays open.
- In جشب, [جَشْبٌ](https://habib-ibrahim.github.io/ArabicLiterature/lisan-350.html?token=88823) and [جَشِبٌ](https://habib-ibrahim.github.io/ArabicLiterature/lisan-350.html?token=88824) both describe food. In تعس, the same page records [تَعِسَ](https://habib-ibrahim.github.io/ArabicLiterature/lisan-350.html?token=1085453) and [تَعَسَ](https://habib-ibrahim.github.io/ArabicLiterature/lisan-350.html?token=1085455).
- The entry عفج has عَفَنْجَج followed by [عَنْفَجِيج](https://habib-ibrahim.github.io/ArabicLiterature/lisan-350.html?token=377400). The second spelling recurs in the verse. Its letter order agrees with print.

The [adjacent words](context-differences.csv) are outside the 200 priorities. In [زلخ](https://habib-ibrahim.github.io/ArabicLiterature/lisan-350.html?token=490697), the source has دخض [مزلة] مزلة where the printed phrase has دحض مزلة. In [ثجر](https://habib-ibrahim.github.io/ArabicLiterature/lisan-350.html?token=716143) the bracketed repetition of الثجر has no separate counterpart on the printed line. The fourth row documents the final alif in فتأثّلوا and adds no further discrepancy.

## Personal review

Select **مواضع المراجعة** to open the two differences and the clipped line. Click a line to enlarge it. Confirm agreement with **أؤكّد أن رسم … موافق للطبع** or use **اقتراح قراءة أخرى** to record either a print reading or an editorial conjecture. **تصدير قراراتي** saves a local CSV. **استيراد قراراتي** restores decisions for this batch. The browser stores your decisions locally. This release contains no personal responses.

## Coverage

[177 provisional analyses](recovered.csv.gz) and [23 holds](held.csv.gz) cover the full batch. The [remaining ledger](active-holds.csv.gz) contains **7,716 positions across 6,768 spellings**. Of 187,222 original gaps, 179,506 have a provisional analysis (95.88%). A separate 135 revisions bring the total number of selected positions to 179,641. These counts measure coverage. They do not measure accuracy.

The [next 200 spellings](next-200.csv) have 200 outstanding positions, beginning with وسمويل, شمعل and صلولا. The [first 100](next-100.csv) are also available. The [queue](next-queue.csv.gz) preserves the order of untouched spellings and moves reviewed holds to the end. [Frequency order](remaining-top-100.csv) is separate. The OpenITI text, AAW2 v4 base and Muṣḥaf ledger remain unchanged.

## Reproduction

Run these commands from this directory with Python 3.14. The first verifies the frozen release and writes a new offline HTML file. The rebuild uses the [parent commit](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/27ead0d031c204cd7ed7d7f2ec13eabcce3e06f8), the preceding audit directories, the frozen reviews and line images, and the inputs documented in [L03.44](../L03.44/README.md#reproduction).

```sh
python verify.py --offline Lisan-Audit-L03.50.html
python collect.py .. source.mARkdown path/to/ArabicLiterature path/to/Lexical-77796.csv source-tables
python witness.py .. source.mARkdown path/to/reader-packs
python publish.py .. source-tables source.mARkdown rebuilt
python verify.py --rebuilt rebuilt --site ../..
```

Ibn Manẓūr, Lisān al-ʿArab, OpenITI `0711IbnManzurIfriqi.LisanCarab.Shamela0001687-ara1.mARkdown`. See [source credits](../L03.1/README.md#sources). Derived text and tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The print excerpts come from the [Dār Ṣādir volumes](https://archive.org/details/FP10576).
