# AllanRita Icon Library

Version: V3.3.0 Smart Build + Enhanced Security

External icon links only. No image mirroring.

## Two Main Collections

| Directory | Purpose | Contents |
|---|---|---|
| `Authors/` | Icon sets collected from other authors | Qure, Orz3, Lige, Semporia, Oasisic, KeLee, fmz200 and other upstream packs |
| `Personal/` | Icon sets and records collected or maintained by this project | Apple Emoji, Apple flags, Apple App Store, Google Play, manual registrations and reference indexes |

## Personal collection

- `Personal/Custom.json`: source registration file for manually maintained app icon URLs and Apple App Store app IDs. This is build input, not a direct subscription pack.
- `Personal/Apple-Emoji.json`: Apple Color Emoji pack.
- `Personal/Apple-Flags.json`: Apple country/region flag pack.
- `Personal/Apple-iOS.json`: current Apple App Store app icons.
- `Personal/Apple-iOS-History.json`: visible Apple historical app icons.
- `Personal/Google-Play.json`: manually registered Google Play app icons.
- `Personal/Google-Play-History.json`: Google Play icon history.
- `Personal/Reference/`: reference-only material, not a selectable icon pack. SF Symbols index contains names/versions only, not artwork.

## Author collections

Each JSON in `Authors/` is an independently maintained upstream icon set. Source names are retained for traceability. The build workflow validates and refreshes these sources.

## Generated subscription indexes

These files remain at the `Icon/` root to preserve existing subscription paths:

| Index | Purpose | Link |
|---|---|---|
| `All.json` | All icons | [JSON](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/All.json) |
| `Flags.json` | Countries and regions | [JSON](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/Flags.json) |
| `Streaming.json` | Streaming and music | [JSON](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/Streaming.json) |
| `AI.json` | Artificial intelligence | [JSON](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/AI.json) |

## Build state

The following root-level files are internal workflow state and are not independent icon collections:

- `Source-Cache.json`
- `Apple-iOS-Cache.json`
- `Apple-iOS-History.json`
- `Google-Play-History.json`

## Maintenance rules

- Keep the two main collections separate: upstream authors in `Authors/`, project-collected or manually maintained packs in `Personal/`.
- Do not duplicate Apple Emoji; it is already stored in `Personal/Apple-Emoji.json`.
- Do not place documentation or name-only indexes among selectable icon packs.
- Keep original external image URLs; do not mirror image binaries.
- Do not rename generated root indexes because their subscription URLs must remain stable.
- The build workflow is the source of truth for generated pack paths and publication.

