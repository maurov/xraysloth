# CLAUDE.md — xraysloth

xraysloth is a **public** GitHub repository. Keep tracked files (code, docs, this file,
commit messages) free of details about private projects; private context lives in
`CLAUDE.local.md` (gitignored, loaded automatically when present).

## What this repository is today

Sloth is Mauro's old repository of codes and ideas. Most of it has since been propagated
to other projects, among them the public **xraylarch** (XAS analysis; received sloth's
io/math/rixs code), **larixite** (crystal structures and clusters for XAS: CIF, FDMNES
inputs) and **famewoks** (BM16/BM30 workflows, BLISS → Larch), plus some private ones
(see `CLAUDE.local.md`). The old `sloth/gui/daxs` lives on as the separate daxs project.

Nowadays sloth is used for:

1. creating the personal Python development environment (`binder/`, env `sloth262`),
   see "Development environment" below;
2. a few functions imported by beamline notebooks for BM16 (spectrometer alignment);
3. keeping the old work on raytracing spectrometers in Rowland circle geometry.

## Refactoring plan (proposed 2026-10-02, not started)

Goal: split sloth into three clearly separated things:

1. **`binder/`** — the development environment as the main product of the repo. The folder
   name stays `binder/`: BinderHub (repo2docker) only reads `binder/`, `.binder/` or the repo
   root, and ignores root files when `binder/` exists.
2. **`sloth` library** — small, tested, containing only what is unique and still used:
   crystal/Bragg math, X-ray line data, Rowland geometry, the BM16 spectrometer model,
   peak fitting used for spectrometer alignment.
3. **`archive/`** — raytracing (SHADOW3/ShadowOui) and old examples, not packaged/linted.

### Findings that motivate it

- No other package depends on sloth; its only users are BM16 beamline notebooks.
- Imports still used by current notebooks, and where they should come from:

  | sloth import | target |
  |---|---|
  | `sloth.io.datasource_spech5.DataSourceSpecH5` | `larch.io.specfile_reader.DataSourceSpecH5` (larch lacks `get_curves/get_mrg/get_stack/view`) |
  | `sloth.utils.arrays.merge_arrays_1d` | `larch.io.mergegroups.merge_arrays_1d` |
  | `sloth.utils.strings.str2rng` | `larch.io.str2rng` |
  | `sloth.utils.strings.natural_keys` | `larch.io.specfile_reader.natural_keys` |
  | `sloth.collects.datagroup_rixs.RixsDataPlotter` | `larch.plot.plot_rixsdata.RixsDataPlotter` (same methods) |
  | `sloth.fit.peakfit_silx.fit_splitpvoigt` | keep → `sloth.fit.peaks` |
  | `sloth.utils.bragg` (`SI_ALAT, GE_ALAT, d_cubic, kev2ang, ang2kev, findhkl, get_dspacing`) | keep → `sloth.crystals` |
  | `sloth.utils.xdata` (`fluo_width, xray_line, xray_edge, find_line, get_element`) | keep → `sloth.xdata` |
  | `sloth.inst.rowland.RcHoriz` | keep → `sloth.rowland.geometry` |
  | `sloth.inst.spectro14` (`show_spectro_overview, rotation_matrix`) | keep → `sloth.bm16.spectro14` |
  | `sloth.utils.matplotlib.get_colors` | tiny helper or palettable |

- Already moved elsewhere (drop from sloth):
  `io/*`, `math/*`, `groups/*` → xraylarch; `collects/*` (deprecated);
  `workflows/bliss2larch_fluo.py` → famewoks `bliss2larch.py`;
  `calculators/fdmnes.py`, `io/cif_reader.py` → larixite;
  `gui/*` → daxs. Check `io/canb.py` before dropping.
- `sloth/raytracing` uses only SHADOW3 (`import Shadow`) and ShadowOui/PyQt4; nothing uses
  shadow4 even though `binder/requirements-oasys.txt` installs it.

### Target layout

