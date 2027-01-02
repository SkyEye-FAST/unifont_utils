# 安装

Unifont Utils支持Python 3.11及以上版本。

## 从PyPI安装

``` shell
pip install unifont-utils
```

更新到最新版本：

``` shell
pip install --upgrade unifont-utils
```

!!! tip
    如果`pip`命令无效，请尝试使用`pip3`，或在命令前加上`python3 -m`。

安装后即可使用`unifont-utils`命令，参见[命令行工具](cli.md)。

## 从源代码安装

项目使用[uv](https://docs.astral.sh/uv/)管理依赖。克隆仓库后，在项目目录中同步锁定的环境：

``` shell
git clone https://github.com/SkyEye-FAST/unifont_utils.git
cd unifont_utils
uv sync --locked
```

然后运行测试、检查代码：

``` shell
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
```

## 从`.whl`文件安装

可以从PyPI或[GitHub Releases](https://github.com/SkyEye-FAST/unifont_utils/releases)下载`.whl`文件手动安装。每次推送后，[GitHub Actions](https://github.com/SkyEye-FAST/unifont_utils/actions)也会构建开发版本的安装包，可以用来测试最新的改动。

``` shell
pip install unifont_utils-<version>-py3-none-any.whl
```

其中`<version>`为下载的文件的版本号。

## 构建文档

本文档使用MkDocs构建，源文件位于仓库的`docs`目录，中文和英文分别在`docs/zh`与`docs/en`中。在本地预览两种语言的文档：

``` shell
uv sync --locked --group docs
uv run --locked mkdocs serve
```
