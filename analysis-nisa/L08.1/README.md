# الجاحظ · من كتابه في النساء · L08.1

رسائل الجاحظ، تحقيق عبد السلام محمد هارون، ج ٣، ص ١٣٩–١٥٩، من كتابه في النساء.

[Open the audit](https://habib-ibrahim.github.io/ArabicLiterature/nisa-801.html)

This first pass covers all 2,757 source positions in the 88 word-bearing passages of BK25. The catalogue counts an 89th passage containing only the marker ms10. The title appears on [p. 137](https://archive.org/download/2508091123FP/03_RasayilAljahiz.pdf#page=137). The audit follows the text on pp. 139–159.

* 1,885 analyses were retained and 849 revisions proposed. Of the [23 missing analyses](gaps.csv), 22 receive individual proposals. At [1699](segmentation.csv), ولكنارأينا has two analyses under one source identifier. The [59 gaps in the earlier layer](older-gaps.csv) overlap the 23 at 21 positions.
* [Six readings](priority.csv) need further review. The register identifies the competing readings or syntactic question. All 24 instances of [لم, ولم and فلم](lam.csv) are negative.
* The [line index](print-lines.csv) covers 297 lines of body text and excludes headings, running titles and notes. The [context notes](contexts.csv) group the source words into 277 consecutive units. Individual notes accompany 889 positions.
* [Eleven differences](differences.csv) involve twelve positions. Five are word differences and three concern spelling. The order of the two words at 814–815 is reversed, 1699 is joined in the digital text, and من occurs only in print after 2678. The analysis of من appears in the print record without assigning it a source ordinal. These observations concern wording, spelling and token boundaries. Vocalization, punctuation and ordinary typographic joining are outside this count.
* [The collation](witness.csv) also marks the editor’s three bracketed passages at 54–58, 325–331 and 2116. The uncertainty at 326 concerns the verb inside a bracketed passage. The source layer at 2515 stores a null root for الخصائص. The JSON preserves that null and the CSV displays it as an empty component.

## Files and verification

[Full register](review.csv) · [Print lines](print-lines.csv) · [Earlier gaps](older-gaps.csv) · [Priority list](priority.csv) · [Offline reader](Nisa-Audit-L08.1.zip)

The public reader loads reader.json.gz. The review page and the offline HTML use audit.json.gz. Open the extracted HTML in a browser to read it offline. Links to the scans and external evidence require a connection. Local decisions stay in that browser until exported. Import checks the work, source digest, release and position identifiers.

The analysis layer is 4.0-phase1+L02.24. All decisions here are proposals. The source words, their identifiers and the published analysis remain intact. Candidate matches describe the candidate list at that position. Some proper names, borrowed words and particles use lookup keys in the root field. The page and line references point to Hārūn’s edition.

Run `python verify.py` in this directory with Python 3.9 or later. An optional path to the Hārūn PDF checks its digest. The checks cover file hashes, every word and identifier, the print index, gap accounting, segmentation, review queues, the public reader overlay and the audit inside the offline archive. Linguistic judgements remain open to review.

[OpenITI source](https://github.com/OpenITI/0275AH/blob/47dfd28db9e158c7101c7df1162d4dc99bb70303/data/0255Jahiz/0255Jahiz.Nisa/0255Jahiz.Nisa.Shamela0010428BK25-ara1.mARkdown) · [Hārūn, volume III](https://archive.org/download/2508091123FP/03_RasayilAljahiz.pdf#page=139) · [Source and input hashes](sources.json)

OpenITI · exact source version 0255Jahiz.Nisa.Shamela0010428BK25-ara1.mARkdown. Derived material under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The PDF is linked separately.
