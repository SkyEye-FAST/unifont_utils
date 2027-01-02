# Downloader

`UnifontDownloader` fetches and decompresses official GNU Unifont `.hex` builds from [unifoundry.com](https://unifoundry.com/pub/unifont/), supporting releases from version 7.0.0 onward.

## Quick start

Called with no arguments, `download_hex` checks the upstream release index for the newest version and writes the `unifont_all` build into the current working directory:

``` python
from unifont_utils import UnifontDownloader

path, version = UnifontDownloader().download_hex()
print(f"Downloaded {version} to {path}")
```

You can also pick a specific release version, build variant, destination path, and request timeout:

``` python
downloader = UnifontDownloader(timeout=60)
path, version = downloader.download_hex(
    version="17.0.03",
    output="cache/unifont_jp-17.0.03.hex",
    variant="unifont_jp",
    force=True,  # Overwrite if the destination already exists
)
```

- `version` expects `<major>.<minor>.<patch>` (such as `"17.0.03"` or `"v17.0.03"`) with major version `7` or higher; omitting it looks up the latest release automatically.
- Omitting `output` writes `<variant>-<version>.hex` in the current directory.
- If the destination file already exists and `force=True` is not set, `download_hex` raises `FileExistsError`.
- Archives are size-checked, decompressed, and validated as UTF-8 `.hex` data before being committed atomically to disk, so failed downloads never corrupt an existing file.

## Release variants

`variant` defaults to `"unifont_all"`. All valid build names are listed on `UnifontDownloader.ALLOWED_VARIANTS`:

| Variant | Contents |
| --- | --- |
| `unifont` | Basic Multilingual Plane (Plane 0) |
| `unifont_upper` | Standard Unicode supplementary planes above Plane 0 |
| `unifont_csur` | ConScript Unicode Registry (CSUR) private-use glyphs |
| `unifont_all` | Combined Plane 0, supplementary planes, and CSUR |
| `unifont_jp` | Plane 0 using Japanese ideograph glyph forms |
| `unifont_t` | Plane 0 using Unicode T-source (Taiwan) ideograph forms |
| `unifont_sample`, `unifont_jp_sample`, `unifont_upper_sample`, `unifont_t_sample` | Corresponding builds with dashed reference circles drawn on combining marks |

Helper methods are also available directly: `latest_version` queries the newest version online, `normalize_version` and `normalize_variant` validate inputs, and `build_download_url` returns the full `.hex.gz` URL.

## Progress callbacks

Pass `progress_callback` to receive `(downloaded_bytes, total_bytes)` updates while the archive streams in:

``` python
def show_progress(downloaded: int, total: int | None) -> None:
    if total:
        percent = downloaded * 100 / total
        print(f"\r{percent:5.1f}% ({downloaded}/{total} bytes)", end="")
    else:
        print(f"\r{downloaded} bytes", end="")


UnifontDownloader().download_hex(progress_callback=show_progress)
print()
```

`total` is `None` whenever the server omits a `Content-Length` header.

## Command line

Use `unifont-utils download` for the same functionality from your shell; see [Command line](cli.md#download):

``` shell
unifont-utils download -v 17.0.03 -t unifont_jp -o unifont_jp.hex --force
```
