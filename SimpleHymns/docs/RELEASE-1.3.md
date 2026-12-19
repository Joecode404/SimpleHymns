# Release 1.3

New: calendar (Monday-first), multiple named sessions per day, portable v3 service format, local calendar saves, explicit local copy of USB session, visible selected date/name, unsaved-change warning, indexed duplicate checking, bulk catalogue stage/review/approve tooling, 12 extra traditional hymns. Retains v1.2 manual-only updates, GitHub build/Pages and projector.

## Data flow
```mermaid
flowchart TD
 A[Hymnary / historical Wesley / other approved sources] --> B[Maintainer manually downloads text]
 B --> C[Stage and duplicate check]
 C --> D[Human UK rights and wording review]
 D --> E[Publish approved versioned library on GitHub]
 E -->|Manual check and download| F[(Home local library)]
 E -->|Manual download then USB library package| G[(Church local library)]
 F --> H[Calendar: date and service name]
 H --> I[Ordered hymn and notice snapshots]
 I --> J[Optional save to local calendar]
 I --> K[USB service file]
 K --> L[Open offline at church]
 G --> L
 L --> M[Projector: live lyrics only]
```
Opening a service does not require G to contain its hymns; G is only needed for local preparation. One temporary recovery file is retained during editing and cleared on save/finish/discard. Calendar entries are separate text snapshots; save only if desired. The library includes metadata, one previous backup and an official snapshot; no repeated download archives. The old v1.2 startup duplicate cleanup was removed to avoid accidentally deleting valid local records; new inserts/updates are checked.

## Pilot tests still needed
- Windows 10/11, small-screen laptop scaling and large text accessibility with actual volunteers.
- Physical USB drive and safe eject, two monitors, projector placement and F11, real keyboard/mouse drag-and-drop.
- Actual Windows build, GitHub Pages deployment, installer and upgrade over 1.2, actual HTTPS download after repository configuration.
- Test large approved datasets and real source layouts. 5,000 synthetic records tested for index functionality, not 5,000 real hymns.
- Unsigned offline update packages, no auto projector detection, no real-time fuzzy lyric matching, no official full Singing the Faith. All new lyric wording needs human review.

19 automated tests passed. GUI smoke test used Xvfb and blocked urllib network requests: startup, calendar window, dated service save/read, projector creation, go live/blank, Updates window and finish cleanup. Not a physical Windows or USB test.
