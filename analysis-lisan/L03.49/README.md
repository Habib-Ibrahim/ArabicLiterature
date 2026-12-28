# Lisān al-ʿArab · L03.49

[Open the audit](https://habib-ibrahim.github.io/ArabicLiterature/lisan-349.html) · [See the four digital repetitions](https://habib-ibrahim.github.io/ArabicLiterature/lisan-349.html?view=review) · [Inspect all 22 open analyses](https://habib-ibrahim.github.io/ArabicLiterature/lisan-349.html?view=open)

قابلنا المواضع الـ١٩٨ من أوّل مئة رسم في القائمة السابقة على ١٢٧ صفحة من طبعة دار صادر. اقترحنا تحليلًا لـ١٧٦ موضعًا وبقي ٢٢ للمراجعة. أربعة منها تكرار رقمي، وفي الثمانية عشر الباقية وافق الرسمُ المطبوعَ وظلّ التحليل معلّقًا. لم نغيّر المتن ولا أرقام الكلمات.

## Scope and evidence

The [previous queue](../L03.48/next-100.csv) contains 98 pairs and two single occurrences. Every selected ordinal has a [line image](lines/), a [print comparison](collation.csv) and an [Arabic note](review.tsv). The 198 image files represent 158 distinct extracts from 127 printed pages. Two tokens on the same line can share a crop. [Image metadata](collation.tsv) gives the volume, printed page, zero-based Archive leaf, source image digest, pixel rectangle and PNG digest. The printed page comes from the closing OpenITI page marker. The reader's passage marker can refer to an earlier page.

Agreement concerns the unvocalized spelling at a numbered word, allowing the reader's existing word boundaries. For example, the prefixed ف in [فانشظت](https://habib-ibrahim.github.io/ArabicLiterature/lisan-349.html?token=2699886) already has its own ordinal. The proposed lemmas and vocalizations are interpretations. The print witnesses, [secondary references](sources.json), [paired occurrences](comparisons.csv.gz) and morphological proposals are kept distinct. The 196 directional links cover all 98 pairs. Another 40 links supply context outside the batch.

| Print comparison | Provisional analysis | Open | Total |
| --- | ---: | ---: | ---: |
| Spelling present | 176 | 18 | 194 |
| Extra occurrence in the digital text | 0 | 4 | 4 |
| Total | 176 | 22 | 198 |

## Findings

- [بأعنقك](https://habib-ibrahim.github.io/ArabicLiterature/lisan-349.html?q=بأعنقك) occurs with النوائم in دعع and القوائم in عنق. The latter entry identifies أعنق as a plural of عناق. The readings of the adjoining adjective are preserved.
- [وبذا](https://habib-ibrahim.github.io/ArabicLiterature/lisan-349.html?q=وبذا) combines a conjunction, a preposition and a demonstrative in قمع. The second occurrence pairs a short verbal noun with بذاء.
- [سنوان](https://habib-ibrahim.github.io/ArabicLiterature/lisan-349.html?q=سنوان) is the dual of سنا in two contexts, lightning and a shrub.
- [هلممن](https://habib-ibrahim.github.io/ArabicLiterature/lisan-349.html?q=هلممن) has the feminine plural imperative ending in the usage attributed to Tamīm. The proposal follows the entry's explicit grammatical description.
- In [صذم](https://habib-ibrahim.github.io/ArabicLiterature/lisan-349.html?token=2204959), the words ولا يقال سدوم straddle an article heading and a line of running text. The heading supplies the negative particle. The short reader excerpt alone can invert the sense.

The [four extra positions](differences.csv) are the second أرينب, الوهافة, جرندق and الصليا. All except جرندق are bracketed. By contrast, the print repeats both قطربل and ميكايين as headword and entry text. All digital positions remain addressable.

The [four context observations](context-differences.csv) are outside the 198 targets. In volume 10, page 46, the print repeats [حزق عير](https://habib-ibrahim.github.io/ArabicLiterature/lisan-349.html?token=1663842) before قد بقيت. Ordinal 1663843 identifies the word immediately before the omission. The reading field records the missing phrase, with no new ordinal. On page 135 the print has [الإراقة والهراقة](https://habib-ibrahim.github.io/ArabicLiterature/lisan-349.html?token=1695583) where the digital forms end in ه. In volume 14, page 189, both versions of والحقوان are printed, followed by a single [حقوه after يشتكي](https://habib-ibrahim.github.io/ArabicLiterature/lisan-349.html?token=2606511). The digital version repeats حقوه in brackets. No source patches were applied.

## Personal review

Open a card and enlarge the line by clicking the image. Use **اقتراح قراءة أخرى** for a reading of the printed line or an editorial conjecture. **تصدير قراراتي** saves a local CSV and **استيراد قراراتي** restores it for this batch. The browser keeps personal decisions locally. This release contains no personal decisions.

## Coverage

[176 provisional analyses](recovered.csv.gz) cover 93 spellings, including 85 with all remaining occurrences provisionally analysed. [22 positions](held.csv.gz) remain open across 15 spellings. The [full ledger](active-holds.csv.gz) now has **7,893 gaps in 6,945 spellings**. Of the original 187,222 gaps, 179,329 have a provisional analysis (95.78%). A separate 135 revisions bring the total number of selected positions to 179,464. These are coverage figures. They do not measure accuracy.

The [next 100 spellings](next-100.csv) have 100 occurrences, starting with كنثأت, الشداخة and بأخشاه. Untouched words retain priority ahead of the returns from this batch. [Frequency order](remaining-top-100.csv) is available separately. The source, AAW2 v4 and the Muṣḥaf ledger remain unchanged.

## Reproduction

Run these commands from this directory with Python 3.14. The first verifies the frozen release and writes a new offline HTML file. The rebuild uses the [parent commit](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/e86a7fa674e46af764b49fa21955284448019188), the preceding audit directories, the frozen reviews and line images, and the inputs documented in [L03.44](../L03.44/README.md#reproduction).

```sh
python verify.py --offline Lisan-Audit-L03.49.html
python collect.py .. source.mARkdown path/to/ArabicLiterature path/to/Lexical-77796.csv source-tables
python witness.py .. source.mARkdown path/to/reader-packs
python publish.py .. source-tables source.mARkdown rebuilt
python verify.py --rebuilt rebuilt --site ../..
```

Ibn Manẓūr, Lisān al-ʿArab, OpenITI `0711IbnManzurIfriqi.LisanCarab.Shamela0001687-ara1.mARkdown`. See [source credits](../L03.1/README.md#sources). Derived text and tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The print excerpts come from the [Dār Ṣādir volumes](https://archive.org/details/FP10576).
