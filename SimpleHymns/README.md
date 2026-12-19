# SimpleHymns 1.14 — guided service planner

Free, offline-first church presentation software. Python/Tkinter and SQLite. No subscriptions, accounts, telemetry or automatic internet access. Pilot release: test the actual church laptop and projector before relying on it during a service.

## Start in VS Code
Extract the entire ZIP. Open the folder containing `app.py` in VS Code, select Python 3.11 or 3.12, then run `py -3 app.py` on Windows (or `python app.py` if recognised) or press F5 with the Python/debugpy extension. No third-party runtime Python packages are needed. On Linux, install your distribution's Tk package if missing. To isolate the Windows test profile, run `$env:LOCALAPPDATA = "$PWD\test-profile"` before launching. Back up `%LOCALAPPDATA%\SimpleHymns` before upgrading (Linux default: `~/.local/share/SimpleHymns`).

## Five simple screens
1. **Choose a date:** Select a day in the calendar and Create service; enter the service name. Open an existing dated service instead if desired. The top bar also opens a file directly from USB.
2. **Choose hymns:** Search by title, author, lyrics or hymn number; use seasonal filters. Select and add hymns, or choose a wording version. Use Move up/down or drag-and-drop to arrange the service.
3. **Review and edit:** Select an item, preview its slides privately, correct words or change verse selections. Leave a blank line between verses. Use Arrange verses and choruses to insert, repeat, move or remove a section without deleting its stored words. Changes apply to the session, not the master library. Use Choose another version to replace a service item with another library version.
4. **Save or export:** Save locally to the calendar, export just the service to USB, or export the service and official library update. A USB session contains its own lyrics and works even if the church library differs. Finish to clear the working copy; exporting alone does not create a permanent local saved service.
5. **Present:** Connect VGA/HDMI, choose Windows+P > Extend. Open projector window, the app attempts to locate a secondary display on Windows. If necessary, move it manually onto the congregation display and press F11. Projector settings includes a private test, display selection, maximum font size and margins. Choose the first item and press SHOW ON SCREEN. Next/Previous moves through slides and across service items. Blank/restore is independent of the selected hymn. The measured renderer fits centred text into the actual output area. Press Escape in the projector window to leave fullscreen.

## Library and wording versions
405 distinct historical hymn identities, four additional selectable wording/verse-selection versions, and one welcome notice (410 total records). 360 hymn groups are visible under default quality screening. 310 new source-verified historical Watts transcriptions are included; they are not certified church wording. The alternate versions are an extended historical Amazing Grace transcription shortened selections of And can it be and Abide with me, and an eight-verse Abide with me transcription. They are not certified official Singing the Faith versions. Some base entries contain selected verses; verify against the church hymn book. To create a local version: select a hymn > Choose wording version > Create local wording version, name it and edit the lyrics before saving. Identical lyrics are blocked; different versions can coexist if explicitly grouped under the original ID, or separately approved as a genuinely distinct hymn with a similar title. Session edits remain private and are exported in the session file.

## New in v1.14: ten-source acquisition and GitHub download website

The editable JSON source lives in [database/README.md](database/README.md).
The included database builds offline from the original 100 records plus
310 strict 1818 Isaac Watts historical transcriptions. The original
historical source is pinned by SHA-256 and the verse boundaries are checked.
This is an explicit source-specific policy, not generic copyright approval.
Correct source text or wording via reviewed corrections. Other new lyric
versions require the existing approval evidence and reviewer fields.

Ten sources are configured. Eight were actually acquired (including a Wesley
scan for reference); seven were parsed. The 310.9 MB Open Christian Data
download succeeded. 40,482 normalized records were screened: 31,700 new
candidates, 8,217 possible duplicate/variant records, 565 exact matches.
These counts are records, not distinct approved English hymns.
The unapproved candidate lyrics are not shipped or uploaded to public GitHub.
See [RELEASE-1.14.md](docs/RELEASE-1.14.md) and the included acquisition receipt.

