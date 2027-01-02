# Downloader

`UnifontDownloader` downloads and decompresses official `.hex` releases from [unifoundry.com](https://unifoundry.com/pub/unifont/), from version 7.0.0 onwards.

## Quick start

``` python
from unifont_utils import UnifontDownloader

# Download the latest unifont_all to the current directory
path, version = UnifontDownloader().download_hex()
print(f"Downloaded {version} to {path}")
```

Choose the version, variant and output path:

``` python
downloader = UnifontDownloader(timeout=60)
path, version = downloader.download_hex(
    version="17.0.03",
    output="cache/unifont_jp-17.0.03.hex",
    variant="unifont_jp",
    force=True,  # Overwrite an existing file
)
```

- Without `version`, the latest version is looked up on the release page. Versions have the form `<major>.<minor>.<patch>`, optionally with a `v` prefix.
- Without `output`, the file is saved as `<variant>-<version>.hex` in the current directory.
- If the output file exists and `force=True` is not given, a `FileExistsError` is raised.
- The output is committed atomically only after the download, decompression (with size limits) and `.hex` validation succeed, so a failed or unexpected response never damages an existing file. Without `force=True`, concurrent creation of the target raises `FileExistsError`.

## Variants

`variant` defaults to `unifont_all`; the choices are in `UnifontDownloader.ALLOWED_VARIANTS`:

| Variant | Contents |
| --- | --- |
| `unifont` | Basic Multilingual Plane (plane 0) |
| `unifont_upper` | Standard Unicode planes other than plane 0 |
| `unifont_csur` | ConScript Unicode Registry (CSUR) private use glyphs |
| `unifont_all` | All of the above |
| `unifont_jp` | Plane 0 with Japanese ideograph forms |
| `unifont_t` | Plane 0 with Unicode T-source (Taiwan) ideograph forms |
| `unifont_sample`, `unifont_jp_sample`, `unifont_upper_sample`, `unifont_t_sample` | The matching variant with dashed circles on combining characters |

`normalize_version` and `normalize_variant` normalize and check versions and variants, and `build_download_url` returns the download URL.

## Progress

`progress_callback` receives the bytes downloaded so far and the total size during the download:

``` python
def show_progress(downloaded: int, total: int | None) -> None:
    if total:
        print(f"\r{downloaded * 100 / total:5.1f}%", end="")
    else:
        print(f"\r{downloaded} bytes", end="")


UnifontDownloader().download_hex(progress_callback=show_progress)
print()
```

`total` is `None` when the server sends no `Content-Length`.

## Command line

``` shell
unifont-utils download -v 17.0.03 -t unifont_jp -o unifont_jp.hex --force
```

See [Command line](cli.md#download).
