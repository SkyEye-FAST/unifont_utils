# 安裝

## 從 PyPI 安裝

Unifont Utils 目前支援 Python 3.11 以上版本。請參見 [PyPI 上的套件頁面](https://pypi.org/project/unifont-utils/)。

請執行下列指令從 PyPI 安裝 Unifont Utils：

``` shell
pip install unifont-utils
```

!!! tip
    如果終端機找不到 `pip` 指令，請改試 `pip3`，或在指令前加上 `python3 -m`。

安裝完成後，`unifont-utils` 指令也會自動加入系統路徑，用法請見[命令列工具](cli.md)。

### 更新套件

若要升級至最新版本，請執行：

``` shell
pip install --upgrade unifont-utils
```

## 從原始碼安裝

本專案使用 [uv](https://docs.astral.sh/uv/) 管理相依套件與虛擬環境。若要從原始碼安裝，請先安裝 `uv`。

將 GitHub 儲存庫複製到本機，進入專案目錄並同步鎖定環境：

``` shell
git clone https://github.com/SkyEye-FAST/unifont_utils.git
cd unifont_utils
uv sync --locked
```

同步完成後，可執行下列指令跑測試與程式碼檢查：

``` shell
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
```

## 從 `.whl` 檔案安裝

如果所在環境不便直接連線至 PyPI，也可以從 PyPI 或 [GitHub Releases](https://github.com/SkyEye-FAST/unifont_utils/releases) 手動下載 `.whl` 檔案安裝。

每次推送程式碼後，專案也會透過 [GitHub Actions](https://github.com/SkyEye-FAST/unifont_utils/actions) 自動建置開發版套件，可從該處下載建置產物來測試最新改動。

取得 `.whl` 檔案後，請執行下列指令安裝：

``` shell
pip install unifont_utils-<version>-py3-none-any.whl
```

其中 `<version>` 請替換為所下載檔案的實際版本號。

## 建置說明文件

本文件使用 MkDocs 建置，原始檔位於儲存庫的 `docs` 目錄：簡體中文位於 `docs/zh-Hans`，繁體中文位於 `docs/zh-Hant`，英文位於 `docs/en`。

若要在本機預覽說明文件，請執行：

``` shell
uv sync --locked --group docs
uv run --locked mkdocs serve
```
