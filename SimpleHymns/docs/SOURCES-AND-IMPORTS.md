> Historical reference. For v1.13 source paths, stricter approval fields and live publication steps use [DATABASE-V1.13.md](DATABASE-V1.13.md).

# Building a larger UK catalogue (maintainer guide)

No network in the desktop app except explicit manual update checks/downloads. Source acquisition is a separate maintainer workflow performed on an internet-connected machine. The build environment could browse descriptions but direct file downloads failed (DNS/download tool), so no bulk third-party records are represented as imported. The bundled 32 hymns include 12 new historical transcriptions; some are selected verses rather than full original works. Verify every version against an appropriate source before public redistribution or projection.

## Recommended source list
- Hymnary.org / Calvin University: https://hymnary.org/ ; https://github.com/OpenChristianData/open-christian-data/blob/main/data/hymns/hymnary-pd/README.md ; https://huggingface.co/datasets/OpenChristianDataOrg/open-christian-data . The retained CSV has 34,895 records, older JSON 34,904. The provider designation is specific to the supplied US public-domain export, not UK rights clearance. Link to Hymnary and tell them about the project via https://hymnary.org/contact. Do not assume all Hymnary site material is reusable.
- Open Hymnal Project: https://openhymnal.org/editions.html ; source/lyrics files available. Mixed rights and US legal basis, check every exact version. Use only text, not audio or scores. ABC files require conversion to CSV/JSON before staging.
- Wesley historical texts: https://divinity.duke.edu/initiatives/wesleyan-methodist/cswt-cw-published and https://wesley.nnu.edu/charles-wesley/wesley-hymn-collection/ . Excellent Methodist candidates; use original historical editions rather than copying modern editorial material without clearance. Convert to CSV/JSON before staging.
- Historical BHB JSON: https://github.com/josmithua/song-data (see earlier DATA-AND-RIGHTS notes); confirm exact text, author/translator and terms. This is not a UK Methodist hymnal.
- UK Methodist copyright reference: https://www.methodist.org.uk/for-churches/digital-church/online-worship-toolkit/copyright-quick-reference-for-methodist-materials/ . Use to check references and rights, not as a licence to republish Singing the Faith.

## Import instructions
Download source data manually from the source website or its repository, into `source-downloads/` (ignored by Git). Convert to UTF-8 CSV, JSON array, or JSONL; supported columns are `title`, `text`, `author`, `rights` (aliases for lyrics, first line, etc. are supported). Blank lines separate stanzas. JSON `verses` may be a list of strings or lists of lines; for BHB chorus sequencing or complex sources, convert the exact verse order explicitly first. Source-specific schemas have not been tested against the full upstream files. Example normalized input:
```
[{"title":"Example historical hymn","text":"First line\nSecond line\n\nNext verse","author":"Author (dates)","rights":"Source rights statement"}]
```
Run from project root (example filenames, change to actual downloads):
```
python build_catalogue.py stage --source source-downloads/hymnary.csv https://hymnary.org/ --source source-downloads/wesley.json https://wesley.nnu.edu/charles-wesley/wesley-hymn-collection/ --out review.json
```
The report contains exact duplicate counts, possible matches, invalid records and new candidates. No new candidate is approved by default. Review language, exact historical wording, rights of author/translator/adaptation/edition in UK, source permission and publication, then set `approved` and `wording_checked` to true and provide `uk_rights_evidence`. Verify hymnal number independently and add to hymn.number if warranted. Exclude uncertain rights or unsuitable language. Keep private/modern copyrighted lyrics out of this public workflow. Reconcile possible duplicates manually; the current library conservatively rejects shared title or first line even if the works differ. This version does not support simultaneous distinct wording variants under a single identity; review and resolve before adding.
```
python build_catalogue.py approve review.json --out data/starter.json
python publish_library.py 2026.12.003
python -m unittest discover -s tests -v
```
Update test expected count if changing the fixed starter fixture (or use dynamic assertions), verify manifest, then commit data to GitHub. Never publish the unreviewed report. For future scheduled GitHub maintenance, fetch upstream only on GitHub, stage review reports privately, then publish after human approval. No automatic scheduled import is enabled in this release. GitHub Actions for app build and website are included. There is no automatic UK rights classifier; rights review is human work, not guaranteed by a flag.

## Duplicate design
The index normalizes case, punctuation and Unicode and checks full lyrics, title and sufficiently long first line. Exact duplicates skip; conflicts are quarantined in review report. New candidates use a deterministic hash of normalized lyrics. Runtime merging checks against one master SQLite library and preserves local edits. Similarity/fuzzy matching, source cross-references and version variants are future work. Distinct hymns sharing titles can be flagged incorrectly; never claim perfect semantic deduplication.
