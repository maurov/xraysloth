#!/usr/bin/env python
"""Helper tasks for the pixi environment (sloth262), run via `pixi run <task>`.

Subcommands:
    devstack-local  install the private checkouts of binder/devstack.local.txt
                    (gitignored) in editable mode, with `pip install --no-deps -e`
    check           checks: pip check, key imports, no PyQt5/PySide6, conda-only
                    packages not replaced from PyPI (and newer builds not installable),
                    CLI tools and their login, headless Chromium of playwright,
                    Chrome of kaleido (plotly static export)
    export-binder   write binder/environment.yml from the `binder` env of pixi.lock
    nbpdf NOTEBOOK [-o PDF]
                    notebook to PDF with the Chrome of kaleido (no playwright): HTML
                    with the `webpdf` template of nbconvert, printed by headless Chrome

Environment variables:
    DEVEL_ROOT  directory containing the local checkouts (default: parent of this repo)
"""

from __future__ import annotations

import argparse
import importlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from importlib.metadata import PackageNotFoundError, distribution
from pathlib import Path

from packaging.version import Version
from pydantic import BaseModel

HERE: Path = Path(__file__).resolve().parent
REPO: Path = HERE.parent
DEVEL_ROOT: Path = Path(os.environ.get("DEVEL_ROOT", REPO.parent))
PIXI: str = os.environ.get("PIXI_EXE") or shutil.which("pixi") or "pixi"
PLATFORM: str = "linux-64"
ENV_NAME: str = "sloth262"

#: conda-forge packages that must never come from PyPI: conda name -> PyPI name
CONDA_ONLY: dict[str, str] = {"wxpython": "wxPython"}
IMPORTS: list[str] = [
    "numpy", "scipy", "matplotlib", "h5py", "silx", "PyMca5", "pyFAI", "PyQt6",
    "wx", "xraylib", "larch", "larixite", "famewoks", "sloth", "jupyterlab", "pydantic",
]  # fmt: skip
UNWANTED: list[str] = ["PyQt5", "PySide6"]
CLI_TOOLS: list[str] = ["git", "gh", "glab", "ruff", "pre-commit"]


class Output(BaseModel):
    """Exit code and output of a command."""

    code: int
    stdout: str
    stderr: str


class Package(BaseModel):
    """A package of the pixi environment, as listed by `pixi list --json`."""

    name: str
    version: str | None = None  #: None for editable path dependencies
    kind: str  #: "conda" or "pypi"


def info(msg: str) -> None:
    print(f"\033[1;34m[pixi_env]\033[0m {msg}", flush=True)


def warn(msg: str) -> None:
    print(f"\033[1;33m[pixi_env]\033[0m {msg}", flush=True)


def run(cmd: list[str], *, capture: bool = False, cwd: Path | None = None) -> Output:
    """Run a command, returning its exit code and (if captured) its output."""
    out = subprocess.run(cmd, text=True, check=False, capture_output=capture, cwd=cwd)
    return Output(code=out.returncode, stdout=out.stdout or "", stderr=out.stderr or "")


# --- devstack-local -------------------------------------------------------------------
def read_devstack(path: Path) -> list[Path]:
    """Return the `-e <path>` entries of a devstack file (relative to DEVEL_ROOT)."""
    paths: list[Path] = []
    for line in path.read_text().splitlines():
        m = re.match(r"^\s*-e\s+(\S+)", line.split("#", 1)[0])
        if m is None:
            continue
        p = DEVEL_ROOT / m.group(1)
        if p.is_dir():
            paths.append(p)
        else:
            warn(f"skipping missing checkout: {p}")
    return paths


def devstack_local() -> int:
    path = HERE / "devstack.local.txt"
    if not path.is_file():
        info(f"no {path.name}: nothing to install")
        return 0
    paths = read_devstack(path)
    if not paths:
        return 0
    info(f"installing editable checkouts from {path.name} (--no-deps)")
    args = [a for p in paths for a in ("-e", str(p))]
    return run([sys.executable, "-m", "pip", "install", "--no-deps", *args]).code


# --- check ----------------------------------------------------------------------------
def pixi_list() -> list[Package]:
    out = run([PIXI, "list", "--json"], capture=True, cwd=REPO)
    return [Package.model_validate(p) for p in json.loads(out.stdout)]


def latest_conda_version(name: str) -> str | None:
    out = run([PIXI, "search", name, "-p", PLATFORM, "--json"], capture=True)
    try:
        builds = json.loads(out.stdout)[PLATFORM]
    except (json.JSONDecodeError, KeyError):
        return None
    versions = [Version(b["version"]) for b in builds if b.get("name", name) == name]
    return str(max(versions)) if versions else None


