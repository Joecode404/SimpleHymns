# SimpleHymns 1.8 — guided service planner

Free, offline-first church presentation software. Python/Tkinter and SQLite. No subscriptions, accounts, telemetry or automatic internet access. Pilot release: test the actual church laptop and projector before relying on it during a service.

## Start in VS Code
Extract the entire ZIP. Open the folder containing `app.py` in VS Code, select Python 3.11 or 3.12, then run `python app.py` or press F5 with the Python/debugpy extension. No third-party runtime Python packages are needed. On Linux, install your distribution's Tk package if missing. To isolate the Windows test profile, run `$env:LOCALAPPDATA = "$PWD\test-profile"` before launching. Back up `%LOCALAPPDATA%\SimpleHymns` before upgrading (Linux default: `~/.local/share/SimpleHymns`).

## Five simple screens
1. **Choose a date:** Select a day in the calendar and Create service; enter the service name. Open an existing dated service instead if desired. The top bar also opens a file directly from USB.
2. **Choose hymns:** Search by title, author, lyrics or hymn number; use seasonal filters. Select and add hymns, or choose a wording version. Use Move up/down or drag-and-drop to arrange the service.
3. **Review and edit:** Select an item, preview its slides privately, correct words or change verse selections. Leave a blank line between verses. Changes apply to the session, not the master library. Use Choose another version to replace a service item with another library version.
4. **Save or export:** Save locally to the calendar, export just the service to USB, or export the service and official library update. A USB session contains its own lyrics and works even if the church library differs. Finish to clear the working copy; exporting alone does not create a permanent local saved service.
5. **Present:** Connect VGA/HDMI, choose Windows+P > Extend. Open projector window, move it onto the congregation display and press F11. Choose the first item and press SHOW ON SCREEN. Next/Previous moves through slides and across service items. Blank/restore is independent of the selected hymn. The measured renderer fits centred text into the actual output area. Press Escape in the projector window to leave fullscreen.

## Library and wording versions
95 distinct historical hymn identities, three additional selectable wording/verse-selection versions, and one welcome notice (99 total records). The alternate versions are an extended historical Amazing Grace transcription and shortened selections of And can it be and Abide with me. They are not certified official Singing the Faith versions. Some base entries contain selected verses; verify against the church hymn book. To create a local version: select a hymn > Choose wording version > Create local wording version, name it and edit the lyrics before saving. Identical lyrics are blocked; different versions can coexist only if explicitly grouped under the original ID. Session edits remain private and are exported in the session file.

## Larger source acquisition (maintainers only)
The current Open Christian Data dataset documents 37,920 hymn records in a roughly 310.9 MB JSONL file. Its Hymnary material is not automatically UK-cleared. The updated importer uses the current documented URL and structured stanza fields; the full upstream download could not be tested here (DNS failed). No bulk dataset is bundled. Other supported acquisition route: historical Watts text from Project Gutenberg. See `docs/RELEASE-1.8.md` for source links, review and publication instructions. Only approved lyrics should be published. Do not commit raw source files or private review files.

On an internet-connected development computer, run `python fetch_catalogue.py --download --source hymnary`, or run **Acquire hymn candidates (manual)** in GitHub Actions. Review `review.json`, including possible variants. Approve only rights-verified and wording-checked records. To approve a distinct version, set `version_of` to an existing canonical record ID and `version_label` to a meaningful name. Then run `python build_catalogue.py approve review.json --out data/starter.json` and `python publish_library.py 2026.12.009`. Increment the database version for every publication.

## Manual updates only
Normal app operation is offline. Updates > Check for updates and confirm, then Download hymn update and confirm, or import a trusted update from USB. Updates preserve local edits and use snapshot packages. Offline packages are not cryptographically signed. No private hymn or session is automatically uploaded.

## GitHub deployment
1. Create an empty repository named SimpleHymns. Review licence and lyric rights before public release.
2. Set the repository name in `config.json` to your actual `USERNAME/SimpleHymns`.
3. Run `git init -b main`, `git add .`, `git commit -m "SimpleHymns 1.8 pilot"`, `git remote add origin https://github.com/USERNAME/SimpleHymns.git`, then `git push -u origin main` (for an existing repository, update files and commit on the existing branch instead).
4. In Settings > Pages set source to GitHub Actions; run the website workflow. Run the Windows build workflow and inspect artifacts before tagging `v1.8.0` and pushing the tag for a release. No compiled Windows executable is included in this ZIP. The build workflow is supplied but not executed here.
5. Run `python -m unittest discover -s tests -v` for tests. `BUILD-WINDOWS.bat` builds locally on Windows with PyInstaller; installer/setup.iss configures Inno Setup. Unsigned builds may prompt Windows warnings.

See `docs/RELEASE-1.8.md` and `docs/TEST-RESULTS-1.8.txt`. Earlier documentation is retained as history; this README supersedes conflicting instructions. Source licence AGPL-3.0-only; third-party lyric rights separate. Not affiliated with the Methodist Church or upstream data providers.
