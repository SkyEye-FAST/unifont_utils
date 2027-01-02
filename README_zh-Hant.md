# Unifont Utils

[![License: GPL v3](https://img.shields.io/badge/License-GPL%20v3-blue.svg)](https://www.gnu.org/licenses/gpl-3.0)

[![CI](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml/badge.svg)](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml)
[![PyPI - Version](https://img.shields.io/pypi/v/unifont_utils)](https://pypi.org/project/unifont-utils/) [![GitHub Release](https://img.shields.io/github/v/release/SkyEye-FAST/unifont_utils)](https://github.com/SkyEye-FAST/unifont_utils/releases)

- **[English](README.md) | [简体中文](README_zh-Hans.md) | [繁體中文](README_zh-Hant.md)**

本專案提供處理 GNU Unifont 字型的 Python 函式庫與命令列工具。

> [!NOTE]
> JavaScript 和 TypeScript 請使用 [unifont-utils-js](https://github.com/SkyEye-FAST/unifont-utils-js)。

**完整教學與說明請見 [Read the Docs 上的說明文件](https://unifont-utils.readthedocs.io/latest/zh-Hant/)。**

## 安裝

請執行下列指令從 PyPI 安裝 Unifont Utils：

``` shell
pip install unifont-utils
```

## 快速上手

讀取 GNU Unifont 的 `.hex` 檔案，檢視或修改字形後儲存：

```python
from unifont_utils import Glyph, GlyphSet, print_glyph

glyphs = GlyphSet.load_hex_file("unifont.hex")
glyph = glyphs["0041"]
print(glyph.hex_str, glyph.width, glyph.unicode_name)
print_glyph(glyph)

glyphs.set_glyph(Glyph("E000", "00" * 16))
glyphs.save_hex_file("edited.hex")
```

本套件依功能劃分為以下模組：

| 模組 | 內容 |
| --- | --- |
| `unifont_utils` | 核心類別與終端機顯示：`Glyph`、`GlyphSet`、`ColorScheme`、圖案類別、`print_glyph`、`print_diff` |
| `unifont_utils.operations` | 合併、範圍與韓文音節擷取、統計、差異比對、旋轉、組合字元虛線圓圈 |
| `unifont_utils.generators` | 與 GNU Unifont 官方程式輸出一致的碼位方框、點字與 Kinya 字形產生 |
| `unifont_utils.formats` | 單一字形與 `unihex2bmp` 碼位頁影像、BDF、GNU hexdraw 純文字、TrueType/CFF OpenType、`.hex` 檢查 |
| `unifont_utils.downloader` | 下載 Unifont 官方釋出的 `.hex` 檔案 |
| `unifont_utils.cli` | 命令列工具 `unifont-utils` |

```python
from unifont_utils.formats import save_opentype, save_page_image
from unifont_utils.operations import select_range

latin = select_range(glyphs, "0020", "007E")
save_page_image(glyphs, "4E", "page.png")
save_opentype(latin, "latin.otf", font_format="otf")
```

互動式終端機字形編輯器已拆分為獨立的 **[UniPie](https://github.com/SkyEye-FAST/unipie)**（`unipie`）專案。

## 命令列

```shell
unifont-utils --help
unifont-utils download  # 下載官方最新釋出版
unifont-utils hex query --path unifont.hex --code_point 0041 --pure
unifont-utils hex merge base.hex overrides.hex --output merged.hex
unifont-utils hex subset --path merged.hex --start 0020 --end 007E --output latin.hex
unifont-utils convert page hex2img --path unifont.hex --page 4E --output page.png
unifont-utils convert font export --path latin.hex --format otf --output latin.otf
unifont-utils generate filler --range E000 E0FF --output filler.hex
```

`hex` 指令群組用來查詢、新增、修改、刪除、檢查與批次處理 `.hex` 檔案。`convert` 指令群組負責單一字形影像、`unihex2bmp` 碼位頁、BDF、hexdraw 純文字與 OpenType 字型轉換。`generate` 指令群組依演算法產生碼位方框、點字與 Kinya 字形。

## 開發

本專案使用 [uv](https://docs.astral.sh/uv/) 管理鎖定環境，並使用 Ruff 檢查與格式化程式碼：

```shell
uv sync --locked
uv run --locked pytest
uv run --locked ruff check .
uv run --locked ruff format --check .
```

說明文件原始檔位於 `docs` 目錄，簡體中文、繁體中文與英文頁面分別位於 `docs/zh-Hans`、`docs/zh-Hant` 與 `docs/en`。在本機預覽三種語言的文件：

```shell
uv sync --locked --group docs
uv run --locked mkdocs serve
```

## 授權條款

本專案採用 [GPL v3 授權條款](LICENSE) 釋出。

``` text
    Unifont Utils
    Copyright (C) 2024-2027 SkyEye_FAST

    This program is free software: you can redistribute it and/or modify
    it under the terms of the GNU General Public License as published by
    the Free Software Foundation, either version 3 of the License, or
    (at your option) any later version.

    This program is distributed in the hope that it will be useful,
    but WITHOUT ANY WARRANTY; without even the implied warranty of
    MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
    GNU General Public License for more details.

    You should have received a copy of the GNU General Public License
    along with this program.  If not, see <https://www.gnu.org/licenses/>.
```

## 回饋與建議

若遇到任何問題或有功能建議，歡迎建立議題（Issue）。

也歡迎提交拉取請求（Pull Request）。
