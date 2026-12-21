# Sloth: slowly evolving utilities for x-ray spectroscopy

```{note}
**Sloth is currently an archive of ideas and old projects.** Most of the code
developed here over the years has since moved to other projects, where it is
maintained. Nowadays sloth is mainly a **development environment** for such
projects.
```

Sloth started as a collection of Python scripts, examples of workflows and
documentation for **x-ray instrumentation, optics and spectroscopy**: data
reduction/analysis and simulation for X-ray Absorption Spectroscopy (XAS,
XANES/EXAFS, HERFD-\*), X-ray Emission Spectroscopy (XES) and Resonant Inelastic
X-ray Scattering (RIXS), plus raytracing of crystal analyzer spectrometers in
Rowland circle geometry.

Today the repository is used for:

- the **main development environment for X-ray spectroscopy** (`sloth262`),
  managed with [pixi](https://pixi.sh) (`pixi.toml`) and also available on
  BinderHub;
- a small library of functions still used for X-ray emission spectrometer
  alignment (crystals/Bragg angles, X-ray lines, Rowland circle geometry, peak
  fitting);
- keeping the old work on raytracing spectrometers.

The main public projects that received the code from sloth are:

- [Larch](https://github.com/xraypy/xraylarch): XAS data analysis (I/O, math,
  RIXS), **recommended for production**;
- [Larixite](https://github.com/xraypy/larixite): crystal structures and
  clusters for XAS calculations.

Backward compatibility is *not guaranteed*. Bugs, enhancements or comments can be
reported in [Github Issues](https://github.com/maurov/xraysloth/issues).

Current version is {{ release }}.

```{toctree}
:maxdepth: 2
:caption: Contents
:hidden:

installation
workflows/git
changelog
modules/index
```

{doc}`installation`
: How to install the development environment `sloth262`.

{doc}`workflows/git`
: Personal notes on Git.

{doc}`changelog`
: List of changes.

{doc}`modules/index`
: Reference automatically built from the docstrings of the packages included in
  *sloth*.

## Indices

- {ref}`genindex`
- {ref}`modindex`
- {ref}`search`
