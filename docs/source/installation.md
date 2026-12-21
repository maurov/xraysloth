# Development environment

The main development environment for X-ray spectroscopy (`sloth262`, Python
3.12, conda-forge) is managed with [pixi](https://pixi.sh) (`pixi.toml` and
`pixi.lock` at the root of the repository).

- Install pixi:

  ```bash
  curl -fsSL https://pixi.sh/install.sh | bash
  ```

- Keep the environments *detached*: in a common user-wide folder,
  `~/local/pixi/envs/` (like the `envs` folder of conda), not in the
  repository directory. Set it once per machine in the user configuration
  (`~/.pixi/config.toml`):

  ```bash
  pixi config set --global detached-environments ~/local/pixi/envs
  ```

  pixi then installs each environment in
  `~/local/pixi/envs/sloth262-<hash>/envs/<env>` and makes `.pixi/envs` in
  the repository a symbolic link to it; `pixi info` shows the prefix of each
  environment. Do not use `detached-environments = true`: it puts the
  environments inside the package cache (`~/.cache/rattler`), so cleaning the
  cache (`pixi clean cache` or deleting the folder to free disk space) would
  delete them too.

  To move existing environments (from `.pixi/envs` or another detached
  folder), change the setting, delete the old ones (`rm -rf .pixi/envs`, or
  the old folder) and install again (`pixi install`, then
  `pixi run devstack-local` if you use local private checkouts, listed in
  the git-ignored `binder/devstack.local.txt`): conda environments cannot be
  moved by copying them.

- Make sure the packages listed in `binder/apt.txt` are available in your
  system (if you have root access, otherwise ignore this step):

  ```bash
  grep -v '^#' binder/apt.txt | xargs sudo apt-get install -y
  ```

- Clone this repository next to the local checkouts of xraylarch, larixite and
  famewoks (installed in editable mode), then create and check the environment:

  ```bash
  git clone https://github.com/maurov/xraysloth.git
  cd xraysloth
  pixi install
  pixi run check
  ```

- Activate it with `pixi shell`, or run single commands with `pixi run ...`
  (e.g. `pixi run jupyter lab`). `pixi run kernel` registers the Jupyter kernel
  `sloth262`.

- To activate it from any directory, e.g. with a shell alias (`--frozen` uses
  the environment as installed, without checking or updating `pixi.lock`; run
  `pixi install` in the repository after changing it):

  ```bash
  alias sloth='eval "$(pixi shell-hook --manifest-path $HOME/devel/xraysloth/pixi.toml --frozen -e default)"'
  ```

- Other environments: `test-py312`, `test-py313`, `test-py314` (the
  library alone, `pixi run -e test-py312 test-lib`) and `docs` (this
  documentation, `pixi run -e docs docs-html`).

- Build this documentation locally (`docs/build_docs.py`, output in
  `docs/build/html`) and open it in the browser:

  ```bash
  pixi run -e docs build-docs --open   # --clean to rebuild from scratch
  ```

- The same environment is available on BinderHub (`binder/environment.yml`,
  generated from `pixi.lock` with `pixi run export-binder`).

```{note}
The environment is for Linux (`linux-64`). Under Microsoft Windows, use the
[Windows Subsystem for Linux (WSL)](https://learn.microsoft.com/en-us/windows/wsl/install)
with Debian or Ubuntu.
```
