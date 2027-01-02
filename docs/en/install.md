# Installation

## From PyPI

Unifont Utils requires Python 3.11 or newer. See the [project page on PyPI](https://pypi.org/project/unifont-utils/) for release history.

Install the package with `pip`:

``` shell
pip install unifont-utils
```

!!! tip
    If your shell cannot find `pip`, try `pip3` or `python3 -m pip install unifont-utils`.

Installing the package also puts the `unifont-utils` command on your `PATH`; see [Command line](cli.md) for usage.

### Upgrading

To upgrade an existing installation to the latest release:

``` shell
pip install --upgrade unifont-utils
```

## From source

Development uses [uv](https://docs.astral.sh/uv/) to manage virtual environments and locked dependencies. Install `uv` first, then clone the repository and sync the environment:

``` shell
git clone https://github.com/SkyEye-FAST/unifont_utils.git
cd unifont_utils
uv sync --locked
```

Run the test suite and Ruff checks to verify your checkout:

``` shell
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
```

## From a `.whl` file

If you are working on a machine without direct access to PyPI, you can download a `.whl` package manually from PyPI or [GitHub Releases](https://github.com/SkyEye-FAST/unifont_utils/releases).

[GitHub Actions](https://github.com/SkyEye-FAST/unifont_utils/actions) also builds a wheel artifact on every push, so you can grab a build there if you want to test unreleased changes.

Once you have the wheel file, install it with:

``` shell
pip install unifont_utils-<version>-py3-none-any.whl
```

Replace `<version>` with the version number in the filename.

## Building the documentation

The documentation is built with MkDocs from the `docs` directory: Simplified Chinese pages live in `docs/zh-Hans`, Traditional Chinese pages in `docs/zh-Hant`, and English pages in `docs/en`.

To preview all three editions locally:

``` shell
uv sync --locked --group docs
uv run --locked mkdocs serve
```
