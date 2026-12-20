"""HTML -> PDF with headless Chrome. Page size comes from each file's @page rule."""
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

DEFAULT_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def chrome() -> str:
    path = os.environ.get("CHROME") or (DEFAULT_CHROME if Path(DEFAULT_CHROME).exists() else shutil.which("google-chrome"))
    if not path:
        raise RuntimeError("Google Chrome not found: set CHROME to its executable")
    return path


def pdf(html_file: Path, out: Path, query: str = "") -> None:
    """Print html_file (optionally with ?query, e.g. 'guides') to out."""
    url = html_file.resolve().as_uri() + (f"?{query}" if query else "")
    tmp = out.with_name(out.name + ".part")
    with tempfile.TemporaryDirectory() as profile:
        cmd = [chrome(), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
               f"--user-data-dir={profile}", "--virtual-time-budget=10000",
               f"--print-to-pdf={tmp}", url]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if r.returncode != 0 or not tmp.exists() or tmp.stat().st_size == 0:
        tmp.unlink(missing_ok=True)
        raise RuntimeError(f"Chrome failed on {html_file.name}: {r.stderr.strip()[-500:]}")
    tmp.replace(out)
