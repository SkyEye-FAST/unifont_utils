# Command line

Installing Unifont Utils provides the `unifont-utils` command.

``` shell
unifont-utils --help
unifont-utils --version
unifont-utils hex add --help
```

The commands form four groups:

| Command | Purpose |
| --- | --- |
| `hex` | Query, edit, check and batch-process `.hex` files |
| `convert` | Convert between `.hex` and images, pages, BDF, hexdraw text and OpenType fonts |
| `generate` | Generate glyphs by algorithm |
| `download` | Download official `.hex` releases |

Commands share these options:

| Option | Meaning |
| --- | --- |
| `-p`, `--path` | Input file |
| `-o`, `--output` | Output file |
| `-c`, `--code_point` | Hexadecimal code point (`hex` group) |
| `-s`, `--hex` | `.hex` bitmap |
| `-c`, `--color_scheme` | Image [color scheme](color_scheme.md) (`convert` group) |
| `-f`, `--format` | Image format; defaults to the file extension |
| `--extended` | Allow extended 4-, 12- and 20-pixel glyph widths when reading or adding `.hex` records (default: 8 and 16 only) |

For invalid input, such as a missing code point, a malformed bitmap or an unreadable file, a command prints `Error: <reason>` and exits with status 1.

## `hex`

### Editing one glyph

| Command | Purpose |
| --- | --- |
| `hex add -p FILE -c CODE_POINT -s BITMAP` | Add a glyph; fails if the code point exists |
| `hex replace -p FILE -c CODE_POINT -s BITMAP` | Replace an existing glyph |
| `hex delete -p FILE -c CODE_POINT` | Delete a glyph |

These commands save the result as `<name>_edited.hex` by default. Use `-o` to choose the output file, or `--overwrite` to overwrite the input.

``` shell
unifont-utils hex add -p unifont.hex -c 10FFFD -s 00000000000000000000000000000000
unifont-utils hex replace -p unifont.hex -c 4E01 -s 00007FFC01000100010001000100010001000100010001000100010005000200 --overwrite
unifont-utils hex delete -p unifont_edited.hex -c 10FFFD -o result.hex
```

### Viewing glyphs

`hex view` draws a glyph in the terminal with the hexadecimal digits and bits of each row. `hex query` prints a glyph's bitmap; with `--pure` it prints only the bitmap:

``` shell
unifont-utils hex view -p unifont.hex -c 5B57
unifont-utils hex query -p unifont.hex -c 5B57
unifont-utils hex query -p unifont.hex -c 5B57 --pure
```

### Batch processing

| Command | Purpose |
| --- | --- |
| `hex check -p FILE` | Check for malformed, duplicate and unsorted lines; exit with 1 if any are found |
| `hex merge FILE... -o OUTPUT` | Merge files in order; later glyphs replace earlier ones |
| `hex subset -p FILE --start START --end END -o OUTPUT` | Copy the glyphs of an inclusive range |
| `hex stats -p FILE [--blocks Blocks.txt]` | Print glyph counts by width and page, and block coverage, as JSON |
| `hex diff BEFORE AFTER` | Print added, removed and changed code points as JSON |
| `hex rotate -p FILE [-n TURNS] -o OUTPUT` | Rotate every glyph clockwise by quarter turns; `-n 0` only centers 8x16 glyphs |
| `hex circles -p FILE --combining combining.txt [--nonprinting FILE] -o OUTPUT` | Draw dashed circles on combining glyphs |
| `hex hangul -p FILE [--kind KIND] -o OUTPUT` | Copy Hangul syllables without a final consonant (`no-final`, the default) or those of KS X 1001 (`ksx1001`) |

``` shell
unifont-utils hex check -p unifont.hex
unifont-utils hex merge unifont.hex custom.hex -o merged.hex
unifont-utils hex subset -p merged.hex --start 0020 --end 007E -o latin.hex
unifont-utils hex stats -p merged.hex --blocks Blocks.txt
unifont-utils hex diff unifont.hex merged.hex
```

For the Python functions, see [Batch operations](operations.md).

## `convert`

### Single glyphs

``` shell
unifont-utils convert single hex2img -s 0000000018242442427E424242420000 -o A.png
unifont-utils convert single hex2img -s 0000000018242442427E424242420000 -o A.png -c transparent_and_white
unifont-utils convert single img2hex -p A.png
```

`hex2img` uses `black_and_white` by default; `img2hex` detects the color scheme when `-c` is omitted.

### Pages

`-g`/`--page` is a hexadecimal page number, such as `00` or `4E`:

``` shell
unifont-utils convert page hex2img -p unifont.hex -g 4E -o page_4E.png
unifont-utils convert page img2hex -p page_4E.png -g 4E -o page_4E.hex
```

For the image layout, see [Images and pages](images.md#pages).

### Fonts and other formats

| Command | Purpose |
| --- | --- |
| `convert font export -p FILE -o OUTPUT --format FORMAT` | Export a BDF (`bdf`), TrueType (`ttf`) or CFF OpenType (`otf`) font |
| `convert font import-bdf -p BDF -o OUTPUT` | Convert a BDF font to a `.hex` file |
| `convert font hex2text -p FILE -o OUTPUT` | Convert to GNU hexdraw text |
| `convert font text2hex -p TEXT -o OUTPUT` | Convert GNU hexdraw text to a `.hex` file |
| `convert font columns -p FILE -o OUTPUT` | Write glyphs column by column, as `unihexpose` does |
| `convert font images -p FILE -d DIRECTORY [-f FORMAT]` | Save every glyph as a BMP (the default) or PNG image |
| `convert font overview -p FILE -o OUTPUT [--plane PLANE]` | Draw a whole plane in one 4096x4096 image |

`export` also accepts:

- `--family`: font family name, `Unifont` by default.
- `--combining`: TTF/OTF only; GNU Unifont's `combining.txt`. Combining glyphs are shifted by its offsets and have zero advance width.
- `--nonprinting`: TTF/OTF only; a `.hex` file whose code points have zero advance width.

``` shell
unifont-utils convert font export -p latin.hex -o latin.otf --format otf --family "Unifont Latin"
unifont-utils convert font hex2text -p latin.hex -o latin.txt
unifont-utils convert font text2hex -p latin.txt -o latin.hex
```

For the Python functions, see [Font formats](formats.md).

## `generate`

| Command | Purpose |
| --- | --- |
| `generate filler [-r START END]... [--file RANGES] -o OUTPUT` | Draw a box showing each code point, as `unihexfill` does |
| `generate braille -o OUTPUT` | Draw the Braille patterns U+2800 to U+28FF |
| `generate kinya -o OUTPUT` | Draw the 3696 Kinya syllables of the CSUR |

`-r` can be repeated, and `--file` reads a `unihexfill` range file. At least one of them is required:

``` shell
unifont-utils generate filler -r E000 E0FF -r F0000 F00FF -o filler.hex
unifont-utils generate braille -o braille.hex
```

## `download`

Download and decompress an official `.hex` release:

| Option | Meaning |
| --- | --- |
| `-v`, `--version` | Version; the latest release when omitted |
| `-t`, `--variant` | Variant, `unifont_all` by default; see [Downloader](downloader.md#variants) |
| `-o`, `--output` | Output file, `./<variant>-<version>.hex` by default |
| `-f`, `--force` | Overwrite an existing output file |
| `--timeout` | Network timeout in seconds, 30 by default |

``` shell
unifont-utils download
unifont-utils download -v 17.0.03 -t unifont_jp -o unifont_jp.hex --force
```
