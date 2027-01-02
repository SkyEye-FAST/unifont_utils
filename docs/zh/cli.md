# 命令行工具

安装Unifont Utils后即可使用`unifont-utils`命令。

``` shell
unifont-utils --help
unifont-utils --version
unifont-utils hex add --help
```

命令分为四组：

| 命令 | 用途 |
| --- | --- |
| `hex` | 查询、编辑、检查和批量处理`.hex`文件 |
| `convert` | 在`.hex`与图片、码位页、BDF、hexdraw文本和OpenType字体之间转换 |
| `generate` | 按算法生成字形 |
| `download` | 下载官方发布的`.hex`文件 |

各命令共用以下选项：

| 选项 | 含义 |
| --- | --- |
| `-p`, `--path` | 输入文件 |
| `-o`, `--output` | 输出文件 |
| `-c`, `--code_point` | 十六进制码位（`hex`命令组） |
| `-s`, `--hex` | `.hex`位图 |
| `-c`, `--color_scheme` | 图片的[配色方案](color_scheme.md)（`convert`命令组） |
| `-f`, `--format` | 图片格式，默认由文件扩展名决定 |
| `--extended` | 读写`.hex`时允许4、12和20像素扩展字宽（默认仅允许8和16） |

输入有误（例如码位不存在、位图格式错误、文件无法读取）时，命令会输出`Error: <原因>`并以状态码1退出。

## `hex`

### 编辑单个字形

| 命令 | 用途 |
| --- | --- |
| `hex add -p 文件 -c 码位 -s 位图` | 添加字形，码位已存在时报错 |
| `hex replace -p 文件 -c 码位 -s 位图` | 替换已有字形 |
| `hex delete -p 文件 -c 码位` | 删除字形 |

这三个命令默认把结果保存为`<原文件名>_edited.hex`。用`-o`指定输出文件，或用`--overwrite`覆盖输入文件。

``` shell
unifont-utils hex add -p unifont.hex -c 10FFFD -s 00000000000000000000000000000000
unifont-utils hex replace -p unifont.hex -c 4E01 -s 00007FFC01000100010001000100010001000100010001000100010005000200 --overwrite
unifont-utils hex delete -p unifont_edited.hex -c 10FFFD -o result.hex
```

### 查看字形

`hex view`在终端中显示字形及每行的十六进制和二进制数据；`hex query`输出字形的位图，加上`--pure`时只输出位图本身：

``` shell
unifont-utils hex view -p unifont.hex -c 5B57
unifont-utils hex query -p unifont.hex -c 5B57
unifont-utils hex query -p unifont.hex -c 5B57 --pure
```

### 批量处理

| 命令 | 用途 |
| --- | --- |
| `hex check -p 文件` | 检查格式错误、重复和未排序的行，有问题时以状态码1退出 |
| `hex merge 文件... -o 输出` | 按顺序合并文件，后面的字形覆盖前面的 |
| `hex subset -p 文件 --start 起始 --end 结束 -o 输出` | 提取闭区间内的字形 |
| `hex stats -p 文件 [--blocks Blocks.txt]` | 以JSON输出字形数、宽度和每页的字形数，以及每个区块的覆盖情况 |
| `hex diff 旧文件 新文件` | 以JSON输出新增、删除和修改的码位 |
| `hex rotate -p 文件 [-n 次数] -o 输出` | 顺时针旋转每个字形90度的整数倍；`-n 0`只把8x16字形居中 |
| `hex circles -p 文件 --combining combining.txt [--nonprinting 文件] -o 输出` | 在组合字符上画虚线圆圈 |
| `hex hangul -p 文件 [--kind 种类] -o 输出` | 提取没有收音的谚文音节（`no-final`，默认），或KS X 1001中的音节（`ksx1001`） |

