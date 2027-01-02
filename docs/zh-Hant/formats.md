# 字型格式

`.hex` 檔案本身由 [`GlyphSet`](glyph_set.md#讀寫-hex-檔案) 讀寫，影像與碼位頁相關函式見[影像與碼位頁](images.md)。其餘格式轉換、檔案檢查與純文字資料表讀取皆位於 `unifont_utils.formats` 模組。

## `.hex` 檔案檢查

`check_hex_file` 用來檢查整份 `.hex` 檔案並回傳所有問題的串列，檔案無誤時回傳空串列。它會回報格式錯誤的行、重複的碼位（含首次出現的行號），以及未按碼位遞增排列的行：

``` python
from unifont_utils.formats import check_hex_file

for issue in check_hex_file("unifont.hex"):
    print(issue)  # 例如 "Line 3: U+0041 is out of order."
```

預設只允許 8 與 16 像素標準字寬。若檔案中含有 4、12 或 20 像素寬的字形，請傳入 `extended=True`。

## BDF 點陣字型

BDF 是 X Window System 使用的純文字點陣字型格式。`save_bdf_file` 與 `to_bdf` 用來產生 ISO 10646-1 編碼的 BDF 2.1 字型，字形高度固定為 16 像素（基線以上 14 像素、基線以下 2 像素）：

``` python
from unifont_utils.formats import from_bdf, load_bdf_file, save_bdf_file, to_bdf

save_bdf_file(glyphs, "unifont.bdf", family="Unifont")
text = to_bdf(glyphs)

glyphs = load_bdf_file("unifont.bdf")
fragment = from_bdf(text)
```

讀取 BDF 時（`load_bdf_file` 或 `from_bdf`），會按下列規則還原字形：

- 字形的前進寬度（`DWIDTH`）必須為 4、8、12、16 或 20 像素，且邊界框（`BBX`）按偏移量放入後不得超出 16 列儲存格，否則會拋出 `ValueError` 例外，不會裁切或縮放。
- 依照 BDF 2.1 規範，4、12 與 20 像素寬的點陣圖列在 BDF 檔案中會向右補零至整位元組，讀取時會自動去除填補位元。
- `ENCODING -1` 的未編碼字形沒有對應碼位，讀取時會自動略過。
- `load_bdf_file` 要求檔案結構完整（必須包含 `STARTFONT`、`ENDFONT`，且 `CHARS` 數量需與包含未編碼字形在內的總記錄數一致）。`from_bdf` 則同時支援完整 BDF 文字與單獨的字形片段。

## GNU hexdraw 純文字

hexdraw 文字以 `#` 與 `-` 畫出每個字形，方便直接在文字編輯器中檢視與修改：

``` text
0041:	--------
	--------
	--------
	--------
	---##---
	…
```

每個字形以 `碼位:` 開頭，後接 16 列以定位字元（Tab）縮排的像素（第一列與碼位在同一行），字形之間以空白行分隔。五種字寬（4、8、12、16 與 20 像素）皆支援讀寫：

``` python
from pathlib import Path

from unifont_utils.formats import from_hexdraw, to_hexdraw

Path("unifont.txt").write_text(to_hexdraw(glyphs), encoding="utf-8")
glyphs = from_hexdraw(Path("unifont.txt").read_text(encoding="utf-8"))
```

若字形不足或超過 16 列、各列寬度不一致，或包含 `#` 與 `-` 以外的字元，`from_hexdraw` 會拋出 `ValueError` 例外。

## TrueType 與 OpenType

`save_opentype` 透過 [fontTools](https://fonttools.readthedocs.io/) 產生 TrueType（`ttf`，預設）或 CFF OpenType（`otf`）向量字型。每個點亮像素會繪製為方形輪廓（相鄰列中左右端點相同的連續像素段會合併為單一縱向矩形），em 為 1024 單位，每像素 64 單位，上升部 14 像素、下降部 2 像素：

``` python
from unifont_utils.formats import read_combining, save_opentype

save_opentype(glyphs, "unifont.ttf")
save_opentype(
    glyphs,
    "unifont.otf",
    family="Unifont Sample",
    font_format="otf",
    combining=read_combining("combining.txt"),
    nonprinting=["00AD", "200B"],
)
```

- `combining` 傳入組合字元及其水平像素偏移量後，對應輪廓會按偏移量平移，且前進寬度設為 `0`。
- `nonprinting` 所列碼位的前進寬度同樣設為 `0`。
- 匯出的字型不產生 GPOS 錨點、內嵌點陣圖或平滑曲線。

!!! warning
    單一 OpenType 字型最多容納 65535 個字形，扣除必備的 `.notdef` 後最多可寫入 65534 個字形。字形數量超出上限時會拋出 `ValueError` 例外，請先透過 [`select_range`](operations.md#擷取子集) 等方法擷取子集。

## 資料表

GNU Unifont 與 Unicode 使用純文字表格記錄輔助資料，`unifont_utils.formats` 提供了對應的讀取函式：

| 函式 | 適用檔案 | 行格式與註解 | 回傳值 |
| --- | --- | --- | --- |
| `read_combining` | GNU Unifont 的 `combining.txt` | 每行 `碼位:偏移`，`#` 後為註解 | `{碼位: 整數偏移}` |
| `read_blocks` | Unicode 的 `Blocks.txt` | 每行 `起始..結束; 名稱`，`#` 後為註解 | `[(起始, 結束, 名稱)]` |
| `read_ranges` | `unihexfill` 的區間檔案 | 每行一個碼位或 `起始 結束`，`;` 後為註解 | `[(起始, 結束)]` |

檔案內容格式有誤時，函式會拋出包含檔名與行號的 `ValueError` 例外。
