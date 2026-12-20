"""Download third-party images listed in assets.toml and normalize them with ImageMagick."""
import subprocess
import tempfile
import tomllib
from pathlib import Path

from . import ROOT
from .embed import ASSETS

NORMALIZE = ["-strip", "-colorspace", "sRGB", "-quality", "92"]


def run(force: bool = False, listing: Path = ROOT / "assets.toml", assets: Path = ASSETS) -> list[str]:
    with open(listing, "rb") as f:
        items = tomllib.load(f).get("asset", [])
    assets.mkdir(exist_ok=True)
    done = []
    for a in items:
        target = assets / a["file"]
        if target.exists() and not force:
            print(f"have {target.name}")
            continue
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / "download"
            r = subprocess.run(["curl", "-fsSL", "--retry", "2", "-o", str(raw), a["url"]],
                               capture_output=True, text=True)
            if r.returncode != 0:
                raise RuntimeError(f"download failed: {a['url']}: {r.stderr.strip()}")
            part = Path(tmp) / ("out" + target.suffix)
            r = subprocess.run(["magick", str(raw), *NORMALIZE, str(part)], capture_output=True, text=True)
            if r.returncode != 0:
                raise RuntimeError(f"ImageMagick failed on {a['url']}: {r.stderr.strip()}")
            part.replace(target)
        print(f"fetched {target.name}")
        done.append(a["file"])
    return done
