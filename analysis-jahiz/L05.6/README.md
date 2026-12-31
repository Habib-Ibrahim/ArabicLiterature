# الجاحظ · فصل من كتاب التربيع والتدوير · L05.6

[Arabic reader](https://habib-ibrahim.github.io/ArabicLiterature/jahiz-506.html?view=new) · [Offline reader](https://raw.githubusercontent.com/Habib-Ibrahim/ArabicLiterature/main/analysis-jahiz/L05.6/Jahiz-Audit-L05.6.zip) · [49 for review](https://habib-ibrahim.github.io/ArabicLiterature/jahiz-506.html?view=priority) · [12 earlier analyses changed](revisions.csv) · [Previous release](../L05.5/README.md)

رسائل الجاحظ، تحقيق عبد السلام محمد هارون، ج ٣، ص ٥٥–١٠٩، فصل من كتاب التربيع والتدوير.

اكتمل التدقيق الأوّل للمواضع البالغ عددها ٦٥٩٦. قوبلت المواضع المتبقّية من الدفعة السابقة وعددها ١٦٠٠ بمتن هارون، ورُوجعت الأولويّات الأربعون. وفي المواضع الجديدة البالغ عددها ١٠٨١ أبقينا التحليل في ٨٠٨ مواضع واقترحنا تعديله في ٢٧٣. هذه أحكام قابلة للمراجعة، وحُفظ النصّ الرقميّ بحروفه وترتيبه.

## What changed

The last 1,081 previously unreviewed positions run from والتصافح on p. 97 through وسلّم on p. 109. They are interleaved with earlier thematic reviews. The previous 1,600 pending positions are a separate set. The 40 priorities are a cross-check of earlier work and overlap those sets of evidence. Counts of checks do not increase the number of unique words.

| Register | Scope |
| --- | --- |
| [review.csv](review.csv) | All 6,596 positions in reader order with the old analysis, the phase-one baseline, the audit decision, nearby words, links and Arabic rationale |
| [new.csv](new.csv) | 1,081 first-pass decisions in this release |
| [scan-checked.csv](scan-checked.csv) | The exact 1,600 IDs in the previous scan queue, now with print references |
| [priorities.csv](priorities.csv) | All 40 previous priorities with earlier and current decisions and print evidence. Thirteen remain qualified |
| [findings.csv](findings.csv) | 88 position-level observations, including bracketed additions, readings, word order and vocalization |
| [revisions.csv](revisions.csv) | The 12 earlier analyses whose lemma, root, segmentation or part of speech changed |
| [priority.csv](priority.csv) | 47 provisional readings or classifications across all six batches plus two holds |
| [witness.csv](witness.csv) | 26 individual print and digital comparisons, including earlier addenda. Group readings and supplied vowels also appear in [textual-notes.csv](textual-notes.csv) |
| [print-lines.csv](print-lines.csv) | 725 main-text lines on pp. 55–109, indexed by digital word IDs |
| [gaps.csv](gaps.csv) · [older-gaps.csv](older-gaps.csv) · [lam.csv](lam.csv) | The 43 phase-one gaps, 155 older gaps and 59 uses of لم and its prefixed forms |

### Readings to inspect

- [يحترق](https://habib-ibrahim.github.io/ArabicLiterature/jahiz-506.html?token=4362) on p. 90 confirms a previous conjecture. The reader retains يخرق.
- On p. 91, [يعتبر](https://habib-ibrahim.github.io/ArabicLiterature/jahiz-506.html?token=4422) stands in the printed text. The passive vocalization is tentative. The note to [بريّ](https://habib-ibrahim.github.io/ArabicLiterature/jahiz-506.html?token=4450) explains the softened hamza. The previous proposals يعتريه and دريّ remain visible in the history.
- The four occurrences of كم on p. 87 express quantity. The annotation records the function in the role field. The inherited tag set only offers an interrogative label for كم.
- On p. 102 the reader places اليوم before لا تصلح. Hārūn ends line 4 with لا تصلح and starts line 5 with اليوم. On p. 105 [أنفع](https://habib-ibrahim.github.io/ArabicLiterature/jahiz-506.html?token=5993) supplies the initial alif missing in نفع.
- The two [holds](https://habib-ibrahim.github.io/ArabicLiterature/jahiz-506.html?view=open) are the second ومفصلا at position 1222, absent from Hārūn’s main text on p. 65, and بأجملها at 6325 on p. 107. The [parallel text](https://www.safahat.org/books/47090584/6/) has بأجمعها. The print spelling is retained and the lemma left open.

### Reading the data

Use reader_ordinals for line membership in printed order. The start and end fields bound the digital range and can overlap across the transposition on p. 102. The opening transposition on p. 55 is represented within a single line. Running titles, page numbers and footnotes are excluded. Both halves of a verse on one line count together. A line identifies a location in the edition. Editorial brackets, alternate readings and other differences are recorded separately. For the 6,595 aligned positions, print_line gives the body line on the linked scan. At position 1222 only witness_line is filled as a locator, with anchor_ordinals marking the boundary in the line table.

The words, spelling, passages, identifiers and published baseline are unchanged. Batch identifies the first review. The cumulative audit contains the previous form of each of the 50 amended older records in superseded, including changes to notes and confidence. The reader stores personal decisions locally under the release ID. Use JSON export and import to carry earlier decisions forward. Existing local decisions win if both files contain the same position.

[Sources and hashes](sources.json) · [Summary](summary.json) · [Hārūn, vol. 3](https://archive.org/download/2508091123FP/03_RasayilAljahiz.pdf#page=55) · [OpenITI corpus](https://github.com/OpenITI/0275AH) · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/)

Run `python verify.py` with Python 3.9 or later. The standard-library checks cover the digests, the reader and offline files, evidence subsets and line mapping. With L05.5 alongside this directory the verifier also checks the previous release, including every superseded decision. The L05.5 verification script now expects 98 records for p. 95. Its data files are unchanged.