Hymnary.org at Calvin University provided hymn data via
[Open Christian Data](https://github.com/OpenChristianData/open-christian-data).
Please notify [Hymnary.org](https://hymnary.org/contact) about SimpleHymns
before publishing data from that collection; no contact has been sent on
your behalf. Link to [Hymnary.org](https://hymnary.org/) in the attribution.

At home: run `py -3 fetch_catalogue.py --download` to acquire candidates
(the partial-success exit code is nonzero if any source fails); run
`py -3 fetch_catalogue.py --cached` to reprocess existing files without
network. Both create a local review.json; use
`py -3 pipeline.py summary review.json review-summary.json` for a
metadata-only report. Never commit the raw review or source downloads.
Weekly GitHub acquisition runs on GitHub servers only, never the church laptop.
Use `py -3 pipeline.py publish` and `py -3 database_tools.py release`
to compile approved records and SQLite assets.

## Manual updates only
Normal app operation is offline. Updates > Check for updates and confirm, then Download hymn update and confirm, or import a trusted update from USB. Updates preserve local edits and use snapshot packages. Offline packages are not cryptographically signed. No private hymn or session is automatically uploaded.

## GitHub deployment (one-time setup)

1. Create an empty **public** GitHub repository named SimpleHymns. Review the
   bundled lyric rights before public release. Extract this ZIP; upload the
   contents, including the hidden `.github` and `.vscode` folders, not the ZIP.
2. For local VS Code testing, set `config.json` to your actual
   `USERNAME/SimpleHymns` if you want manual online checks. GitHub builds
   substitute the repository automatically.
3. In the repository Settings → Pages, set Source to **GitHub Actions**.
   In Settings → Actions, allow Actions and ensure repository policy permits
   workflows to publish releases and commit approved database updates.
4. Push to main using Git (recommended): `git init -b main`, `git add .`,
   `git commit -m "SimpleHymns 1.14 pilot"`,
   `git remote add origin https://github.com/USERNAME/SimpleHymns.git`,
   `git push -u origin main`. For an existing repo, update/commit normally.
5. Actions → Test and build Windows runs on main and publishes a release
   after validation and build. It then dispatches Publish download website;
   if necessary, run both workflows manually. Setting repository variable
   AUTO_PUBLISH_WINDOWS to false opts out of release-on-push.
6. Find the actual Pages URL in Settings → Pages. Normally:
   https://USERNAME.github.io/SimpleHymns/ . This is what volunteers use.
   Once a successful release is available, the page displays the installer,
   portable ZIP and offline library update. The installer requires no Python.
   If the site is not ready, check Actions logs; the website never presents an
   installer button unless the latest release lists the asset.

No Windows executable was generated or run in this Linux environment.
GitHub Actions and the actual Pages deployment require your repository.
See [RELEASE-1.14.md](docs/RELEASE-1.14.md) and
[TEST-RESULTS-1.14.txt](docs/TEST-RESULTS-1.14.txt).
Source licence AGPL-3.0-only; lyric rights separate. Older docs are history.

## 1.11 – simpler review and hymn quality
The normal search groups lyric versions under a hymn identity and prefers a reviewed or longer version among matching records. Unchecked historical selections containing one or two lyric blocks are hidden by default; tick **Show short / unchecked selections** to recover them. The welcome notice, doxology, locally supplied wording and explicitly reviewed versions remain accessible. This is a screening rule, not proof of completeness; some longer hymns also need checking. No stored hymns or old sessions are deleted. Existing sessions retain their own lyrics: use Choose another version or remove and re-add a repaired hymn to update them.

The review page has one private preview, a slide counter and Previous/Next slide controls instead of a separate slide list. Text fitting checks the actual canvas bounds, and the two columns resize together. Two Christmas hymns have expanded historical wording: Angels from the realms of glory (four verses with a repeated refrain), and It came upon the midnight clear (five verses). Compare with the church's preferred hymnal before use. See `docs/RELEASE-1.11.md` and `docs/TEST-RESULTS-1.11.txt`.

## 1.12 – visual polish
Unified header background, consistent widget surfaces, flat calendar buttons and one calendar action area. No hymn or session format changes. Windows visual verification remains required.
