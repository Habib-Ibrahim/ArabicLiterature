# الجاحظ · من كتابه في الردّ على المشبّهة · L13.1

رسائل الجاحظ، تحقيق عبد السلام محمد هارون، ج ٤، ص ٥–١٦. العنوان في ص ٣، الرسالة الحادية عشرة.

[Open the audit](https://habib-ibrahim.github.io/ArabicLiterature/mushabbiha-1301.html)

This register covers al-Jāḥiẓ’s **من كتابه في الردّ على المشبّهة** (OpenITI BK30). Hārūn prints the [title on p. 3](https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf#page=3) and the text on pp. 5–16 of volume IV. The digital text has 54 passages containing words and a final marker-only record (ms6). The register preserves all 1,671 word IDs.

| Review decision | Positions |
| --- | ---: |
| Retain the current analysis | 1,310 |
| Propose a revision | 356 |
| Supply a missing analysis | 5 |
| **Reviewed** | **1,671** |

[العاملية](https://habib-ibrahim.github.io/ArabicLiterature/mushabbiha-1301.html?token=710) is the one provisional analysis in these totals. Hārūn’s note on [p. 10](https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf#page=10) reports that both manuscripts give this form. Its interpretation in the description of Abū Ṣāliḥ and Mujāhid remains uncertain. The register keeps the spelling and marks the proposed nisba for review.

The baseline includes the 16 adjustments already present in the public layer. All [five current gaps](gaps.csv) also occur among the [24 older gaps](older-gaps.csv). The proposals supply an analysis for each one.

| Position | Form | Analysis in context |
| ---: | --- | --- |
| [732](https://habib-ibrahim.github.io/ArabicLiterature/mushabbiha-1301.html?token=732), [857](https://habib-ibrahim.github.io/ArabicLiterature/mushabbiha-1301.html?token=857) | مرئيا | Passive participle of رأى in two arguments about visibility. |
| [956](https://habib-ibrahim.github.io/ArabicLiterature/mushabbiha-1301.html?token=956) | المسئول | Passive participle of سأل in من عادة المسئول. The lemma uses مسؤول. |
| [1081](https://habib-ibrahim.github.io/ArabicLiterature/mushabbiha-1301.html?token=1081) | تأولتم | Form V تأوّل, second person plural, with الحديث as its object. |
| [1084](https://habib-ibrahim.github.io/ArabicLiterature/mushabbiha-1301.html?token=1084) | رويتموه | Form I روى, second person plural. The attached ه refers back to الحديث. |

Of the 356 revisions, 322 change a tag or the division into morphemes. A further 22 change the lemma or root while retaining the tags. The remaining 12 correct the spelling of hamzat al-waṣl in the lemma. The revision_type column in [review.csv](review.csv) distinguishes these classes.

## Reading the evidence

At [position 992](https://habib-ibrahim.github.io/ArabicLiterature/mushabbiha-1301.html?token=992) the digital text reads في تفسيره إنكاره. On [p. 11, body line 14](https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf#page=11), Hārūn prints في تفسير إنكاره. The proposed reading follows the print. The existing analysis already gives the bare noun تفسير, so this [difference in wording](witness.csv) contributes no additional morphological revision. The comparison disregards punctuation, vocalisation and routine typographic differences.

The [editorial additions](editorial.csv) are present in both texts. On p. 7 Hārūn brackets only the first letter in [و]هي. On p. 13 he brackets the whole word [ليس]. The [line index](print-lines.csv) covers 169 lines on 12 pages. Count only lines containing indexed words, skipping running heads, section headings and footnotes.

Three passages are particularly useful for contextual analysis.

- The quotation on [p. 8](https://habib-ibrahim.github.io/ArabicLiterature/mushabbiha-1301.html?token=502) pairs ناضرة from نضر with ناظرة from نظر. On [p. 9](https://habib-ibrahim.github.io/ArabicLiterature/mushabbiha-1301.html?token=685), Mujāhid glosses the latter with تنتظر. The shorter citation on [p. 15](https://habib-ibrahim.github.io/ArabicLiterature/mushabbiha-1301.html?token=1617) reads ناضرة with ḍād in both texts.
- Of the [19 occurrences of لم and prefixed forms](lam.csv), 15 negate a verb. Positions 874, 925, 1133 and 1466 ask why. The analysis separates the preposition لِـ and interrogative ما.
- [جاءنا](https://habib-ibrahim.github.io/ArabicLiterature/mushabbiha-1301.html?token=1633) and [جاءتنا](https://habib-ibrahim.github.io/ArabicLiterature/mushabbiha-1301.html?token=1647) keep the same attached object pronoun as the subject changes from فلان to السماء.

The [context notes](contexts.csv) cover 107 spans. The [reading notes](textual-notes.csv) record individual decisions.

## Files and verification

[Full register](review.csv) · [Print lines](print-lines.csv) · [Differences](differences.csv) · [Further review](priority.csv) · [Offline reader](Mushabbiha-Audit-L13.1.zip)

The public reader loads reader.json.gz. The review page and the offline HTML use audit.json.gz. Open the extracted HTML in a browser to read it offline. Links to the scans and external evidence require a connection. Local decisions stay in that browser until exported. Import checks the work, source digest, release and position identifiers.

The analysis layer is 4.0-phase1+L02.24. All decisions here are proposals. The source words, their identifiers and the published analysis remain intact. Candidate matches describe the candidate list at that position. Some proper names, borrowed words and particles use lookup keys in the root field. The page and line references point to Hārūn’s edition.

Run `python verify.py` in this directory with Python 3.9 or later. An optional path to the Hārūn PDF checks its digest. The checks cover file hashes, every word and identifier, the print index, gap accounting, the recorded difference in wording, editorial boundaries, review queues, the public reader overlay and the audit inside the offline archive. Linguistic judgements remain open to review.

[OpenITI source](https://github.com/OpenITI/0275AH/blob/47dfd28db9e158c7101c7df1162d4dc99bb70303/data/0255Jahiz/0255Jahiz.RaddCalaMushabbiha/0255Jahiz.RaddCalaMushabbiha.Shamela0010428BK30-ara1.mARkdown) · [Hārūn, volume IV](https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf#page=5) · [Source and input hashes](sources.json)

OpenITI · exact source version 0255Jahiz.RaddCalaMushabbiha.Shamela0010428BK30-ara1.mARkdown. Derived material under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The PDF is linked separately.
