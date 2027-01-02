# 字形產生

`unifont_utils.generators` 模組移植了 GNU Unifont 中依演算法產生字形的程式，產出的字形與 GNU Unifont 18.0.01 一致。原版程式以 GPL-2.0-or-later 授權釋出，原作者資訊記載於模組說明字串中。

``` python
from unifont_utils.generators import braille_glyphs, code_point_glyph, fill_ranges, kinya_glyphs
```

## 碼位方框

`code_point_glyph` 會為指定碼位產生一個 16×16 的方框字形，內部以反色的十六進位數字標示碼位，效果與官方的 `unihexgen` 一致。基本多文種平面的碼位分上下兩列顯示、每列 2 位數字，其他平面的碼位分上下兩列顯示、每列 3 位數字：

``` python
box = code_point_glyph("E000")
```

`fill_ranges` 可為一組閉區間內的所有碼位批次產生方框字形，效果與 `unihexfill` 一致。傳入的區間若有重疊或相鄰部分會自動合併，代理區碼位（`U+D800` 至 `U+DFFF`）會自動略過，其餘每個碼位只會產生一次：

``` python
boxes = fill_ranges([("E000", "E0FF"), ("F0000", "F00FF")])
```

區間清單也可以透過 [`read_ranges`](formats.md#資料表) 從 `unihexfill` 格式的純文字檔讀取。

## 點字（Braille）

`braille_glyphs` 會產生 `U+2800` 至 `U+28FF` 的全部 256 個 8×16 點字圖案，輸出與 `hexbraille` 一致。未凸起的點位也會以單像素小點標出：

``` python
braille = braille_glyphs()
```

## Kinya 音節

`kinya_glyphs` 會產生 CSUR 私用區中 `U+F0000` 至 `U+F0E6F` 的全部 3696 個 Kinya 音節字形，輸出與 `hexkinya` 一致：

``` python
kinya = kinya_glyphs()
```

命令列中的對應子命令為 `generate filler`、`generate braille` 與 `generate kinya`，參見[命令列工具](cli.md#generate)。
