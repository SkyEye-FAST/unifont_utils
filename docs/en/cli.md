# Command line

Installing `unifont-utils` adds the `unifont-utils` command to your environment so you can inspect, edit, convert, generate, and download Unifont files straight from a shell.

Pass `--help` to the top-level command or any subcommand to check its options:

``` shell
unifont-utils --help
unifont-utils --version
unifont-utils hex add --help
```

Subcommands fall into four top-level groups:

| Command | Purpose |
| --- | --- |
| `hex` | Query, edit, validate, and batch-process `.hex` files |
| `convert` | Convert between `.hex` and images, `unihex2bmp` pages, BDF, hexdraw text, or OpenType fonts |
| `generate` | Build algorithmic code point boxes, Braille patterns, and Kinya glyphs |
| `download` | Fetch official `.hex` releases from Unifoundry |

Most commands share a common set of flags:

| Option | Meaning |
| --- | --- |
| `-p`, `--path` | Input file path |
| `-o`, `--output` | Output file path |
| `-c`, `--code_point` | Hexadecimal code point (`hex` commands) |
| `-s`, `--hex` | Hexadecimal `.hex` bitmap digits |
| `-c`, `--color_scheme` | Image [color scheme](color_scheme.md) (`convert` commands) |
| `-f`, `--format` | Image format; inferred from the output extension when omitted |
| `--extended` | Accept extended 4-, 12-, and 20-pixel glyph widths in `.hex` inputs and edits (default: 8 and 16 only) |

When an input is invalid (for example, a missing code point, malformed bitmap, or unreadable file), the CLI prints `Error: <reason>` without a Python traceback and exits with status `1`.

## `hex`

### Editing a single glyph

| Subcommand | Description |
| --- | --- |
| `hex add -p FILE -c CODE_POINT -s BITMAP` | Add a new code point; fails if it already exists |
| `hex replace -p FILE -c CODE_POINT -s BITMAP` | Replace the bitmap of an existing code point |
| `hex delete -p FILE -c CODE_POINT` | Delete a code point from the file |

Without `-o/--output`, all three commands write to `<name>_edited.hex` so your source file stays intact. Pass `--overwrite` to update the input file in place (an explicit `-o` takes precedence):

``` shell
unifont-utils hex add -p unifont.hex -c 10FFFD -s 00000000000000000000000000000000
unifont-utils hex replace -p unifont.hex -c 4E01 -s 00007FFC01000100010001000100010001000100010001000100010005000200 --overwrite
unifont-utils hex delete -p unifont_edited.hex -c 10FFFD -o result.hex
```

### Viewing and querying glyphs

`hex view` prints the code point label, Unicode character name, and terminal pixel rendering with row-by-row hex and binary columns. `hex query` prints the `.hex` bitmap string; add `--pure` to omit the code point prefix in scripts:

``` shell
unifont-utils hex view -p unifont.hex -c 5B57
unifont-utils hex query -p unifont.hex -c 5B57
unifont-utils hex query -p unifont.hex -c 5B57 --pure
```

### Validation and batch processing