``` shell
unifont-utils hex check -p unifont.hex
unifont-utils hex merge unifont.hex custom.hex -o merged.hex
unifont-utils hex subset -p merged.hex --start 0020 --end 007E -o latin.hex
unifont-utils hex stats -p merged.hex --blocks Blocks.txt
unifont-utils hex diff unifont.hex merged.hex
```

对应的Python函数参见[批量操作](operations.md)。

## `convert`

### 单个字形

``` shell
unifont-utils convert single hex2img -s 0000000018242442427E424242420000 -o A.png
unifont-utils convert single hex2img -s 0000000018242442427E424242420000 -o A.png -c transparent_and_white
unifont-utils convert single img2hex -p A.png
```

`hex2img`的配色方案默认为`black_and_white`；`img2hex`省略`-c`时自动检测配色方案。

### 码位页

`-g`/`--page`为十六进制页号，例如`00`或`4E`：

``` shell
unifont-utils convert page hex2img -p unifont.hex -g 4E -o page_4E.png
unifont-utils convert page img2hex -p page_4E.png -g 4E -o page_4E.hex
```

图片布局参见[图像与码位页](images.md#码位页)。

### 字体与其他格式

| 命令 | 用途 |
| --- | --- |
| `convert font export -p 文件 -o 输出 --format 格式` | 导出BDF（`bdf`）、TrueType（`ttf`）或CFF OpenType（`otf`）字体 |
| `convert font import-bdf -p BDF文件 -o 输出` | 把BDF字体转换为`.hex`文件 |
| `convert font hex2text -p 文件 -o 输出` | 转换为GNU hexdraw文本 |
| `convert font text2hex -p 文本 -o 输出` | 把GNU hexdraw文本转换为`.hex`文件 |
| `convert font columns -p 文件 -o 输出` | 按列输出字形，与`unihexpose`相同 |
| `convert font images -p 文件 -d 目录 [-f 格式]` | 把每个字形保存为一张BMP（默认）或PNG图片 |
| `convert font overview -p 文件 -o 输出 [--plane 平面]` | 把一个平面画在一张4096x4096的图片上 |

`export`还支持以下选项：

- `--family`：字体族名，默认为`Unifont`。
- `--combining`：仅限TTF/OTF，GNU Unifont的`combining.txt`，组合字符会按其中的偏移移动，宽度为0。
- `--nonprinting`：仅限TTF/OTF，一个`.hex`文件，其中的码位宽度为0。

``` shell
unifont-utils convert font export -p latin.hex -o latin.otf --format otf --family "Unifont Latin"
unifont-utils convert font hex2text -p latin.hex -o latin.txt
unifont-utils convert font text2hex -p latin.txt -o latin.hex
```

对应的Python函数参见[字体格式](formats.md)。

## `generate`

| 命令 | 用途 |
| --- | --- |
| `generate filler [-r 起始 结束]... [--file 区间文件] -o 输出` | 为每个码位生成显示码位的方框，与`unihexfill`相同 |
| `generate braille -o 输出` | 生成U+2800至U+28FF的盲文点字 |
| `generate kinya -o 输出` | 生成CSUR中的3696个Kinya音节 |

`-r`可以重复使用；`--file`读取`unihexfill`格式的区间文件。两者至少需要一个：

``` shell
unifont-utils generate filler -r E000 E0FF -r F0000 F00FF -o filler.hex
unifont-utils generate braille -o braille.hex
```

## `download`

下载并解压官方发布的`.hex`文件：

| 选项 | 含义 |
| --- | --- |
| `-v`, `--version` | 版本号，省略时下载最新版本 |
| `-t`, `--variant` | 变体，默认为`unifont_all`，可选项见[下载器](downloader.md#变体) |
| `-o`, `--output` | 输出文件，默认为`./<variant>-<version>.hex` |
| `-f`, `--force` | 覆盖已存在的输出文件 |
| `--timeout` | 网络超时（秒），默认为30 |

``` shell
unifont-utils download
unifont-utils download -v 17.0.03 -t unifont_jp -o unifont_jp.hex --force
```
