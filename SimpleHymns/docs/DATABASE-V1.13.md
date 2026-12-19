# SimpleHymns v1.13 — database architecture and deployment

## Data flow

```mermaid
flowchart TD
  A[Open Christian Data and historical sources] --> B[Maintainer PC or GitHub Actions]
  B --> C[Private candidate review JSON]
  C --> D{Human checks edition, rights, verses and repeats}
  D -->|Not verified| E[Keep outside published library]
  D -->|Verified and approved| F[database/approved batches and custom JSON]
  G[Frozen v1.12 baseline and approved corrections] --> H[Validate and compile]
  F --> H
  H --> I[Versioned update and SHA-256 manifest]
  H --> J[Compiled SQLite and ZIP]
  I --> K[GitHub main and Windows installer]
  J --> K
  K --> L[Home laptop: manual check and download]
  K --> M[Offline installer initial library]
  L --> N[USB library or service]
  N --> O[Church laptop offline]
  M --> O
  O --> P[Local SQLite and calendar services]
  P --> Q[Private edit and preview]
  Q --> R[Extended VGA or HDMI projector]
```

There is no desktop timer, network preflight, telemetry or background
update checker. Clicking Check for updates asks permission, fetches only
the small manifest, and displays available versions. Downloading a library
requires a separate confirmation and validates the package SHA-256 against
the fetched manifest. The USB path is offline and should only be used for
trusted downloads; packages are not digitally signed. No data uploads.
Service exports contain the selected lyrics, not a copy of the entire
library, unless the volunteer explicitly chooses the service plus library
option. The latest official local snapshot and one previous database backup
are retained as before; repeated service-only exports do not create extra
copies of the master catalogue. Locally saved services and recovery data are
separate. Back up saved services and the application data folder before
upgrades.

## Directory layout

- `database/`: editable source inputs, rights approval evidence and source URLs.
- `data/`: generated compatibility JSON update, starter snapshot, manifest,
  and optional compiled SQLite seed. This preserves v1.12 update compatibility.
- `database_tools.py`: strict structured validation, compile, release, stats.
- `pipeline.py`: deterministic replay of source approvals and corrections,
  exact normalized duplicate rejection, title/first-line conflict checks,
  stable ID and version-parent validation; changes cause a catalogue version
  increment independently of application software version.
- `source-downloads/`, `review.json`: private, ignored candidate downloads.
- `release-assets/`: generated SQLite ZIP, standalone USB update and checksums;
  ignored by Git; CI uploads these, not raw datasets.
- `.github/workflows/`: acquisition, PR checking, catalogue publication,
  Windows installer/portable build and Pages website.

The original 100 records are grandfathered from v1.12 (95 distinct hymns,
4 additional wording versions, 1 notice). The baseline is not a validated
Methodist hymnal. Existing uncertain short selections remain filtered;
50 distinct hymn groups are visible by default, excluding the welcome notice.
The new approval gates apply to new material and corrections. Review
baseline rights and wording before wider distribution. The metadata summary
from the actual Watts acquisition is in `docs/acquisition/`.

## Compiled catalogue

`python database_tools.py compile` writes `data/catalogue.sqlite` from the
approved snapshot. It includes `hymns`, `official`, `metadata` and a
developer-readable `catalogue_search` table (title, author, lyrics,
category suggestions and version group). This is SQLite, not a hosted
database or web service. For example:

```sql
SELECT title, author, categories
FROM catalogue_search
WHERE title LIKE '%Christmas%' OR categories LIKE '%Christmas%'
ORDER BY title;
```

On fresh application profiles, the seed is read locally only, checked
against the bundled snapshot and imported into the normal local SQLite
tables. Missing or mismatched seed falls back to the existing JSON merge.
Existing profiles always use the normal merge: prior locally modified or
deleted hymns remain preserved, and existing calendar services retain
their own embedded lyrics. Local edits are not uploaded. Seasonal
categories are suggestions, Methodist heritage includes Wesley authors;
this is not an official Singing the Faith index or a certified UK spelling
conversion. Alternative wordings remain grouped and independently usable.

Release assets:
- `SimpleHymns-Setup.exe`: Windows per-user installer, bundles approved data
  and SQLite seed (generated on Windows Actions).
- `SimpleHymns-Windows.zip`: portable Windows application folder.
- `SimpleHymns-Library.hymnupdate`: direct USB/desktop library update.
- `SimpleHymns-Database.zip`: SQLite, the compatibility update and manifests,
  for maintainers or offline transfer. Extract before importing the update.
- `database-manifest.json`: version, record/identity counts and SHA-256
  checksums of the SQLite file, compatibility update and inner manifest.

The source ZIP is not an EXE; it contains the same sources used for VS Code
and GitHub.

## Publish on GitHub

1. Extract the source ZIP. Keep hidden folders (`.github`, `.vscode`).
   Open the extracted root in VS Code. If Python is installed on Windows
   but python is not recognised, try `py -3 --version` and `py -3 app.py`.
   If neither command works, install Python 3.11 or 3.12 with Tcl/Tk and
   the launcher from python.org, then reopen the terminal. In VS Code
   select that Python interpreter.
