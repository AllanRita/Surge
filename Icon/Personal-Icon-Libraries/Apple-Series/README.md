# Apple Series

## Current-Icon-Libraries

- **Apple App Store Current** — selectable App Store artwork, including verified local copies of historical artwork that remains useful. Current published manifest: 3,180 rows; 1,847 local PNG assets.
- **Apple Emoji** — 7,116 selectable rows. The source-chain specification is **240px**. Existing local assets are retained; the 29 unresolved source URLs remain on hold and must not trigger a new retrieval campaign without an explicit request.
- **Apple Flags** — 540 selectable rows. The local flag assets are **160px** and stored locally in GitHub.

Different artwork variants for the same app remain separate. Exact-byte duplicates are tracked by the SHA-256 audit; 430 groups and 571 extra PNG copies have been mapped to deterministic canonical paths. No different artwork is merged.

## History-Archive

History-Archive is **metadata-only by policy**. The current Apple App Store History JSON is a legacy selectable output with 514 rows and is still present pending the final workflow refactor. All 514 historical URLs have verified local Current copies. The final refactor must remove the History pack and its remote URLs from All.json, while retaining original URLs, app/icon identity, names, history context and Current asset mappings in metadata.

Historical artwork still needed for selection belongs in Current-Icon-Libraries. If an identical Current asset already exists, reuse that asset rather than creating another PNG.

## Index-Management

Contains the per-library indexes and the Apple Series index manager:
- Apple App Store index
- Apple Emoji index
- Apple Flags index
- Apple Series index manager

## Registration-Index

Contains App Store registration data used by the update workflow. Registration data is not a selectable icon pack.

## Subscription

Icon/All.json remains the **only combined subscription endpoint**. Individual library files and indexes are not additional subscription links.
