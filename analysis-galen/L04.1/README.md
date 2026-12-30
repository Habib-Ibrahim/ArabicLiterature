# Galen · L04.1

**مقالة جالينوس في المولود لسبعة أشهر** · *De septimestri partu*

[Review the Arabic text](https://habib-ibrahim.github.io/ArabicLiterature/galen-401.html) · [Open positions](https://habib-ibrahim.github.io/ArabicLiterature/galen-401.html?view=open) · [Comparison](https://habib-ibrahim.github.io/ArabicLiterature/galen-401.html?view=variants) · [Calculations](https://habib-ibrahim.github.io/ArabicLiterature/galen-401.html?view=math)

The catalogue attributes the translation from Syriac to Ḥunayn ibn Isḥāq. This audit concerns the Arabic linguistic analysis and the internal arithmetic of a historical text. It covers the 2,874 numbered words of the reader, in 24 passages containing words. The 25th passage only carries an end marker. Attached particles and pronouns retain their original word numbers.

## A difference of ten days

[Word 2796, p. 342](https://habib-ibrahim.github.io/ArabicLiterature/galen-401.html?token=2796) reads **وسبعين** in both versions. The first month at its stated minimum of 15 days and the next five at 147½ give 162½ days. Subtracting that amount from 182⅝ gives the stated remainder of 20⅛. The transmitted 172½ leaves 10⅛. **وستين** is a conjecture based on that calculation. No substitution was made. The two discrepancies in the calculation table describe this one problem. The author also mentions a small additional fraction beyond the approximation.

[Word 1130](https://habib-ibrahim.github.io/ArabicLiterature/galen-401.html?token=1130) uses **أشهر** to distinguish the best known bearer of a name in a discussion of several people called Hippocrates. The other 35 occurrences of the same surface form **اشهر** count months. [Words 2577–2578](https://habib-ibrahim.github.io/ArabicLiterature/galen-401.html?token=2577) and 2592–2593 illustrate the question **لِمَ لَمْ يقل**. The first word combines a preposition and an interrogative, while the second negates the following verb.

## Scope of the proposals

Each row is a location in one work. The contextual proposals are machine-assisted and provisional. They leave the source text, the v4 selection, 22 prior L02 changes, all other works and submitted decisions untouched. No unannotated position receives a new confirmation. The individual notes are in Arabic.

| State | Positions | Interpretation |
| --- | ---: | --- |
| supply | 61 | Propose an analysis where v4 is blank |
| revise | 549 | Propose a different analysis of an existing selection |
| keep | 15 | Retain the v4 selection with a note |
| open | 27 | Withhold a proposal, including 21 positions with an earlier v4 selection |
| baseline | 2,222 | Carry through without an individual decision |

Of 610 proposed triples, 389 match a token-specific v4 alternative exactly, 160 differ from all stored alternatives, and 61 have no alternatives. An exact match compares lemma, root and POS including all combining marks. A difference may be due to vocalization or tag conventions. It does not by itself identify a new lexical entry. The 549 changes to existing choices comprise 482 changes involving the tag, 37 further changes involving the root field, eight further changes to lemma letters and 22 to lemma diacritics alone. The comparison checks these fields in that order. For foreign names the root column can be a lookup key.

The older analysis has 72 gaps, counting both direct analyses and preferred candidates as available. The v4 layer has 67 gaps. The two sets intersect at 50 positions. The 89 distinct positions appear once each in [gaps.csv](gaps.csv). Six v4 gaps remain open, at 758, 768, 826, 904, 1155 and 1983. A proposed correction to an existing v4 selection does not increase coverage.

## Evidence and limits

Both OpenITI versions descend from Richard Walzer, “Galens Schrift Über die Siebenmonatskinder”, *Rivista degli Studi Orientali* 15/4 (1935), 335–342. See [the GRAR digital text](https://www.graeco-arabic-studies.org/view/gal.deseptpartu-transl-ar1) and the two exact OpenITI links in [sources.json](sources.json). The comparison uses digital transcriptions of one edition. No facsimile or manuscript was consulted. The page field follows the next OpenITI page-end marker. It is a location aid. Forms inside verse or damaged phrases and the calculation at 2796 require independent examination.

The frozen reader file matches the recorded SHA-256 digest and every token surface. The later OpenITI file contains 2,883 word units. For comparison, extract Arabic letter runs with the regular expression `[ء-يٮ]+` after the header. Fold ي to ى and أ إ آ to ا in both lists solely for matching. Python’s SequenceMatcher with autojunk disabled yields 2,799 paired positions and 72 remaining runs, including five insertions and one deletion. The paired positions may still differ in those letters. Punctuation and vocalization are outside this comparison. The runs are differences between versions, with no automatic preference for either. The three fragments at 1983–1985 match **ابتدأت** in the revision. The two at 1889–1890 match **يسيرا**. All five original IDs stay in place.

## Data and checks

- [readings.csv.gz](readings.csv.gz) contains all positions. [review.csv](review.csv) contains the 652 individually documented positions. [open.csv](open.csv) contains the 27 unresolved positions. Blank proposed fields mean no replacement. Each CSV includes permanent word IDs and reader links. Passage indices start at zero. Word ordinals start at one.
- [variants.csv](variants.csv) gives inclusive word ranges for each version, literal token runs and links to the source lines. An empty span has end one less than start. An insertion uses the following word as anchor, or the last word for the closing prayer. Revised word numbers belong only to the comparison. The reader always uses the older numbering.
- [calculations.csv](calculations.csv) contains 15 checks using fractions. Delta is the compared quantity minus the computed quantity. Row 2783 uses hours, all other rows use days.
- [summary.json](summary.json) records totals and the digest of the decompressed [reader.json.gz](reader.json.gz). Its rows contain ordinal, surface, v4 triple, proposed triple or retained reading, state, category and Arabic note. The public reader checks the version, source, digest, surface and baseline before display.
- Run `python verify.py` here to check files and internal consistency. Run `python verify.py --inputs /path/to/ArabicLiterature /path/to/reader.mARkdown /path/to/revision.mARkdown` to also validate the exact source files and recompute the alignment. Use the commit and raw file bytes specified in sources.json, with no newline conversion. Python 3.10+ and the standard library suffice.

The Arabic review page supports local decisions and alternative readings, with JSON for transfer and CSV for inspection. Export decisions before changing browsers or switching between online and offline editions. They are never uploaded automatically.

OpenITI · GRAR000084-ara1 · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The annotations and extracted comparisons are distributed on the same terms.
