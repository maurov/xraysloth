#!/usr/bin/env python
"""Build the HTML documentation locally and optionally open it in a browser.

Run it in the pixi environment ``docs`` (same as Read the Docs)::

    pixi run -e docs build-docs           # build in docs/build/html
    pixi run -e docs build-docs --open    # build, then open it in the browser
    pixi run -e docs build-docs --clean   # rebuild from scratch

It also works with any Python having Sphinx and the extensions of
``docs/source/conf.py`` (e.g. the default environment): ``python docs/build_docs.py``.
"""

import argparse
import importlib.util
import shutil
import subprocess
import sys
import webbrowser
from pathlib import Path

DOCS_DIR: Path = Path(__file__).resolve().parent
SOURCE_DIR: Path = DOCS_DIR / "source"
DEFAULT_OUTDIR: Path = DOCS_DIR / "build" / "html"
REPO_DIR: Path = DOCS_DIR.parent
REQUIRED_MODULES: tuple[str, ...] = ("sphinx", "myst_parser", "sloth")


def missing_modules() -> list[str]:
    """Return the required modules that cannot be imported."""
    return [name for name in REQUIRED_MODULES if importlib.util.find_spec(name) is None]


def build(outdir: Path, *, clean: bool, quiet: bool) -> int:
    """Run sphinx-build (HTML builder) and return its exit code."""
    if clean and outdir.exists():
        shutil.rmtree(outdir)
    doctrees: Path = outdir.parent / "doctrees"
    if clean and doctrees.exists():
        shutil.rmtree(doctrees)
    cmd: list[str] = [
        sys.executable,
        "-m",
        "sphinx",
        "-b",
        "html",
        "-d",
        str(doctrees),
        str(SOURCE_DIR),
        str(outdir),
    ]
    if quiet:
        cmd.append("-q")
    print("[build_docs]", " ".join(cmd), flush=True)
    return subprocess.run(cmd, check=False).returncode


def open_in_browser(index: Path) -> bool:
    """Open the built index page in the default web browser."""
    url: str = index.as_uri()
    print(f"[build_docs] opening {url}", flush=True)
    if not webbrowser.open(url):
        print(f"[build_docs] no browser found: open {url} by hand", file=sys.stderr)
        return False
    return True


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build the sloth HTML documentation locally (Sphinx + MyST)"
    )
    parser.add_argument(
        "--open", action="store_true", help="open the documentation in the browser"
    )
    parser.add_argument(
        "--clean", action="store_true", help="remove the previous build first"
    )
    parser.add_argument(
        "-q", "--quiet", action="store_true", help="only show warnings and errors"
    )
    parser.add_argument(
        "-o",
        "--outdir",
        type=Path,
        default=DEFAULT_OUTDIR,
        help=f"output directory (default: {DEFAULT_OUTDIR.relative_to(REPO_DIR)})",
    )
    args = parser.parse_args()

    missing: list[str] = missing_modules()
    if missing:
        print(
            f"[build_docs] missing modules: {', '.join(missing)}; "
            "run it in the docs environment: pixi run -e docs build-docs",
            file=sys.stderr,
        )
        return 1

    outdir: Path = args.outdir.resolve()
    code: int = build(outdir, clean=args.clean, quiet=args.quiet)
    if code != 0:
        print(f"[build_docs] sphinx-build failed (exit code {code})", file=sys.stderr)
        return code
    index: Path = outdir / "index.html"
    print(f"[build_docs] documentation built: {index}", flush=True)
    if args.open:
        open_in_browser(index)
    return 0


if __name__ == "__main__":
    sys.exit(main())
