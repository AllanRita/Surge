# Google Series

## Current-Icon-Libraries

**Google Play Current** is the selectable library. The current repository snapshot contains 7,996 rows: 7,156 registered upstream URLs plus 840 verified local selectable assets.

The 840 local PNG files are stored in Local-Icon-Assets/ and mapped by Google-Local-Asset-Record.json. All 840 mappings are active in the Google Play registration index, Current library, Google index and All.json.

## History-Archive

History-Archive is **metadata-only by policy**. The Google Play History JSON currently has zero rows and is a legacy empty output pending removal in the final workflow refactor. Original source URLs and archive state remain in Google-Icon-History-Record.json. Historical URLs must not be reintroduced into the selectable subscription merely because they remain in metadata.

## Registration-Index

Registration-Index/Google-Play-Registration-Index.json is the registration data read by the automatic update workflow.

## Index-Management

The Google per-library index is maintained at Google-Series/Index-Management/Google-Play-Icon-Library-Index.json. Google-Series-Icon-Library-Index.json is the series-level index manager. Neither index is a subscription endpoint.

## Subscription

Icon/All.json remains the **only combined subscription endpoint**. Individual library files and indexes are not additional subscription links.
