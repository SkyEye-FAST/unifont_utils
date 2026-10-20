# Installation

Unifont Utils supports Python 3.10 and later.

## From PyPI

``` shell
pip install unifont-utils
```

To upgrade to the latest version:

``` shell
pip install --upgrade unifont-utils
```

!!! tip
    If the `pip` command is not found, try `pip3`, or prefix the command with `python3 -m`.

The installation provides the `unifont-utils` command; see [Command line](cli.md).

## From source

The project manages its dependencies with [uv](https://docs.astral.sh/uv/). Clone the repository and sync the locked environment:

``` shell
git clone https://github.com/SkyEye-FAST/unifont_utils.git
cd unifont_utils
uv sync --locked
```

Then run the tests and checks:

``` shell
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
```

## From a `.whl` file

Wheels are available on PyPI and [GitHub Releases](https://github.com/SkyEye-FAST/unifont_utils/releases). [GitHub Actions](https://github.com/SkyEye-FAST/unifont_utils/actions) also builds a development package after every push, which you can use to try the latest changes.

``` shell
pip install unifont_utils-<version>-py3-none-any.whl
```

Replace `<version>` with the version of the downloaded file.

## Building the documentation

This documentation is built with MkDocs from the `docs` directory of the repository: Chinese pages are in `docs/zh` and English pages in `docs/en`. To preview both languages locally:

``` shell
uv sync --locked --group docs
uv run --locked mkdocs serve
```
