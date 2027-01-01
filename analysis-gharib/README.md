# L83.1 · غريب الحديث لابن قتيبة

[Arabic review](https://habib-ibrahim.github.io/ArabicLiterature/gharib-hadith.html) · [Individual readings](studies.csv) · [Register](register.csv.gz) · [Manifest](manifest.json)

The numbered text comprises 148,843 positions in 5,710 passages. Each surface form was matched to the pinned OpenITI source and checked against the AAW2 v4 phase 1 selection with L02.24 applied. The audit preserves the text, candidate pools, selected analyses, token IDs and all 545 earlier corrections. It is a provisional review of digital witnesses. No printed page or manuscript image was collated here.

## What was reviewed

| Evidence | Revise | Fill gap | Split | Retain | Defer | Positions |
|---|---:|---:|---:|---:|---:|---:|
| Individual readings in 103 studies | 168 | 54 | 11 | 77 | 45 | 355 |
| Automatic suggestions | 3,852 | 931 | 0 | 0 | 0 | 4,783 |
| Other gaps without a proposal | 0 | 0 | 0 | 0 | 3,497 | 3,497 |
| Register | 4,020 | 985 | 11 | 77 | 3,542 | 8,635 |

All 4,499 current gaps have an empty native pool. Among the 45 individually deferred positions, six are gaps and 39 have an existing selection. After setting aside 985 suggested completions and 11 possible splits, 3,503 gaps remain unresolved. Each split keeps one original ID. Of 4,020 suggested revisions, 3,033 use an exact triple in the native pool and 987 are outside it. A position absent from the register has no finding in this release.

Individual readings use the passage, the author’s explanations and selected parallels. Automatic proposals use short local patterns, including the narration formulas, passives, names and singular/plural explanations. They require review. The rules stop at passage and source heading boundaries and use punctuation to restrict local context. They exclude the six marked ending ranges, earlier corrections and individually studied tokens. A root field for a name or cited letter may be a lookup key.

## Reading the evidence

- [وَهَلَ ابن عمر](https://habib-ibrahim.github.io/ArabicLiterature/gharib-hadith.html?view=cases&at=118054) occurs twice. The explanation «وهلت أهل وهلا» supports a verbal reading. The corresponding Lisān entries also discuss a second vocalization.
- [وأيت and وأويت](https://habib-ibrahim.github.io/ArabicLiterature/gharib-hadith.html?view=cases&at=127827) differ in the reported correction itself. The digital Gharīb reads «والصحيح وأويت» and the Lisān passage reads «والصحيح وأيت على نفسي». The reading stays open.
- [The endings](https://habib-ibrahim.github.io/ArabicLiterature/gharib-hadith.html?view=endings) group two notices naming ʿAbd al-Ghanī b. ʿAbd al-Wāḥid b. ʿAlī al-Maqdisī in Fusṭāṭ in 571 AH. A separate terminal passage mentions Baghdad in Muḥarram 279 AH. These dates report the digital wording alone.
- [The source index](https://habib-ibrahim.github.io/ArabicLiterature/gharib-hadith.html?view=guide) lists all 215 unnumbered heading and divider lines and 5,254 occurrences of selected spellings. The concordance counts exact surfaces regardless of grammatical function.
- [Parallel passages](https://habib-ibrahim.github.io/ArabicLiterature/gharib-hadith.html?view=pairs) show 92 exact runs across 12 other works. The search compared L29.1, L48.1, L54.1, L61.1, L62.1, L74.1, L75.1 and L77.1–L82.1. It used the first 24 starts of each 12-token sequence in this work, extended matches without crossing source headings and retained at most 12 non-overlapping examples per pair, longest first. Shared chains, reports and formulae do not establish the direction of borrowing.
- 47 studies cite 55 distinct passages from the digital Lisān al-ʿArab. The dictionary sometimes transmits the same report. An agreement can thus reflect dependence. The cited words come from the reader blocks identified by repository, commit and blob in the manifest.

## Data and verification

Token ordinals and source lines start at 1. Passage indices start at 0. Ranges include both endpoints. Blank analysis triples represent missing analyses. The CSVs are UTF-8 with a BOM. Browser decisions are private to the current browser and can be exported as JSON.

- `L83.1/reader.json.gz` stores the register, source boundaries, page spans, contexts and passage starts. Rows contain ordinal, surface, previous triple, proposed triple, decision, type, note, print page, print line, proposed parts, evidence, candidate status, source line, passage and optional prior analogy. Print fields are empty. Volume/page labels in the review use digital PageV markers.
- `studies.json.gz` contains the 103 studies and their cited dictionary passages. `guide.json.gz` contains the heading index and concordance. `comparisons.json.gz` gives both locations of each parallel. Text excerpts retain the ordered corpus words. Use the linked source for punctuation, unnumbered headings and line breaks.
- `manifest.json` pins the underlying corpus, overlay, source versions, earlier revision and reader payloads. The JSON payload hashes apply after decompression. The candidate hash applies to the compressed file.

Run the following from the repository root with Python 3.10 or later and assertions enabled. The first command checks the package. The second also reads the underlying corpus, candidate file, earlier overlay and parallel texts. The third reproduces the automatic suggestions using the published earlier layers and the individual decisions as fixed inputs.

```sh
python analysis-gharib/verify.py
python analysis-gharib/verify.py --corpus
python analysis-gharib/propose.py
```

Add `--source PATH` to the corpus check for the exact OpenITI source file. Add `--lisan DIRECTORY` to check the cited dictionary blocks, named by their start indices with the suffix `.json.gz`. The latter blocks are in the separate volume repository recorded in the manifest.

OpenITI · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) · [0276IbnQutaybaDinawari.GharibHadith.Shamela0007012-ara1.mARkdown](https://github.com/OpenITI/0300AH/blob/fd63638f690c1989966d9cc7612145fca19d878b/data/0276IbnQutaybaDinawari/0276IbnQutaybaDinawari.GharibHadith/0276IbnQutaybaDinawari.GharibHadith.Shamela0007012-ara1.mARkdown). The manifest identifies the other texts and their versions.
