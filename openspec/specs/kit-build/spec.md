# kit-build Specification

## Purpose
TBD - created by archiving change add-banned-books-kit. Update Purpose after archive.
## Requirements
### Requirement: Edition configs
A build SHALL take one edition config (TOML) with `name`, `library_name`, `date_stamp`, `nudge_x`, `nudge_y`. An empty `library_name` SHALL print the blank `LIBRARY OF ____` line on the pockets; an empty `date_stamp` SHALL omit the card date stamp. The BANNED stamp SHALL always print. `configs/blog.toml` and `configs/gift.example.toml` SHALL be tracked; `configs/*.local.toml` SHALL be ignored by git.

#### Scenario: Blog edition is anonymous
- **WHEN** the blog edition is built
- **THEN** no output contains a personal library name or a date stamp, and every card still shows the BANNED stamp

#### Scenario: Gift edition
- **WHEN** an edition with a library name and a date stamp is built
- **THEN** every pocket shows `<library name> LIBRARY` over `BANNED BOOKS`, and every card shows the date stamp in the first empty row after its ban rows

### Requirement: One build command
`python3 -m bbkit build --config FILE [--out DIR] [--no-pdf]` SHALL write, into `DIR` (default `out/<name>`): `cards.html`, `cards.pdf`, `cards-TEST.pdf`, `pockets.html`, `pockets.pdf`, `pockets-print.html`, `pockets-print.pdf`, `pockets-print-TEST.pdf`, `band.html`, `band.pdf`, overwriting existing files. With `--no-pdf` only the HTML files SHALL be written.

#### Scenario: Rebuild into an archive folder
- **WHEN** `build --out` points at a folder that already holds the outputs
- **THEN** the files are replaced in place with the same names

#### Scenario: Missing asset
- **WHEN** an image input is missing from `assets/`
- **THEN** the build stops before writing and tells the user to run `fetch`

### Requirement: Self-contained HTML
Every generated HTML file SHALL inline its CSS and embed its images as `data:` URIs, so it renders the same when moved alone to another folder (fonts excepted, loaded from Google Fonts).

#### Scenario: Moved HTML
- **WHEN** `band.html` is copied alone to another folder and opened
- **THEN** the banner image and the styling still show

### Requirement: Faithful port
For the same data and an edition matching the original gift files, the pocket generator SHALL write markup identical to the original `pockets-gen.py`, and the rendered cards, pockets and band SHALL match renders of the original HTML page by page within the compare threshold. Geometry (the CSS `:root` measurements and printer nudges) SHALL be carried over unchanged.

#### Scenario: Port check
- **WHEN** the gift edition and the original HTML files are rendered with the same Chrome and compared
- **THEN** every page pair has the same size and an RMSE below the threshold, or the difference is recorded and explained

### Requirement: Alignment test prints
`cards-TEST.pdf` and `pockets-print-TEST.pdf` SHALL be renders of the same HTML with the `?guides` switch (fake ruled lines or pocket outlines, printer nudge not applied).

#### Scenario: Guides
- **WHEN** `cards-TEST.pdf` is opened
- **THEN** each page shows the ruled-line guides and the card text

### Requirement: PDF compare
`python3 -m bbkit compare A.pdf B.pdf [--threshold N]` SHALL rasterize both files with ImageMagick, report page counts, page sizes and per-page RMSE, and exit non-zero if counts or sizes differ or any page exceeds the threshold.

#### Scenario: Identical files
- **WHEN** a PDF is compared with itself
- **THEN** every page reports 0 and the exit status is 0

### Requirement: Private data stays untracked
A test SHALL fail when the `library_name` or `date_stamp` of any `configs/*.local.toml` appears in a git-tracked file, and SHALL be skipped when no local config exists.

#### Scenario: Name leaked
- **WHEN** the gift library name is typed into a tracked file
- **THEN** the privacy test fails and names the file

