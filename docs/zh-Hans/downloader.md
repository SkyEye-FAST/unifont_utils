# 下载器

`UnifontDownloader` 用于从 [unifoundry.com](https://unifoundry.com/pub/unifont/) 下载并解压官方发布的 GNU Unifont `.hex` 文件，支持 7.0.0 及之后的所有版本。

## 快速开始

不传参数调用 `download_hex` 时，会自动查找最新发布版本，将 `unifont_all` 变体下载并解压到当前目录：

``` python
from unifont_utils import UnifontDownloader

path, version = UnifontDownloader().download_hex()
print(f"Downloaded {version} to {path}")
```

初始化时可以指定超时时间，下载时也能指定版本号、发行变体和输出路径：

``` python
downloader = UnifontDownloader(timeout=60)
path, version = downloader.download_hex(
    version="17.0.03",
    output="cache/unifont_jp-17.0.03.hex",
    variant="unifont_jp",
    force=True,  # 已存在同名文件时覆盖
)
```

- 版本号格式为 `<major>.<minor>.<patch>`（如 `"17.0.03"`，支持带 `v` 前缀的 `"v17.0.03"`），主版本号最低为 `7`。省略时从发布页自动获取最新版本。
- 省略 `output` 时，默认保存为当前目录下的 `<variant>-<version>.hex`。
- 目标文件已存在且未传入 `force=True` 时，会抛出 `FileExistsError` 异常。
- 下载内容在完成大小检查、解压与 `.hex` 记录校验后才会原子写入目标路径，下载失败或响应异常不会损坏已有文件。

## 发行变体

`variant` 默认为 `"unifont_all"`，可选值见 `UnifontDownloader.ALLOWED_VARIANTS`：

| 变体 | 内容 |
| --- | --- |
| `unifont` | 基本多文种平面（平面 0） |
| `unifont_upper` | 平面 0 以外的标准 Unicode 平面 |
| `unifont_csur` | CSUR（ConScript Unicode Registry）私用区字形 |
| `unifont_all` | 以上三部分合并的完整版本 |
| `unifont_jp` | 采用日文汉字字形的平面 0 |
| `unifont_t` | 采用 Unicode T 源（台湾）汉字字形的平面 0 |
| `unifont_sample`、`unifont_jp_sample`、`unifont_upper_sample`、`unifont_t_sample` | 对应变体为组合字符画上虚线圆圈的版本 |

下载器还提供了几个辅助方法：`latest_version` 在线查询最新版本号，`normalize_version` 和 `normalize_variant` 用于校验并规范化版本号与变体名，`build_download_url` 用于拼接完整的 `.hex.gz` 下载地址。

## 进度回调

下载过程中可以通过 `progress_callback` 获取实时进度，回调函数接收已下载字节数和总字节数：

``` python
def show_progress(downloaded: int, total: int | None) -> None:
    if total:
        percent = downloaded * 100 / total
        print(f"\r{percent:5.1f}% ({downloaded}/{total} bytes)", end="")
    else:
        print(f"\r{downloaded} bytes", end="")


UnifontDownloader().download_hex(progress_callback=show_progress)
print()  # 换行
```

服务器未返回 `Content-Length` 时，`total` 为 `None`。

## 命令行

命令行中的对应命令为 `unifont-utils download`，参见[命令行工具](cli.md#download)：

``` shell
unifont-utils download -v 17.0.03 -t unifont_jp -o unifont_jp.hex --force
```
