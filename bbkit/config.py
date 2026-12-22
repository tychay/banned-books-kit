"""Edition configs: what personalizes a build."""
import tomllib
from pathlib import Path

DEFAULTS = {"library_name": "", "date_stamp": "", "nudge_x": "2.5mm", "nudge_y": "-1mm", "handwriting": {}, "handwriting_reversed": {}}


def load(path: Path) -> dict:
    with open(path, "rb") as f:
        c = {**DEFAULTS, **tomllib.load(f)}
    if not c.get("name"):
        raise ValueError(f"{path}: missing 'name'")
    return c
