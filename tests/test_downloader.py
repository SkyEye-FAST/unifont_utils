"""Release discovery and downloads, with the network replaced by stubs."""

import gzip

import pytest

from unifont_utils.downloader import UnifontDownloader


def test_normalize_version():
    assert UnifontDownloader.normalize_version(" v17.0.03 ") == "17.0.03"
    for version in ("6.0.0", "17.0"):
        with pytest.raises(ValueError):
            UnifontDownloader.normalize_version(version)


def test_normalize_variant():
    assert UnifontDownloader.normalize_variant(None) == "unifont_all"
    assert UnifontDownloader.normalize_variant("Unifont_Upper") == "unifont_upper"
    with pytest.raises(ValueError):
        UnifontDownloader.normalize_variant("unknown")


def test_parse_versions_keeps_supported_versions_in_order():
    html = "".join(
        f'<a href="unifont-{version}/">unifont-{version}/</a>'
        for version in ("6.0.01", "7.0.01", "18.0.01", "17.0.03", "17.0.05")
    )
    assert UnifontDownloader.parse_versions(html) == ["7.0.01", "17.0.03", "17.0.05", "18.0.01"]


@pytest.mark.parametrize("variant", ["unifont_jp", "unifont_t", "unifont_t_sample", "unifont_csur"])
def test_build_download_url(variant):
    assert UnifontDownloader().build_download_url("18.0.01", variant=variant) == (
        f"https://unifoundry.com/pub/unifont/unifont-18.0.01/font-builds/{variant}-18.0.01.hex.gz"
    )


def test_download_hex_uses_latest_release(tmp_path, monkeypatch):
    downloader = UnifontDownloader()
    urls = []
    valid_hex = b"0041:" + b"0" * 32 + b"\n"
    monkeypatch.setattr(downloader, "latest_version", lambda: "18.0.01")
    monkeypatch.setattr(
        downloader, "_download", lambda url, _: urls.append(url) or gzip.compress(valid_hex)
    )

    path, version = downloader.download_hex(output=tmp_path / "font.hex")
    assert (path.read_text(encoding="utf-8"), version) == (valid_hex.decode("utf-8"), "18.0.01")
    assert urls == [downloader.build_download_url("18.0.01")]
    with pytest.raises(FileExistsError):
        downloader.download_hex(output=path)


@pytest.mark.parametrize(
    "payload",
    [
        b"",
        gzip.compress(b""),
        b"not gzip",
        gzip.compress(b"0041:" + b"0" * 32 + b"\n")[:-4],
        gzip.compress(b"<html><body>error</body></html>"),
        gzip.compress(b"0041:" + b"0" * 32 + b"\n0041:" + b"F" * 32 + b"\n"),
        gzip.compress(b"\x80\x81\x82"),
    ],
)
def test_failed_download_keeps_existing_file(tmp_path, monkeypatch, payload):
    downloader = UnifontDownloader()
    monkeypatch.setattr(downloader, "_download", lambda url, _: payload)
    path = tmp_path / "font.hex"
    path.write_text("original", encoding="utf-8")
    with pytest.raises((OSError, ValueError)):
        downloader.download_hex("17.0.03", path, force=True)
    assert path.read_text(encoding="utf-8") == "original"
    assert list(tmp_path.glob("*.tmp")) == []


def test_downloader_enforces_archive_and_decompressed_limits(tmp_path, monkeypatch):
    downloader = UnifontDownloader()
    monkeypatch.setattr(downloader, "MAX_ARCHIVE_BYTES", 32)
    path = tmp_path / "font.hex"
    path.write_text("original", encoding="utf-8")
    monkeypatch.setattr(downloader, "_download", lambda url, _: b"x" * 33)
    with pytest.raises(ValueError, match="exceeds limit"):
        downloader.download_hex("17.0.03", path, force=True)
    assert path.read_text(encoding="utf-8") == "original"

    downloader = UnifontDownloader()
    monkeypatch.setattr(downloader, "MAX_DECOMPRESSED_BYTES", 64)
    big_hex = gzip.compress((b"0041:" + b"0" * 32 + b"\n") * 5)
    monkeypatch.setattr(downloader, "_download", lambda url, _: big_hex)
    with pytest.raises(ValueError, match="exceeds limit"):
        downloader.download_hex("17.0.03", path, force=True)
    assert path.read_text(encoding="utf-8") == "original"
    assert list(tmp_path.glob("*.tmp")) == []


def test_downloader_does_not_overwrite_concurrently_created_file(tmp_path, monkeypatch):
    downloader = UnifontDownloader()
    target = tmp_path / "font.hex"
    valid_hex = gzip.compress(b"0041:" + b"0" * 32 + b"\n")

    def race_download(url, progress_callback=None):
        target.write_text("from other task", encoding="utf-8")
        return valid_hex

    monkeypatch.setattr(downloader, "_download", race_download)
    with pytest.raises(FileExistsError):
        downloader.download_hex("17.0.03", target, force=False)
    assert target.read_text(encoding="utf-8") == "from other task"
    assert list(tmp_path.glob("*.tmp")) == []

    downloader.download_hex("17.0.03", target, force=True)
    assert target.read_text(encoding="utf-8") == "0041:" + "0" * 32 + "\n"


@pytest.mark.parametrize("timeout", [0, -1, True, float("nan"), float("inf")])
def test_downloader_rejects_invalid_timeout(timeout):
    with pytest.raises(ValueError, match="positive finite"):
        UnifontDownloader(timeout)


def test_downloader_rejects_directory_output(tmp_path, monkeypatch):
    called = []
    downloader = UnifontDownloader()
    monkeypatch.setattr(downloader, "_download", lambda *args: called.append(args))
    with pytest.raises(IsADirectoryError):
        downloader.download_hex("17.0.03", tmp_path, force=True)
    assert called == []


@pytest.mark.parametrize("header", ["unknown", "-5", "0"])
def test_downloader_handles_invalid_content_length(monkeypatch, header):
    import requests

    class FakeResponse:
        headers = {"Content-Length": header}

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def raise_for_status(self):
            pass

        def iter_content(self, size):
            yield b"ok"

    seen = []
    monkeypatch.setattr(requests, "get", lambda *args, **kwargs: FakeResponse())
    data = UnifontDownloader()._download(
        "https://example.invalid/a", lambda n, t: seen.append((n, t))
    )
    assert data == b"ok"
    assert seen == [(0, None), (2, None)]
