# Sloth: slowly evolving utilities for x-ray spectroscopy

> [!NOTE]
> **Sloth is currently an archive of ideas and old projects.** Most of the code
> developed here over the years has since moved to other projects, where it is
> maintained. Nowadays sloth is mainly a **development environment** for such
> projects.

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

Multiple not-yet-public projects are under heavy development and will be
presented later on.

Backward compatibility is *not guaranteed*. Bugs, enhancements or comments can be
reported in [Github Issues](https://github.com/maurov/xraysloth/issues).

I recommend visiting the [Sloth appreciation society](http://www.slothville.com/)
and I acknowledge them for inspiring the logo.

## Development environment

Install [pixi](https://pixi.sh), clone this repository next to the local
checkouts of xraylarch, larixite and famewoks, then run in the repository:

```bash
pixi config set --global detached-environments ~/local/pixi/envs  # once per machine
pixi install       # create/update the environment from pixi.lock
pixi run check     # check the environment
pixi shell         # activate it
```

## Resources

- **Documentation**: https://xraysloth.readthedocs.io [![Documentation Status](https://readthedocs.org/projects/xraysloth/badge/?version=latest)](https://xraysloth.readthedocs.io/en/latest/?badge=latest)
- Documentation (*backup*): http://mauro.rovezzi.net/xraysloth
- Tests: [![Tests status](https://github.com/maurov/xraysloth/actions/workflows/test-ubuntu.yml/badge.svg?branch=master)](https://github.com/maurov/xraysloth/actions/workflows/test-ubuntu.yml)
- Citation: [![Citation DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.821221.svg)](https://doi.org/10.5281/zenodo.821221)
- License: [![License](https://img.shields.io/github/license/maurov/xraysloth.svg)](https://github.com/maurov/xraysloth/blob/master/LICENSE.txt)
- BinderHub (*experimental*): [![Launch Sloth on Binder](https://img.shields.io/badge/launch-sloth-579ACA.svg)](https://mybinder.org/v2/gh/maurov/xraysloth/master?filepath=notebooks%2Findex.ipynb)
