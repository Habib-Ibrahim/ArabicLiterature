# الجاحظ · من كتابه في تفضيل البطن على الظهر · L21.1

رسائل الجاحظ، تحقيق عبد السلام محمد هارون، ج ٤، ص ١٥٥–١٦٦. العنوان في ص ١٥٣، الرسالة التاسعة عشرة.

[Open the audit](https://habib-ibrahim.github.io/ArabicLiterature/batn-2101.html) · [Print comparison](https://habib-ibrahim.github.io/ArabicLiterature/batn-2101.html?view=print) · [Three questions](https://habib-ibrahim.github.io/ArabicLiterature/batn-2101.html?view=priority) · [Offline reader](Batn-Audit-L21.1.zip)

The six excerpts of Hārūn’s [selection 19](https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf#page=153) occupy pp. 155–166 of volume IV. This audit covers all 1,754 indexed words of OpenITI BK38. The last of 61 records contains only the marker ms6.

| Decision | Positions |
| --- | ---: |
| Retain | 1,137 |
| Propose a revision | 594 |
| Supply a missing analysis | 23 |
| **Reviewed** | **1,754** |

The [register](review.csv) records a second pass over the source and analyses pinned in [sources.json](sources.json). All 14 earlier L02 decisions remain in place. The proposals leave the digital words, identifiers and published analysis intact. Of the 594 revisions, 525 change the tags or segmentation, 51 change the lemma or root within the same tags, and 18 change only the initial hamza in the lemma. The [context notes](contexts.csv) cover 295 consecutive units. The register also includes 73 individual notes.

All [23 gaps](gaps.csv) in the current layer have proposals. They include [عضيهة](https://habib-ibrahim.github.io/ArabicLiterature/batn-2101.html?token=353), [خمصانة](https://habib-ibrahim.github.io/ArabicLiterature/batn-2101.html?token=684), [مسترضع](https://habib-ibrahim.github.io/ArabicLiterature/batn-2101.html?token=1125) and [أوكتا](https://habib-ibrahim.github.io/ArabicLiterature/batn-2101.html?token=1556). The [earlier analysis](older-gaps.csv) had 77 gaps, 20 of which are also gaps in this layer. All 23 current gaps have empty candidate lists. Among the 594 revisions, 343 are already available as exact candidates. Use the spelling differences in [witness.csv](witness.csv) to distinguish a change of source reading from a missing analysis when evaluating candidate generation.

## Reading the print

On [p. 159, line 2](https://habib-ibrahim.github.io/ArabicLiterature/batn-2101.html?token=565), ولا مع الاعترام separates دَرَكٌ from فَلَجٌ. The digital text omits these words. Their [three analyses](print-only.csv) are attached to position 565 in reading order. The print has 1,757 words under the same counting convention. No additional digital identifiers were assigned.

The [seven differences](differences.csv) include two substitutions, the omission, one letter transposition and three spelling differences. The print reads الجهة in the parallel clauses, نفيسًا opposite الخسيس, and ما where the digital text reads مما. The reading of the small final hamza mark on مخطئ is less certain. Punctuation, vocalization and routine final yāʾ dotting are excluded. [Five bracketed words](editorial.csv) are already represented in OpenITI.

The [page view](https://habib-ibrahim.github.io/ArabicLiterature/batn-2101.html?view=lines) groups the corrected readings by print page. All 1,754 positions have [page references](print-pages.csv). The [line index](print-lines.csv) covers all 192 body lines. It excludes titles, section headings and footnotes. Position 429, [تذمّها](https://habib-ibrahim.github.io/ArabicLiterature/batn-2101.html?token=429), is on p. 158, line 2. This corrects the former line 1 reference. The update preserves all 1,754 decisions and identifiers. The line text is a normalized reconstruction and includes the three print-only words on p. 159.

The [selected apparatus](apparatus.csv) links 30 positions to 28 notes. Reports about manuscript readings derive from Hārūn. At [1535](https://habib-ibrahim.github.io/ArabicLiterature/batn-2101.html?token=1535) the proposal follows his text والجهل فضلًا and records the alternative والجهل علمًا in the note.

## Comparisons

[Ten paired readings](contrasts.csv) distinguish, among others, سِنَة from سُنّة, the two senses of العادية, and the verbs ظَهَرَ and بَطَنَ from the corresponding nouns. The highlighted vocalizations are interpretive. The [three quotations](parallels.csv) cover 26:165–166, part of 16:69 and part of 7:33. All [33 words](quran-words.csv) match the Muṣḥaf corpus in spelling and 32 agree in lemma, root and tag. At [الفواحش](https://habib-ibrahim.github.io/ArabicLiterature/batn-2101.html?token=1201) the proposal distinguishes a broken plural with a feminine singular. Hārūn’s reference to 51:41 is editorial and is excluded from that count.

## Three open questions

The following provisional decisions are included in the totals.

- [80 · أن](https://habib-ibrahim.github.io/ArabicLiterature/batn-2101.html?token=80) — The particle precedes a conditional clause. Its relation to the second أن before يسبق needs review.
- [700 · وطهارته](https://habib-ibrahim.github.io/ArabicLiterature/batn-2101.html?token=700) — The parallel with بطانة and ظِهارة on p. 162 suggests وظِهارته. The proposal keeps the apparent reading of p. 160.
- [1611 · بعد](https://habib-ibrahim.github.io/ArabicLiterature/batn-2101.html?token=1611) — The digital text and print agree. The possible emendation بعض الفضائل remains a conjecture.

## Files and verification

The public reader loads reader.json.gz. The review page and offline HTML use audit.json.gz. Extract the HTML from the ZIP and open it in a browser to read offline. Links to the scans and external evidence require a connection. Local decisions stay in that browser until exported. Import checks the work, source digest, release and position identifiers.

The analysis layer is 4.0-phase1+L02.24. Candidate matches describe the candidate list at that position. Some proper names, borrowed words and particles use lookup keys in the root field. Run `python verify.py` in this directory with Python 3.9 or later. An optional path to the PDF of volume IV checks the scan digest. The checks cover file hashes, every word and identifier, the print and gap registers, the editorial brackets, the Qurʾānic parallels, the contextual comparisons, the review queue, the public reader overlay and the audit inside the offline archive. Linguistic judgements remain open to review.

[OpenITI source](https://github.com/OpenITI/0275AH/blob/4062e52abe3e15aa12ba492a6cdbd7da57706b3d/data/0255Jahiz/0255Jahiz.TafdilBatn/0255Jahiz.TafdilBatn.Shamela0010428BK38-ara1.mARkdown) · [Hārūn, volume IV](https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf#page=155) · [Source and input hashes](sources.json)

OpenITI · exact source version 0255Jahiz.TafdilBatn.Shamela0010428BK38-ara1.mARkdown. Derived material under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The PDF is linked separately.
