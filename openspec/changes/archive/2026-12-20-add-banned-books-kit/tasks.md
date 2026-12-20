## 1. Setup

- [x] 1.1 Repo skeleton: `bbkit/` package, `data/`, `configs/`, `styles/`, `tests/`, `.gitignore` (`out/`, `assets/`, `configs/*.local.toml`, `__pycache__/`), MIT `LICENSE`, README stub
- [x] 1.2 `python3 -m bbkit` CLI with `build`, `fetch`, `compare` subcommands (argparse)

## 2. Data

- [x] 2.1 `data/books.toml`: 4 works (band title, byline, reasons, ban rows) and 5 volumes, taken from the reference `kit-cards.html`, `pockets-gen.py`, `band-gen.py`
- [x] 2.2 Add `source` / `checked` to ban rows from the research notes where a URL is recorded
- [x] 2.3 Band text that is content (header, back-panel quote with redaction widths, bubble, hero alt) in `data/books.toml` too
- [x] 2.4 Loader + validation (`bbkit/data.py`) with error messages naming entry and field; unit tests

## 3. Editions

- [x] 3.1 Config loader (`bbkit/config.py`); `configs/blog.toml`, `configs/gift.example.toml`; local gift config matching the reference files (untracked)
- [x] 3.2 Privacy test (`tests/test_privacy.py`)

## 4. Generators

- [x] 4.1 Pockets: port `pockets-gen.py` (same functions, seeds, call order); edition switches library line and nudges; test: output equals reference markup for the gift edition (reference HTML read from a path given by env var, test skipped without it)
- [x] 4.2 Cards: new generator reproducing `kit-cards.html` structure; date stamp row from row count; empty `date_stamp` omits it
- [x] 4.3 Band: port `band-gen.py`; CSS to `styles/band.css`, inlined at build; hero embedded as data URI
- [x] 4.4 Self-contained output: all CSS inline, images as data URIs; missing asset → stop, name `fetch`
- [x] 4.5 Unit tests: blog edition has no library name, no date stamp, still BANNED; sources never printed

## 5. Render, fetch, compare

- [x] 5.1 Headless Chrome PDF render (`bbkit/render.py`), `?guides` TEST variants, `CHROME` override
- [x] 5.2 `fetch`: `assets.toml`, curl + `magick` normalize, atomic write, `--force`
- [x] 5.3 `compare`: rasterize with `magick` at 150 dpi, page count/size check, per-page RMSE, threshold exit code

## 6. Verification

- [x] 6.1 Fetch the banner; compare with the reference asset (size, RMSE)
- [x] 6.2 Render the reference HTML files with the same Chrome (same asset); build the gift edition; compare every PDF pair; record results in the README or explain differences
- [x] 6.3 Build the blog edition; look at every page
- [x] 6.4 Full test run green; `git grep` and history grep for the gift name before any push
- [x] 6.5 README: what it is, requirements, fetch/build/compare usage, editions, data format, privacy note, license
