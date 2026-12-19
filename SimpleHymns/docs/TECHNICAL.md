> Historical reference. For v1.13 source paths, stricter approval fields and live publication steps use [DATABASE-V1.13.md](DATABASE-V1.13.md).

> Version 1.0 reference. For current features and limitations see RELEASE-1.1.md.

# Technical design and maintenance
Version 1.0 pilot, 19 December 2026. Python standard library Tkinter, SQLite, JSON and XML. Chosen over PySide6 to avoid third-party runtime installation. No network use except explicit database download. No account system.

## Architecture
`app.py`: slides() splits blocks at blank lines and chunks at six lines; normalise() adapts BHB JSON; validate() enforces basic required fields; Store encapsulates local SQLite records; App manages controls, service snapshots, preview and independent Toplevel projection. `atomic()` writes JSON via temporary file then replacement. UI operations are synchronous. Download can block for the network request timeout. SQL uses parameterized queries.

Data location: `%LOCALAPPDATA%/SimpleHymns` on Windows, `~/.local/share/SimpleHymns` otherwise. `library.sqlite` is the library; `current-service.json` is auto-saved after order edits; `initialized` prevents deleted starters returning. Close application before copying this folder for a full backup. No scheduled rotating backup; use Backup manually. No encryption; avoid confidential pastoral information in notices.

## Formats
Library JSON: array of records with string id, number, title, author, rights, text. Blank lines separate slides. Service JSON: object with version 1 and items array of the same records. BHB JSON: id/title/author/verses arrays, optional chorus. Main chorus repeated after each verse; addedChorus deliberately not inserted as it may be an optional adaptation. Single OpenLyrics XML import is basic; verseOrder, copyright metadata, multiple titles and advanced markup are not fully supported. Import is merge by ID, not replace. Import only trusted local files. No proprietary EasyWorship database importer yet.

## Test and build
`python -m unittest discover -s tests -v` runs logic tests. `python app.py` launches. Windows build script uses PyInstaller on Windows; not reproducibly pinned yet. Manual acceptance: test Windows extended monitor, F11, long hymns, import full collection, reorder by mouse, save/open USB file, power cycle recovery, permissions and font readability. Actual church deployment pending. No claim of production readiness.

## Roadmap
V1.1: native Windows monitor selection, nonblocking downloads, automatic rotating backups, keyboard accessibility, more robust OpenLyrics metadata/verse order and font fitting. V1.2: EasyWorship migration once actual export format known, themes and copyright reporting. V1.3: signed or verified Windows installer and church acceptance testing.
