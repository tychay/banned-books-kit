# asset-fetch Specification

## Purpose
TBD - created by archiving change add-banned-books-kit. Update Purpose after archive.
## Requirements
### Requirement: Copyrighted inputs stay out of git
Third-party images (the publisher's banner) SHALL NOT be tracked. `assets/` SHALL be ignored by git; `assets.toml` SHALL list each input with its source URL, target file name and ImageMagick normalization.

#### Scenario: Fresh clone
- **WHEN** the repo is cloned
- **THEN** `assets/` is absent and `assets.toml` says where each image comes from

### Requirement: Fetch command
`python3 -m bbkit fetch [--force]` SHALL download each listed input with curl, normalize it with ImageMagick (`magick`, JPEG, sRGB, metadata stripped) into `assets/<file>`, and skip inputs that already exist unless `--force`. A failed download or conversion SHALL stop with the URL and the error, leaving no partial file.

#### Scenario: Download banner
- **WHEN** `fetch` runs with no `assets/` folder
- **THEN** `assets/prh-read-banned-books-hero.jpg` exists as a 2560 × 1440 sRGB JPEG

#### Scenario: Network failure
- **WHEN** a URL cannot be fetched
- **THEN** the command exits non-zero, names the URL, and no file for it is left in `assets/`