These subcommands wrap [`check_hex_file`](formats.md#checking-hex-files) and [Batch operations](operations.md):

| Subcommand | Description |
| --- | --- |
| `hex check -p FILE` | Report malformed, duplicate, or unsorted lines; exits with `1` if any issues exist |
| `hex merge FILE... -o OUTPUT` | Merge `.hex` files in order, with later files overriding earlier ones |
| `hex subset -p FILE --start START --end END -o OUTPUT` | Extract an inclusive code point range |
| `hex stats -p FILE [--blocks Blocks.txt]` | Print JSON counts by total glyphs, width, page, and optional Unicode block coverage |
| `hex diff BEFORE AFTER` | Print added, removed, and changed code points between two files as JSON |
| `hex rotate -p FILE [-n TURNS] -o OUTPUT` | Rotate glyphs clockwise by `n` quarter turns into 16×16 cells (`-n 0` centers widths ≤16; fails on 20-pixel glyphs) |
| `hex circles -p FILE --combining combining.txt [--nonprinting FILE] -o OUTPUT` | Overlay dashed combining circles on 8- or 16-pixel combining glyphs |
| `hex hangul -p FILE [--kind KIND] -o OUTPUT` | Extract Hangul syllables without final consonants (`no-final`, default) or KS X 1001 syllables (`ksx1001`) |

``` shell
unifont-utils hex check -p unifont.hex
unifont-utils hex merge unifont.hex custom.hex -o merged.hex
unifont-utils hex subset -p merged.hex --start 0020 --end 007E -o latin.hex
unifont-utils hex stats -p merged.hex --blocks Blocks.txt
unifont-utils hex diff unifont.hex merged.hex
```

## `convert`

### Single-glyph images

`convert single` converts between one `.hex` bitmap string (any of the five supported widths) and an image file. `hex2img` defaults to `black_and_white`, while `img2hex` reads PNG metadata or auto-detects colors when `-c` is omitted:

``` shell
unifont-utils convert single hex2img -s 0000000018242442427E424242420000 -o A.png
unifont-utils convert single hex2img -s 0000000018242442427E424242420000 -o A.png -c transparent_and_white
unifont-utils convert single img2hex -p A.png
```

### Page images

`convert page` takes a hexadecimal page number via `-g/--page` (such as `00` or `4E`) and converts between `.hex` files and 576×544 `unihex2bmp` page grids (target page glyphs must be 8 or 16 pixels wide; see [Images and pages](images.md#page-images)):

``` shell
unifont-utils convert page hex2img -p unifont.hex -g 4E -o page_4E.png
unifont-utils convert page img2hex -p page_4E.png -g 4E -o page_4E.hex
```

### Fonts and other formats

See [Font formats](formats.md) for details on the underlying Python APIs:

| Subcommand | Description |
| --- | --- |
| `convert font export -p FILE -o OUTPUT --format FORMAT` | Export a BDF (`bdf`), TrueType (`ttf`), or CFF OpenType (`otf`) font |
| `convert font import-bdf -p BDF -o OUTPUT` | Convert a BDF bitmap font (widths 4/8/12/16/20) to a `.hex` file |
| `convert font hex2text -p FILE -o OUTPUT` | Convert a `.hex` file to GNU hexdraw plain text |
| `convert font text2hex -p TEXT -o OUTPUT` | Convert GNU hexdraw plain text back to a `.hex` file |
| `convert font columns -p FILE -o OUTPUT` | Serialize glyphs column by column like `unihexpose` |
| `convert font images -p FILE -d DIR [-f BMP\|PNG]` | Export every glyph as an individual BMP (default) or PNG image |
| `convert font overview -p FILE -o OUTPUT [--plane PLANE]` | Render an entire Unicode plane into a 4096×4096 overview image (widths ≤16) |

`convert font export` also accepts:

- `--family`: Font family name (`Unifont` by default).
- `--combining`: TTF/OTF only; path to GNU Unifont's `combining.txt` for horizontal offsets and zero advance widths.
- `--nonprinting`: TTF/OTF only; path to a `.hex` file listing code points that should receive zero advance width.

``` shell
unifont-utils convert font export -p latin.hex -o latin.otf --format otf --family "Unifont Latin"
unifont-utils convert font hex2text -p latin.hex -o latin.txt
unifont-utils convert font text2hex -p latin.txt -o latin.hex
```

## `generate`

Generate algorithmic glyphs into a `.hex` file (see [Glyph generators](generators.md)):

| Subcommand | Description |
| --- | --- |
| `generate filler [-r START END]... [--file RANGES] -o OUTPUT` | Draw hexadecimal code point boxes like `unihexfill` |
| `generate braille -o OUTPUT` | Generate all 256 Braille patterns (`U+2800`–`U+28FF`) |
| `generate kinya -o OUTPUT` | Generate all 3,696 CSUR Kinya syllable glyphs |

Repeat `-r/--range` for multiple intervals, or pass a `unihexfill` range file with `--file` (at least one is required):

``` shell
unifont-utils generate filler -r E000 E0FF -r F0000 F00FF -o filler.hex
unifont-utils generate braille -o braille.hex
```

## `download`

Download and decompress an official `.hex` build with a live terminal progress bar:

| Option | Description |
| --- | --- |
| `-v`, `--version` | Release version (`>=7.0.0`); fetches the newest release when omitted |
| `-t`, `--variant` | Build variant (`unifont_all` by default); see [Downloader](downloader.md#release-variants) |
| `-o`, `--output` | Output path (`./<variant>-<version>.hex` by default) |
| `-f`, `--force` | Overwrite an existing destination file |
| `--timeout` | Network timeout in seconds (`30` by default) |

``` shell
unifont-utils download
unifont-utils download -v 17.0.03 -t unifont_jp -o unifont_jp.hex --force
```
