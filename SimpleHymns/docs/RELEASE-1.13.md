# Release 1.13.0 — 19 December 2026

## Implemented
- Frozen, fingerprinted v1.12 baseline; separate GitHub-editable custom
  entries, corrections and approved-batch directory.
- Explicit source registry and scheduled/manual maintainer acquisition.
- Mandatory human review fields for new publications, including UK
  redistribution basis/evidence, source/edition, reviewer and expected
  distinct verse count. Strict structured lyric/sequence consistency
  checks, duplicate checks and canonical-parent validation.
- Compilation of approved JSON to SQLite; consistent snapshot and checksums.
  New profiles use the optional bundled seed; older profiles merge approved
  changes without overwriting private edits or deleted hymns.
- Automated PR validation, publication artifact, Windows build integration
  and website links to release assets. No installer/website is deployed
  merely by unzipping this archive.
- Fixed plain verse-list imports with a separate chorus, and consistently
  write UTF-8 snapshot text on Windows/Linux.
- No change to existing volunteer navigation, calendar, service export,
  manual-only online update controls or projector rendering.

## Actual contents
Software 1.13.0; official library 2026.12.010 (unchanged lyrics).
100 records = 95 hymn identities + 4 extra wording/selection versions
+ 1 welcome notice. 50 distinct hymns default-visible excluding notice;
unchecked short selections remain accessible via the existing filter.

Watts source #13341 downloaded successfully: 366,780 bytes, SHA-256
da345a262661c9b29b83d4d7f1fa1e1025991a3156fcfdeb930b9399338a22e4.
356 candidate hymn records parsed, 353 straightforward candidates and
3 possible duplicates; 0 invalid and 0 exact duplicates. Candidate counts
are not proof of complete lyrics or clearance. No new lyrics approved.
A metadata-only snapshot is included in docs/acquisition; the original
source and full candidate review are supplied as a separate review-only
archive. Three possible variants: Come, let us join our cheerful songs;
Give me the wings of faith to rise; When I survey the wondrous cross.

Attempted Open Christian Data/Hymnary ~310.9 MB JSONL: urlopen timed out.
No full large corpus was obtained; no 37,920-record database is bundled.
GitHub Actions acquisition is configured but not run on GitHub here.

## Testing
80 automated tests passed on Linux/Python 3.12.16; also passed on an
independent local Git checkout simulation without compiled files.
SQLite integrity, release ZIP and byte hashes verified. All 61 inherited
tests pass, including calendar/service logic, editing, slides and
library merge. Added 19 new tests covering approval, duplicates,
completeness, compilation/seed, release assets and offline updates.

Not tested: Windows installer build/execution, live GitHub Actions/Pages,
actual VGA hardware, interactive GUI on the church laptop, full bulk
catalogue-scale performance, or independent legal verification of legacy
lyrics. See DATABASE-V1.13.md and TEST-RESULTS-1.13.txt.
