# 下載器

`UnifontDownloader` 用來從 [unifoundry.com](https://unifoundry.com/pub/unifont/) 下載並解壓縮官方釋出的 GNU Unifont `.hex` 檔案，支援 7.0.0 及之後的所有版本。

## 快速上手

不帶參數呼叫 `download_hex` 時，會自動查詢最新釋出版本，將 `unifont_all` 變體下載並解壓縮至目前工作目錄：

``` python
from unifont_utils import UnifontDownloader

path, version = UnifontDownloader().download_hex()
print(f"Downloaded {version} to {path}")
```

初始化時可指定逾時秒數，下載時也能指定版本號、發行變體與輸出路徑：

``` python
downloader = UnifontDownloader(timeout=60)
path, version = downloader.download_hex(
    version="17.0.03",
    output="cache/unifont_jp-17.0.03.hex",
    variant="unifont_jp",
    force=True,  # 若已有同名檔案則直接覆寫
)
```

- 版本號格式為 `<major>.<minor>.<patch>`（例如 `"17.0.03"`，也支援帶 `v` 前綴的 `"v17.0.03"`），主版本號最低為 `7`。省略時會從釋出頁面自動取得最新版本。
- 省略 `output` 時，預設儲存為目前目錄下的 `<variant>-<version>.hex`。
- 目標檔案已存在且未傳入 `force=True` 時，會拋出 `FileExistsError` 例外。
- 下載內容在完成大小限制檢查、解壓縮與 `.hex` 記錄驗證後才會透過原子寫入寫入目標路徑，下載失敗或回應異常不會損壞既有檔案。

## 發行變體

`variant` 預設為 `"unifont_all"`，可用選項列於 `UnifontDownloader.ALLOWED_VARIANTS`：

| 變體 | 內容 |
| --- | --- |
| `unifont` | 基本多文種平面（第 0 平面） |
| `unifont_upper` | 第 0 平面以外的標準 Unicode 平面 |
| `unifont_csur` | CSUR（ConScript Unicode Registry）私用區字形 |
| `unifont_all` | 以上三部分合併的完整版本 |
| `unifont_jp` | 採用日文漢字字形的第 0 平面 |
| `unifont_t` | 採用 Unicode T 源（臺灣）漢字字形的第 0 平面 |
| `unifont_sample`、`unifont_jp_sample`、`unifont_upper_sample`、`unifont_t_sample` | 對應變體為組合字元畫上虛線圓圈的版本 |

下載器另外提供幾個輔助方法：`latest_version` 可線上查詢最新版本號，`normalize_version` 與 `normalize_variant` 用來檢查並正規化版本號與變體名稱，`build_download_url` 則回傳完整的 `.hex.gz` 下載網址。

## 進度回呼

下載過程中可透過 `progress_callback` 取得即時進度，回呼函式會收到已下載位元組數與總位元組數：

``` python
def show_progress(downloaded: int, total: int | None) -> None:
    if total:
        percent = downloaded * 100 / total
        print(f"\r{percent:5.1f}% ({downloaded}/{total} bytes)", end="")
    else:
        print(f"\r{downloaded} bytes", end="")


UnifontDownloader().download_hex(progress_callback=show_progress)
print()  # 換行
```

當伺服器未回傳 `Content-Length` 時，`total` 為 `None`。

## 命令列

命令列中的對應指令為 `unifont-utils download`，參見[命令列工具](cli.md#download)：

``` shell
unifont-utils download -v 17.0.03 -t unifont_jp -o unifont_jp.hex --force
```
