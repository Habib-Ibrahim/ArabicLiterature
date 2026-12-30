# الجاحظ · فصل من كتاب التربيع والتدوير · L05.1

[Arabic review](https://habib-ibrahim.github.io/ArabicLiterature/jahiz-501.html) · [Gaps](https://habib-ibrahim.github.io/ArabicLiterature/jahiz-501.html?view=gaps) · [Full reader](https://habib-ibrahim.github.io/ArabicLiterature/jahiz-501.html?view=text) · [OpenITI source](https://github.com/OpenITI/0275AH/blob/47dfd28db9e158c7101c7df1162d4dc99bb70303/data/0255Jahiz/0255Jahiz.TarbicWaTadwir/0255Jahiz.TarbicWaTadwir.Shamela0010428BK22-ara1.mARkdown) · [Scan](https://archive.org/download/2508091123FP/03_RasayilAljahiz.pdf#page=55)

رسائل الجاحظ، تحقيق عبد السلام محمد هارون، ج ٣، ص ٥٥–١٠٩، فصل من كتاب التربيع والتدوير.

## First pass

The source is headed **فصل من كتاب التربيع والتدوير**. The audit covers the extract in this edition, pp. 55–109. All 6,596 words were aligned with the frozen OpenITI text across 239 passages including one trailing marker. The page number follows the closing PageV03P marker of each text segment. The reader's inherited passage label may refer to a preceding page. Printed pages in the scan examined have the same number as the PDF page.

453 positions have a contextual or textual review. They comprise 346 proposed revisions, 42 new analyses of single words, 60 retained readings with notes, two joined words spanning four IDs, and one word ID with two analyses. The remaining 6,143 positions have their existing analyses available for consultation. They have not received this level of review.

- [The 43 gaps](gaps.csv) were located in Hārūn's print. Word [158](https://habib-ibrahim.github.io/ArabicLiterature/jahiz-501.html?token=158) reads **النصف** after القسم, and word [498](https://habib-ibrahim.github.io/ArabicLiterature/jahiz-501.html?token=498) reads **القضافة** as confirmed by the note on p. 65. At [1387](https://habib-ibrahim.github.io/ArabicLiterature/jahiz-501.html?token=1387), **سلعة أهلها** has two components under one ID. The 42 single-word proposals and this split account for all current gaps.
- [All 155 older gaps](older-gaps.csv) were rechecked. Of these, 39 also have no current v4 selection. The union of the two gap sets is 159 words.
- [All 59 occurrences of لم، ولم، فلم](lam.csv) include 11 instances of interrogative لِمَ and 48 of negative لَمْ. The questions at the opening, on p. 68, at the end of p. 77 and on p. 100 are especially clear.
- The 28 instances of كأنّ and its attached forms on pp. 64 and 84–85 introduce similes. The personal names هرمس and أرسطاطاليس on p. 72 are two corrections to automatic tagging. Compare the noun عرضك at 352 with the two verbs عرّضك at 4713 and 4719.
- [Text and segmentation notes](textual-notes.csv) distinguish the printed text from readings in the apparatus. On p. 56 the text at 213 has الصنعة and note 6 has الضعة. Compare the [opening passage](https://habib-ibrahim.github.io/ArabicLiterature/jahiz-501.html?token=65) for the transposition of كيف and يعرف.

## How to read the records

The layer is provisional. No reader token, source wording, prior human decision or underlying AAW2 selection has been replaced. A printed form, a contextual analysis and an editorial emendation have independent status. No item receives a scholar's confirmation by default. Local notes can be exported from the reader. Nothing is sent on save.

[Review](review.csv) includes one row per reviewed ID with the original surface, context, proposed analysis, page link and rationale. The base is AAW2 v4 Phase I plus L02.24. A lexical lookup key can stand in the root column for names or loans. The @ delimiter marks attached elements. Read a span and its parts together. A split stores two triples in parts, with no fabricated extra token. For a qualified interpretation see mode. A tentative reading and a conjecture both require editorial judgment.

The candidate column reports exact identity, identity after removing ordinary vocalization (marks), same root and POS (root_pos), same POS (pos), no matching POS (outside), or no candidate (empty). These labels compare triples and do not certify accuracy. Candidate diagnostics are omitted for grouped words and unchanged analyses.

[Summary](summary.json) · [Source hashes](sources.json) · [Checksums](SHA256SUMS). Run `python verify.py` from this folder to check counts, IDs, alignments, linked records, grouped readings, content digests and selected regression cases. This integrity test does not automate the philological decisions. The two compressed files contain the full review and the smaller public reader overlay. Scans are linked, not redistributed.

Arabic source and derived annotations shared under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) with attribution to OpenITI and the exact version listed in sources.json.
