"""Library cards: text-only overlay for store-bought date-due cards (82 x 127 mm).

One absolutely positioned line per field; ban row N (from 1) sits at row1-y + (N-1) * row-h. The date stamp,
if the edition has one, goes in the first empty row after the ban rows, the BANNED stamp on top of the rows.
"""
import html
from string import Template

from . import ROOT
from .data import accession

TITLE = "Banned books: text-only overlay for store-bought date-due cards (82 x 127 mm)"
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Special+Elite&family=Courier+Prime'
         '&family=Black+Ops+One&family=Barlow+Condensed:wght@600&display=block" rel="stylesheet">')
GUIDES_JS = ("<script>if (location.search.includes('guides')) document.documentElement.classList.add('g'), "
             "addEventListener('DOMContentLoaded', () => document.body.classList.add('guides'));</script>")


def row_top(i):
    """CSS top of ban row i (0-based)."""
    if i == 0:
        return "var(--row1-y)"
    if i == 1:
        return "calc(var(--row1-y) + var(--row-h))"
    return f"calc(var(--row1-y) + {i} * var(--row-h))"


def t(cls, pos, text):
    return f'  <div class="t{(" " + cls) if cls else ""}" style="{pos}">{html.escape(text, quote=False)}</div>'


def card(v, edition):
    lines = [
        '<div class="card">',
        t("tiny", "left:var(--col1-x);top:var(--callno-y)", f"CALL NO. {v['call'][0]} {v['call'][1]}"),
        t("tiny", "right:6mm;top:var(--callno-y)", f"ACC. NO. {accession(v)}"),
        t("", "left:var(--field-x);top:var(--author-y)", v["card_author"]),
        t("", "left:var(--field-x);top:var(--title-y)", v["card_title"]),
    ]
    for i, row in enumerate(v["bans"]):
        lines.append(t("small", f"left:var(--col1-x);top:{row_top(i)}", row["when"]))
        lines.append(t("small narrow", f"left:var(--col2-x);top:{row_top(i)}", row["where"]))
    if edition["date_stamp"]:
        lines.append(f'  <div class="datestamp" style="--r:{len(v["bans"])}">'
                     f'{html.escape(edition["date_stamp"], quote=False)}</div>')
    lines.append('  <div class="stamp">BANNED</div>')
    lines.append("</div>")
    return "\n".join(lines)


def page(data, edition):
    css = Template((ROOT / "styles" / "cards.css").read_text(encoding="utf-8")).substitute(
        nudge_x=edition["nudge_x"], nudge_y=edition["nudge_y"])
    head = ('<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
            f"<title>{TITLE}</title>\n{FONTS}\n<style>\n{css}</style>\n{GUIDES_JS}\n</head>\n<body>\n"
            "<!-- row N baseline = row1-y + (N-1) * row-h -->\n\n")
    return head + "\n\n".join(card(v, edition) for v in data["volumes"]) + "\n\n</body>\n</html>\n"
