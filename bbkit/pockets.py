"""Card pockets: typed call number, author and title, a quote, and the library marker.

Ported from the original pockets-gen.py: same functions, seeds and call order, so the same data and
edition give the same markup. The typewriter wobble is random but seeded per volume.
"""
import html
import random
from string import Template

from . import ROOT

FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Special+Elite&family=Stardos+Stencil:wght@700'
         '&family=Source+Serif+4:wght@400;600&family=Jost:wght@700&display=block" rel="stylesheet">')
GUIDES_JS = ("<script>if(location.search.includes('guides'))addEventListener('DOMContentLoaded',"
             "()=>document.body.classList.add('guides'))</script>")


def line(text, rng, wiggle=.6):
    """one typed line, every character (spaces too) on the same monospace grid, so indents are real spaces"""
    out = ""
    for ch in text:
        dy = rng.uniform(-.25, .25) * wiggle; dx = rng.uniform(-.04, .12) * wiggle; op = rng.uniform(.82, 1)
        out += f'<i style="top:{dy:.2f}pt;margin-right:{dx:.2f}pt;opacity:{op:.2f}">{html.escape(ch)}</i>'
    return out


def library_line(edition):
    name = edition["library_name"]
    return f"{html.escape(name)} LIBRARY" if name else 'LIBRARY OF <span class="blank"></span>'


def pocket(v, edition):
    rng = random.Random(v["seed"])
    head = f'''<div class="year">GN0{v["year"]}01</div>
<div class="tw"><div class="ln">{line(v["call"][0], rng)}</div><div class="ln">{line("     " + v["pocket_author"], rng)}</div><div class="ln">{line("      " + v["pocket_title"], rng)}</div></div>'''
    qs = "".join(f'<p class="q">“{html.escape(q["text"])}”<span class="by">—{html.escape(q["by"])}</span></p>'
                 for q in v["quotes"])
    return f'''<section class="pocket">{head}<div class="quote">{qs}</div>
<div class="lib"><div class="l1">{library_line(edition)}</div><div class="l2">BANNED BOOKS</div></div></section>'''


def page(data, edition, rot=False):
    css = Template((ROOT / "styles" / "pockets.css").read_text(encoding="utf-8")).substitute(
        nudge_x=edition["nudge_x"], nudge_y=edition["nudge_y"])
    title = "Banned books: pocket text DRAFT 4" + (" (named)" if edition["library_name"] else " (blank library name)")
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{title}</title>\n{FONTS}\n<style>\n'
            + css + "</style>" + GUIDES_JS + "</head><body" + (' class="rot"' if rot else "") + ">\n"
            + "\n".join(pocket(v, edition) for v in data["volumes"]) + "\n</body></html>\n")
