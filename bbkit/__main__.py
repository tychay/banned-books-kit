"""python3 -m bbkit {build,fetch,compare}"""
import argparse
import sys
from pathlib import Path

from . import build, compare, config, fetch
from .data import DataError
from .embed import MissingAsset


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="bbkit", description="Banned-books gift kit: cards, pockets, band.")
    sub = p.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build", help="build one edition (HTML + PDF)")
    b.add_argument("--config", required=True, type=Path, help="edition config, e.g. configs/blog.toml")
    b.add_argument("--out", type=Path, help="output folder (default out/<name>); existing files are replaced")
    b.add_argument("--no-pdf", action="store_true", help="write HTML only")
    f = sub.add_parser("fetch", help="download third-party images into assets/")
    f.add_argument("--force", action="store_true", help="download again even if present")
    c = sub.add_parser("compare", help="compare two PDFs page by page")
    c.add_argument("a", type=Path)
    c.add_argument("b", type=Path)
    c.add_argument("--threshold", type=float, default=0.01, help="max normalized RMSE per page (default 0.01)")
    args = p.parse_args(argv)
    try:
        if args.cmd == "build":
            build.run(config.load(args.config), args.out, pdf=not args.no_pdf)
        elif args.cmd == "fetch":
            fetch.run(args.force)
        else:
            return 0 if compare.run(args.a, args.b, args.threshold) else 1
    except (DataError, MissingAsset, RuntimeError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
