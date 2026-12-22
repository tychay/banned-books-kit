import os
import tempfile
import unittest
from pathlib import Path

from bbkit import ROOT, band, build, cards, config, pockets
from bbkit.data import load
from bbkit.embed import MissingAsset

DATA = load(ROOT / "data" / "books.toml")
BLOG = config.load(ROOT / "configs" / "blog.toml")
GIFT = {**BLOG, "name": "gift", "library_name": "JANE DOE", "date_stamp": "JAN 1 2027"}


def fake_assets(tmp: Path) -> Path:
    (tmp / "prh-read-banned-books-hero.jpg").write_bytes(b"\xff\xd8\xff\xd9")
    return tmp


class EditionTest(unittest.TestCase):
    def test_blog_is_anonymous(self):
        c, p = cards.page(DATA, BLOG), pockets.page(DATA, BLOG)
        self.assertNotIn('class="datestamp"', c.split("</style>")[1])
        self.assertEqual(c.count('<div class="stamp"'), 5)
        self.assertEqual(c.count('<div class="stamp" style="--stamp-y:'), 1)  # Persepolis moved up
        self.assertEqual(p.count('LIBRARY OF <span class="blank"></span>'), 5)
        self.assertNotIn("JANE DOE", c + p)

    def test_gift_personalized(self):
        c, p = cards.page(DATA, GIFT), pockets.page(DATA, GIFT)
        self.assertEqual(p.count("JANE DOE LIBRARY"), 5)
        self.assertEqual(c.count(">JAN 1 2027</div>"), 5)
        # date stamp in the first empty row: Anne Frank has 10 rows
        self.assertIn('<div class="datestamp" style="--r:10">', c)

    def test_handwriting(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "hw.png").write_bytes(b"\x89PNG")
            c = cards.page(DATA, {**GIFT, "handwriting": {"black-hole": "hw.png"}}, Path(tmp))
            self.assertEqual(c.count('<img class="hw"'), 1)
            self.assertIn('<img class="hw" style="--r:2" src="data:image/png;base64,', c)
            (Path(tmp) / "raw.gif").write_bytes(b"GIF8")
            both = {**GIFT, "handwriting": {"black-hole": "hw.png"}, "handwriting_reversed": {"black-hole": "raw.gif"}}
            self.assertIn("image/png", cards.page(DATA, both, Path(tmp)))
            self.assertNotIn("image/png", cards.page(DATA, both, Path(tmp), reverse=True))
            self.assertIn("image/gif", cards.page(DATA, both, Path(tmp), reverse=True))
            with self.assertRaisesRegex(ValueError, "no volume maus-3"):
                cards.page(DATA, {**GIFT, "handwriting": {"maus-3": "hw.png"}}, Path(tmp))
            with self.assertRaises(MissingAsset):
                cards.page(DATA, {**GIFT, "handwriting": {"maus-1": "none.png"}}, Path(tmp))
        self.assertNotIn('class="hw"', cards.page(DATA, BLOG))

    def test_cards_reversed(self):
        fwd, rev = cards.page(DATA, BLOG), cards.page(DATA, BLOG, reverse=True)
        order = lambda html: [t for t in ("Maus I<", "Maus II<", "Persepolis<", "Black Hole<", "Anne Frank's Diary<") if t in html]
        pos = lambda html: sorted(order(html), key=html.index)
        self.assertEqual(pos(rev), pos(fwd)[::-1])

    def test_row_positions(self):
        self.assertEqual(cards.row_top(0), "var(--row1-y)")
        self.assertEqual(cards.row_top(1), "calc(var(--row1-y) + var(--row-h))")
        self.assertEqual(cards.row_top(6), "calc(var(--row1-y) + 6 * var(--row-h))")

    def test_sources_never_printed(self):
        with tempfile.TemporaryDirectory() as tmp:
            html = build.html_files(DATA, GIFT, fake_assets(Path(tmp)))
        out = "".join(html.values())
        for w in DATA["works"]:
            for row in w["bans"]:
                if row.get("source"):
                    self.assertNotIn(row["source"], out)

    def test_self_contained(self):
        with tempfile.TemporaryDirectory() as tmp:
            html = band.page(DATA, BLOG, fake_assets(Path(tmp)))
        self.assertIn('src="data:image/jpeg;base64,', html)
        self.assertNotIn('rel="stylesheet" href="', html.replace('href="https://fonts.googleapis.com', ""))

    def test_missing_asset_writes_nothing(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            with self.assertRaisesRegex(MissingAsset, "fetch"):
                build.run(BLOG, out, pdf=False, assets=Path(tmp) / "none")
            self.assertFalse(out.exists())

    def test_redaction_bars(self):
        self.assertEqual(band.redacted("a [█1.5in] b"), 'a <span class="red" style="width:1.5in"></span> b')

    @unittest.skipUnless(os.environ.get("BBKIT_REF"), "set BBKIT_REF to the original pockets-gen.py output folder")
    def test_pockets_match_original(self):
        """BBKIT_REF holds pockets.html and pockets-print.html made by the original script ("named"),
        and BBKIT_REF_CONFIG the matching local edition config."""
        ref = Path(os.environ["BBKIT_REF"])
        ed = config.load(Path(os.environ["BBKIT_REF_CONFIG"]))
        self.assertEqual(pockets.page(DATA, ed, rot=False), (ref / "pockets.html").read_text(encoding="utf-8"))
        self.assertEqual(pockets.page(DATA, ed, rot=True), (ref / "pockets-print.html").read_text(encoding="utf-8"))
        self.assertEqual(pockets.page(DATA, BLOG, rot=False), (ref / "pockets-blank.html").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
