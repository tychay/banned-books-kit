"""Belly band for the book stack: print sheets (Letter).

Panel order around the stack: front (top) -> side A -> back (bottom) -> side B. Geometry lives in
styles/band.css (:root); the sheet layout (cut lines, fold ticks, labels) in styles/band-sheet.css.
"""
import html
import re

from . import ROOT
from .embed import ASSETS, data_uri

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">'
         '<link href="https://fonts.googleapis.com/css2?family=Archivo+Black&family=Special+Elite'
         '&family=Courier+Prime:wght@400;700&family=Jost:wght@700;800'
         '&family=Playfair+Display:wght@800&display=block" rel="stylesheet">')
REDACT = re.compile(r"\[█([0-9.]+in)\]")


def esc(s):
    return html.escape(s, quote=False)


def book(w):
    items = "".join(f"<li>{esc(i)}</li>" for i in w["reasons"])
    return (f'<div class="book"><h3>{esc(w["band_title"])}<span>{esc(w["band_by"])}</span></h3>'
            f"<ul>{items}</ul></div>")


def redacted(text):
    out, pos = "", 0
    for m in REDACT.finditer(text):
        out += esc(text[pos:m.start()]) + f'<span class="red" style="width:{m.group(1)}"></span>'
        pos = m.end()
    return out + esc(text[pos:])


def panels(data, hero_src):
    b = data["band"]
    hdr = f'<div class="hdr">{esc(b["header"])}</div>'

    def side(cls):
        books = "".join(book(w) for w in data["works"] if w["band_side"] == cls)
        return f'<div class="panel sd side {cls}"><div class="view">{hdr}{books}</div></div>'

    front = ('<div class="panel fb front"><div class="hero"><div>'
             f'<img src="{hero_src}" alt="{html.escape(b["hero_alt"])}">'
             '</div></div></div>')
    back = ('<div class="panel fb back">'
            f'<div class="blk">{esc(b["back_block"])}</div>'
            f'<div class="quote">{redacted(b["back_quote"])}</div>'
            f'<div class="bubble"><b>{esc(b["back_name"])}</b><i>{"<br>".join(esc(x) for x in b["back_title"])}</i></div>'
            '</div>')
    return {"front": front, "a": side("a"), "back": back, "b": side("b")}


def cut(label, panels_html, ticks=()):
    t = "".join(f'<div class="tk" style="left:{x}in"></div>' for x in ticks)
    return f'<div class="cut">{panels_html}{t}<div class="lbl">{label}</div></div>'


def sheet(p):
    # page 1 (landscape): front + side A in one piece, creased between them (no seam to tape)
    p1 = ('<div class="page land">' +
          cut("FRONT (top, 6.05 in) + SIDE A (4.55 in): one piece, crease at the tick, then wrap A down the stack",
              p["front"] + p["a"], ticks=(6.05,)) + "</div>")
    # page 2: back exact; side B carries the slack as two tuck tabs
    p2 = ('<div class="page">' +
          cut("BACK (bottom of stack) 7.25 x 4.9 in", p["back"]) +
          cut("SIDE B 4.55 in + 0.6 in tuck tabs each end: tabs go inside, under the front and back edges",
              p["b"], ticks=(0.6, 0.6 + 4.55)) + "</div>")
    return p1 + p2


def page(data, edition, assets=ASSETS):
    styles = ROOT / "styles"
    css = (styles / "band.css").read_text(encoding="utf-8")
    sheet_css = (styles / "band-sheet.css").read_text(encoding="utf-8")
    body = sheet(panels(data, data_uri(data["band"]["hero"], assets)))
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Banned books band (print)</title>{FONTS}'
            f"<style>{css}</style><style>{sheet_css}</style></head><body>{body}</body></html>")
