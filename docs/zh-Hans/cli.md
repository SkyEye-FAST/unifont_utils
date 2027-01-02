# 命令行工具

本项目提供名为 `unifont-utils` 的命令行工具，安装 `unifont-utils` 包后会自动加入系统路径。

可以使用 `--help` 查看全局或子命令的帮助信息：

``` shell
unifont-utils --help
unifont-utils --version
unifont-utils hex add --help
```

命令按用途分为四组：

| 命令 | 用途 |
| --- | --- |
| `hex` | 查询、增删改、检查和批量处理 `.hex` 文件 |
| `convert` | 在 `.hex` 与图片、码位页、BDF、hexdraw 文本及 OpenType 字体之间转换 |
| `generate` | 按算法生成码位方框、盲文和 Kinya 字形 |
| `download` | 下载官方发布的 `.hex` 文件 |

各子命令共用以下常见选项：

| 选项 | 含义 |
| --- | --- |
| `-p`, `--path` | 输入文件路径 |
| `-o`, `--output` | 输出文件路径 |
| `-c`, `--code_point` | 十六进制码位（用于 `hex` 命令组） |
| `-s`, `--hex` | `.hex` 十六进制位图字符串 |
| `-c`, `--color_scheme` | 图片的[配色方案](color_scheme.md)（用于 `convert` 命令组） |
| `-f`, `--format` | 图片格式，省略时按文件扩展名推断 |
| `--extended` | 读写或检查 `.hex` 文件时允许 4、12 和 20 像素扩展字宽（默认仅允许 8 和 16） |

输入有误（如码位不存在、位图格式非法或文件无法读取）时，命令会打印 `Error: <原因>` 并以状态码 `1` 退出。

## `hex`

### 编辑单个字形

| 子命令 | 说明 |
| --- | --- |
| `hex add -p <文件> -c <码位> -s <位图>` | 新增字形，码位已存在时报错 |
| `hex replace -p <文件> -c <码位> -s <位图>` | 替换已有码位的位图 |
| `hex delete -p <文件> -c <码位>` | 删除指定码位 |

未指定 `-o/--output` 时，这三个命令默认将结果保存为 `<原文件名>_edited.hex`。如需直接覆盖原文件，可以加上 `--overwrite`（同时指定 `-o` 时以 `-o` 为准）：

``` shell
unifont-utils hex add -p unifont.hex -c 10FFFD -s 00000000000000000000000000000000
unifont-utils hex replace -p unifont.hex -c 4E01 -s 00007FFC01000100010001000100010001000100010001000100010005000200 --overwrite
unifont-utils hex delete -p unifont_edited.hex -c 10FFFD -o result.hex
```

### 查看与查询字形

`hex view` 在终端中渲染指定码位的字形，并列出每行的十六进制和二进制数据。`hex query` 输出指定码位的 `.hex` 位图字符串，加上 `--pure` 后只输出位图本身：

``` shell
unifont-utils hex view -p unifont.hex -c 5B57
unifont-utils hex query -p unifont.hex -c 5B57
unifont-utils hex query -p unifont.hex -c 5B57 --pure
```

### 检查与批量处理

