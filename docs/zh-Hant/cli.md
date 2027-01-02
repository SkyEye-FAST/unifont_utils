# 命令列工具

本專案提供名為 `unifont-utils` 的命令列工具，安裝 `unifont-utils` 套件後會自動加入系統路徑。

可使用 `--help` 檢視全域或各子命令的說明訊息：

``` shell
unifont-utils --help
unifont-utils --version
unifont-utils hex add --help
```

指令依用途分為四組：

| 指令 | 用途 |
| --- | --- |
| `hex` | 查詢、新增、修改、刪除、檢查與批次處理 `.hex` 檔案 |
| `convert` | 在 `.hex` 與影像、碼位頁、BDF、hexdraw 純文字及 OpenType 字型之間轉換 |
| `generate` | 依演算法產生碼位方框、點字與 Kinya 字形 |
| `download` | 下載官方釋出的 `.hex` 檔案 |

各子命令共用下列常用選項：

| 選項 | 說明 |
| --- | --- |
| `-p`, `--path` | 輸入檔案路徑 |
| `-o`, `--output` | 輸出檔案路徑 |
| `-c`, `--code_point` | 十六進位碼位（用於 `hex` 指令群組） |
| `-s`, `--hex` | `.hex` 十六進位點陣圖字串 |
| `-c`, `--color_scheme` | 影像的[配色方案](color_scheme.md)（用於 `convert` 指令群組） |
| `-f`, `--format` | 影像格式，省略時依副檔名推斷 |
| `--extended` | 讀寫或檢查 `.hex` 檔案時允許 4、12 與 20 像素擴充字寬（預設僅允許 8 與 16） |

輸入有誤（例如碼位不存在、點陣圖格式錯誤或檔案無法讀取）時，指令會印出 `Error: <原因>` 並以狀態碼 `1` 結束。

## `hex`

### 編輯單一字形

| 子命令 | 說明 |
| --- | --- |
| `hex add -p <檔案> -c <碼位> -s <點陣圖>` | 新增字形，若碼位已存在則報錯 |
| `hex replace -p <檔案> -c <碼位> -s <點陣圖>` | 替換既有碼位的點陣圖 |
| `hex delete -p <檔案> -c <碼位>` | 刪除指定碼位 |

未指定 `-o/--output` 時，這三個指令預設會將結果另存為 `<原檔名>_edited.hex`。若要直接覆寫原檔案，可加上 `--overwrite`（同時指定 `-o` 時以 `-o` 為準）：

``` shell
unifont-utils hex add -p unifont.hex -c 10FFFD -s 00000000000000000000000000000000
unifont-utils hex replace -p unifont.hex -c 4E01 -s 00007FFC01000100010001000100010001000100010001000100010005000200 --overwrite
unifont-utils hex delete -p unifont_edited.hex -c 10FFFD -o result.hex
```

### 檢視與查詢字形

`hex view` 會在終端機繪製指定碼位的字形，並列出每一列的十六進位與二進位資料。`hex query` 會輸出指定碼位的 `.hex` 點陣圖字串，加上 `--pure` 後只輸出點陣圖本身：

``` shell
unifont-utils hex view -p unifont.hex -c 5B57
unifont-utils hex query -p unifont.hex -c 5B57
unifont-utils hex query -p unifont.hex -c 5B57 --pure
```

### 檢查與批次處理

