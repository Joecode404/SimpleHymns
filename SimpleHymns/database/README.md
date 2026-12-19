# The editable hymn database (v1.14)

This directory is the maintainer's source of truth. Volunteers **do not** edit
these files. They use SimpleHymns as before.

| File | What to do |
| --- | --- |
| `hymns.json` | Look up the original 1.12 records and stable IDs. Frozen baseline, not an independently verified hymnal. |
| `custom_hymns.json` | Add individual, checked new hymns here. |
| `corrections.json` | Correct an existing ID without losing existing local edits or saved services. |
| `approved/your-batch.json` | Add checked batches from a source review; split into manageable files. |
| `historical/watts-1818.txt` | Pinned 1818 Watts transcription; do not change without reviewing and updating the explicit source policy. |
| `sources.json` | Maintainer-only HTTPS source URL and filename registry. |

Do not edit `data/starter.json`, `data/library.hymnupdate` or its manifest.
They are generated together. The original baseline is fingerprinted; edit
via approved additions/corrections instead. A record's ID must stay stable.
There is no removal/revocation synchronisation yet: deleting published
approval files is rejected. If rights are disputed, stop publishing and
arrange a reviewed software/database migration; never silently remove or
redistribute a disputed lyric.

## Add a single hymn in GitHub

1. Open the repository, select **database → custom_hymns.json → Edit** (pencil).
2. In the `candidates` array insert a record like the shape below. Replace
   all placeholders. Use a unique ID, e.g. `uk-local-001`. Blank lines are
   JSON escapes `\n\n`. Do not copy modern hymnal text into a public repo
   without appropriate redistribution permission.
3. Compare every stanza and any repeated refrain to the specific authorised
   edition. Record the author, translation/adaptation if applicable, edition,
   source URL, rights evidence, your name and number of distinct verse
   sections. A genuinely short hymn may be approved after that check.
4. Only when fully verified, set all three Boolean flags to true and choose
   the rights basis. Keep unchecked lyrics **outside the public repository**,
   even if approved is false.
5. Commit to a separate branch and open a pull request. Check the validation
   workflow, then merge into main. The publishing workflow recompiles,
   tests and commits the approved runtime files.

Example shape (not a real hymn; do not publish):

```json
{
  "candidates": [
    {
      "hymn": {
        "id": "uk-local-001",
        "number": "",
        "title": "REPLACE WITH TITLE",
        "author": "REPLACE WITH AUTHOR",
        "text": "First verse line 1\nFirst verse line 2\n\nSecond verse line 1\nSecond verse line 2"
      },
      "source": "REPLACE WITH EDITION AND URL",
      "approved": false,
      "wording_checked": false,
      "expected_verse_count": 2,
      "uk_rights_basis": "",
      "uk_rights_evidence": "",
      "redistribution_checked": false,
      "reviewed_by": ""
    }
  ]
}
```

Allowed rights bases: `public-domain-uk`, `open-license`,
`permission-to-redistribute`. Evidence should address UK author/translator
and arranger/adaptor rights, the exact text edition, source terms/database
rights, permission to redistribute online and in offline installer/USB
files, plus required attribution. A church projection licence alone is not
proof of permission to publish a public database. This software checks the
presence and consistency of approvals, not their truth or legal validity.

Use `version_of` and `version_label` on the outer approval entry for an
alternative wording, referring to the canonical ID in `hymns.json` or an
approved batch. Same normalized lyrics never become a second version.
Do not use `distinct_identity: true` unless you have verified two matching
titles/first lines genuinely identify separate hymns.

## Correct an existing record

Open `corrections.json` and add an object with the stable ID and a patch.
Only one active correction per ID; amend the patch for subsequent fixes.
The approval requirements are identical to additions. The version of the
approved catalogue increases only when the generated records change.

```json
[
  {
    "id": "REPLACE WITH EXISTING ID",
    "changes": {
      "text": "Complete checked verse one\n\nComplete checked verse two"
    },
    "source": "REPLACE WITH EDITION AND URL",
    "approved": false,
    "wording_checked": false,
    "expected_verse_count": 2,
    "uk_rights_basis": "",
    "uk_rights_evidence": "",
    "redistribution_checked": false,
    "reviewed_by": ""
  }
]
```

If replacing `text` only, old section structure is removed and rebuilt
from blank lines. Include all intended repeats in the text. To preserve
chorus labels and order explicitly, provide `parts` (list of objects with
unique `id`, `label`, `text`) and `sequence` (list of IDs, repeats
allowed) together with matching expanded `text`. Unused sections or a
mismatching expansion fail publication. The distinct verse count excludes
sections labelled Chorus or Refrain; it is not a slide count.

## Large source batches

Run at home, from VS Code or a terminal (substitute `py -3` for `python`
on Windows if required):

```sh
python fetch_catalogue.py --download
python pipeline.py summary review.json review-summary.json
```

Or from GitHub Actions run **Acquire hymn candidates**. The large source
is downloaded into ignored `source-downloads/`; review JSON is also
ignored. The scheduled action runs on GitHub servers, not church PCs.
In a public repository only the metadata summary is retained as an artifact;
a private repository also provides the full candidate review artifact.
If a source fails but another succeeds, the action retains a partial report
and fails visibly. Do not commit raw downloads, unapproved full reviews or
personal services.

Review each proposed entry in the private `review.json`. Supply the same
fields described above. Once verified:

```sh
python pipeline.py select review.json database/approved/batch-001.json
python pipeline.py publish
python database_tools.py release
python -m unittest discover -s tests -v
```

Commit just approved batch files when publishing via GitHub. The existing
`catalogue-approvals/` directory still works for older workflows but entries
now require the v1.13 approval fields too; use `database/approved/` for
new batches. Source-level licensing, duplicate candidates, edition and
wording must be reviewed before publishing.

A local source can also be staged without a network connection:

```sh
python build_catalogue.py stage --source path/to/source.json https://example.org/source --out review.json
```

Accepted inputs are JSON, JSONL and CSV. The importer supports simple
lyrics, verse lists, stanzas and explicit refrains. Unrecognised/missing
text is rejected, not fabricated. Check source-specific stanza parsing
before approving a new dataset.

See [deployment and technical documentation](../docs/DATABASE-V1.13.md).
