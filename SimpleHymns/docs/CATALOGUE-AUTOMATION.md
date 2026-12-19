> Historical reference. For v1.13 source paths, stricter approval fields and live publication steps use [DATABASE-V1.13.md](DATABASE-V1.13.md).

# Catalogue automation (1.10)

## First GitHub upload
Use the repository root (including hidden .github and .vscode folders), main branch, and enable Actions. The acquisition workflow runs on the first push that contains its workflow file or acquisition scripts, on Mondays at 04:23 UTC, and on demand. Look in Actions > Acquire hymn candidates. GitHub may delay scheduled jobs or disable schedules in inactive public repositories. No desktop background requests are added. GitHub Actions consumes GitHub runner resources; private repositories have plan-dependent allowances. The workflow downloads complete sources every run, not incremental changes.

Sources currently implemented: Open Christian Data Hymnary JSONL and Gutenberg Isaac Watts historical text. Other sources listed in LARGE-CATALOGUE.md are proposed, not implemented adapters. See fetch_catalogue.py for URLs. The source schema and full download need first-run verification. If one source fails, the workflow fails visibly but saves the partial summary when available. If neither downloads, there is no new review file. A successful run is not a guarantee of complete or UK-cleared lyrics.

## Review and approval
Public repository artifacts contain metadata only (no complete unapproved lyrics); private repository runs also provide private-hymn-review. On your developer laptop, run `python fetch_catalogue.py --download` to create the full review.json locally. Alternatively use a private staging repo, download its full review artifact and review locally. Never commit raw downloads, review.json, copyrighted church content or private services. A public repository cannot safely serve as a private holding area for uncertain rights.

Each entry has hymn, source, row, approved, wording_checked and uk_rights_evidence. Check against historical source editions, including translators, editors, complete verses and chorus order. For a variant set version_of to the existing canonical hymn ID and version_label; for an unrelated same-title hymn use distinct_identity: true. The automatic screening only highlights historical author dates or rights warning terms and is not a legal determination. Seasonal categories are inferred locally; they are not official Methodist tags. Example of review flags (not real rights evidence):

    "approved": true,
    "wording_checked": true,
    "uk_rights_evidence": "Specific edition, author/translator dates and redistribution basis verified by reviewer"

Run `python pipeline.py select review.json catalogue-approvals/batch-001.json`. This exports only explicitly approved entries with wording and rights evidence. Inspect the file before committing; use a pull request for human review. Once merged to main, Publish reviewed hymn catalogue validates the entries, checks duplicates and version parents, increments the library version when records change, generates the snapshot and SHA-256 manifest, runs tests, and pushes the three data files to main. Re-running the same approved selection does not add duplicates. The workflow refuses packages near 95 MiB; compressed/chunked packages remain future work. Approval batches are additive; deleting a batch does not retract previously published hymns. Correct/remove public content via a reviewed maintainer change and a new snapshot; existing desktop clients currently preserve local deletions and do not automatically purge records absent from snapshots.

The publish workflow needs Actions contents:write and actions:write permissions, and a main branch that permits the bot push. If branch protection prevents it, run `python pipeline.py publish` locally, test, and submit the generated files via a normal pull request. Do not disable branch protection solely for this workflow. If another push wins the race, rerun the workflow from current main. GitHub token pushes do not automatically trigger push workflows; publication explicitly dispatches the Windows workflow.

## Windows releases
Every approved publication triggers a fresh Windows build containing the approved snapshot and the correct repository config. Build artifacts are available in Actions. Public installer release remains opt-in until pilot testing is complete. To release manually, use Actions > Test and build Windows > Run workflow, select main and tick publish_library_release; or push a new v1.10.0 tag after checking the approved catalogue. To automatically publish a new installer after each catalogue publication, set repository variable AUTO_PUBLISH_WINDOWS to true under Settings > Secrets and variables > Actions > Variables. Builds will create a distinct release tag with software and library version; existing releases are not overwritten. The download website links to releases/latest. Check that release assets install properly before sharing with volunteers. Workflows have not been executed in GitHub in this environment.

## Volunteers
Install the latest tested build or start from source. No automatic update check occurs. At home choose Updates > Check for updates and confirm, then Download hymn update and confirm. Export official library to USB or just export a service. The church can import the update offline or open the service directly. Service lyrics are self-contained; opening a service does not duplicate the master database. Local edits and existing saved services remain private. SHA-256 checks integrity but does not digitally sign USB packs; only import trusted packs.

## Local test commands
`python -m unittest discover -s tests -v`
`python pipeline.py publish` (only after reviewing committed approval files)
`python app.py`
