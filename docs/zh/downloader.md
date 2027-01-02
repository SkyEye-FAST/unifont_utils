# 下载器

`UnifontDownloader`从[unifoundry.com](https://unifoundry.com/pub/unifont/)下载并解压官方发布的`.hex`文件，支持7.0.0及以后的版本。

## 快速开始

``` python
from unifont_utils import UnifontDownloader

# 下载最新版本的unifont_all，保存到当前目录
path, version = UnifontDownloader().download_hex()
print(f"Downloaded {version} to {path}")
```

指定版本、变体和输出路径：

``` python
downloader = UnifontDownloader(timeout=60)
path, version = downloader.download_hex(
    version="17.0.03",
    output="cache/unifont_jp-17.0.03.hex",
    variant="unifont_jp",
    force=True,  # 覆盖已存在的文件
)
```

- 省略`version`时，会从发布页面查找最新版本。版本号格式为`<major>.<minor>.<patch>`，可以带`v`前缀。
- 省略`output`时，保存为当前目录下的`<variant>-<version>.hex`。
- 输出文件已存在且没有指定`force=True`时，会抛出`FileExistsError`。
- 只有下载、解压（受大小上限保护）及`.hex`记录校验全部成功后，才会原子提交输出文件，因此下载失败或响应异常不会破坏已有文件。未传入`force=True`时，若下载期间出现同名目标文件，会抛出`FileExistsError`。

## 变体

`variant`默认为`unifont_all`，可选项见`UnifontDownloader.ALLOWED_VARIANTS`：

| 变体 | 内容 |
| --- | --- |
| `unifont` | 基本多文种平面（平面0） |
| `unifont_upper` | 平面0以外的标准Unicode平面 |
| `unifont_csur` | CSUR（ConScript Unicode Registry）私用区字形 |
| `unifont_all` | 以上全部 |
| `unifont_jp` | 使用日文汉字字形的平面0 |
| `unifont_t` | 使用Unicode T源（台湾）汉字字形的平面0 |
| `unifont_sample`、`unifont_jp_sample`、`unifont_upper_sample`、`unifont_t_sample` | 对应变体加上组合字符虚线圆圈的版本 |

`normalize_version`和`normalize_variant`会规范化并检查版本号和变体，`build_download_url`返回下载地址。

## 进度回调

`progress_callback`会在下载过程中收到已下载的字节数和总字节数：

``` python
def show_progress(downloaded: int, total: int | None) -> None:
    if total:
        print(f"\r{downloaded * 100 / total:5.1f}%", end="")
    else:
        print(f"\r{downloaded} bytes", end="")


UnifontDownloader().download_hex(progress_callback=show_progress)
print()
```

服务器没有返回`Content-Length`时，`total`为`None`。

## 命令行

``` shell
unifont-utils download -v 17.0.03 -t unifont_jp -o unifont_jp.hex --force
```

参见[命令行工具](cli.md#download)。
