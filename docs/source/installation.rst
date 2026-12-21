Installation
------------

Currently, the recommended installation method is from source on a Linux-like
environment.

.. note:: For Microsoft Windows users, it is recommended to run the following setup in a `Windows Subsystem for Linux (WSL) <https://docs.microsoft.com/en-us/windows/wsl/install-win10>`_. Debian or Ubuntu are preferred Linux distributions. Furthermore, an optimized experience is obtained with `MobaXterm <https://mobaxterm.mobatek.net/>`_.

Jupyter kernel (for ESRF users)
...............................

You can install a `sloth` kernel and use it directly on the ESRF cloud.

- First of all, login into [https://jupyter-slurm.esrf.fr]

- Open a terminal and install the kernel::

      /home/esrf/rovezzi/local/conda/envs/sloth/bin/python -m ipykernel install --user --name sloth --display-name "sloth"

- You now create and run notebooks using the `sloth` kernel.

.. note:: To get your experimental data accessible into the notebook, you should create a symbolic link in your home directory.

Library only
............

The `sloth` library can be installed with pip (from a clone of the repository)::

    git clone https://github.com/maurov/xraysloth.git
    pip install ./xraysloth

Development environment
.......................

The main development environment for X-ray spectroscopy (`sloth262`, Python
3.12, conda-forge) is managed with `pixi <https://pixi.sh>`_ (``pixi.toml`` and
``pixi.lock`` at the root of the repository).

- Install pixi::

      curl -fsSL https://pixi.sh/install.sh | bash

- Keep the environments *detached*: in a common user-wide folder,
  ``~/local/pixi/envs/`` (like the ``envs`` folder of conda), not in the
  repository directory. Set it once per machine in the user configuration
  (``~/.pixi/config.toml``)::

      pixi config set --global detached-environments ~/local/pixi/envs

  pixi then installs each environment in
  ``~/local/pixi/envs/sloth262-<hash>/envs/<env>`` and makes ``.pixi/envs`` in
  the repository a symbolic link to it; ``pixi info`` shows the prefix of each
  environment. Do not use ``detached-environments = true``: it puts the
  environments inside the package cache (``~/.cache/rattler``), so cleaning the
  cache (``pixi clean cache`` or deleting the folder to free disk space) would
  delete them too.

  To move existing environments (from ``.pixi/envs`` or another detached
  folder), change the setting, delete the old ones (``rm -rf .pixi/envs``, or
  the old folder) and install again (``pixi install``, then
  ``pixi run devstack-local`` if you use local private checkouts, listed in
  the git-ignored ``binder/devstack.local.txt``): conda environments cannot be
  moved by copying them.

- Make sure the packages listed in ``binder/apt.txt`` are available in your
  system (if you have root access, otherwise ignore this step)::

      grep -v '^#' binder/apt.txt | xargs sudo apt-get install -y

- Clone this repository next to the local checkouts of xraylarch, larixite and
  famewoks (installed in editable mode), then create and check the environment::

      git clone https://github.com/maurov/xraysloth.git
      cd xraysloth
      pixi install
      pixi run check

- Activate it with ``pixi shell``, or run single commands with ``pixi run ...``.
  ``pixi run kernel`` registers the Jupyter kernel `sloth262`.

- Other environments: ``test-py312``, ``test-py313``, ``test-py314`` (the
  library alone, ``pixi run -e test-py312 test-lib``) and ``docs`` (this
  documentation, ``pixi run -e docs docs-html``).

- The same environment is available on BinderHub (``binder/environment.yml``,
  generated from ``pixi.lock`` with ``pixi run export-binder``).

Daily working environment
.........................

For a daily working environment, you should use a `Python IDE
<https://wiki.python.org/moin/IntegratedDevelopmentEnvironments>`_.

Recommended IDEs are:

- `Microsoft Visual Studio Code <https://code.visualstudio.com/>`_::

      $ wget https://go.microsoft.com/fwlink/?LinkID=760868
      $ dpkg -i <downloaded_file.deb>

.. note:: Under Windows install it the application the standard way and use the integrated WSL extension.

- `Spyder <https://www.spyder-ide.org/>`_ (not in the environment, install it
  on demand)

- `Jupyter lab <https://jupyterlab.readthedocs.io/en/stable/#>`_::

      $ pixi run jupyter lab

Notes requirements
..................

Currently, the mandatory requirements are:

* Numpy_
* Matplotlib_
* SciPy_
* SILX_
* Larch_
* XrayLib_

Nevertheless, other libraries are required to fully run all the scripts:

* PyMca_
* SHADOW3_
* OASYS_
* XOP_
* XRT_


Usage
-----

Full documentation will reside in the ``docs`` directory at a certain
point. Meanwhile, the best is to read directly the ``__doc__`` strings
in the source code. The Python files sometimes have a test/example
included in the ``__main__`` block or referring to the ``examples``
directory where each script has its own examples/tests. Unit tests are
in progress and will reside in ``sloth.test``.

The functionality of the scripts can be easily converted to Larch_
plugins in order to have access via the Domain Specific Language (DSL)
of Larch. If you need it, just drop me a line! Some functions are
already exposed to Larch.  To load the plugins into Larch is described
`here <http://xraypy.github.io/xraylarch/devel/index.html#plugins>`_.


.. _Numpy : http://www.numpy.org
.. _Matplotlib : http://matplotlib.org
.. _SciPy : https://scipy.org/
.. _SILX : https://github.com/silx-kit/silx
.. _PyMca : https://github.com/vasole/pymca
.. _Larch : https://github.com/xraypy/xraylarch
.. _XrayLib : https://github.com/tschoonj/xraylib/wiki
.. _SHADOW3 : https://forge.epn-campus.eu/projects/shadow3
.. _XOP : http://ftp.esrf.eu/pub/scisoft/xop2.3/
.. _CRYSTAL : https://github.com/srio/CRYSTAL
.. _OASYS: https://github.com/oasys-kit/OASYS1
.. _Orange3 : https://github.com/biolab/orange3
.. _Orange-Shadow: https://github.com/lucarebuffi/Orange-Shadow
.. _Orange-XOPPY: https://github.com/srio/Orange-XOPPY
.. _XRT : https://github.com/kklmn/xrt
