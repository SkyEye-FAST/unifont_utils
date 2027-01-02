# 配色方案

Unifont 點陣圖常會以不同的配色儲存為影像。例如 GNU 官方點陣圖採用「白色為 `0`、黑色為 `1`」，Minecraft 字型貼圖則採用「透明為 `0`、白色為 `1`」。

本套件透過 `ColorScheme` 列舉內建了四種常用配色方案：

| 配色方案名稱 | 列舉成員 | 前景色（`1`） | 背景色（`0`） | 範例影像 |
| --- | --- | --- | --- | --- |
| `black_and_white` | `BLACK_AND_WHITE` | 黑色 | 白色 | ![black_and_white](../assets/images/black_and_white.png) |
| `inverted_black_and_white` | `INVERTED_BLACK_AND_WHITE` | 白色 | 黑色 | ![inverted_black_and_white](../assets/images/inverted_black_and_white.png) |
| `transparent_and_white` | `TRANSPARENT_AND_WHITE` | 白色 | 透明 | ![transparent_and_white](../assets/images/transparent_and_white.png) |
| `transparent_and_black` | `TRANSPARENT_AND_BLACK` | 黑色 | 透明 | ![transparent_and_black](../assets/images/transparent_and_black.png) |

## `ColorScheme` 類別

函式庫中所有可指定配色方案的地方，都可以傳入名稱字串或 `ColorScheme` 列舉成員。

``` python
from unifont_utils import ColorScheme

scheme = ColorScheme("transparent_and_white")
scheme is ColorScheme.TRANSPARENT_AND_WHITE  # True
scheme.background  # (0, 0, 0, 0)
scheme.foreground  # (255, 255, 255, 255)
scheme.opaque  # ColorScheme.INVERTED_BLACK_AND_WHITE
```

顏色皆以 RGBA 四元組表示：白色為 `(255, 255, 255, 255)`，黑色為 `(0, 0, 0, 255)`，透明為 `(0, 0, 0, 0)`。`opaque` 屬性會回傳對應的不透明配色方案，供 BMP 等不支援透明色版的影像格式使用。

## 自動偵測

讀取影像時若未指定 `color_scheme`，會優先讀取 [`save_glyph_image`](images.md#單一字形影像) 寫入 PNG 檔案的配色中繼資料。若檔案中沒有中繼資料，則按下列規則自動偵測：

- 影像中含有透明像素時，將透明視為背景色。
- 影像中沒有透明像素時，將右上角像素的顏色視為背景色。

若呼叫時明確傳入了 `color_scheme` 參數，則一律以傳入的方案為準，優先於 PNG 中繼資料。

!!! note
    影像中若出現白、黑、透明以外的顏色，或同一張影像同時包含這三種顏色，都會拋出 `ValueError` 例外。整張只有單一顏色的影像一律會讀成空白字形。

也可以直接呼叫 `ColorScheme.detect` 方法，傳入像素串列與一個已知屬於背景的像素顏色：

``` python
from unifont_utils.colors import BLACK, WHITE

ColorScheme.detect([WHITE, BLACK, WHITE], background=WHITE)  # BLACK_AND_WHITE
```

## 像素轉換

`to_rgba` 方法可將 `0` 與 `1` 組成的像素串列轉換為 RGBA 顏色串列，`to_data` 方法則將顏色串列轉換回 `0` 與 `1`。遇到不屬於該配色方案的顏色時，`to_data` 會拋出 `ValueError` 例外。

``` python
colors = ColorScheme.BLACK_AND_WHITE.to_rgba([0, 1])  # [WHITE, BLACK]
ColorScheme.BLACK_AND_WHITE.to_data(colors)  # [0, 1]
```