以下子命令对应 Python API 中的 [`check_hex_file`](formats.md#hex-文件检查) 与[批量操作](operations.md)：

| 子命令 | 说明 |
| --- | --- |
| `hex check -p <文件>` | 检查格式错误、重复码位和未排序行，存在问题时以状态码 `1` 退出 |
| `hex merge <文件...> -o <输出>` | 按顺序合并多个 `.hex` 文件，同码位时后面的文件覆盖前面的文件 |
| `hex subset -p <文件> --start <起始> --end <结束> -o <输出>` | 提取闭区间内的字形 |
| `hex stats -p <文件> [--blocks Blocks.txt]` | 以 JSON 输出总字形数、各字宽数量、各页字形数及可选的区块覆盖率 |
| `hex diff <旧文件> <新文件>` | 以 JSON 输出新增、删除和修改的码位 |
| `hex rotate -p <文件> [-n <次数>] -o <输出>` | 顺时针旋转每个字形 `n` 个 90 度（结果均为 16×16）。`-n 0` 仅将宽度不超过 16 像素的字形居中，含 20 像素字形时报错 |
| `hex circles -p <文件> --combining combining.txt [--nonprinting <文件>] -o <输出>` | 为 8 或 16 像素宽的组合字符绘制虚线圆圈 |
| `hex hangul -p <文件> [--kind <种类>] -o <输出>` | 提取无收音谚文音节（`no-final`，默认）或 KS X 1001 音节（`ksx1001`） |

``` shell
unifont-utils hex check -p unifont.hex
unifont-utils hex merge unifont.hex custom.hex -o merged.hex
unifont-utils hex subset -p merged.hex --start 0020 --end 007E -o latin.hex
unifont-utils hex stats -p merged.hex --blocks Blocks.txt
unifont-utils hex diff unifont.hex merged.hex
```

## `convert`

### 单个字形图片

`convert single` 在单串位图（支持 4、8、12、16、20 像素字宽）与图片之间转换。`hex2img` 默认使用 `black_and_white` 配色，`img2hex` 省略 `-c` 时自动读取 PNG 元数据或检测配色：

``` shell
unifont-utils convert single hex2img -s 0000000018242442427E424242420000 -o A.png
unifont-utils convert single hex2img -s 0000000018242442427E424242420000 -o A.png -c transparent_and_white
unifont-utils convert single img2hex -p A.png
```

### 码位页图片

`convert page` 通过 `-g/--page` 指定十六进制页号（如 `00`、`4E`），在 `.hex` 文件与 576×544 整页图片之间转换（目标页字形须为 8 或 16 像素宽，布局说明见[图像与码位页](images.md#码位页图片)）：

``` shell
unifont-utils convert page hex2img -p unifont.hex -g 4E -o page_4E.png
unifont-utils convert page img2hex -p page_4E.png -g 4E -o page_4E.hex
```

### 字体与其他格式

对应 Python 函数说明请见[字体格式](formats.md)：

| 子命令 | 说明 |
| --- | --- |
| `convert font export -p <文件> -o <输出> --format <格式>` | 导出 BDF（`bdf`）、TrueType（`ttf`）或 CFF OpenType（`otf`）字体 |
| `convert font import-bdf -p <BDF文件> -o <输出>` | 将 BDF 字体转换为 `.hex` 文件（支持五种字宽） |
| `convert font hex2text -p <文件> -o <输出>` | 转换为 GNU hexdraw 文本 |
| `convert font text2hex -p <文本> -o <输出>` | 将 GNU hexdraw 文本转换为 `.hex` 文件 |
| `convert font columns -p <文件> -o <输出>` | 按列输出字形数据，格式同 `unihexpose` |
| `convert font images -p <文件> -d <目录> [-f BMP\|PNG]` | 将每个字形单独保存为 BMP（默认）或 PNG 图片 |
| `convert font overview -p <文件> -o <输出> [--plane <平面>]` | 将指定 Unicode 平面绘制为 4096×4096 总览图（字宽须不超过 16 像素） |

`convert font export` 还支持以下选项：

- `--family`：字体族名称，默认为 `Unifont`。
- `--combining`：仅用于 `ttf`/`otf`，传入 GNU Unifont 的 `combining.txt`，按偏移平移组合字符并将宽度设为 `0`。
- `--nonprinting`：仅用于 `ttf`/`otf`，传入一个 `.hex` 文件，将其中的码位宽度设为 `0`。

``` shell
unifont-utils convert font export -p latin.hex -o latin.otf --format otf --family "Unifont Latin"
unifont-utils convert font hex2text -p latin.hex -o latin.txt
unifont-utils convert font text2hex -p latin.txt -o latin.hex
```

## `generate`

按算法生成字形并保存为 `.hex` 文件（参见[字形生成](generators.md)）：

| 子命令 | 说明 |
| --- | --- |
| `generate filler [-r <起始> <结束>]... [--file <区间文件>] -o <输出>` | 为区间内的码位生成十六进制方框，效果同 `unihexfill` |
| `generate braille -o <输出>` | 生成 `U+2800` 至 `U+28FF` 的 256 个盲文字形 |
| `generate kinya -o <输出>` | 生成 CSUR 中的 3696 个 Kinya 音节字形 |

`generate filler` 的 `-r/--range` 可以重复传入多组起止码位，`--file` 用于读取 `unihexfill` 区间文件，两者至少需要提供一个：

``` shell
unifont-utils generate filler -r E000 E0FF -r F0000 F00FF -o filler.hex
unifont-utils generate braille -o braille.hex
```

## `download`

下载并解压官方发布的 `.hex` 文件：

| 选项 | 说明 |
| --- | --- |
| `-v`, `--version` | Unifont 版本号（`>=7.0.0`），省略时下载最新版本 |
| `-t`, `--variant` | 发行变体，默认为 `unifont_all`，可选项见[下载器](downloader.md#发行变体) |
| `-o`, `--output` | 输出文件路径，默认为 `./<variant>-<version>.hex` |
| `-f`, `--force` | 覆盖已存在的同名输出文件 |
| `--timeout` | 网络超时秒数，默认为 `30` |

``` shell
unifont-utils download
unifont-utils download -v 17.0.03 -t unifont_jp -o unifont_jp.hex --force
```
