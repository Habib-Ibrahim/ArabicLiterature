# Lisān al-ʿArab · L03.48

[Open the audit](https://habib-ibrahim.github.io/ArabicLiterature/lisan-348.html) · [Line images](https://habib-ibrahim.github.io/ArabicLiterature/lisan-348.html?view=scans) · [Three print questions](https://habib-ibrahim.github.io/ArabicLiterature/lisan-348.html?view=review) · [Previous reviewer](https://habib-ibrahim.github.io/ArabicLiterature/lisan-347-review.html?view=review)

The [first 100 spellings](../L03.47/next-100.csv) in the previous queue contain **249 open positions**. Forty-nine spellings occur three times in the queue and 51 occur twice. The [review](reviewed.csv.gz) proposes 226 contextual analyses across 96 spellings. All the queued occurrences of 83 spellings now have proposals. [Twenty-three positions](held.csv.gz) remain open. Every proposal belongs to one token in the reader.

## Readings in context

- In [وعذبه](https://habib-ibrahim.github.io/ArabicLiterature/lisan-348.html?q=وعذبه), عَذْبًا and تعذيبًا distinguish عَذَبَهُ from عَذَّبَهُ on the same line.
- [يصعن](https://habib-ibrahim.github.io/ArabicLiterature/lisan-348.html?q=يصعن) illustrates the difference between يَصَعْنَ from وَصَعَ and يَصُعْنَ from صَاعَ.
- [لبنات](https://habib-ibrahim.github.io/ArabicLiterature/lisan-348.html?q=لبنات) can be the plural of لَبْنَة or the preposition لِـ followed by بنات.

The [396 comparison links](comparisons.csv.gz) connect each position to every other queued instance of its spelling in this batch. The page also supplies 15 contextual references outside the batch. See [source lines](source-lines.csv.gz), [editorial decisions](review.tsv) and [external references](sources.json). The marker @ separates components in the lemma, key and part of speech.

## Comparison with Dār Ṣādir

The [collation](collation.csv) covers a targeted subset of the 249 positions. It links 100 occurrences of 54 spellings to 75 printed pages in [FP10576](https://archive.org/details/FP10576). Seven additional links reuse a crop containing another target, giving 93 distinct extracts. The [image ledger](collation.tsv) gives each position its own file and digest. The page number follows the closing OpenITI page marker. Archive leaf numbering starts at zero.

| Observation | Occurrences |
| --- | ---: |
| [Consonantal spelling agrees after omitting vocalization](retained.csv) | 97 |
| [One different reading](https://habib-ibrahim.github.io/ArabicLiterature/lisan-348.html?token=1308462) | 1 |
| [One bracketed repetition absent from the print](https://habib-ibrahim.github.io/ArabicLiterature/lisan-348.html?token=625897) | 1 |
| [Uncertain dots](uncertain.csv) | 1 |

In vol. 7, p. 311 the first digital محرزق appears as مصرزق in print. The second occurrence on that page reads محرزق. The print has one بكنهل where the digital source has بكنهل [بكنهل]. The extra token retains its ordinal and has an empty printed reading. The dots in أثالا remain uncertain. These observations concern the witness. The sample was selected for review and cannot estimate a corpus error rate.

[Two words in the surrounding text](context-differences.csv) have their own ordinals outside the 249 positions. The scan shows أطرافها for أكرافها and جنونا for حنونا. Both are flags only.

## Personal review

Select **اقتراح قراءة أخرى** to record either a reading of the printed line or an editorial conjecture. The two categories have separate meanings. You can confirm agreement with the print and propose an editorial emendation at the same position. **تصدير قراراتي** saves your decisions as a CSV. **استيراد قراراتي** restores a local export for this batch. The published review starts empty of personal decisions. Browser storage and the exported file are under the reviewer's control.

## Coverage

There are [8,069 remaining gaps](active-holds.csv.gz) in [7,030 spellings](next-queue.csv.gz). Untouched spellings stay ahead of the revisited ones, preserving the previous order within each group. The [next 100](next-100.csv) contain 198 occurrences. A separate [frequency table](remaining-top-100.csv) ranks the remaining items by count.

**179,153 of 187,222 original gaps (95.69%)** now have provisional analyses. Another 135 revisions concern positions outside that denominator. These figures measure coverage of the original gaps. The OpenITI text, AAW2 v4 and the Muṣḥaf ledger remain unchanged.

## Reproduction

Use Python 3.14 in this directory. The first command checks the release and creates a new offline HTML file. The remaining commands check a full rebuild using the [parent release](https://github.com/Habib-Ibrahim/ArabicLiterature/commit/64af2365a1bb59c42b2a4b8589a76429dc4f3f5b), the preceding audit directories, the frozen reviews and line images, and the inputs listed under [L03.44](../L03.44/README.md#reproduction).

```sh
python verify.py --offline Lisan-Audit-L03.48.html
python collect.py .. source.mARkdown path/to/ArabicLiterature path/to/Lexical-77796.csv source-tables
python witness.py .. source.mARkdown path/to/reader-packs
python publish.py .. source-tables source.mARkdown rebuilt
python verify.py --rebuilt rebuilt --site ../..
```

Ibn Manẓūr, Lisān al-ʿArab, OpenITI `0711IbnManzurIfriqi.LisanCarab.Shamela0001687-ara1.mARkdown`. See [source credits](../L03.1/README.md#sources). Derived text and tables retain [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Print excerpts are credited separately to the linked Dār Ṣādir scan.