```
xraysloth/
├── pixi.toml, pixi.lock    # the dev environment sloth262 (done 2026-12-07, see below)
├── binder/                 # stays here for BinderHub (repo2docker)
│   ├── environment.yml     # generated from pixi.lock; + apt.txt, postBuild (BinderHub)
│   ├── pixi_env.py         # pixi tasks: check, devstack-local, export-binder
│   └── requirements-{oasys,xrt}.txt  # not in the env (raytracing → archive?)
├── src/sloth/
│   ├── __init__.py         # version only (drop NullClass, __pkgs__)
│   ├── crystals.py         # ← utils/bragg
│   ├── xdata.py            # ← utils/xdata (xraydb only; drop xraylib/PyMca/GUI imports)
│   ├── rowland/geometry.py # ← inst/rowland (rotations via numpy or larch.math.transformations)
│   ├── rowland/dthetaxz.py # ← inst/dthetaxz + dthetaxz_plot
│   ├── bm16/spectro14.py   # ← inst/spectro14
│   ├── fit/peaks.py        # ← fit/peakfit_silx (+ peakfit_lmfit if still used)
│   └── _compat.py          # temporary re-exports (step 4)
├── tests/                  # crystals, xdata, rowland, spectro14 with known values
├── archive/                # raytracing/, examples/, macros/, data/ — not packaged
├── notebooks/  docs/
└── pyproject.toml          # deps: numpy, scipy, matplotlib, xraydb, silx (no pymca/xraylib)
```

### Migration steps

1. Tag current state `v25.1-legacy` (archived notebooks pin to it).
2. ~~Reorganize `binder/` in place~~ — done 2026-11-20, moved to pixi 2026-12-07, see
   "Development environment".
3. Restructure to `src/` layout with the kept modules; remove PyQt4/xraylib/PyMca
   dependencies from them; add real tests.
4. Add compatibility shims for one release (`sloth.io.datasource_spech5`,
   `sloth.utils.{strings,arrays,bragg,xdata}`, `sloth.inst.*`, `sloth.fit.peakfit_silx`)
   re-exporting from larch / new locations with a `DeprecationWarning`.
5. Update imports in the current beamline notebooks (scriptable from the table above);
   archived notebooks stay on the legacy tag. Paths are in `CLAUDE.local.md`.
6. Drop shims and dead modules, move raytracing to `archive/`, release `26.x`.

### Open decisions (ask Mauro before starting)

1. Raytracing: archive in-repo (recommended), legacy tag only, or port to shadow4 as its own project?
2. ~~Environment scope~~ — decided 2026-11-20: one main dev env (this one) + a minimal
   env per project (the production env), see "Development environment".
3. Upstream `fit_splitpvoigt` and Bragg/crystal math to xraylarch instead of keeping them?
4. Keep the name `sloth` for the library, or rename it (e.g. `rowland`, `bm16spectro`) and
   keep "sloth" for the environment?

## State before the refactoring (done 2026-10-02)

Commits `7ec8ca1`..`4c93389`: CI moved to GitHub Actions, RTD/Sphinx modernized, packaging
fixed (`GPL-3.0-or-later`), Python 2 leftovers removed, f-strings, raw strings for LaTeX,
undefined names fixed, `utils/xafsplots.py` and scipy.weave code removed.

Known remaining issues: 7 modules fail to import (`io.rixs_aps_gsecars`,
`raytracing.{shadow_spectro1,shadowoui_plotter,shadowoui_screens,shadowoui_spectro1}`,
`utils.ipylarch`, `utils.jupyter`); the test suite is a single version test;
`sloth/examples` is a symlink to `examples/`.

## Development environment (agreed 2026-11-20, moved to pixi 2026-12-07)

- `pixi.toml` (repo root) holds the **main development environment for X-ray
  spectroscopy**, workspace/env name `sloth262` (Python 3.12, conda-forge only,
  `linux-64`). It is a superset used for development. `pixi.lock` is committed.
- Each project keeps its **own minimal environment**, which is the one used in production;
  the main env does not replace or extend them.
- Tracked files must not list the side projects: describe packages by purpose, not by
  which project uses them.
- **pixi is the only environment manager** (no mamba/conda commands, no `make_env.sh`).
  Scope: environment only; sloth itself is still built with setuptools.
- **Environments are detached** (decided 2026-12-21): they live in a common user-wide
  location, not in the repository directory: `~/local/pixi/envs/` (like conda's envs
  folder, and not inside the package cache, so `pixi clean cache` or deleting
  `~/.cache/rattler` does not remove them). Set once per machine in the user config
  (`pixi config set --global detached-environments ~/local/pixi/envs` →
  `~/.pixi/config.toml`); pixi then installs to
  `~/local/pixi/envs/sloth262-<hash>/envs/<env>` and makes `.pixi/envs` a symlink to it.
  Nothing in the manifest or tasks may assume envs under `.pixi/envs`.
