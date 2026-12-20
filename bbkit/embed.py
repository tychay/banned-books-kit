"""Make generated HTML self-contained: images as data: URIs."""
import base64
import mimetypes
from pathlib import Path

from . import ROOT

ASSETS = ROOT / "assets"


class MissingAsset(FileNotFoundError):
    pass


def data_uri(name: str, assets: Path = ASSETS) -> str:
    path = assets / name
    if not path.is_file():
        raise MissingAsset(f"missing asset {path}: run `python3 -m bbkit fetch` first")
    mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"
