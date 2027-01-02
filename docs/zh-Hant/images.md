# 影像與碼位頁

由於製作與修改字形常會直接編輯影像，`unifont_utils.formats` 模組提供了一組在字形與影像之間互相轉換的函式。其中涉及的顏色規則請見[配色方案](color_scheme.md)。

## 單一字形影像

`save_glyph_image` 用來將單一 `Glyph` 儲存為影像，`load_glyph_image` 則從影像讀取字形。五種支援的字寬（4×16、8×16、12×16、16×16 與 20×16）皆可直接讀寫：

``` python
from unifont_utils.formats import load_glyph_image, save_glyph_image

save_glyph_image(glyph, "5B57.png")
save_glyph_image(glyph, "5B57.png", color_scheme="transparent_and_white")

glyph = load_glyph_image("5B57", "5B57.png")
glyph = load_glyph_image("5B57", "5B57.png", color_scheme="transparent_and_white")
```

- 輸出格式預設依副檔名推斷，也可以透過 `img_format` 參數指定 Pillow 支援的格式名稱。
- 讀取影像時若省略 `color_scheme`，會優先讀取 `save_glyph_image` 寫入 PNG 檔案的配色中繼資料。沒有中繼資料時則按[自動偵測規則](color_scheme.md#自動偵測)判斷配色。
- 影像尺寸不屬於上述五種規格之一時，會拋出 `ValueError` 例外。

!!! warning
    BMP 格式無法保存透明度資訊。選用透明背景的配色方案並儲存為 BMP 時，會自動改用對應的不透明方案：`transparent_and_black` 會改為 `black_and_white`，`transparent_and_white` 會改為 `inverted_black_and_white`。

## 批次匯出與平面總覽圖

`save_glyph_images` 會將字形集中的每個字形分別存成目錄裡的 `U+<碼位>.<格式>` 影像（例如 `U+0041.bmp`），目標目錄不存在時會自動建立：

``` python
from unifont_utils.formats import save_glyph_images

save_glyph_images(glyphs, "images", img_format="PNG")
```

`save_plane_image` 會把整個 Unicode 平面（平面編號 `0` 至 `16`，預設為 `0`）繪製在一張 4096×4096 的白底黑字影像上：

``` python
from unifont_utils.formats import save_plane_image

save_plane_image(glyphs, "plane0.png", plane=0)
```

影像中每個碼位佔一個 16×16 的方格。碼位的低 8 位元決定欄號，往上的 8 位元決定列號，例如 `U+4E2D` 位於第 `0x4E` 列、第 `0x2D` 欄。平面總覽圖支援寬度不超過 16 像素的字形（較窄的字形靠左繪製），若目標平面中含有 20 像素寬的字形則會拋出 `ValueError` 例外。

## 碼位頁影像

碼位頁影像用來按頁（每頁連續 256 個碼位）與 `.hex` 資料互相轉換，網格配置與 GNU Unifont 的 `unihex2bmp` 一致。整張影像固定為 576×544 像素，由 18 欄、17 列共 306 個 32×32 像素的儲存格組成：首列與首欄為十六進位標頭，其餘 16×16 個儲存格中，碼位 `頁號 × 256 + offset` 位於第 `offset >> 4` 欄、第 `offset & 0xF` 列。

### 繪製碼位頁影像

`hex_page_to_image` 會回傳 Pillow 的 `Image` 物件，方便在記憶體中繼續處理。`save_page_image` 則直接儲存為影像檔案：

``` python
from unifont_utils.formats import hex_page_to_image, save_page_image

save_page_image(glyphs, "4E", "page_4E.png")
save_page_image(glyphs, 0x4E, "page_4E.png", color_scheme="transparent_and_white")
image = hex_page_to_image(glyphs, "4E")
```

- `page` 參數可傳入十六進位字串或整數，範圍為 `0` 至 `0x10FF`。
- `black_and_white` 方案會產生灰階影像（`"L"` 模式），其他配色方案則產生 `"RGBA"` 影像。儲存為 BMP 時同樣會自動轉為不透明方案。
- 碼位頁格式僅支援標準的 8 像素與 16 像素字寬。若目標頁內含有 4、12 或 20 像素寬的字形，會拋出 `ValueError` 例外。

### 從碼位頁影像讀回字形

編輯完碼位頁影像後，可使用 `image_to_hex_page` 將非空白字形讀取為新的 `GlyphSet`，再合併回原本的字形集：

``` python
from unifont_utils.formats import image_to_hex_page
from unifont_utils.operations import merge_glyph_sets

page = image_to_hex_page("page_4E.png", "4E")
glyphs = merge_glyph_sets(glyphs, page)  # 以影像中的字形覆寫原有字形
```

- 影像尺寸必須為 576×544 像素，否則會拋出 `ValueError` 例外。
- 空白儲存格會自動略過。省略 `color_scheme` 時會自動偵測配色方案。
- 儲存格右半部（後 8 欄）含有點亮像素時，字形按 16 像素寬讀取，否則按 8 像素寬讀取。因此，右半部全空的 16 像素寬字形讀回後會被辨識為 8 像素寬。

命令列中的對應子命令為 `convert single`、`convert page`、`convert font images` 與 `convert font overview`，參見[命令列工具](cli.md#convert)。
