# SimpleHymns 1.14.0 — expanded catalogue and direct Windows download

## Working library and candidate expansion

410 records: 405 hymn identities (360 visible by default), four alternative
versions, one notice. Original baseline preserved. 310 new hymns from the
1818 London edition of Isaac Watts; checked for sequential numbering, stanza
boundaries, lyric-like line lengths, at least three verses and duplicates.
This is a pinned source-specific historical policy, not a human review of each
hymn or legal certification. The 1818 edition predates modern wording; compare
with the church hymn book. Some earlier baseline short selections remain hidden.
No official Singing the Faith copyrighted texts are claimed or imported.

## Acquisition performed during development

| Source | Normalized records | Outcome |
| --- | ---: | --- |
| Open Christian Data / Hymnary.org | 36,974 | 37,920 raw JSONL rows successfully downloaded; multilingual and individual rights require review |
| Open Hymnal | 352 | ThML; restore original line breaks and refrain order |
| FreeHymns | 844 | English text; syllabification/chorus needs review |
| 88 favourite Christmas carols | 88 | Historical text candidate parser |
| Christian Hymn Book (1870) | 1,324 | Historical text candidate parser |
| Otterbein hymnal | 547 | Historical text candidate parser |
| Isaac Watts | 353 | Candidate parser plus separate strict pinned publication |
| Wesley 1739 | 0 | Scan acquired; OCR too unreliable for automatic lyrics |
| Methodist hymnal 1877 | 0 | HTTP 403 |
| Olney Hymns | 0 | HTTP 403 |

Totals: 40,482 normalized records; 31,700 new candidates and 8,217 possible
duplicates/versions; 565 exact normalized lyric matches. These are not counts
of distinct usable songs. Duplicate screening uses normalized full words,
titles and first lines, not exhaustive fuzzy matching. Exact matches are
skipped; different wording is retained for review (never silently shortened).
Candidates may include non-English, incomplete, or copyrighted content; full
candidate lyrics are excluded from the public source ZIP. Receipt:
`docs/acquisition/v1.14-acquisition.json`. At home, acquire the sources with
`py -3 fetch_catalogue.py --download`. Partial source failure leaves a usable
local review file and nonzero command exit. Cached mode needs no network.
The weekly GitHub job publishes only metadata on public repos.

Hymnary.org at Calvin University supplied data via
https://github.com/OpenChristianData/open-christian-data. Link
https://hymnary.org/ and inform the provider via https://hymnary.org/contact
before using their data in a published release. No contact has been sent.
Source-specific rights remain distinct from the application licence.

## Distribution flow

```mermaid
flowchart TD
  A[Ten source registry] --> B[Explicit maintainer download or weekly GitHub job]
  B --> C[Local normalized review and duplicate screening]
  C --> D{Rights and wording approved?}
  D -->|No| E[Private review only]
  D -->|Yes| F[Editable approved JSON]
  G[Pinned Watts source + historical baseline] --> H[Compile approved catalogue]
  F --> H
  H --> I[SQLite + offline update package]
  I --> J[Windows build + installer]
  J --> K[GitHub release assets]
  K --> L[GitHub Pages download]
  L --> M[Volunteer installs at home]
  M --> N[Offline service + USB export]
  N --> O[Church laptop and projector]
  K --> P[Manual update at home / USB]
  P --> O
```

One repository, one public Pages installation page; no separate paid hosting.
Release assets: Windows installer, portable ZIP, SQLite database ZIP,
offline library package and manifest. The first main push publishes a release
after tests; Pages checks available assets and refreshes after the release.
A failed installer build cannot produce a working download. A repo owner can
opt out of release-on-push via AUTO_PUBLISH_WINDOWS=false. On subsequent
software edits bump version constants; library releases use the library version.
Manual desktop checks still read the repository manifest only after explicit
confirmation; no startup background fetch. USB export includes the exact
service lyrics; it does not duplicate the whole database per service.

See README for setup. The Pages URL is not yet live: it depends on your GitHub
account and deployment. Windows installer/build/physical projector testing
remain outstanding; unsigned installer. Linux unit tests and SQLite compilation
were run locally. Do not rely on the pilot for a service until it is tested.