def check_imports() -> bool:
    ok = True
    for mod in IMPORTS:
        try:
            importlib.import_module(mod)
        except Exception as exc:
            ok = False
            print(f"  FAIL import {mod}: {exc!r}")
    for mod in UNWANTED:
        if importlib.util.find_spec(mod) is not None:
            ok = False
            print(f"  FAIL unwanted Qt binding installed: {mod}")
    print("  imports OK" if ok else "  imports FAILED")
    return ok


def check_conda_only(packages: list[Package]) -> bool:
    ok = True
    for cname, pname in CONDA_ONLY.items():
        kinds = {p.kind: p.version for p in packages if p.name.lower() == cname}
        try:
            installer = (distribution(pname).read_text("INSTALLER") or "").strip()
        except PackageNotFoundError:
            installer = "missing"
        conda_version = kinds.get("conda")
        if conda_version and "pypi" not in kinds and installer in ("", "conda"):
            print(f"  {cname:10s} {conda_version} (conda-forge)")
        else:
            warn(f"{cname}: pixi={kinds or 'none'} INSTALLER={installer!r} (PyPI?)")
            ok = False
            continue
        latest = latest_conda_version(cname)
        if latest is not None and Version(latest) > Version(conda_version):
            warn(
                f"{cname} {latest} is on conda-forge but not installable with the"
                f" rest of the env (try: pixi add '{cname}>={latest}' --no-install)"
            )
    return ok


def check_cli() -> bool:
    ok = True
    for tool in CLI_TOOLS:
        out = run([tool, "--version"], capture=True) if shutil.which(tool) else None
        if out is None or out.code != 0:
            warn(f"missing CLI: {tool}")
            ok = False
        else:
            print(f"  {tool:10s} {(out.stdout or out.stderr).splitlines()[0]}")
    logins = {"gh": "gh auth login", "glab": "glab auth login --hostname <host>"}
    for tool, hint in logins.items():
        if shutil.which(tool) and run([tool, "auth", "status"], capture=True).code:
            warn(f"{tool} not logged in: run '{hint}'")
    return ok


def check_browser() -> bool:
    """Warn when the Chromium expected by playwright is missing or does not start.

    Only warnings: the browser lives outside the env (`~/.cache/ms-playwright`) and is
    needed only by `nbconvert --to webpdf` and other headless rendering.
    """
    if shutil.which("playwright") is None:
        warn("playwright not installed: skipping the Chromium check")
        return True
    out = run(["playwright", "install", "--dry-run", "chromium"], capture=True)
    dirs = [Path(m) for m in re.findall(r"Install location:\s+(\S+)", out.stdout)]
    dirs = [d for d in dirs if "chromium" in d.name]
    if out.code or not dirs:
        warn("cannot get the Chromium location from 'playwright install --dry-run'")
        return True
    missing = [d for d in dirs if not d.is_dir()]
    if missing:
        names = ", ".join(d.name for d in missing)
        warn(f"Chromium for playwright missing ({names}): run 'pixi run browser'")
        warn("  (without it, notebook to PDF: 'pixi run nbpdf NOTEBOOK')")
        return True
    code = (
        "from playwright.sync_api import sync_playwright\n"
        "with sync_playwright() as p:\n"
        "    b = p.chromium.launch(); print(b.version); b.close()\n"
    )
    out = run([sys.executable, "-c", code], capture=True)
    if out.code:
        err = (out.stderr.strip().splitlines() or ["?"])[-1]
        warn(f"Chromium does not start ({err}): system libraries missing? run")
        warn("  'sudo $(pixi run -e default which playwright) install-deps chromium'")
    else:
        print(f"  chromium   {out.stdout.strip()} ({dirs[0].parent})")
    return True


def kaleido_chrome() -> str | None:
    """Chrome used by kaleido: its download, else a system Chrome/Chromium."""
    find = "from choreographer.browsers.chromium import Chromium\n"
    find += "print(Chromium.find_browser(skip_local=False) or '')\n"
    out = run([sys.executable, "-c", find], capture=True)
    return out.stdout.strip() or None


def check_kaleido() -> bool:
    """Warn when kaleido (plotly static export) has no Chrome or cannot render.

    Only warnings: kaleido downloads Chrome outside the env
    (`~/.local/share/choreographer/deps`, found without configuration).
    """
    if importlib.util.find_spec("kaleido") is None:
        warn("kaleido not installed: skipping the plotly export check")
        return True
    path = kaleido_chrome()
    if path is None:
        warn("no Chrome for kaleido: run 'pixi run browser-kaleido'")
        return True
    code = (
        "import plotly.graph_objects as go, plotly.io as pio\n"
        "print(len(pio.to_image(go.Figure(go.Scatter(y=[1, 3, 2])), format='png')))\n"
    )
    out = run([sys.executable, "-c", code], capture=True)
    if out.code:
        err = (out.stderr.strip().splitlines() or ["?"])[-1]
        warn(f"plotly PNG export with kaleido failed ({err}), Chrome: {path}")
    else:
        print(f"  kaleido    PNG export OK, Chrome: {path}")
    return True


