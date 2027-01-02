# 安装

## 从 PyPI 安装

Unifont Utils 目前支持 Python 3.11 及以上版本。请参见 [PyPI 上的项目页面](https://pypi.org/project/unifont-utils/)。

请使用下面的命令从 PyPI 安装 Unifont Utils：

``` shell
pip install unifont-utils
```

!!! tip
    如果 `pip` 命令无效，请尝试使用 `pip3` 或在命令前加上 `python3 -m`。

安装完成后，`unifont-utils` 命令也会加入系统路径，用法请见[命令行工具](cli.md)。

### 更新

请使用下面的命令更新 Unifont Utils：

``` shell
pip install --upgrade unifont-utils
```

## 从源代码安装

项目使用 [uv](https://docs.astral.sh/uv/) 管理依赖与虚拟环境。如果需要从源代码安装，请先安装 `uv`。

从 GitHub 上将项目克隆到本地，进入项目目录并同步锁定环境：

``` shell
git clone https://github.com/SkyEye-FAST/unifont_utils.git
cd unifont_utils
uv sync --locked
```

同步完成后，可以使用下面的命令运行测试和代码检查：

``` shell
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
```

## 从 `.whl` 文件安装

如果无法直接在终端里从 PyPI 安装，可以从 PyPI 或 [GitHub Releases](https://github.com/SkyEye-FAST/unifont_utils/releases) 下载 `.whl` 文件手动安装。

每次推送代码后，项目也会通过 [GitHub Actions](https://github.com/SkyEye-FAST/unifont_utils/actions) 自动构建开发版本的安装包，可以下载此处构建的包来测试最新版本。

获得 `.whl` 文件后，请使用下面的命令安装：

``` shell
pip install unifont_utils-<version>-py3-none-any.whl
```

其中 `<version>` 取决于下载的 `.whl` 文件版本号。

## 构建文档

本文档使用 MkDocs 构建，源文件位于仓库的 `docs` 目录：简体中文位于 `docs/zh-Hans`，繁体中文位于 `docs/zh-Hant`，英文位于 `docs/en`。

在本地预览文档，请使用下面的命令：

``` shell
uv sync --locked --group docs
uv run --locked mkdocs serve
```
