"""Build one edition: HTML files, then PDFs."""
from pathlib import Path

from . import ROOT, band, cards, pockets, render
from .data import load as load_data
from .embed import ASSETS

# (html file, [(pdf file, query)]) in build order
PDFS = {
    "cards.html": [("cards.pdf", ""), ("cards-TEST.pdf", "guides")],
    "cards-reversed.html": [("cards-reversed.pdf", "")],
    "pockets.html": [("pockets.pdf", "")],
    "pockets-print.html": [("pockets-print.pdf", ""), ("pockets-print-TEST.pdf", "guides")],
    "band.html": [("band.pdf", "")],
}


def html_files(data: dict, edition: dict, assets: Path = ASSETS) -> dict[str, str]:
    """All HTML of an edition, built in memory first so a missing asset stops before anything is written."""
    return {
        "cards.html": cards.page(data, edition, assets),
        "cards-reversed.html": cards.page(data, edition, assets, reverse=True),
        "pockets.html": pockets.page(data, edition, rot=False),
        "pockets-print.html": pockets.page(data, edition, rot=True),
        "band.html": band.page(data, edition, assets),
    }


def run(edition: dict, out: Path | None = None, pdf: bool = True,
        data_file: Path = ROOT / "data" / "books.toml", assets: Path = ASSETS) -> Path:
    out = out or ROOT / "out" / edition["name"]
    files = html_files(load_data(data_file), edition, assets)
    out.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (out / name).write_text(text, encoding="utf-8")
        print(f"wrote {out / name}")
    if pdf:
        for name, targets in PDFS.items():
            for target, query in targets:
                render.pdf(out / name, out / target, query)
                print(f"wrote {out / target}")
    return out