def check() -> int:
    status = True
    info("pip check")
    if run([sys.executable, "-m", "pip", "check"]).code:
        warn("pip check reported problems")
        status = False
    info("imports")
    status &= check_imports()
    info(f"conda-only packages: {', '.join(CONDA_ONLY)}")
    status &= check_conda_only(pixi_list())
    info("CLI tools")
    status &= check_cli()
    info("headless Chromium (playwright)")
    status &= check_browser()
    info("Chrome for kaleido (plotly static export)")
    status &= check_kaleido()
    if status:
        info("all checks OK")
    else:
        warn("checks finished with problems")
    return 0 if status else 1


# --- export-binder --------------------------------------------------------------------
BINDER_HEADER: str = """\
# Conda environment for BinderHub (repo2docker): https://github.com/maurov/xraysloth
# GENERATED by `pixi run export-binder` from the `binder` env of pixi.lock: do not edit,
# change pixi.toml instead. Pinned to the versions of pixi.lock (frozen export).
# The local env is managed by pixi (pixi.toml), not by this file.
"""
#: pip options added on top of the pip section: pip fails instead of replacing these
#: conda-forge packages (PyPI has no Linux wheels for wxPython)
PIP_GUARDS: list[str] = [f"--only-binary={p}" for p in CONDA_ONLY.values()]


def export_binder() -> int:
    target = HERE / "environment.yml"
    cmd = [PIXI, "workspace", "export", "conda-environment", "-e", "binder"]
    cmd += ["-n", ENV_NAME, "-p", PLATFORM, "--from-lock-file"]
    out = run(cmd, capture=True, cwd=REPO)
    if out.code:
        sys.stderr.write(out.stderr)
        return out.code
    text = out.stdout
    if "- pip:\n" not in text:
        warn("no pip section in the export")
        return 1
    #: pixi writes git refs as `.git#<sha>`, pip needs `.git@<sha>`
    text = re.sub(r"(git\+\S+?\.git)#([0-9a-f]{7,40})\b", r"\1@\2", text)
    guards = "".join(f"  - {g}\n" for g in PIP_GUARDS)
    text = text.replace("- pip:\n", f"- pip:\n{guards}", 1)
    target.write_text(BINDER_HEADER + text)
    info(f"wrote {target.relative_to(REPO)}")
    return 0


# --- nbpdf ----------------------------------------------------------------------------
#: time given to the page scripts (MathJax, widgets) before printing, in milliseconds
NBPDF_JS_BUDGET: int = 10000


def nbpdf(notebook: Path, output: Path | None) -> int:
    """Notebook to PDF with kaleido's Chrome, instead of playwright's Chromium."""
    chrome = kaleido_chrome()
    if chrome is None:
        warn("no Chrome for kaleido: run 'pixi run browser-kaleido'")
        return 1
    #: pixi runs tasks in the workspace root: relative paths are from the caller's cwd
    cwd = Path(os.environ.get("INIT_CWD", Path.cwd()))
    notebook = cwd / notebook
    output = cwd / (output or notebook.with_suffix(".pdf"))
    with tempfile.TemporaryDirectory() as tmp:
        cmd = [sys.executable, "-m", "jupyter", "nbconvert", "--to", "html"]
        cmd += ["--template", "webpdf", "--output-dir", tmp, "--output", "nb"]
        if run([*cmd, str(notebook)]).code:
            return 1
        cmd = [chrome, "--headless", "--no-pdf-header-footer"]
        cmd += [f"--virtual-time-budget={NBPDF_JS_BUDGET}", f"--print-to-pdf={output}"]
        out = run([*cmd, (Path(tmp) / "nb.html").as_uri()], capture=True)
    if out.code or not output.is_file():
        sys.stderr.write(out.stderr)
        warn(f"Chrome failed to print {notebook}")
        return 1
    info(f"wrote {output}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Helper tasks for the pixi env")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("devstack-local")
    sub.add_parser("check")
    sub.add_parser("export-binder")
    pdf = sub.add_parser("nbpdf", help="notebook to PDF with the Chrome of kaleido")
    pdf.add_argument("notebook", type=Path)
    pdf.add_argument("-o", "--output", type=Path, help="default: NOTEBOOK.pdf")
    args = parser.parse_args()
    cmd = args.command
    if cmd == "nbpdf":
        return nbpdf(args.notebook, args.output)
    if cmd == "devstack-local":
        return devstack_local()
    if cmd == "check":
        return check()
    return export_binder()


if __name__ == "__main__":
    sys.exit(main())
