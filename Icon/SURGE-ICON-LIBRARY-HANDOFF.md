# Surge Icon Library — Project Handoff

Last verified: 2026-12-10 UTC  
Repository: AllanRita/Surge · branch: main  
Declared project version: 3.6.2

> This is the authoritative handoff for future Surge icon-library chats. Read this file first, then inspect the latest GitHub Actions run and linked reports. Do not rely on chat history or repeat completed work without checking current repository state.

## 1. Current verified status

- Workflow: `.github/workflows/BuildIcons.yml` (Build Icon Library).
- Schedule: hourly at minute 17 UTC (`17 * * * *`), plus manual dispatch and push when the workflow file changes.
- Concurrency: `surge-icon-library-main`, cancel-in-progress disabled.
- Previous accepted run: #175 / ID `48447386661`, commit `3c2ce45177a28904cbbf6115069d552bd9d7920b`; build and publish both succeeded.
- **Current optimization run: #176 / ID `48453846363`, commit `751c12ef3548bc4def407fca90436f6a8589d6da`; build job was in progress at the latest check.** This run adds selectable-library references to the Apple duplicate audit. Do not mark it successful until build and publish both complete.
- Run #174 was cancelled; it is not the latest successful run.
- Latest subsequent commit observed: `ad2ac26140e1b4946e867c075589f2893b92bb84`, “Update Surge icon library validated indexes”.
- Run link: https://github.com/AllanRita/Surge/actions/runs/48447386661
- A green workflow proves workflow execution and publishing, not that every content-cleanup objective is accepted.

## 2. User-approved permanent rules

