# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a
Changelog](https://keepachangelog.com/en/1.1.0/).

Since 26.2, the versioning scheme followed is `YY.MAJOR.MINOR`:

- `YY`: year of release
- `MAJOR`: major feature (= change in API)
- `MINOR`: minor feature (= bug fixes, minor changes not affecting the API, backward
  compatible)

Earlier versions: `0.x`, then `25.1.0`.

## [26.2.0] - unreleased

Development version `26.2.0.dev0`. Sloth is now mainly an archive of old projects
and the main development environment for X-ray spectroscopy; the `sloth` library
stays installable.

### Changed
  - Versioning scheme `YY.MAJOR.MINOR` (from `25.1.0`).
  - The development environment `sloth262` (Python 3.12, conda-forge) is managed
    with [pixi](https://pixi.sh): `pixi.toml` and `pixi.lock` at the repository
    root replace mamba, `binder/make_env.sh` and the `binder/requirements-*.txt`
    files. Environments: `default` (local, with editable checkouts of xraylarch,
    larixite and famewoks) and `binder` (the same packages from git).
  - The pixi environments are detached from the repository, in the user-wide folder
    `~/local/pixi/envs/` (`pixi config set --global detached-environments
    ~/local/pixi/envs`), outside the package cache; documented in the README and
    the installation page.
  - `binder/environment.yml` is generated from `pixi.lock` (`pixi run
    export-binder`) for BinderHub.
  - Tasks `pixi run check|devstack-local|export-binder|kernel|lint|test|dist`
    (`binder/pixi_env.py`).
  - CI (GitHub Actions) uses pixi: environments `test-py312`, `test-py313` and
    `test-py314` with the sloth library alone (`pixi run -e test-py3XX test-lib`).
  - Read the Docs builds the documentation in the pixi environment `docs`
    (`pixi run -e docs docs-html`); installation page updated for pixi.
  - Documentation in Markdown only: `README.rst` and the Sphinx pages (`docs/source`)
    converted to Markdown (MyST); docstrings stay in reStructuredText. The changelog
    is now included in the documentation.
  - Documentation reduced to the current content: home page following the README,
    installation of the development environment only, personal Git notes, changelog
    and the automatically generated reference. Removed the notes on the data model
    (deprecated) and the old setup notes of a virtual machine. README: removed the
    link to the old documentation backup, no longer online.
  - License file moved back to the repository root (`LICENSE`, GPL-3.0), where GitHub
    detects it (README license badge).
  - `docs/build_docs.py` (task `pixi run -e docs build-docs`): build the documentation
    locally, `--open` opens it in the browser, `--clean` rebuilds from scratch.
  - README: sloth described as an archive of ideas and old projects moved to
    xraylarch and larixite, and as a development environment.

### Added
  - Development environment: packages for documents and the web (conda-forge):
    pypdf, pymupdf, pdfplumber, markitdown, trafilatura and python-duckdb.
  - Task `pixi run browser`: downloads the headless Chromium of playwright
    (`~/.cache/ms-playwright`, outside the env) used by `nbconvert --to webpdf`;
    `pixi run check` warns when it is missing or does not start.
  - Task `pixi run browser-kaleido`: downloads the Chrome used by kaleido for
    plotly static export (`~/.local/share/choreographer`, outside the env);
    `pixi run check` warns when it is missing or a PNG export fails.
  - Task `pixi run nbpdf NOTEBOOK [-o PDF]`: notebook to PDF with the Chrome of
    kaleido instead of playwright (nbconvert `webpdf` template printed by headless
    Chrome), for systems where playwright has no Chromium.

### Removed
  - `binder/make_env.sh`, `binder/devstack.txt` and
    `binder/requirements-{dev,doc,jupyter,nexus,larch,ewoks,projects,mamba-only}.txt`.

## [0.4.0 - unrelased]

### Changed
  - Moved to Larch:
    - Reading RIXS data from ESRF-BM16 -> :mod:`larch.io.rixs_esrf_fame`
    - Spec/HDF5 files reading -> :mod:`larch.io.specfile_reader`

## [0.3.1 - unreleased]

## Added
  - `sloth.gui.jupyx`
    - Jupyter UI -> :mod:`sloth.utils.jupyter` **deprecated**.
  - `sloth.gui.daxs`
    - Qt-based GUI application featuring a TreeModel/View from **Marius
      Retegan** and the SILX group at ESRF. The GUI has an internal Jupyter
      kernel that give access to core components directly from a Qtconsole. DAXS
      stands for **Data Analysis in X-ray Spectroscopy**. It has its own name
      because this GUI-project may be consider as a submodule of Sloth.
  - `sloth.io.datasource_spech5`
    - unified way of reading Spec, HDF5 and NeXus files via :mod:`silx.io.open`
  - `sloth.utils`
    - strong refactoring!
  - `sloth.inst.spectro14`
    - simple geometry calculations of the FAME-UHD (BM16 at ESRF) X-ray emission
      spectrometer (2 rows of 7 spherically bent crystal analyzers arranged in a
      _mixed_ Rowland circle)
  - `sloth.gui.sloth_main`
    - initial GUI layout (mainly an IPython embedded shell).
  - `sloth.raytracing.shadow_utils`
    - utilities for running SHADOW3 simulations (specific cases).
  - `sloth.utils.xdata`
    - :func:`xray_edge` + cleaning output of :func:`xray_line`

### Fixed
  - `sloth.inst.rowland.RcVert` -> bug in `chi` calculation.
  - `sloth.__init__`
    - re-enable larch imports in `_slothKit` (currently disabled
      because loading seems too slow!!!)

### Changed
  - The whole library is not backward compatible at this stage!
  - Removed :mod:`sloth.utils.genericutils`
  - `sloth.collect`
  - `DataGroup` objects and derivative have methods with `_`
      (e.g. `self.getkwsd` -> `self.get_kwsd`)

## [0.2.1 - 2018-07-04 ]

### Added
  - `sloth.inst`: TEXS pantograph final version.
  - `sloth.raytracing`: Added `shadow3` test with a real SBCA to carefully check its installation.

## [0.2.0 - 2017-06-29]

  - First *stable* release: published to Zenodo `DOI:10.5281/zenodo.821221 <https://doi.org/10.5281/zenodo.821221>`_

### [0.1.0 - 2016-11-16]

  - First *testing* release.