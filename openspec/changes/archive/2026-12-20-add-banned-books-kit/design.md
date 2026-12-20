## Context

The kit prints onto store-bought supplies (82 × 127 mm date-due cards, 95 × 127 mm kraft pockets) and plain Letter paper (the band). The existing files are the reference: `kit-cards.html` (hand-written), `pockets-gen.py` (writes four pocket HTML variants from arguments `named|blank` and `rot`), `band-gen.py` + `banned-books-band.css` (writes the band HTML, which loads `assets/prh-read-banned-books-hero.jpg`). The PDFs were rendered with headless Chrome 159. Geometry was measured by hand on the real supplies and tuned on a real printer (HP 9120e), so those CSS numbers must survive the port unchanged.

## Goals / Non-Goals

**Goals:**
- Same printed result as the reference files for the personal edition (proved by pixel comparison).
- One place for book facts; one command per edition; personal data never tracked.
- No Python dependencies: anyone with Python 3.11, Chrome and ImageMagick can build it.

**Non-Goals:**
- The old "printables" sheet (cover collage + first band) is retired, not ported.
- Book cover images are not fetched (nothing in the three kept pieces uses them).
- No GUI, no web service, no font bundling (Google Fonts are loaded at render time, as before).
- No automatic upload anywhere; archiving the outputs is the caller's job.

## Decisions

1. **TOML data, standard library only.** `tomllib` ships with Python 3.11; YAML would need PyYAML. Data is small and hand-edited, TOML reads fine.
2. **Works and volumes.** The band talks about four works (Maus, Persepolis, Black Hole, Anne Frank's Diary) with reasons; cards and pockets are per physical volume (Maus I and Maus II each get one). So `[[work]]` carries band title/byline, reasons and ban rows; `[[volume]]` references a work and carries call number, accession year, card/pocket author and title, quotes, typewriter seed, and may override the work's ban rows. Maus I and II share their work's rows, as today.
3. **Ban rows are data with provenance.** Each row: `when` (as printed, e.g. `APR 2015`), `where` (as printed), optional `source` (URL or citation), `checked` (bool: an independent source confirmed it, not only an AI-generated list). Only `when`/`where` print; the rest is for readers of the repo.
4. **Edition config (TOML).** Keys: `name` (edition id, default output folder `out/<name>`), `library_name` (string, or empty for the blank `LIBRARY OF ____` line), `date_stamp` (string such as `JAN 1 2027`, or empty for none), `nudge_x` / `nudge_y` (printer offset). The BANNED stamp is part of the design and always printed. `configs/blog.toml` and `configs/gift.example.toml` are committed; `configs/*.local.toml` is gitignored. The blog edition: blank library line, no date stamp.
5. **Generators port, not rewrite.** The pocket generator keeps its functions, random seeds and call order, so for the same data and edition it writes the same markup character for character (the jitter is the design). The band keeps its markup; its CSS moves into a file in the repo. The card generator emits the same element structure as the hand-written file (one absolutely positioned line per field, row N at `row1-y + (N-1) * row-h`, the date stamp in the first empty row).
6. **Self-contained HTML.** CSS is inlined and images are embedded as `data:` URIs, so each HTML file works on its own wherever it is archived (the archive does not keep folder layouts). Fonts still come from Google Fonts.
7. **Rendering.** Headless Chrome (`--headless=new --print-to-pdf --no-pdf-header-footer --virtual-time-budget=…`), page size from each file's `@page`. TEST variants load the same file with `?guides`. Chrome path overridable by `CHROME` env var.
8. **Outputs per edition:** `cards.html`, `cards.pdf`, `cards-TEST.pdf`, `pockets.html` (upright), `pockets.pdf`, `pockets-print.html` (rotated 180° for the printer feed), `pockets-print.pdf`, `pockets-print-TEST.pdf`, `band.html`, `band.pdf`. Same names in every edition; the folder tells them apart. Existing files are overwritten (that is the point of `--out` into an archive).
9. **Fetch.** `assets.toml` lists each input: URL, target file, ImageMagick normalization (`-strip -colorspace sRGB -quality 92`, JPEG out). The banner is served by Cloudinary with `f_auto`, so the downloaded format can vary; normalizing makes the input stable. `assets/` is gitignored. Build fails with a clear message naming `fetch` when an asset is missing.
10. **Compare.** `compare A.pdf B.pdf` rasterizes both with ImageMagick (150 dpi), checks page counts and sizes, prints per-page RMSE, exit status non-zero above a threshold. Used once to prove the port, and afterwards for any edit.
11. **Privacy guard.** A test reads `configs/*.local.toml` if present and fails if its `library_name` or `date_stamp` appears in any git-tracked file. It is skipped when no local config exists (a fresh clone).

Alternatives considered: one generator script with flags (rejected: the three pieces share data, not layout); Jinja templates (rejected: dependency for little gain); committing generated HTML (rejected: it embeds the copyrighted banner).

## Risks / Trade-offs

- [Google Fonts not loaded when Chrome prints] → `display=block` in the font links plus a virtual time budget; the compare against the reference PDFs catches a fallback font.
- [Downloaded banner differs from the reference copy (re-encoded)] → port check renders both sides with the same asset file; the asset itself is checked separately (same size, small RMSE).
- [Reference PDFs older than their HTML (`kit-cards-TEST.pdf` predates later card edits)] → the port is compared against fresh renders of the reference HTML, not against old PDFs.
- [Recipient's name leaks through git history] → gitignored config, privacy test, and a grep of the whole history before the first push.
- [Chrome version changes rendering] → accepted; compare against a previous build to see it.

## Migration Plan

1. Port the data and generators; build the gift edition with a local config matching today's files.
2. Render the reference HTML files with the same Chrome; compare page by page; differences are explained or fixed.
3. Build the blog edition; check it by eye.
4. The reference folder's scripts and HTML are then retired by the caller (archived elsewhere).

## Open Questions (resolved during apply)

- Card row sources were filled from the research notes (URL where recorded, else the citation). Two rows stay `checked = false`: Black Hole 2008 (date disputed) and Anne Frank 1983 (one secondary source).
