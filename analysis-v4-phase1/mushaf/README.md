# Muṣḥaf audit and release history

The [L02.24 audit](https://habib-ibrahim.github.io/ArabicLiterature/mushaf-24.html) covers all 77,797 reader positions. The [release notes](../L02.24.md) explain the last 100 decisions. The [release table](releases.csv) records cumulative and incremental totals and the digest of each decompressed patch from L02.1 through L02.24.

## Review the final decisions

Every position from the [L02.23 queue](L02.23/Review-93.csv) has an editorial decision in [Queued-93.csv](L02.24/Queued-93.csv). The [53 recurring cases](L02.24/Repeated-53.csv) and [40 individual cases](L02.24/Singleton-40.csv) partition that list. Another [seven positions](L02.24/Linked-7.csv) cover the corresponding negatives in لا جرم and two other occurrences of ارتضى.

[decisions.jsonl](L02.24/decisions.jsonl) records the 100 decisions. Each row gives the original and selected analyses, supporting evidence, a reason and any alternative. Candidate indices are one-based. Zero indicates a supplement. Consult [lexical-spans.json](L02.24/lexical-spans.json) for the joint reading of the two written parts at Q 37:130. [By-sura.csv](L02.24/By-sura.csv) records the totals for all 114 suras. [regressions.jsonl](L02.24/regressions.jsonl) covers the 83 changes.

## Recover the evidence

Run these commands from this directory with Python 3.10 or later. Choose a new destination directory with 225 MB available.

```sh
python L02.24/restore.py restored-24
python L02.24/rebuild.py
```

The first command verifies the patch, decompresses [the complete ledger](L02.24/All-77797.csv.xz) and reconstructs its L02.23 parent. It compares both SHA-256 values with the original CSVs, checks all 25,325 cumulative Muṣḥaf changes, verifies closure of the previous queue and exports Lexical-77796.csv. This last view combines only إل and ياسين at Q 37:130. The L02.24 lexical columns of All-77797.csv carry the same preferred reading and its counting weight.

The second command independently rebuilds the L02.24 patch from the L02.23 patch and decision records. It checks the decompressed bytes against the release digest. An optional output filename saves the reconstructed JSON. The [L02.23 recovery scripts](L02.23/) remain available for reproducing the earlier stage.

## Earlier work

| Record | Scope |
|---|---|
| [Earlier audit tables](history/Earlier-audits.zip) | L02.6 priorities, selected L02.7–16 review tables, the L02.12 JSON ledger and the 463 published L02.14 review positions. Original release files remain in the parent directory. |
| [Regression records](history/Regression-cases-L02.17-23.zip) | The 17,963 changes introduced from L02.17 through L02.23. Ordinals and target analyses were checked against the cumulative patch. |
| [Quotation and transfer study](history/AAW2-Transfer-L02.17.zip) | Historical comparison of the other 332 works against L02.17, including 11,962 matches for inspection. No transfer was applied. |
| [Contextual preview](history/AAW2-Context-v4.1-preview.zip) | A separate, opt-in experiment using L02.18. It includes a small phrase-based wrapper, a frozen edition replay and diagnostic results. The production engine and its lexical data are excluded. The 44 matched cases helped define the rules and cannot measure independent accuracy. |

To reproduce the historical preview after unpacking it, run its tests and pass the current exported All-77797.csv to its verify.py. The verifier reads the L02.18 columns. Historical counts and links in the packages refer to their own releases. For the final decisions use the worksheets above.

See [sources and original notices](../L02.24.md#sources) before reusing data.