### Subscription and directory structure
- Exactly one Surge subscription entry point: `Icon/All.json`. Never add another subscription link.
- Keep `Icon/Authors-Icon-Libraries/` (other authors' icon packs) separate from `Icon/Personal-Icon-Libraries/` (personal/project-maintained packs).
- Apple and Google series remain independently organized into Current-Icon-Libraries, History-Archive and Registration-Index.
- Registration-Index is workflow registration/input data, not a selectable icon pack.
- `Icon/Workflow-Data/` contains workflow caches, reports and state, not selectable icon packs.
- `Icon/All.json` is the only combined Surge subscription output. No separate category subscriptions/indexes for AI, streaming, country, etc.
- Preserve directory layout and naming unless the user explicitly approves a change.

### Duplicate / variant rules
- Deduplicate only when the underlying image asset is proven identical (exact URL or verified identical content).
- Same App name, display name, package identity or filename is not sufficient evidence to delete.
- Keep different artwork for the same App, including alternate, regional, seasonal/event and activity icons. User chooses among them in Surge.
- Do not delete a record just because its name repeats.
- For Current vs History, verify actual image content and app/region identity. If a historical icon is needed in the active local collection and is absent from Current, migrate/copy it to Current before removing its History copy. The active subscription must not depend on History-Archive.
- Never restore content the user explicitly asked to delete. A historical record is not authorization to restore.

### Local assets and resolution
- Apple series uses local assets; do not rely on third-party links remaining available.
- **Apple Flags: 160px.** The user explicitly confirmed on 2026-12-08: “Flags已经明确是160的”.
- **Apple Emoji: the source-chain documentation/link specifies 240px.** The user explicitly clarified on 2026-12-08: “emoji链上说的是240。所以不需要再管了”.
- Do not swap these two rules: 160px belongs to Apple Flags; 240px is the stated source-chain specification for Apple Emoji.
- The 240px source-chain specification is not an instruction to restart retrieval or change the existing local assets. The user said there was no need to pursue this further. Preserve the previously agreed local-library state; do not launch a new 240px collection/conversion task unless explicitly requested.
- Do not reintroduce blurry assets the user asked to remove. Validate image decoding, dimensions and manifest references.
- PNG dimensions alone do not prove native Apple provenance.
### Other constraints
- Icon-library work only; do not mix Surge rule-set maintenance into this project.
- User has already renamed icon sets; do not repeat Icons8 name comparison/renaming without a verified defect.
- User-provided Surge official icons should be converted to Surge-compatible format and integrated according to prior direction, preserving source/attribution requirements.
- Preserve original source separation and the user's ability to select icons manually.

## 3. Verified repository structure and implementation notes

- `Icon/All.json`: only combined subscription.
- `Icon/Authors-Icon-Libraries/`: other authors' selectable icon packs.
- `Icon/Personal-Icon-Libraries/Personal-Additions-Icon-Library/`: personal additions.
- `Icon/Personal-Icon-Libraries/Apple-Series/`: Apple current, history and registration data.
- `Icon/Personal-Icon-Libraries/Google-Series/`: Google Play current, history and registration data.
- `Icon/Workflow-Data/`: machine-maintenance state and reports.
- See [Icon/README.md](README.md) for full structure/storage rules.
- Apple App Store uses an artwork URL cache and separate history-state file.
- Google Play uses its registration index and history-state file; it intentionally has no separate current-artwork cache. Do not add one merely for symmetry.

## 4. Latest audit observations — recheck before acting

### Apple PNG duplicate audit
- File: `Icon/Workflow-Data/Apple-PNG-Duplicate-Audit.json`.
- Mode: `read-only-no-deletion`.
- Classification totals: `within-current: 430`; `current-history: 0`; `within-history: 0`; `other-apple: 0`.
- 430 audit items. This is an audit only; no deletion or migration is confirmed.
- Next: inspect all 430 items and the classification code. Separate identical image assets from same-name/different-artwork variants and repeated local copies. Preserve variants. Before any cleanup, ensure the correct local icon exists in Current and is included in the published output.

### HD coverage report
- File: `Icon/Workflow-Data/HD-Coverage-Report.json`.
- Reports version 3.6.2, original emoji count 3587, hd_count 3558, with unresolved items on cooldown until 2026-12-19.
- It includes old 240px-source references and 160px flags. Treat it as a legacy/diagnostic report relative to the user's final 160px decision. Do not restart 240px retrieval or alter icons just to make this old report green.
- Next: verify actual local Emoji/Flags assets and current-library references satisfy the 160px policy; update or clearly label the report if misleading.

### History/current separation and recent fixes
Recent commits observed:
- `bcca533`: fix Apple history asset deletion across build and publish jobs.
- `41a1afd`: block Apple history cleanup until every PNG is content-verified.
- `777c684`: classify history cleanup by verified Current asset copies.
- `3c2ce45`: correct Apple history manifest JSON and filename validation.
- `ad2ac26`: update validated indexes.
These commit messages indicate fixes were attempted; verify source code and run logs before concluding behavior is correct.

## 5. Work queue — continue in order

### P0 — maintain this handoff
- Update latest run, commit, outcomes, content acceptance and work queue after every meaningful batch.
- Every new chat starts by reading this document.

### P1 — safely finish duplicate classification
1. Read the full 430-item audit and the code generating it.
2. Classify each item as identical content, same-name/different-artwork, Current/History repeat, within-Current repeat, or ambiguous.
3. Keep different artwork even when the App/name matches.
4. Do not delete ambiguous/unverified items.
5. Where Current/History duplication is proven, verify the Current local copy and published subscription output before removing redundant History copies/metadata.
6. Add regression coverage proving same App/name with different image bytes is retained.
7. Inspect exact changed-file list and regenerated output.

### P2 — verify History-to-Current policy
- Check History items that should remain selectable have corresponding Current assets, or are explicitly archive-only.
- No deletion based solely on app ID, name or filename.
- Require content verification and proof the Current copy is in the published output.
- Preserve alternate/regional/seasonal variants.

### P3 — verify Apple local resolution/assets
- Apple Flags: 160px. Apple Emoji: original source-chain specification is 240px; this does not authorize a new 240px retrieval campaign.
- Check each series separately for local PNG existence, decoding, actual dimensions, missing files and manifest references.
- Confirm current libraries and `All.json` reference the correct local assets; do not apply one resolution to both series.
- Reconcile the legacy HD coverage report with these distinct requirements.

### P4 — verify Google and combined output
- Verify Google current/history/registration records and no unintended History-only dependency.
- Confirm `All.json` includes intended current local collections and author collections without unintended duplicates.
- Preserve artwork variants.

### P5 — regression and acceptance
- Run scheduled/manual workflow without changing cadence.
- Inspect build/publish logs, indexes, state files, reports and exact changed files.
- Acceptance requires valid JSON, decodable assets, no unintended removals, preserved variants, correct Current/History handling, one subscription endpoint and successful publication.
- Record run number/ID, commit, counts, changed files, unresolved items and acceptance decision.

## 6. Change log

### 2026-12-10 — Chat window 11 handoff created, corrected and optimization resumed
- Read repository README, Icon README, workflow, latest commits, run list and run #175 jobs/artifacts.
- Verified run #175 build and publish succeeded.
- Recorded fixed user rules and remaining work.
- Identified Apple duplicate audit as read-only with 430 `within-current` items; no deletion claimed.
- Recorded HD report as legacy relative to final 160px policy.
- This document creation does not change icon assets, library contents, subscription path or workflow schedule.
- User corrected the chat-window number: this session is **Surge Icon Library chat window 11**, not 10. Future handoff references must use 11 as the current window.
- User corrected the resolution rule: one of Apple Flags / Apple Emoji follows the original/source-chain specification at 240px, while the other is 160px. The previous blanket claim that both are 160px is superseded. Exact mapping must be checked against the original/source-chain instruction before any asset changes; do not guess.
- Corrected the resolution mapping using the user's earlier direct statement from 2026-12-08: Apple Flags = 160px; Apple Emoji source-chain specification = 240px (“Flags已经明确是160的，emoji链上说的是240。所以不需要再管了”). This does not authorize restarting 240px retrieval or changing existing local assets.
- Began P1: confirmed the Apple duplicate report contains 430 groups / 571 additional copies, all within Current and based on exact SHA-256 file-byte matches. No files were deleted.
- Updated `.github/workflows/BuildIcons.yml` in commit `751c12e` to attach each duplicate asset's selectable library references (pack, icon name and URL) to the read-only audit. This allows review of cross-App reuse before any cleanup. Run #176 (`48453846363`) was in progress at last check; acceptance pending.
- Confirmed current Apple App Store pack has 3,180 records; Apple Emoji pack 7,116 records; Flags pack 540 records. These counts include local and external selectable variants and are not counts of unique underlying apps.

## 7. Mandatory checklist for every new chat

1. Read this file first.
2. Read `Icon/README.md`.
3. Fetch latest Actions runs and inspect the newest Build Icon Library run (build and publish).
4. Re-fetch reports/state files; do not assume stored counts remain current.
5. Continue the highest-priority unfinished item above.
6. Append a dated change-log entry and update status after each meaningful batch.
7. Never claim a workflow is running, a fix is complete or an asset changed unless confirmed by tool results.
