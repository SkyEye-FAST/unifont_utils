# 批次處理

`unifont_utils.operations` 模組提供針對字形集與字形的批次處理函式。除非另有說明，這些函式都會回傳新的 `GlyphSet` 或 `Glyph` 物件，不會修改傳入的原物件。

``` python
from unifont_utils.operations import merge_glyph_sets, select_range
```

## 合併字形集

`merge_glyph_sets` 會依參數順序合併多個字形集。同一個碼位出現在多個字形集中時，後面的字形會覆寫前面的字形，行為與 GNU 的 `hexmerge` 相同：

``` python
merged = merge_glyph_sets(base, overrides)
```

## 擷取子集

`select_range` 用來擷取閉區間內的字形，回傳新的 `GlyphSet`：

``` python
latin = select_range(glyphs, "0020", "007E")
```

`select_hangul` 用來從韓文音節範圍（`U+AC00` 至 `U+D7A3`）擷取常用子集。預設會擷取全部 399 個無終聲（收音）音節，傳入 `ksx=True` 時則會擷取 KS X 1001 標準收錄的 2350 個音節：

``` python
from unifont_utils.operations import select_hangul

no_final = select_hangul(glyphs)
ksx1001 = select_hangul(glyphs, ksx=True)
```

## 統計

`page_counts` 按每頁 256 個碼位統計各頁的字形數量，回傳以整數頁號為鍵的字典：

``` python
from unifont_utils.operations import page_counts

page_counts(glyphs)  # {0: 256, 1: 256, ...}
```

`coverage` 用來統計各個區塊中的已定義字形數。區塊參數為 `(start, end, name)` 元組序列，可直接搭配 [`read_blocks`](formats.md#資料表) 讀取 Unicode 的 `Blocks.txt` 檔案：

``` python
from unifont_utils.formats import read_blocks
from unifont_utils.operations import coverage

for block in coverage(glyphs, read_blocks("Blocks.txt")):
    print(block["name"], block["defined"], block["total"])
```

回傳串列中的每一項都是字典，包含 `name`、`start`、`end`、`defined`（現有字形數）與 `total`（區塊總碼位數）。

## 比較字形集

`diff_glyph_sets` 會比對兩個字形集，列出新增、刪除與點陣圖有變動的碼位：

``` python
from unifont_utils.operations import diff_glyph_sets

diff_glyph_sets(before, after)
# {"added": ["E000"], "removed": [], "changed": ["0041"]}
```

逐像素比較兩個字形的 `diff_glyphs` 函式，請見[圖案與差異](patterns.md#比較字形差異)。

## 變換與欄輸出

### 旋轉字形

`rotate_glyph` 會將字形順時針旋轉 90 度的整數倍，回傳結果固定為 16×16 像素。寬度小於 16 像素的字形（4、8 或 12 像素）會先在 16 像素寬的方格內水平置中，傳入 `quarter_turns=0` 時只置中而不旋轉。20 像素寬的字形無法放入 16×16 方格，會拋出 `ValueError` 例外：

``` python
from unifont_utils.operations import rotate_glyph

rotated = rotate_glyph(glyph)  # 順時針 90 度
upside_down = rotate_glyph(glyph, 2)  # 180 度
counterclockwise = rotate_glyph(glyph, -1)  # 逆時針 90 度
```

### 組合字元虛線圓圈

`add_combining_circles` 會在組合字元上疊加 GNU Unifont 使用的虛線圓圈。`offsets` 為組合字元碼位到水平像素偏移量的映射，可透過 [`read_combining`](formats.md#資料表) 從 GNU Unifont 的 `combining.txt` 讀取。列於 `nonprinting` 中的碼位（以及 `U+1107F` 與 `U+1D1A0`）不會繪製圓圈：

``` python
from unifont_utils.formats import read_combining
from unifont_utils.operations import add_combining_circles

circled = add_combining_circles(glyphs, read_combining("combining.txt"), nonprinting=["034F"])
```

需要畫圓圈的組合字元寬度必須為 8 或 16 像素，遇到其他擴充寬度時會拋出 `ValueError` 例外。

### 按欄序列化輸出

`column_hex` 會按欄（直行）序列化字形，供點陣顯示器控制器使用，輸出格式與 GNU 的 `unihexpose` 一致：先按欄輸出上半部 8 列，再按欄輸出下半部 8 列，每半欄佔 1 個位元組，最上方的像素位於最高位元：

``` python
from unifont_utils.operations import column_hex

column_hex(glyph)
```

!!! note
    `column_hex` 回傳的字串為按欄排列，不能直接當成一般逐列排列的 `.hex` 點陣圖字串傳給 `Glyph`。
