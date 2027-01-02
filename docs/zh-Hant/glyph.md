# 字形

## `.hex` 格式字串

在 Unifont 的 `.hex` 檔案中，每一行代表一個字形，由 Unicode 碼位與十六進位點陣圖字串組成，中間以冒號分隔。舉例來說，拉丁字母「A」（U+0041）在 `.hex` 檔案中這一行寫作：

``` text
0041:0000000018242442427E424242420000
```

Unifont 字形的高度固定為 16 像素，官方標準寬度為 8 像素或 16 像素。點陣圖由上而下逐行排列，每個十六進位字元代表橫向連續的 4 個像素，最高位元在左。因此，寬 8 像素的字形共有 32 個十六進位字元，寬 16 像素的字形共有 64 個十六進位字元。

若逐行展開對照，上面這段字串所表示的資料如下：

``` text
00 00000000 --------
00 00000000 --------
00 00000000 --------
00 00000000 --------
18 00011000 ---##---
24 00100100 --#--#--
24 00100100 --#--#--
42 01000010 -#----#-
42 01000010 -#----#-
7E 01111110 -######-
42 01000010 -#----#-
42 01000010 -#----#-
42 01000010 -#----#-
42 01000010 -#----#-
00 00000000 --------
00 00000000 --------
```

除了官方標準的 8 像素與 16 像素寬度外，Unifont Utils 也支援 4、12 與 20 像素三種擴充字寬，高度同樣為 16 像素，分別對應 16、48 與 80 個十六進位字元。

## 建立 `Glyph` 物件

`Glyph` 類別用來儲存單一字形的 Unicode 碼位與點陣圖資料。建立 `Glyph` 物件時，需傳入 Unicode 碼位與 `.hex` 點陣圖字串：

``` python
from unifont_utils import Glyph

hex_string = "020001007FFE400280041FE0004000800100FFFE010001000100010005000200"
glyph = Glyph("5B57", hex_string)
glyph = Glyph(0x5B57, hex_string)
glyph = Glyph(23383, hex_string)
```

也可以使用 `Glyph.init_from_hex(code_point, hex_str)` 方法，效果與直接呼叫 `Glyph(code_point, hex_str)` 相同。

!!! warning
    碼位必須為 `str` 或 `int` 型別，範圍介於 `U+0000` 至 `U+10FFFF` 之間（不含 `U+D800` 至 `U+DFFF` 代理區），否則會拋出 `ValueError` 例外。

    若碼位為 `str` 型別，一律按十六進位解析，大小寫不拘，且不包含前綴 `U+`。**請注意不要把十進位整數誤當成字串傳入**：`Glyph("23383", ...)` 代表的是 `U+23383`，十進位 23383 對應的碼位則是 `U+5B57`。

    點陣圖字串的長度必須為 16、32、48、64 或 80 個字元，且只能包含十六進位字元，否則同樣會拋出 `ValueError` 例外。

除了直接傳入十六進位點陣圖，也可以透過 `from_data` 方法從像素序列建立字形，或用 `parse` 方法解析 `.hex` 檔案中的單行記錄：

``` python
glyph = Glyph.from_data("0041", [0] * 128)  # 8×16，共 128 個像素
glyph = Glyph.parse("0041:0000000018242442427E424242420000")
```

!!! note
    `Glyph.parse` 預設啟用 `extended=True`，接受全部五種字寬。若只允許 8 像素或 16 像素的標準字寬，可傳入 `extended=False`。

## 讀取字形資訊

可透過 `Glyph` 物件的屬性檢視字元與點陣圖資訊：

| 屬性 | 說明 | 範例 |
| --- | --- | --- |
| `code_point` | 正規化後的碼位字串：基本多文種平面（BMP）為 4 位，其他平面為 6 位 | `"5B57"`、`"01F600"` |
| `label` | 帶 `U+` 前綴的碼位標記，不補多餘的前導零 | `"U+5B57"`、`"U+1F600"` |
| `character` | 碼位對應的字元 | `"字"` |
| `unicode_name` | Unicode 字元名稱，未命名的碼位會回傳空字串 `""` | `"CJK UNIFIED IDEOGRAPH-5B57"` |
| `hex_str` | 大寫的 `.hex` 點陣圖字串 | `"0200…0200"` |
| `width` | 字形寬度（像素），可能為 `4`、`8`、`12`、`16` 或 `20` | `16` |
| `data` | 從左上角開始逐行排列的像素串列，元素為 `0` 或 `1` | `[0, 0, 0, 0, 0, 0, 1, …]` |

`str(glyph)` 會回傳該字形在 `.hex` 檔案中的單行文字，例如 `"5B57:0200…0200"`。當兩個 `Glyph` 物件的碼位與點陣圖都相同時，兩者視為相等。

## 修改點陣圖

`glyph.data` 每次讀取都會回傳一個新的串列，直接修改該串列不會改變字形本身。修改完串列後再指派回 `glyph.data` 即可更新點陣圖，也可以直接指派新的字串給 `glyph.hex_str`：

``` python
data = glyph.data
data[0] = 1  # 點亮左上角的像素
glyph.data = data

glyph.hex_str = "00" * 32
```

!!! note
    指派給 `glyph.data` 的像素總數必須為 64（4×16）、128（8×16）、192（12×16）、256（16×16）或 320（20×16），否則會拋出 `ValueError` 例外。

`Glyph` 物件建立後，碼位無法變更。若需要一份獨立的複本，可呼叫 `glyph.copy()` 方法，修改複本不會影響原字形。

## 在終端機印出字形

使用 `print_glyph` 函式即可在終端機直接印出字形，無須先存成影像就能快速檢視目前儲存的點陣圖。

這項功能以 [Rich](https://rich.readthedocs.io/) 實作，終端機需支援 ANSI 跳脫序列。在 Windows 系統上，請使用 Windows Terminal 等現代終端機環境，舊版傳統主控台可能無法正常顯示色塊。

``` python
from unifont_utils import print_glyph

print_glyph(glyph)
```

![print_glyph](../assets/images/print_glyph.svg)

`print_glyph` 也支援在每一行前列出對應的十六進位與二進位資料，可透過 `show_hex` 與 `show_bits` 參數開啟：

``` python
print_glyph(glyph, show_hex=True, show_bits=True)
```

![print_glyph 顯示每行資料](../assets/images/print_glyph_rows.svg)

`color_scheme` 參數用來指定顯示配色，預設為白底黑字的 `black_and_white`。由於終端機沒有影像中的透明色版，選用透明背景的配色方案時，背景部分會直接顯示終端機本身的底色。詳見[配色方案](color_scheme.md)。

``` python
print_glyph(glyph, color_scheme="inverted_black_and_white")
```

![反色顯示](../assets/images/print_glyph_inverted.svg)

若需要將輸出導向其他位置（例如錄製成 SVG 檔案），可透過 `console` 參數傳入自訂的 Rich `Console` 物件。

## 與影像互相轉換

單一字形與影像之間的讀寫函式位於 `unifont_utils.formats` 模組，詳細用法請見[影像與碼位頁](images.md)。
