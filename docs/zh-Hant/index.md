# 開始使用

Unifont Utils 是一套處理 [GNU Unifont](https://unifoundry.com/unifont/) 的 Python 函式庫，同時提供同名的命令列工具 `unifont-utils`，方便在 Python 工作流程與終端機中操作 Unifont 字形資料。

你可以用它讀寫 Unifont 的 `.hex` 檔案，檢視或修改字形，執行比對與批次處理，或是直接下載官方釋出的字型檔案。同時支援在 `.hex` 與影像、BDF 之間轉換，並支援 hexdraw 純文字與 TrueType/OpenType 字型。

- GitHub 儲存庫：<https://github.com/SkyEye-FAST/unifont_utils>
- PyPI 套件頁面：<https://pypi.org/project/unifont-utils/>

[![Documentation Status](https://readthedocs.org/projects/unifont-utils/badge/?version=latest)](https://unifont-utils.readthedocs.io/latest/zh-Hant/?badge=latest)
[![CI](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml/badge.svg)](https://github.com/SkyEye-FAST/unifont_utils/actions/workflows/ci.yml)
[![PyPI - Version](https://img.shields.io/pypi/v/unifont_utils)](https://pypi.org/project/unifont-utils/)
[![GitHub Release](https://img.shields.io/github/v/release/SkyEye-FAST/unifont_utils)](https://github.com/SkyEye-FAST/unifont_utils/releases)

本專案不以逐一複製 GNU 官方的 [Unifoundry Unifont Utilities (UUU)](https://unifoundry.com/unifont/unifont-utilities.html) 為目標，但盡可能涵蓋了其中的常用功能，並額外提供適合 Python 環境的工具。其中碼位方框、點字（Braille）與 Kinya 字形產生器，以及相容 `unihex2bmp` 的碼位頁影像，輸出結果均與官方程式逐像素一致。

## 快速上手

載入 `.hex` 檔案，在終端機檢視字形資訊，寫入新字形並儲存：

``` python
from unifont_utils import Glyph, GlyphSet, print_glyph

glyphs = GlyphSet.load_hex_file("unifont.hex")
glyph = glyphs["5B57"]
print(glyph.unicode_name)  # CJK UNIFIED IDEOGRAPH-5B57
print_glyph(glyph)

glyphs.set_glyph(Glyph("E000", "00" * 16))
glyphs.save_hex_file("edited.hex")
```

## 模組架構

Unifont Utils 依功能劃分為以下幾個模組：

| 模組 | 內容 | 說明文件 |
| --- | --- | --- |
| `unifont_utils` | 核心類別與終端機顯示：`Glyph`、`GlyphSet`、`ColorScheme`、圖案類別、`print_glyph`、`print_diff` | [字形](glyph.md)、[字形集](glyph_set.md)、[配色方案](color_scheme.md)、[圖案與差異](patterns.md) |
| `unifont_utils.operations` | 合併、範圍與韓文音節擷取、統計、差異比對、旋轉、組合字元虛線圓圈等批次操作 | [批次處理](operations.md) |
| `unifont_utils.generators` | 依演算法產生碼位方框、點字與 Kinya 字形 | [字形產生](generators.md) |
| `unifont_utils.formats` | 影像、碼位頁、BDF、hexdraw 文字、OpenType 字型、`.hex` 檔案檢查與資料表讀取 | [影像與碼位頁](images.md)、[字型格式](formats.md) |
| `unifont_utils.downloader` | 下載官方釋出的 `.hex` 檔案 | [下載器](downloader.md) |
| `unifont_utils.cli` | 命令列工具 `unifont-utils` | [命令列工具](cli.md) |

!!! tip
    互動式終端機字形編輯器已拆分為獨立的 [UniPie](https://github.com/SkyEye-FAST/unipie)（`unipie`）專案。若需要在終端機裡直接用鍵盤或滑鼠繪製字形，可另行安裝 `unipie` 搭配使用。