- Manifest layout:
  - `[dependencies]` — conda-forge packages: numeric stack, Qt via **PyQt6 only** (use the
    `*-base` packages: silx-base, pyfai-base, qtconsole-base, matplotlib-base, so that no
    PyQt5/PySide6 gets in), wxPython, and the CLIs `git`, `gh` (GitHub), `glab` (GitLab).
  - `[pypi-dependencies]` — PyPI packages grouped by purpose (dev, doc, jupyter, nexus,
    larch, ewoks, projects). pixi resolves them against the conda packages, so a conda
    package is never replaced from PyPI. A conda package without PyPI metadata gets
    installed twice when a PyPI package requires it: take it from PyPI only (xraylib).
  - **wxPython: the newest compatible build from conda-forge, never from PyPI.**
    `pixi update` takes the newest compatible build; `pixi run check` fails if it comes
    from PyPI and warns when a newer conda-forge version is not installable (e.g. wxpython
    and pyqt6 need the same `sip` minor).
  - feature `devstack` — public local checkouts (`../xraylarch`, `../larixite`,
    `../famewoks`, this repo) as editable path dependencies (with their dependencies).
  - feature `git` — the same packages from git, for BinderHub.
  - environments: `default` = stack + `devstack` (the local sloth262), `binder` = stack +
    `git`.
  - feature `lib` — the sloth library alone (minimal conda stack + sloth editable);
    environments `test-py312|313|314` (`no-default-feature`) run `test-lib` in CI
    (GitHub Actions, `setup-pixi` with `frozen: true`: `--locked` fails without the
    sibling checkouts).
  - feature `docs` — Sphinx + extensions of `docs/source/conf.py`; environment `docs`
    (`lib` + `docs`), task `docs-html [outdir]`. Read the Docs installs pixi in
    `create_environment` and builds with `--frozen` (`.readthedocs.yaml`).
- Private checkouts: `binder/devstack.local.txt` (gitignored, `-e ./path` relative to the
  parent of this repo, `DEVEL_ROOT`), installed by `pixi run devstack-local` with
  `pip install --no-deps -e` (some pin xraylarch/larixite to git refs that would replace
  the checkouts; their dependencies must be in the manifest). pixi keeps them on
  `pixi install`/`update` (checked 2026-12-07); rerun after `pixi clean`.
- BinderHub: `binder/environment.yml` is **generated** (`pixi run export-binder`, frozen
  from the `binder` env of `pixi.lock`, git refs rewritten to `@<sha>`, plus
  `--only-binary=wxPython` in the pip section): regenerate and commit it after each
  `pixi update`; never edit it by hand.
- Tasks: `pixi run check` (`pip check`, key imports, no PyQt5/PySide6, conda-only
  packages, CLI versions, hint when `gh`/`glab` are not logged in; authentication is
  never stored in the repo; warning when playwright's Chromium is missing or does not
  start), `devstack-local`, `browser` (`playwright install chromium` to
  `~/.cache/ms-playwright`: not on conda-forge, outside the env, rerun after a
  playwright update; not in Binder), `browser-kaleido` (`kaleido_get_chrome` to
  `~/.local/share/choreographer/deps`, found by kaleido without configuration; check
  renders a plotly PNG), `nbpdf NOTEBOOK [-o PDF]` (nbconvert `webpdf` template printed
  by kaleido's Chrome, no playwright: for WSL Ubuntu 20.04, where playwright 1.66 has no
  Chromium), `export-binder`, `kernel` (Jupyter kernel
  `sloth262`), `lint`, `test`, `dist`; `test-lib` in the `test-py3XX` envs; `docs-html [outdir]` (Read the Docs) and
  `build-docs [--open] [--clean]` (`docs/build_docs.py`, local build) in the `docs` env.

## Working conventions

- Dev env: environment `default` (sloth262, Python 3.12), detached outside the repo
  (`pixi info` shows the prefix; `.pixi/envs` is a symlink): `pixi install`, then
  `pixi run devstack-local`; run tools with `pixi run ...` or in `pixi shell`.
- Checks: `pixi run lint`, `pixi run test`, `pixi run dist` (build + `twine check`).
- Versioning `YY.MAJOR.MINOR` (since 26.2; version in `sloth/__init__.py`, current
  `26.2.0.dev0`); every change goes in `CHANGELOG.md`. The library stays installable.
- Do not commit unless asked (see global instructions).
