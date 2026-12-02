# AllanRita Icon Library

Version: V3.4.0 Smart Build + Enhanced Security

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
- `Personal/Google-Play-History.json`: Google Play icons removed from the active `Custom.json` registration. It is expected to be empty while all archived Google Play URLs remain active; keep the file so future removals automatically appear here.
- `Personal/Reference/`: reference-only material, not a selectable icon pack. SF Symbols index contains names/versions only, not artwork.

## Author collections

Each JSON in `Authors/` is an independently maintained upstream icon set. Source names are retained for traceability. The build workflow validates and refreshes these sources. Do not mix these packs into `Personal/`.

## Single Surge subscription

**There is exactly one Surge subscription entry point:**

- `All.json` — the complete icon collection, combining author packs and the project's Personal collection.

[Open the only subscription JSON](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/All.json)

The following root-level files are internal category indexes only. They are not separate Surge subscriptions and must not be added separately in Surge:

- `Flags.json` — country and region category index.
- `Streaming.json` — streaming, music and AI category index.

## Build state

The following root-level files are internal workflow state and are not independent icon collections:

- `Source-Cache.json`
- `Apple-iOS-Cache.json`
- `Apple-iOS-History.json`: internal append-only Apple app/version history, cache, validation checks and cursor. Not a Surge icon pack.
- `Google-Play-History.json`: internal append-only Google Play URL archive, availability checks and cursor. Not a Surge icon pack.

## Maintenance rules

- Keep the two main collections separate: upstream authors in `Authors/`, project-collected or manually maintained packs in `Personal/`.
- Add manual image URLs and Apple App Store registrations only to `Personal/Custom.json` (`icons` and `ios_apps`); do not manually edit generated packs.
- Apple Color Emoji is already generated into `Personal/Apple-Emoji.json`; do not duplicate the full Emoji set in `Custom.json`. Apple country/region flags are generated into `Personal/Apple-Flags.json`.
- Apple App Store current artwork and version history are generated from `ios_apps`; Google Play URLs are manually registered in `Custom.json`. Removing a Google URL moves it to the visible history pack while retaining the archive.
- Deduplicate identical image URLs only. Keep different artwork for the same app, including regional, alternate and seasonal icons; disambiguate display names rather than discarding an image.
- Keep documentation and reference-only indexes under `Personal/Reference/`; never publish them as selectable icon packs.
- Preserve exactly one Surge subscription entry point: `All.json`. `Flags.json` and `Streaming.json` are internal category indexes only, never additional subscriptions.
- Do not duplicate Apple Emoji; it is already stored in `Personal/Apple-Emoji.json`.
- Do not place documentation or name-only indexes among selectable icon packs.
- Keep original external image URLs; do not mirror image binaries.
- Do not rename generated root indexes because their subscription URLs must remain stable.
- Root-level history files are workflow state; similarly named files under `Personal/` are user-facing icon packs. They are different data structures and must not be moved, merged, or deleted as duplicates.
- `Personal/Google-Play-History.json` currently has 0 visible historical icons because all 548 archived Google Play URLs are still active in `Personal/Google-Play.json`. This is a valid empty state, not a failed collection.
- The build workflow is the source of truth for generated pack paths and publication.

