# 字形集

`GlyphSet` 類別用來保存與管理一組字形。它以正規化後的碼位為鍵保存字形，走訪或寫入檔案時一律按碼位的數值順序排列。

## 建立字形集

直接呼叫 `GlyphSet()` 可建立一個空白字形集。也可以在建立時傳入一組 `Glyph` 物件，或 `(code_point, hex_str)` 形式的元組：

``` python
from unifont_utils import Glyph, GlyphSet

empty_set = GlyphSet()
glyphs = GlyphSet([Glyph("0041", "0" * 32), ("4E00", "0" * 64)])
```

!!! note
    若傳入的資料中同一個碼位重複出現，`GlyphSet` 會拋出 `ValueError` 例外。像 `"41"` 與 `0x41` 這類寫法不同但指向同一碼位的鍵，同樣視為重複。

## 讀寫 `.hex` 檔案

可使用 `load_hex_file` 方法從 `.hex` 檔案載入字形集，修改後再用 `save_hex_file` 儲存為 `.hex` 檔案：

``` python
glyphs = GlyphSet.load_hex_file("unifont.hex")
glyphs.save_hex_file("output.hex")
```

- 讀取檔案時會自動略過空白行。預設情況下 `extended=False`，只接受標準的 8×16 與 16×16 字形。若檔案中含有 4×16、12×16 或 20×16 的擴充字寬字形，請傳入 `extended=True`。
- 檔案中出現格式錯誤的行或重複碼位時，`load_hex_file` 會拋出 `ValueError` 例外，並在錯誤訊息中標明檔名與行號。
- `save_hex_file` 會按碼位遞增順序儲存所有字形，採用 UTF-8 編碼與 `\n` 換行符號，並透過原子寫入寫回磁碟。

!!! tip
    如果只想檢查檔案而不載入記憶體，可使用 [`check_hex_file`](formats.md#hex-檔案檢查) 函式。它會一次列出檔案中的所有問題，不會在遇到第一處錯誤時就停下來。

## 查詢與走訪字形

`GlyphSet` 提供與 Python 字典及集合相近的操作語法：

``` python
glyph = glyphs["0041"]  # 也可寫成 glyphs[0x41] 或 glyphs["41"]
maybe = glyphs.get("0042")  # 不存在時回傳 None
"0041" in glyphs  # True
len(glyphs)  # 字形總數
glyphs.code_points  # 按數值排序的碼位串列，例如 ["0041", "4E00"]

for glyph in glyphs:
    print(glyph.label)
```

碼位的不同寫法（例如 `"41"`、`"0041"`、`"000041"` 與 `0x41`）在內部都對應同一個鍵。使用 `glyphs[code_point]` 存取不存在的碼位時，會拋出 `KeyError` 例外。

若需要走訪或統計某個閉區間內的字形，可使用 `iter_range(start, end)` 與 `count_range(start, end)` 方法：

``` python
for glyph in glyphs.iter_range("4E00", "9FFF"):
    ...

cjk_count = glyphs.count_range("4E00", "9FFF")
```

`glyphs.mapping` 屬性會回傳內部字典的唯讀映射檢視，鍵為正規化碼位字串，值為 `Glyph` 物件。

## 修改字形

`GlyphSet` 提供四個新增、更新與刪除字形的方法，分別對應不同的碼位檢查規則：

| 方法 | 碼位已存在時 | 碼位不存在時 |
| --- | --- | --- |
| `add_glyph(glyph)` | 拋出 `ValueError` | 新增字形 |
| `update_glyph(glyph)` | 替換原有字形 | 拋出 `KeyError` |
| `set_glyph(glyph)` | 替換原有字形 | 新增字形 |
| `remove_glyph(code_point)` | 刪除並回傳該 `Glyph` 物件 | 拋出 `KeyError` |

前三個方法都可以傳入 `Glyph` 物件，也可以傳入 `(code_point, hex_str)` 元組：

``` python
glyphs.add_glyph(("0042", "0" * 32))
glyphs.update_glyph(Glyph("0042", "F" * 32))
glyphs.set_glyph(("0043", "0" * 32))
removed = glyphs.remove_glyph("0043")
```

!!! warning
    `GlyphSet` 內部保存的是 `Glyph` 物件本身。直接修改從字形集中取出的 `Glyph` 物件，也會一併改變字形集裡的內容。

    若需要一份互不影響的獨立複本，請呼叫 `copy()` 方法：

    ``` python
    backup = glyphs.copy()
    ```

當兩個字形集所包含的字形完全相同時，兩者視為相等。字形集的合併、範圍擷取與差異比對等操作，請見[批次處理](operations.md)。
