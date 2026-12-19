# Version 1.8 — guided workflow and better lyric output

## Design changes
The original crowded console was replaced by five pages. Calendar is embedded on the landing screen. Search and ordering are separate from private review. Save/export is separate from presentation. An opened service file goes straight to presentation, but Back allows review or editing. The projector is a separate window, not PowerPoint.

The former renderer calculated a font from screen dimensions, regardless of actual word length and line count. The new shared canvas renderer measures text in pixels using the active font, wraps only where needed, centres the result, and reserves margins. Long verses are divided into balanced slides (up to six original lines per slide) instead of a six-line slide followed by a short orphan. Actual display aspect ratio controls the layout, including 4:3 VGA. Extremely long single words and tiny windows may still render poorly; use review and edit to split unusual material. The window must still be moved to the correct display manually. No automatic monitor selection.

## Database
95 hymn identities, 98 lyric records, 1 notice. Three alternate versions are included. Existing base records are unchanged. Versions use optional `version_of` (canonical ID) and `version_label`. The indexed duplicate checker rejects identical lyrics even if grouped; distinct text may coexist when explicitly grouped under the same canonical ID. Unrelated similar titles continue to be flagged. This is not a full music/hymnal identity matching system. No modern official Methodist wording is claimed. Local versions remain local unless deliberately included in a portable service. Back up local data before upgrading.

## Larger dataset
* https://huggingface.co/datasets/OpenChristianDataOrg/open-christian-data — current documentation lists 37,920 hymn records and a 310.9 MB JSONL download. Direct URL: https://huggingface.co/datasets/OpenChristianDataOrg/open-christian-data/resolve/main/data/hymns/train.jsonl
* https://github.com/OpenChristianData/open-christian-data — source metadata, rights and upstream documentation. The Hymnary export is provider-designated public domain; this does not guarantee UK copyright clearance of particular translations or adaptations. Review source terms and attribution requirements.
* https://openhymnal.org/ — useful supplementary hymn and seasonal collection. Individual works may have licence terms, including restrictions on alteration; review before redistribution. No automatic adapter in this version.
* https://divinity.duke.edu/initiatives/wesleyan-methodist/cswt-jw — historical Wesley editions, useful for Methodist wording reference. No automatic adapter in this version.
* https://www.gutenberg.org/ebooks/13341 — historical Isaac Watts collection; existing acquisition/parser retained.

The downloader is maintainer-only and requires an explicit command or manually triggered GitHub workflow. The source path was updated to the current documented dataset. Structured stanza/section/segment lines are extracted where available, and language filtering and source metadata extraction added. Refrain placement and the entire real upstream schema remain to be verified; inspect every approved text. Raw downloads are not included in release or committed. DNS failure prevented downloading the live dataset here; only synthetic fixtures exercised the adapter. Do not treat a record count as a count of unique or UK-cleared hymns.

## Test coverage and remaining work
41 automated tests passed. Graphical smoke test on a virtual Linux display with network calls blocked: startup on calendar; creation of dated service; adding two hymns; navigation through review, save, presentation; projector output; resize to 1024x768; output bounding box within canvas. Physical Windows/VGA, full volunteer workflow, actual GitHub Actions builds, and real bulk imports remain untested. The user's reported output issue may have additional causes; please test on the actual hardware and provide a screenshot if needed.
