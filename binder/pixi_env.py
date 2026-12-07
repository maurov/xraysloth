#!/usr/bin/env python
"""Helper tasks for the pixi environment (sloth262), run via `pixi run <task>`.

Subcommands:
    devstack-local  install the private checkouts of binder/devstack.local.txt
                    (gitignored) in editable mode, with `pip install --no-deps -e`
    check           checks: pip check, key imports, no PyQt5/PySide6, conda-only
                    packages not replaced from PyPI (and newer builds not installable),
                    CLI tools and their login
    export-binder   write binder/environment.yml from the `binder` env of pixi.lock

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


def main() -> int:
    parser = argparse.ArgumentParser(description="Helper tasks for the pixi env")
    parser.add_argument("command", choices=["devstack-local", "check", "export-binder"])
    cmd = parser.parse_args().command
    if cmd == "devstack-local":
        return devstack_local()
    if cmd == "check":
        return check()
    return export_binder()


if __name__ == "__main__":
    sys.exit(main())
