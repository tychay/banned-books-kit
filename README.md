# banned-books-kit

Printables for gifting a stack of banned graphic novels as a "banned books library". The story behind it, with photos of the finished gift: [I'll Be Banned for Christmas](https://terrychay.com/article/gifting-banned-books-set.shtml).

<a href="https://www.flickr.com/photos/tychay/55728783052/"><img src="https://live.staticflickr.com/65535/55728783052_9f25077883_z.jpg" alt="A stack of four books wrapped in a printed paper band" width="640"></a>

It makes:

- **Library cards**: text printed onto store-bought date-due cards (82 × 127 mm). The "date due" rows are the places and dates each book was challenged or banned, with a red BANNED stamp over them.
- **Card pockets**: text printed onto kraft card pockets (95 × 127 mm): typed call number, author and title, a quote from the author, and a library marker.
- **Belly band**: four panels (front, two sides, back) that wrap the stack: the publisher's banner, "why they were challenged", and a redacted Spiegelman quote.

The books: *Maus I* and *Maus II* (Art Spiegelman), *Persepolis* (Marjane Satrapi), *Black Hole* (Charles Burns), *Anne Frank's Diary: The Graphic Adaptation* (Ari Folman, David Polonsky).

<a href="https://www.flickr.com/photos/tychay/55729754449/"><img src="https://live.staticflickr.com/65535/55729754449_c624e2ef17_z.jpg" alt="Library pockets and checkout cards on the inside covers of both Maus volumes" width="640"></a>

<a href="https://www.flickr.com/photos/tychay/55729541111/"><img src="https://live.staticflickr.com/65535/55729541111_442aa193b1_z.jpg" alt="Side of the book band headed Why they were challenged, listing reasons for Maus and Persepolis" width="310"></a> <a href="https://www.flickr.com/photos/tychay/55729696593/"><img src="https://live.staticflickr.com/65535/55729696593_88867ba531_z.jpg" alt="Back of the book band reading Censored but never silenced beside a partly blacked-out quote" width="310"></a>

The photos show the personal edition: it adds a date stamp and a handwritten line to each card (see [Editions](#editions)).

## Requirements

- Python 3.11 or newer (standard library only)
- Google Chrome (PDFs are printed with headless Chrome; set `CHROME` to use another path)
- ImageMagick 7 (`magick`) and `curl`
- Internet access at build time (fonts come from Google Fonts)
- To make the real thing: blank date-due cards and self-adhesive kraft pockets in the sizes above, Letter paper for the band, a craft knife and tape

## Use

```sh
python3 -m bbkit fetch                                 # download the banner image into assets/
python3 -m bbkit build --config configs/blog.toml      # -> out/blog/
python3 -m bbkit build --config configs/gift.local.toml --out ~/somewhere   # replaces files there
python3 -m bbkit compare old.pdf new.pdf               # page-by-page pixel check
python3 -m unittest                                    # tests
```

Each build writes self-contained HTML (CSS inline, images embedded) and PDFs:

| File | What |
|---|---|
| `cards.html`, `cards.pdf` | library cards, one per page |
| `cards-reversed.html`, `cards-reversed.pdf` | library cards, last card first (feeders that need the order reversed) |
| `cards-TEST.pdf` | same text over fake ruled lines: print on plain paper, hold over a real card against a window |
| `pockets.html`, `pockets.pdf` | pockets, upright (for viewing) |
| `pockets-print.html`, `pockets-print.pdf` | pockets rotated 180° (the pocket's open top must not feed first) |
| `pockets-print-TEST.pdf` | rotated pockets with outline and margin guides, no printer nudge |
| `band.html`, `band.pdf` | band print sheets (Letter): front + side A in one piece, then back and side B |

## Printing

<a href="https://www.flickr.com/photos/tychay/55729697838/"><img src="https://live.staticflickr.com/65535/55729697838_02d1bc3536_z.jpg" alt="Two blank library date-due cards and two kraft pockets on a cutting mat beside a steel ruler" width="640"></a>

- Print at 100% / actual size, no margins, background graphics on. Card and pocket pages use a custom paper size.
- Print the TEST pages on plain paper first and hold them against a real card or pocket. If the text is off, change `nudge_x` and `nudge_y` in the config and rebuild. The values in the repository were tuned on an HP 9120e.
- The cards this was made for look the same on both sides, so each one goes through the printer twice, once per side.
- Some printers put out a stack in the opposite order. Check with two cards before running them all; `cards-reversed.pdf` is for that case.
- Buy spare cards and pockets. The first few will be misprints.

## Editions

An edition config says what personalizes a build:

| Key | Meaning |
|---|---|
| `name` | edition id; default output folder `out/<name>` |
| `library_name` | printed as `<library_name> LIBRARY` on the pockets; empty = a blank `LIBRARY OF ____` line |
| `date_stamp` | stamped on each card in the first empty row after the ban rows; empty = none |
| `nudge_x`, `nudge_y` | printer offset (positive x = right, negative y = up) |
| `handwriting` | optional table, volume id → scanned handwritten line under `assets/` (git-ignored), printed in the name column of the date-stamp row; see `configs/gift.example.toml` |
| `handwriting_reversed` | optional, same shape: used by `cards-reversed` instead of `handwriting` |

### Handwriting images

The kit does not include a tool to cut handwriting out of a scan; make the images in any image editor. Each is one card's line:

- 300 dpi PNG with a transparent background, 10.5 mm tall (124 px)
- the left edge sits on the card's column rule
- the ruled line is 7 mm (83 px) below the top

Put them under `assets/handwriting/` and list them in the `[handwriting]` table of your local config (see `configs/gift.example.toml`).

`configs/blog.toml` is the anonymous edition. For a personal one, copy `configs/gift.example.toml` to `configs/gift.local.toml`: `*.local.toml` is ignored by git, and `tests/test_privacy.py` fails if its name or date appears in a tracked file.

## Make your own set

- **Other books:** edit `data/books.toml`. Every printed book fact is there, and a new `[[volume]]` gets its own card and pocket. The band has two side panels, `band_side = "a"` and `"b"`.
- **Another look:** the layouts are plain CSS in `styles/`.
- **With an AI agent:** `openspec/` holds the specs the kit was built from ([OpenSpec](https://github.com/Fission-AI/OpenSpec)). Point your agent at them before asking for changes.

## Data

All book facts live in `data/books.toml` (see the comments at its top): works (band text and reasons, ban rows) and volumes (one card and one pocket each). Ban rows carry an optional `source` and a `checked` flag for readers; neither is printed. Rows marked `checked = false` come from unverified lists. Corrections with sources are welcome.

Layout measurements (rows, columns, pocket margins, band panel sizes) are in `styles/*.css`, at the top of each file. They were measured on one brand of cards and pockets and one printer: check with the TEST prints before printing on real stock.

## Third-party material

The banner image belongs to Penguin Random House and is not in this repository: `fetch` downloads it from the source listed in `assets.toml`. Quotes are short attributed excerpts.

The photos above are © Terry Chay and are loaded from Flickr; they are not in this repository.

## License

MIT (see `LICENSE`). This covers the code and the data file, not the fetched images, the quoted text or the photos.
