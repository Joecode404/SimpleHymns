# Release 1.1
## Changes
- Save dialog: local file or USB folder. Portable .simplehymns UTF-8 JSON stores complete lyric records in order, with version 2 and export date. Atomic replacement and overwrite confirmation; no software or database copied to USB. Open supports legacy JSON too. USB folder selection is manual; no automatic drive detection. No requirement for Internet on either machine.
- Larger 12–14 point controls and 13-point list text, green SHOW ON SCREEN action, Help, library administration moved into Manage hymns. All major controls still available without dragging. Advanced BHB download removed from primary UI; import downloaded JSON manually if desired. Projection is unchanged by preview selection.
- Added 17 traditional hymns including seven Wesley texts, with British spelling conventions. Existing 3 hymns and sample notice retained. These are traditional transcriptions, not verified line-by-line against Singing the Faith; some verses differ or are omitted. Four new hymns have cross-reference numbers; other numbers intentionally blank. The earlier BHB number is not a StF number.
- Duplicate checks on normalized titles, full lyrics and matching first lines longer than 15 characters, ignoring punctuation/case/spacing. Import skips existing IDs and matches, edits reject conflicting records. Startup cleans matching existing records after writing a full backup to local application data. Distinct songs sharing titles may be rejected; alternative wording can evade checks. Repeated hymns in a service are allowed deliberately. Existing services are not modified by library cleanup.

## Rights and sources
Historical lyrics transcribed from traditional versions; the new texts are not a downloaded official Methodist database or a reproduction of a modern copyrighted edition. Methodist Church guidance confirms Charles Wesley words are public domain, but modern adaptations and other lyrics may have rights. See https://www.methodist.org.uk/for-churches/care-and-accountability/copyright-guidance/ and https://www.methodist.org.uk/for-churches/resources/copyright-matters/ . The Methodist anniversary poll supports cross-references 345, 364, 564: https://www.methodist.org.uk/for-churches/resources/articles/and-can-it-be-tops-wesley-anniversary-poll/ . StF 328 is listed in the Methodist CD booklet. Historical variants can be compared using Hymnary.org. No modern copyrighted hymns deliberately bundled; check each local version and permission before projection. Original BHB importer source remains in code; upstream full collection is not bundled or validated. No official endorsement implied.

## Acceptance checklist (church volunteer)
1. At home prepare a service with a custom notice and hymn, save locally and export to a real USB drive.
2. On church PC with clean library open exported file; compare every verse and order.
3. Test duplicate import, confirm counts, verify backup and existing service recovery.
4. Connect actual projector, extend display, move window and enter fullscreen; check lyric size from back pew and blank screen behaviour.
5. Rehearse a full service with a volunteer. Compare all hymn words with local hymn book. Do not rely on this pilot live until accepted.

## Data and upgrade
SQLite and recovery file remain in %LOCALAPPDATA%/SimpleHymns on Windows. Back up this directory before upgrading. Upgrade seeds new IDs only; duplicate cleanup writes duplicate-backup-*.json before deleting matching records. Restore manually by importing selected records after resolving conflicts. No telemetry, accounts or subscription. Windows build requires Internet to install PyInstaller once. Physical Windows and USB testing outstanding.
