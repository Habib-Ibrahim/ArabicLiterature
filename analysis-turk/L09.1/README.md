# الجاحظ · مناقب الترك وعامة جند الخلافة · L09.1

رسائل الجاحظ، تحقيق عبد السلام محمد هارون، ج ٣، ص ١٦٣–٢٢٠، فصل من صدر رسالته إلى الفتح بن خاقان في مناقب الترك وعامة جند الخلافة.

[Open the audit](https://habib-ibrahim.github.io/ArabicLiterature/turk-901.html)

This first pass covers all 7,150 word positions in 225 passages. One additional passage contains only the marker `ms24`. We checked the text against the body of Hārūn’s edition on pp. 163–220. Page 161 carries the title. The audit indexes the words of the digital text and records selected differences in spelling and wording. It does not transcribe every vowel, punctuation mark or typographic convention.

* The [register](review.csv) retains 4,886 analyses and proposes 2,124 individual revisions. The [137 gaps](gaps.csv) receive 136 single analyses and a split at 5262. The [242 older gaps](older-gaps.csv) overlap the current gaps at 129 positions.
* [Word boundaries](segmentation.csv) cover four positions. The analyses split فيالصورة at 3141 and ولايبقى at 5262. The two words في الحرب at 6196–6197 correspond to بالحرب in the print. Only the first position carries the joint analysis.
* The [print index](print-lines.csv) covers 795 lines on 58 pages. Count body lines containing indexed words, including the basmala on p. 196. Skip page headers, the section heading on p. 211 and footnotes. The [context notes](contexts.csv) group related decisions across 312 spans.
* The [26 differences](differences.csv) involve 27 positions and include 13 word changes, 10 spelling differences, two splits and one two-word correspondence. The [witness register](witness.csv) separately records 11 bracketed additions across 34 positions. A difference from this edition is not by itself proof of a typo.
* [Further review](priority.csv) lists 19 provisional readings or analyses. [لم, ولم and فلم](lam.csv) include 48 negatives and the question وَلِمَ at position 6016.

## Files and verification

[Full register](review.csv) · [Print lines](print-lines.csv) · [Earlier gaps](older-gaps.csv) · [Priority list](priority.csv) · [Offline reader](Turk-Audit-L09.1.zip)

The public reader loads reader.json.gz. The review page and the offline HTML use audit.json.gz. Open the extracted HTML in a browser to read it offline. Links to the scans and external evidence require a connection. Local decisions stay in that browser until exported. Import checks the work, source digest, release and position identifiers.

The analysis layer is 4.0-phase1+L02.24. All decisions here are proposals. The source words, their identifiers and the published analysis remain intact. Candidate matches describe the candidate list at that position. Some proper names, borrowed words and particles use lookup keys in the root field. The page and line references point to Hārūn’s edition.

Run `python verify.py` in this directory with Python 3.9 or later. An optional path to the Hārūn PDF checks its digest. The checks cover file hashes, every word and identifier, the print index, gap accounting, segmentation, review queues, the public reader overlay and the audit inside the offline archive. Linguistic judgements remain open to review.

[OpenITI source](https://github.com/OpenITI/0275AH/blob/47dfd28db9e158c7101c7df1162d4dc99bb70303/data/0255Jahiz/0255Jahiz.ManaqibTurk/0255Jahiz.ManaqibTurk.Shamela0010428BK26-ara1.mARkdown) · [Hārūn, volume III](https://archive.org/download/2508091123FP/03_RasayilAljahiz.pdf#page=163) · [Source and input hashes](sources.json)

OpenITI · exact source version 0255Jahiz.ManaqibTurk.Shamela0010428BK26-ara1.mARkdown. Derived material under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The PDF is linked separately.
