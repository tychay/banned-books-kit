"""Load and check data/books.toml."""
import tomllib
from pathlib import Path


class DataError(ValueError):
    pass


WORK_FIELDS = ("id", "band_title", "band_by", "band_side", "reasons", "bans")
VOLUME_FIELDS = ("id", "work", "seed", "call", "year", "card_author", "card_title",
                 "pocket_author", "pocket_title", "quotes")
BAND_FIELDS = ("header", "hero", "hero_alt", "back_block", "back_quote", "back_name", "back_title")


def _need(entry: dict, fields, label: str) -> None:
    for f in fields:
        if f not in entry or entry[f] in ("", None):
            raise DataError(f"{label}: missing field '{f}'")


def _check_bans(bans, label: str) -> None:
    for i, row in enumerate(bans):
        _need(row, ("when", "where"), f"{label} ban row {i + 1}")


def check(d: dict) -> dict:
    """Validate a parsed books.toml; return it with each volume's resolved `bans` and `work` filled in."""
    _need(d.get("band", {}), BAND_FIELDS, "[band]")
    works = {}
    for w in d.get("work", []):
        _need(w, WORK_FIELDS, f"work '{w.get('id', '?')}'")
        if w["id"] in works:
            raise DataError(f"work '{w['id']}': duplicate id")
        if w["band_side"] not in ("a", "b"):
            raise DataError(f"work '{w['id']}': band_side must be 'a' or 'b'")
        _check_bans(w["bans"], f"work '{w['id']}'")
        works[w["id"]] = w
    ids, accs = set(), set()
    vols = []
    for v in d.get("volume", []):
        label = f"volume '{v.get('id', '?')}'"
        _need(v, VOLUME_FIELDS, label)
        if v["id"] in ids:
            raise DataError(f"{label}: duplicate id")
        ids.add(v["id"])
        if v["work"] not in works:
            raise DataError(f"{label}: unknown work '{v['work']}'")
        if len(v["call"]) != 2:
            raise DataError(f"{label}: call must be [top, bottom]")
        acc = accession(v)
        if acc in accs:
            raise DataError(f"{label}: duplicate accession number {acc}")
        accs.add(acc)
        for i, q in enumerate(v["quotes"]):
            _need(q, ("text", "by"), f"{label} quote {i + 1}")
        bans = v.get("bans", works[v["work"]]["bans"])
        _check_bans(bans, label)
        vols.append({**v, "bans": bans, "work_entry": works[v["work"]]})
    if not vols:
        raise DataError("no [[volume]] entries")
    return {"band": d["band"], "works": list(works.values()), "volumes": vols}


def accession(v: dict) -> str:
    return f"GN0{v['year']}01"


def load(path: Path) -> dict:
    with open(path, "rb") as f:
        return check(tomllib.load(f))
