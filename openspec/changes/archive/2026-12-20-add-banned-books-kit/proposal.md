## Why

The banned-books gift kit (library cards, card pockets, belly band for a stack of four Pantheon graphic novels) was built ad hoc in a notes folder: two Python generators, one hand-edited HTML file for the cards, and PDFs printed from headless Chrome. The ban research lives in prose, then gets copied by hand into the card HTML and the band generator, so the two drift. There is also no clean way to make a second, anonymized edition (for a blog post) without hand-editing the personal one. Turning it into a small, data-driven project fixes both and lets it be shared publicly later.

## What Changes

- One data file (`data/books.toml`) holds every book fact the kit prints: call numbers, accession years, authors, titles, quotes, ban rows (date, place, outcome, optional source URL, checked flag) and the band's "why they were challenged" reasons.
- Three generators read that data: cards (new; replaces the hand-written card HTML), pockets and band (ported from the existing scripts, same output).
- An edition config picks what personalizes a build: library name on the pockets (or a blank line), the date stamp on the cards, printer nudges, output folder. The personal gift config is gitignored; an example and the anonymized blog config are committed.
- One command builds an edition: self-contained HTML (CSS inline, images embedded) and PDFs through headless Chrome, including the alignment TEST prints and the rotated pocket print.
- Copyrighted inputs (the publisher's banner image) are not in the repo: a fetch command downloads them and normalizes them with ImageMagick.
- A compare command rasterizes two PDFs and reports per-page pixel differences, used to prove the port matches the original prints and to check later edits.

## Capabilities

### New Capabilities
- `kit-data`: the book data file, its schema and validation.
- `kit-build`: edition configs, the three generators, HTML/PDF rendering, and PDF comparison.
- `asset-fetch`: downloading and normalizing copyrighted image inputs that stay out of git.

### Modified Capabilities

(none; new project)

## Impact

- New repository `banned-books-kit` (Python 3.11+, standard library only; external tools: Google Chrome, ImageMagick `magick`, `curl`).
- Output goes to `out/<edition>/` by default, or any folder (`--out`), so a rebuild can overwrite files where they are archived.
- Private data (the recipient's name, the gift date) only in a gitignored config; a test guards against it leaking into tracked files.
