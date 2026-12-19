# SimpleHymns 1.11 – review layout and catalogue quality

## Changes
- Rebuilt review/presentation columns with proportional layout. The review slide list is no longer displayed: Previous/Next and a slide counter replace it. The single dark preview is intentional and private. Canvas text wrapping and actual bounds checks supplement measured fitting.
- Normal search returns one preferred version per identity; choose another version with the existing version picker. Reviewed versions take priority, then verse count. Matching unreviewed one-/two-block historical selections are hidden by default, with a recovery checkbox. Exceptions include locally supplied wording, explicitly reviewed short hymns, the doxology and notices. Nothing is deleted. The rule counts text blocks, not physical slides, and is not a full completeness test.
- Angels from the realms of glory: expanded historical four-verse selection, refrain separately stored and repeated four times. It came upon the midnight clear: expanded historical five-verse selection. References for comparison: https://hymnary.org/text/angels_from_the_realms_of_glory and https://hymnary.org/text/it_came_upon_the_midnight_clear. These are not certified Singing the Faith transcriptions. Existing saved services preserve their original lyrics; choose another version or remove and re-add from the library to update.
- Catalogue acquisition summary now includes verse counts and a short-selection flag. Approval gating, weekly acquisition and Windows release workflow from 1.10 are retained. The external dataset is not bundled or verified. No automatic desktop network requests.

## Next development
1. Run GitHub acquisition workflow, review the downloaded sources privately, confirm original/translation rights, completeness and refrains. Prioritise replacement of quarantined short versions. Publish approved candidates in batches, linking legitimate variants to the existing identity. Do not approve merely because a hymn is long.
2. Add source-edition comparisons, explicit expected verse counts, automated missing-verse checks and a maintainer review interface; improve provenance and verified Methodist hymnal numbers.
3. Test display at actual Windows DPI settings and church VGA resolution; test USB loading, projector selection, and installer upgrades. Consider saved projector settings and a rehearsal mode.
4. Add signed/compressed database packages after large real-source imports have been tested. Keep manual-only desktop updates.

## Verification
61 automated tests passed. Virtual Linux graphical test at 1024×768: private preview within window bounds, old slide list unmapped, slide navigation, eight slides for Angels, projector creation and presentation with urlopen blocked. Physical Windows/VGA and live GitHub acquisition/build tests remain outstanding. No compiled EXE is included.
