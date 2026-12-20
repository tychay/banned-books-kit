"""Compare two PDFs page by page: rasterize with ImageMagick, report size and RMSE per page."""
import subprocess
import tempfile
from pathlib import Path

DPI = 150


def _pages(pdf: Path, out: Path) -> list[Path]:
    if not pdf.is_file():
        raise RuntimeError(f"no such file: {pdf}")
    r = subprocess.run(["magick", "-density", str(DPI), str(pdf), "-background", "white", "-alpha", "remove",
                        str(out / "p-%03d.png")], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"ImageMagick could not read {pdf}: {r.stderr.strip()[-300:]}")
    return sorted(out.glob("p-*.png"))


def _size(png: Path) -> str:
    return subprocess.run(["magick", "identify", "-format", "%wx%h", str(png)],
                          check=True, capture_output=True, text=True).stdout


def _rmse(a: Path, b: Path) -> float:
    # ImageMagick prints "absolute (normalized)" on stderr and exits 1 when the images differ.
    r = subprocess.run(["magick", "compare", "-metric", "RMSE", str(a), str(b), "null:"],
                       capture_output=True, text=True)
    if r.returncode > 1:
        raise RuntimeError(r.stderr.strip())
    return float(r.stderr.split("(")[1].split(")")[0])


def run(a: Path, b: Path, threshold: float = 0.01) -> bool:
    """Print a report; return True when page counts and sizes match and every page is under threshold."""
    with tempfile.TemporaryDirectory() as ta, tempfile.TemporaryDirectory() as tb:
        pa, pb = _pages(a, Path(ta)), _pages(b, Path(tb))
        ok = len(pa) == len(pb)
        print(f"{a.name}: {len(pa)} pages, {b.name}: {len(pb)} pages")
        for i, (x, y) in enumerate(zip(pa, pb), 1):
            sx, sy = _size(x), _size(y)
            if sx != sy:
                print(f"  page {i}: size {sx} vs {sy}")
                ok = False
                continue
            e = _rmse(x, y)
            flag = "" if e <= threshold else "  <-- over threshold"
            ok = ok and e <= threshold
            print(f"  page {i}: RMSE {e:.5f}{flag}")
    print("OK" if ok else "DIFFERENT")
    return ok
