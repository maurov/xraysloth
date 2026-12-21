Sloth: slowly evolving utilities for x-ray spectroscopy
=======================================================

.. note::

   **Sloth is currently an archive of ideas and old projects.** Most of the code
   developed here over the years has since moved to other projects, where it is
   maintained. Nowadays sloth is mainly a **development environment** for such
   projects.

Sloth started as a collection of Python scripts, examples of workflows and
documentation for **x-ray instrumentation, optics and spectroscopy**: data
reduction/analysis and simulation for X-ray Absorption Spectroscopy (XAS,
XANES/EXAFS, HERFD-\*), X-ray Emission Spectroscopy (XES) and Resonant Inelastic
X-ray Scattering (RIXS), plus raytracing of crystal analyzer spectrometers in
Rowland circle geometry.

Today the repository is used for:

- the **main development environment for X-ray spectroscopy** (``sloth262``),
  managed with `pixi <https://pixi.sh>`_ (``pixi.toml``) and also available on
  BinderHub;
- a small library of functions still used for X-ray emission spectrometer
  alignment (crystals/Bragg angles, X-ray lines, Rowland circle geometry, peak
  fitting);
- keeping the old work on raytracing spectrometers.

The main public projects that received the code from sloth are:

- `Larch <https://github.com/xraypy/xraylarch>`_: XAS data analysis (I/O, math,
  RIXS), **recommended for production**;
- `Larixite <https://github.com/xraypy/larixite>`_: crystal structures and
  clusters for XAS calculations.

Multiple not-yet-public projects are under heavy development and will be
presented later on.

Backward compatibility is *not guaranteed*. Bugs, enhancements or comments can be
reported in `Github Issues <https://github.com/maurov/xraysloth/issues>`_.

I recommend visiting the `Sloth appreciation society
<http://www.slothville.com/>`_ and I acknowledge them for inspiring the logo.

Development environment
-----------------------

Install `pixi <https://pixi.sh>`__, clone this repository next to the local
checkouts of xraylarch, larixite and famewoks, then run in the repository::

    pixi config set --global detached-environments ~/local/pixi/envs  # once per machine
    pixi install       # create/update the environment from pixi.lock
    pixi run check     # check the environment
    pixi shell         # activate it

Resources
---------

- **Documentation**: https://xraysloth.readthedocs.io |rtd|
- Documentation (*backup*): http://mauro.rovezzi.net/xraysloth
- Tests: |tests|
- Citation: |zenodo|
- License: |license|
- BinderHub (*experimental*): |binder|

.. |license| image:: https://img.shields.io/github/license/maurov/xraysloth.svg
    :target: https://github.com/maurov/xraysloth/blob/master/LICENSE.txt
    :alt: License

.. |zenodo| image:: https://zenodo.org/badge/DOI/10.5281/zenodo.821221.svg
    :target: https://doi.org/10.5281/zenodo.821221
    :alt: Citation DOI

.. |tests| image:: https://github.com/maurov/xraysloth/actions/workflows/test-ubuntu.yml/badge.svg?branch=master
    :target: https://github.com/maurov/xraysloth/actions/workflows/test-ubuntu.yml
    :alt: Tests status

.. |rtd| image:: https://readthedocs.org/projects/xraysloth/badge/?version=latest
    :target: https://xraysloth.readthedocs.io/en/latest/?badge=latest
    :alt: Documentation Status

.. |binder| image:: https://img.shields.io/badge/launch-sloth-579ACA.svg
    :target: https://mybinder.org/v2/gh/maurov/xraysloth/master?filepath=notebooks%2Findex.ipynb
    :alt: Launch Sloth on Binder