下列子命令對應 Python API 中的 [`check_hex_file`](formats.md#hex-檔案檢查) 與[批次處理](operations.md)：

| 子命令 | 說明 |
| --- | --- |
| `hex check -p <檔案>` | 檢查格式錯誤、重複碼位與未排序行，發現問題時以狀態碼 `1` 結束 |
| `hex merge <檔案...> -o <輸出>` | 依序合併多個 `.hex` 檔案，同碼位時後面的檔案覆寫前面的檔案 |
| `hex subset -p <檔案> --start <起始> --end <結束> -o <輸出>` | 擷取閉區間內的字形 |
| `hex stats -p <檔案> [--blocks Blocks.txt]` | 以 JSON 輸出總字形數、各字寬數量、各頁字形數及選用的區塊涵蓋率 |
| `hex diff <舊檔案> <新檔案>` | 以 JSON 輸出新增、刪除與修改的碼位 |
| `hex rotate -p <檔案> [-n <次數>] -o <輸出>` | 順時針旋轉每個字形 `n` 個 90 度（結果皆為 16×16）。`-n 0` 僅將寬度不超過 16 像素的字形置中，含 20 像素字形時報錯 |
| `hex circles -p <檔案> --combining combining.txt [--nonprinting <檔案>] -o <輸出>` | 為 8 或 16 像素寬的組合字元繪製虛線圓圈 |
| `hex hangul -p <檔案> [--kind <種類>] -o <輸出>` | 擷取無終聲韓文音節（`no-final`，預設）或 KS X 1001 音節（`ksx1001`） |

``` shell
unifont-utils hex check -p unifont.hex
unifont-utils hex merge unifont.hex custom.hex -o merged.hex
unifont-utils hex subset -p merged.hex --start 0020 --end 007E -o latin.hex
unifont-utils hex stats -p merged.hex --blocks Blocks.txt
unifont-utils hex diff unifont.hex merged.hex
```

## `convert`

### 單一字形影像

`convert single` 可在單串點陣圖（支援 4、8、12、16、20 像素字寬）與影像之間互相轉換。`hex2img` 預設使用 `black_and_white` 配色，`img2hex` 省略 `-c` 時會自動讀取 PNG 中繼資料或偵測配色：

``` shell
unifont-utils convert single hex2img -s 0000000018242442427E424242420000 -o A.png
unifont-utils convert single hex2img -s 0000000018242442427E424242420000 -o A.png -c transparent_and_white
unifont-utils convert single img2hex -p A.png
```

### 碼位頁影像

`convert page` 透過 `-g/--page` 指定十六進位頁號（例如 `00`、`4E`），在 `.hex` 檔案與 576×544 整頁影像之間轉換（目標頁字形須為 8 或 16 像素寬，配置說明見[影像與碼位頁](images.md#碼位頁影像)）：

``` shell
unifont-utils convert page hex2img -p unifont.hex -g 4E -o page_4E.png
unifont-utils convert page img2hex -p page_4E.png -g 4E -o page_4E.hex
```

### 字型與其他格式

對應的 Python 函式說明請見[字型格式](formats.md)：

| 子命令 | 說明 |
| --- | --- |
| `convert font export -p <檔案> -o <輸出> --format <格式>` | 匯出 BDF（`bdf`）、TrueType（`ttf`）或 CFF OpenType（`otf`）字型 |
| `convert font import-bdf -p <BDF檔案> -o <輸出>` | 將 BDF 字型轉換為 `.hex` 檔案（支援五種字寬） |
| `convert font hex2text -p <檔案> -o <輸出>` | 轉換為 GNU hexdraw 純文字 |
| `convert font text2hex -p <文字檔> -o <輸出>` | 將 GNU hexdraw 純文字轉換為 `.hex` 檔案 |
| `convert font columns -p <檔案> -o <輸出>` | 按欄輸出字形資料，格式同 `unihexpose` |
| `convert font images -p <檔案> -d <目錄> [-f BMP\|PNG]` | 將每個字形單獨儲存為 BMP（預設）或 PNG 影像 |
| `convert font overview -p <檔案> -o <輸出> [--plane <平面>]` | 將指定 Unicode 平面繪製為 4096×4096 總覽圖（字寬須不超過 16 像素） |

`convert font export` 另支援下列選項：

- `--family`：字型家族名稱，預設為 `Unifont`。
- `--combining`：僅適用於 `ttf`/`otf`，傳入 GNU Unifont 的 `combining.txt`，按偏移量平移組合字元並將前進寬度設為 `0`。
- `--nonprinting`：僅適用於 `ttf`/`otf`，傳入一個 `.hex` 檔案，將其中所列碼位的前進寬度設為 `0`。

``` shell
unifont-utils convert font export -p latin.hex -o latin.otf --format otf --family "Unifont Latin"
unifont-utils convert font hex2text -p latin.hex -o latin.txt
unifont-utils convert font text2hex -p latin.txt -o latin.hex
```

## `generate`

依演算法產生字形並儲存為 `.hex` 檔案（參見[字形產生](generators.md)）：

| 子命令 | 說明 |
| --- | --- |
| `generate filler [-r <起始> <結束>]... [--file <區間檔案>] -o <輸出>` | 為區間內的碼位產生十六進位方框，效果同 `unihexfill` |
| `generate braille -o <輸出>` | 產生 `U+2800` 至 `U+28FF` 的 256 個點字字形 |
| `generate kinya -o <輸出>` | 產生 CSUR 中的 3696 個 Kinya 音節字形 |

`generate filler` 的 `-r/--range` 可重複傳入多組起訖碼位，`--file` 用來讀取 `unihexfill` 區間檔案，兩者至少需提供其一：

``` shell
unifont-utils generate filler -r E000 E0FF -r F0000 F00FF -o filler.hex
unifont-utils generate braille -o braille.hex
```

## `download`

下載並解壓縮官方釋出的 `.hex` 檔案：

| 選項 | 說明 |
| --- | --- |
| `-v`, `--version` | Unifont 版本號（`>=7.0.0`），省略時下載最新版本 |
| `-t`, `--variant` | 發行變體，預設為 `unifont_all`，可用選項見[下載器](downloader.md#發行變體) |
| `-o`, `--output` | 輸出檔案路徑，預設為 `./<variant>-<version>.hex` |
| `-f`, `--force` | 覆寫已存在的同名輸出檔案 |
| `--timeout` | 網路逾時秒數，預設為 `30` |

``` shell
unifont-utils download
unifont-utils download -v 17.0.03 -t unifont_jp -o unifont_jp.hex --force
```