2. Set `config.json` `repository` to `YOUR-USERNAME/SimpleHymns`.
   GitHub Windows builds set this automatically using the repo identifier.
3. Use Git rather than browser ZIP upload: create an empty GitHub repository,
   then `git init -b main`, `git add .`, `git commit -m "SimpleHymns v1.13"`,
   `git remote add origin https://github.com/YOUR-USERNAME/SimpleHymns.git`,
   `git push -u origin main`. If upgrading an existing repository, copy the
   source files into its checked-out working tree, commit on a branch and
   merge via pull request. Back up old work first. Do not overwrite any
   personal library/services. Large SQLite and generated release assets are
   ignored; workflows recompile them.
4. Repository Settings → Actions → General: enable workflows; repository
   policy must permit a write-capable token for catalogue publishing and
   Releases. Allow the supplied workflow to commit generated data to main
   (branch protection may block this; keep protections and run a reviewed
   publication branch/manual merge if needed). The review workflow only
   needs contents read. The publish workflow uses contents/actions write
   to commit approved data and dispatch the Windows workflow.
5. Under Actions run Acquire hymn candidates, inspect logs and summary.
   It also runs weekly, Monday 04:23 UTC, and on changes to acquisition
   inputs. This is on GitHub and uses no church Wi-Fi. It retries the full
   sources each run; no delta protocol exists yet. On public GitHub,
   only metadata artifacts are retained. Private repositories can retain
   full review data for seven days. A private repository cannot serve
   unauthenticated raw desktop updates; use USB until an appropriate public
   release repo with verified rights is available.
6. Add approved lyrics via database files and merge. Run Publish reviewed
   hymn catalogue if needed. It validates, generates the update, tests,
   uploads the database artifact and commits the generated files. It then
   triggers the Windows build on a changed snapshot. A simultaneous
   main-branch Windows run may fail while the catalogue is not yet published;
   the dispatched build after publication should succeed. Never bypass
   the Windows verification step.
7. Run Test and build Windows manually and inspect its artifacts before
   releasing. For the first official release, tag the exact validated
   main commit: `git pull`, `git tag v1.13.0`, `git push origin v1.13.0`.
   The tag workflow publishes the installer and database assets together.
   Or dispatch the Windows workflow and tick publish_library_release.
   Subsequent catalogue publication automatically builds artifacts; set
   repo Settings → Secrets and variables → Actions → Variables →
   `AUTO_PUBLISH_WINDOWS` to `true` only if you want successful approved
   catalogue builds to create releases automatically. Leave it unset for
   manual release decisions. Existing releases are not silently overwritten.
8. Settings → Pages → Build and deployment → GitHub Actions. Run Publish
   download website. Pages links to the latest released installer and
   database assets. The links require a successful release with those
   asset names; until then they will not resolve. The source does not
   create or publish a real repository by itself.

## Rights and verification

UK literary copyright commonly lasts until the end of the 70th calendar
year after the author's death; joint authorship, anonymous works,
translations, modern editions, transitional rules and database rights may
change the result. Confirm the actual applicable rules and permissions.
Sources: https://www.legislation.gov.uk/ukpga/1988/48/section/12 ;
https://www.nationalarchives.gov.uk/terms-and-conditions/copyright/copyright-and-related-rights/ .
Open Christian Data dataset: https://huggingface.co/datasets/OpenChristianDataOrg/open-christian-data .
Its dataset card lists 37,920 hymn records (~310.9 MB JSONL); not all are
distinct or UK-cleared. Gutenberg Watts edition:
https://www.gutenberg.org/ebooks/13341 . It is labelled public domain in
the USA; the transcriber's note identifies an 1818 London printing.
Check redistribution rights in the intended countries, and do not assume
a blanket licence from either site. Check the church's projection licence
separately. Approval flags are not a legal certification.

## Limits

The pipeline uses title/first-line normalization and full expanded lyric
fingerprints (punctuation/case ignored). It does not magically identify
every spelling variant, translated hymn or missing verse. Review flagged
similar records and compare all words against the source. Publication has
a conservative 95 MiB per JSON file limit and the desktop caps update
downloads at 100 MiB. If a future approved snapshot reaches this limit,
implement chunked binary transport, signed manifests and incremental
merging rather than raising the limits blindly. The current pipeline
downloads raw candidates separately; it never places the 310.9 MB raw
file on the church laptop. Large-source scale and actual 37,920-record
import are not verified by the current tests.

The installer is unsigned. Windows Actions, GitHub Pages deployment,
real dual-monitor VGA output and interactive Windows use must still be
checked on the church's actual hardware. Source review scheduling is
GitHub Actions best-effort; it may be delayed or disabled for inactive
repositories. Review any Actions usage limits or charges before enabling
scheduled acquisition.
