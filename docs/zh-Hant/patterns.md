# 圖案與差異

## 圖案搜尋與替換

在整理大量字形時，常會需要將某個部件批次替換成新的形狀。本套件使用 `SearchPattern` 與 `ReplacePattern` 兩個類別來表示搜尋與替換所用的圖案。

### 準備圖案

兩種圖案皆儲存從左上角開始、逐行排列的像素串列：

- `SearchPattern`：元素只能為 `0` 或 `1`。比對時只要求圖案中為 `1` 的位置在字形中也都是 `1`，圖案中為 `0` 的位置不參與比較。
- `ReplacePattern`：元素只能為 `-1`、`0` 或 `1`。其中 `0` 與 `1` 會寫入字形，`-1` 代表保留原像素不變。

!!! note
    圖案的寬度必須介於 3 到 20 像素之間，高度必須介於 3 到 16 像素之間，且像素總數必須等於 `寬度 × 高度`，否則會拋出 `ValueError` 例外。

#### 直接初始化

直接建立 `SearchPattern` 與 `ReplacePattern` 時，需傳入像素串列與圖案寬度。高度參數可省略，省略時會以像素總數除以寬度自動計算：

``` python
from unifont_utils import ReplacePattern, SearchPattern

search = SearchPattern([1, 1, 1, 1, 0, 1, 1, 1, 1], 3)
replace = ReplacePattern([-1, 0, -1, 0, 1, 0, -1, 0, -1], 3, 3)
```

#### 從影像載入

也可以先用繪圖軟體畫好小圖，再透過 `from_image` 方法從影像建立圖案物件：

``` python
search = SearchPattern.from_image("search.png")
replace = ReplacePattern.from_image("replace.png")
```

黑色像素代表 `1`，白色像素代表 `0`，透明像素代表 `-1`。

!!! note
    影像中的黑色必須為 `(0, 0, 0, 255)`，白色必須為 `(255, 255, 255, 255)`，透明必須為 `(0, 0, 0, 0)`。若含有其他顏色，或在 `SearchPattern` 的影像中出現透明像素，都會拋出 `ValueError` 例外。

### 搜尋與替換

準備好圖案後，可使用 `Glyph` 物件的三個方法執行搜尋與替換。

`find_matches` 方法會找出字形中的所有符合位置，回傳符合區域左上角的 `(row, col)` 座標串列。若圖案寬度大於字形寬度，則直接回傳空串列：

``` python
matches = glyph.find_matches(search)  # 例如 [(9, 0)]
```

`apply_pattern` 方法會在指定的左上角座標處寫入 `ReplacePattern`。若圖案超出字形邊界，會拋出 `ValueError` 例外：

``` python
glyph.apply_pattern(9, 0, replace)
```

`replace` 方法會將所有符合位置統一替換為相同尺寸的 `ReplacePattern`。所有符合位置會在替換開始前一次找出，替換後產生的新像素不會觸發二次比對：

``` python
glyph.replace(search, replace)
```

!!! tip
    若同一個字形中有多處符合位置、需要逐一確認是否替換，可使用 [UniPie](https://github.com/SkyEye-FAST/unipie) 提供的互動式圖案替換工具。

## 比較字形差異

### 取得差異

使用 `unifont_utils.operations` 中的 `diff_glyphs` 函式可逐像素比較兩個寬度相同的字形。傳入的參數可以是 `Glyph` 物件，也可以是 `.hex` 點陣圖字串：

``` python
from unifont_utils.operations import diff_glyphs

marks = diff_glyphs(before, after)
```

兩個字形寬度不一致時會拋出 `ValueError` 例外。回傳的串列按像素順序排列，每個標記的意義如下：

- `"0"`：兩個字形在該位置皆為 `0`。
- `"1"`：兩個字形在該位置皆為 `1`。
- `"+"`：第一個字形為 `0`、第二個字形為 `1`（新增像素）。
- `"-"`：第一個字形為 `1`、第二個字形為 `0`（刪除像素）。

### 印出差異

使用 `print_diff` 函式可在終端機並排檢視修改前、差異與修改後的字形。新增像素會以綠色標示，刪除像素會以紅色標示：

``` python
from unifont_utils import print_diff

print_diff(before, after)
```

下方的差異範例是將「過」左下方的辵部圖案「辶」替換為「⻎」的結果：

![print_diff](../assets/images/print_diff.svg)

`print_diff` 與 `print_glyph` 一樣支援 `color_scheme` 與 `console` 參數。若要比較兩個 `.hex` 檔案之間新增、刪除與修改了哪些碼位，請見[批次處理](operations.md#比較字形集)。
