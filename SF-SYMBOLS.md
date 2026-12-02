# SF Symbols

This folder stores a searchable **name/reference index** for Apple's SF Symbols. It is not an image pack and does not contain Apple's proprietary glyph artwork or SF Pro font files.

## Files

- `symbols.json` — 9,476 symbol identifiers with community-reported introduction versions.
- The source repository describes this snapshot as SF Symbols 1.0 through 8.0 beta. Treat the 8.0 entries as beta/source-reported and verify availability on the target Apple OS.

## Official Apple references

- SF Symbols overview: https://developer.apple.com/sf-symbols/
- Apple Design Resources / official SF Symbols app download: https://developer.apple.com/design/resources/
- Human Interface Guidelines: https://developer.apple.com/design/human-interface-guidelines/sf-symbols

Apple describes SF Symbols as a library of 7,000+ symbols, with nine weights and three scales. The official SF Symbols app is required to browse/export artwork. SF Symbols are intended to be used through Apple's system frameworks (for example SwiftUI `Image(systemName:)` or UIKit `UIImage(systemName:)`), not treated as independent PNG assets.

## Third-party index source

- Repository: https://github.com/pat-in-a-hat/sf-symbols-reference
- File: https://github.com/pat-in-a-hat/sf-symbols-reference/blob/main/symbols.json

This is a community-maintained index, not an Apple-published dataset. The count is the number of identifiers in that snapshot, not a claim that every symbol is available on every OS version.

## Surge compatibility note

Surge's SF Symbols picker is a native symbol-selection feature. The JSON index is a reference/catalog for searching symbol names; importing this JSON as a custom icon set will not render SF Symbols in Surge. Use the built-in SF Symbols picker in Surge where supported.
