# Muṣḥaf audit and release history

The [L02.23 audit](https://habib-ibrahim.github.io/ArabicLiterature/mushaf-23.html) covers all 77,797 reader positions. The [release notes](../L02.23.md) explain the last 114 decisions and include source notices. The [release table](releases.csv) records cumulative and incremental totals and the digest of each decompressed patch from L02.1 through L02.23.

## Resume the review

Start with [the 93 outstanding positions](L02.23/Review-93.csv) or [the list of 59 questions](L02.23/Review-categories.csv). The worksheets divide the positions into two non-overlapping sets.

- [Repeated-53.csv](L02.23/Repeated-53.csv) groups 53 positions under 19 recurring questions. Compare the individual contexts, especially the five instances involving keys and stores. The two parts of إل ياسين at Q 37:130 share one QAC location. Keep both token IDs and settle the lexical count together.
- [Singletons-40.csv](L02.23/Singletons-40.csv) contains the 40 questions represented by one position each.

The proposal fields on both sheets are blank. Use the ordinal and the stable token ID to align each proposal with the original reading. [By-sura.csv](L02.23/By-sura.csv) separates new decisions from the full open queue. [decisions.jsonl](L02.23/decisions.jsonl) records all 114 decisions, including retained analyses, comparison tags, evidence links and alternatives. Candidate indices are one-based. Zero indicates an editorial supplement.

## Recover the evidence

Run this command from this directory with Python 3.10 or later. Choose a new destination directory. The two CSVs together occupy about 192 MB.

```sh
python L02.23/restore.py exported
python L02.23/rebuild.py
```

The script verifies the cumulative patch, decompresses [the complete ledger](L02.23/All-77797.csv.xz) and reconstructs its L02.22 parent. It compares both SHA-256 values with the original CSVs, checks all 25,242 cumulative Muṣḥaf changes, and verifies the queue and decision counts. The current CSV preserves the earlier comparison columns. The L02.23 fields give the current selection. The complete reader text, native candidate pools and statistical model remain unchanged.

The second command independently rebuilds the L02.23 patch from the L02.22 patch and decision records. It checks the decompressed bytes against the release digest. An optional output filename saves the reconstructed JSON.

## Earlier work

| Record | Scope |
|---|---|
| [Earlier audit tables](history/Earlier-audits.zip) | L02.6 priorities, selected L02.7–16 review tables, the L02.12 JSON ledger and the 463 published L02.14 review positions. Original release files remain in the parent directory. |
| [Regression records](history/Regression-cases-L02.17-23.zip) | The 17,963 changes introduced from L02.17 through L02.23. Ordinals and target analyses were checked against the cumulative patch. |
| [Quotation and transfer study](history/AAW2-Transfer-L02.17.zip) | Historical comparison of the other 332 works against L02.17, including 11,962 matches for inspection. No transfer was applied. |
| [Contextual preview](history/AAW2-Context-v4.1-preview.zip) | A separate, opt-in experiment using L02.18. It includes a small phrase-based wrapper, a frozen edition replay and diagnostic results. The production engine and its lexical data are excluded. The 44 matched cases helped define the rules and cannot measure independent accuracy. |

To reproduce the historical preview after unpacking it, run its tests and pass the current exported All-77797.csv to its verify.py. The verifier reads the L02.18 columns. Historical counts and links in the packages refer to their own releases. For the latest queue use the worksheets above.

See [sources and original notices](../L02.23.md#sources) before reusing data.
