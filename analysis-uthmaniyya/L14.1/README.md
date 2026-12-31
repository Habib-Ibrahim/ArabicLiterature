# الجاحظ · من كتابه في مقالة العثمانية · L14.1

رسائل الجاحظ، تحقيق عبد السلام محمد هارون، ج ٤، ص ١٩–٤٣. العنوان في ص ١٧، الرسالة الثانية عشرة.

[Open the audit](https://habib-ibrahim.github.io/ArabicLiterature/uthmaniyya-1401.html)

This audit covers all 3,807 word positions in the four selections from al-Jāḥiẓ’s **من كتابه في مقالة العثمانية** (OpenITI BK31). Hārūn prints the [title on p. 17](https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf#page=17) and the selections on pp. 19–43 of volume IV of Rasāʾil al-Jāḥiẓ. See [p. 19, note 1](https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf#page=19) for the distinction between these selections and his separate edition of the complete work. The digital text has 93 passages containing words and a final marker-only record (ms13).

| Decision on the published analysis | Positions |
| --- | ---: |
| Retain | 2,670 |
| Propose a revision | 1,113 |
| Supply a missing analysis | 24 |
| **Reviewed** | **3,807** |

[Five readings](https://habib-ibrahim.github.io/ArabicLiterature/uthmaniyya-1401.html?view=priority) remain provisional within these totals. They are ودللته on p. 32, وسال on p. 33, the paired verbs ارتدت and أملت on p. 36, and موجبه on p. 38. The Arabic notes distinguish readings reported by Hārūn from editorial conjectures. His apparatus is the source of the manuscript readings cited here.

The baseline includes the 14 adjustments already present in the public layer. Of the [24 current gaps](gaps.csv), 21 also occur among the [74 older gaps](older-gaps.csv). All 24 now have proposed analyses. The two gap counts overlap.

Of the 1,113 revisions, 1,032 change a tag or the division into morphemes, 40 change the lemma or root while retaining the tags, and 41 correct the spelling of hamzat al-waṣl in the lemma. The revision_type column in [review.csv](review.csv) distinguishes these classes.

## Reading the evidence

The [line index](print-lines.csv) covers 380 lines on 25 pages. Count body lines containing indexed words, skipping titles, running heads and footnotes. The [comparison](witness.csv) records three differences in wording, three in spelling and a preposition present only in print. Ordinary variations in punctuation, type and vocalisation are outside this count. The six [bracketed supplements](editorial.csv) are already represented in the digital text.

| Position | Page and line | Digital text | Hārūn | Evidence |
| ---: | --- | --- | --- | --- |
| [1616](https://habib-ibrahim.github.io/ArabicLiterature/uthmaniyya-1401.html?token=1616) | [29.3](https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf#page=29) | قائلا | قليلا | The following عزّته وقلّته echoes عزيزًا قليلًا. |
| [2882](https://habib-ibrahim.github.io/ArabicLiterature/uthmaniyya-1401.html?token=2882) | [37.10](https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf#page=37) | السياسة | الساسة | Hārūn prints the plural of سائس. Note 7 reports السياسة in both copies. |
| [2937](https://habib-ibrahim.github.io/ArabicLiterature/uthmaniyya-1401.html?token=2937) | [38.1](https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf#page=38) | وأوفت كل | وأوفت على كل | The preposition follows وأوفت. The word at 2937 keeps the analysis of the verb with its conjunction. |
| [2948](https://habib-ibrahim.github.io/ArabicLiterature/uthmaniyya-1401.html?token=2948) | [38.2](https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf#page=38) | يعطها | يطعها | The printed verb is أطاع with اللسان as subject. |
| [3330](https://habib-ibrahim.github.io/ArabicLiterature/uthmaniyya-1401.html?token=3330) | [41.1](https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf#page=41) | وخطأه | وخطاه | Note 3 explains the easing of hamza. The verb pairs with صوّبه. |
| [3450](https://habib-ibrahim.github.io/ArabicLiterature/uthmaniyya-1401.html?token=3450) and [3452](https://habib-ibrahim.github.io/ArabicLiterature/uthmaniyya-1401.html?token=3452) | [41.14](https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf#page=41) | معتوهأ أو طفلأ | معتوها أو طفلا | The final alifs carry no hamza in print. |

To reconstruct the compared readings, substitute the printed field for each row marked print in [witness.csv](witness.csv). For the single row marked insert, keep the original word and append the printed field after it. The additional preposition has its own analysis in that file and no new digital identifier.

At [1954–1956](https://habib-ibrahim.github.io/ArabicLiterature/uthmaniyya-1401.html?token=1954), ولهذه هذا ذليقا reads ولَهَذَّه هذًّا ذليقًا. The verb, its cognate accusative and the adjective parallel لحفظه حفظًا عجيبًا. Of the [55 occurrences of لم and prefixed forms](lam.csv), 54 negate a verb. The question [فَلِمَ قلتم](https://habib-ibrahim.github.io/ArabicLiterature/uthmaniyya-1401.html?token=3624) on p. 42 contains the preposition لِـ and interrogative ما.

The [context notes](contexts.csv) cover 206 spans. The [reading notes](textual-notes.csv) record individual decisions.


## Files and verification

[Full register](review.csv) · [Print lines](print-lines.csv) · [Differences](differences.csv) · [Further review](priority.csv) · [Offline reader](Uthmaniyya-Audit-L14.1.zip)

The public reader loads reader.json.gz. The review page and the offline HTML use audit.json.gz. Open the extracted HTML in a browser to read it offline. Links to the scans and external evidence require a connection. Local decisions stay in that browser until exported. Import checks the work, source digest, release and position identifiers.

The analysis layer is 4.0-phase1+L02.24. All decisions here are proposals. The source words, their identifiers and the published analysis remain intact. Candidate matches describe the candidate list at that position. Some proper names, borrowed words and particles use lookup keys in the root field. The page and line references point to Hārūn’s edition.

Run `python verify.py` in this directory with Python 3.9 or later. An optional path to the Hārūn PDF checks its digest. The checks cover file hashes, every word and identifier, the print index, gap accounting, the seven print differences, editorial boundaries, review queues, the public reader overlay and the audit inside the offline archive. Linguistic judgements remain open to review.

[OpenITI source](https://github.com/OpenITI/0275AH/blob/47dfd28db9e158c7101c7df1162d4dc99bb70303/data/0255Jahiz/0255Jahiz.Cuthmaniyya/0255Jahiz.Cuthmaniyya.Shamela0010428BK31-ara1.mARkdown) · [Hārūn, volume IV](https://archive.org/download/2508091123FP/04_RasayilAljahiz.pdf#page=19) · [Source and input hashes](sources.json)

OpenITI · exact source version 0255Jahiz.Cuthmaniyya.Shamela0010428BK31-ara1.mARkdown. Derived material under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The PDF is linked separately.
