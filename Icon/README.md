# Surge Icon Library

Version: V3.5.0 — organized icon libraries and registration indexes

## Top-level structure

| Folder / file | Meaning |
|---|---|
| `Authors-Icon-Libraries/` | Actual icon libraries collected from external authors. Each pack is a selectable icon collection. |
| `Personal-Icon-Libraries/` | Actual icon libraries collected or maintained by this project, grouped into Personal Additions, Apple Series and Google Series. |
| `All.json` | The one and only Surge subscription entry point. |
| `Flags.json` | Internal country/region category index; not a separate icon pack or subscription. |
| `Streaming.json` | Internal streaming, music and AI category index; not a separate icon pack or subscription. |
| `Workflow-Data/` | Internal updater state and caches; not selectable icon libraries. |

## Personal icon library structure

### Personal Additions

- `Personal-Additions-Icon-Library.json`: actual supplementary icon pack.
- `Personal-Additions-Registration-Index.json`: input list for manually collected additions.
- `Legacy-Registration-Archive/Legacy-Combined-Custom-Registration-Archive.json`: preserved copy of the former combined registration file for rollback/audit only; not used by the workflow.

### Apple Series

- `Current-Icon-Libraries/Apple-Emoji-Icon-Library.json`: current Apple Color Emoji pack.
- `Current-Icon-Libraries/Apple-Flags-Icon-Library.json`: current Apple country/region flag pack.
- `Current-Icon-Libraries/Apple-App-Store-Current-Icon-Library.json`: current Apple App Store artwork.
- `History-Archive/Apple-App-Store-History-Icon-Library.json`: selectable historical Apple artwork archive.
- `Registration-Index/Apple-App-Store-Registration-Index.json`: Apple app IDs, storefronts and fallback URLs used by the updater.

### Workflow data

- `Workflow-Data/Apple-App-Store-Cache.json`: current Apple artwork URL cache keyed by storefront and app ID.
- `Workflow-Data/Apple-App-Store-History-State.json`: Apple artwork history, validation checks and processing cursor.
- `Workflow-Data/Google-Play-History-State.json`: Google Play historical URL archive, validation checks and processing cursor.
- `Workflow-Data/Source-Cache.json`: validated source cache used for fallback and safe builds.

These files are required by the updater. They are separate from the selectable personal icon libraries and must not be deleted independently.

## Google Series

- `Current-Icon-Libraries/Google-Play-Current-Icon-Library.json`: current Google Play icon pack.
- `History-Archive/Google-Play-History-Icon-Library.json`: selectable historical Google Play artwork archive.
- `Registration-Index/Google-Play-Registration-Index.json`: manually registered Google Play image URLs. The workflow does not scrape the Google Play Store.

## Authors

The external author directory keeps the original source identity in each filename. The 14 packs are Qure (3), Orz3 (5), Lige, Semporia, Oasisic, KeLee, KeLee-Flags and fmz200.

## Indexes and subscription

Only `All.json` is added to Surge. It combines the external author libraries and all selectable personal icon libraries, including current and visible historical Apple/Google icons.

`Flags.json` and `Streaming.json` are internal category indexes for browsing/maintenance. They are not separate subscriptions.

[Open the only subscription JSON](https://raw.githubusercontent.com/AllanRita/Surge/main/Icon/All.json)

## Maintenance rules

- Keep external author libraries and project-maintained libraries in their two separate top-level folders.
- Keep selectable current and historical icon packs under Personal-Icon-Libraries; keep editable registration inputs under each platform's Registration-Index; keep updater state only under Workflow-Data.
- Registration indexes and workflow state are not icon packs and must never be included as selectable icons.
- Deduplicate identical image URLs only. Keep different artwork for the same app, including regional, alternate and seasonal icons.
- Preserve the existing `All.json` URL.
- Apple uses a storefront-and-app-ID keyed current-artwork URL cache plus a separate history-state file.
- Google Play uses manually registered image URLs and its history-state file (archive, checks and cursor); it intentionally has no separate current-artwork cache file. Do not create one merely to mirror Apple's structure.
- Do not delete or rename Workflow-Data files unless every workflow read, write, artifact-upload and publish path is migrated and verified.
- Preserve original external image URLs; do not mirror image binaries.
