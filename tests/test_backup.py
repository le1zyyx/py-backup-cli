from __future__ import annotations

import gzip
import io
import tarfile
from datetime import datetime, timezone
from pathlib import Path

import pytest

import backup
import compress as compression
from archive_safety import UnsafeArchiveError

FORMATS = ["zip", "gzip", "bz2", "lzma"]


@pytest.fixture()
def source_tree(tmp_path: Path) -> Path:
    root = tmp_path / "project"
    (root / "docs").mkdir(parents=True)
    (root / "src").mkdir()
    (root / "notes.txt").write_text("top level notes\n", encoding="utf-8")
    (root / "docs" / "guide.txt").write_text("nested guide\n", encoding="utf-8")
    (root / "src" / "main.py").write_text("print('hi')\n", encoding="utf-8")
    (root / "image.png").write_bytes(b"\x89PNG\r\n")
    return root


@pytest.mark.parametrize("archive_type", FORMATS)
def test_roundtrip_all_formats(tmp_path: Path, source_tree: Path, archive_type: str) -> None:
    archive = backup.compress(source_tree, tmp_path / "archives", archive_type)
    assert archive.is_file()
    assert archive.name.endswith(compression.get_ext(archive_type))

    restored = tmp_path / f"restored-{archive_type}"
    backup.decompress(archive, restored)

    assert (restored / "notes.txt").read_text(encoding="utf-8") == "top level notes\n"
    assert (restored / "docs" / "guide.txt").read_text(encoding="utf-8") == "nested guide\n"
    assert (restored / "src" / "main.py").read_text(encoding="utf-8") == "print('hi')\n"
    assert (restored / "image.png").read_bytes() == b"\x89PNG\r\n"


def test_extension_filtering_preserves_subdirectories(tmp_path: Path, source_tree: Path) -> None:
    archive = backup.compress(source_tree, tmp_path / "archives", "gzip", extensions=["txt"])
    restored = tmp_path / "filtered"
    backup.decompress(archive, restored)

    assert (restored / "notes.txt").is_file()
    assert (restored / "docs" / "guide.txt").is_file()
    assert not (restored / "src" / "main.py").exists()
    assert not (restored / "image.png").exists()


def test_daily_sequence_numbering_ignores_unrelated_names(tmp_path: Path) -> None:
    today = datetime.now(timezone.utc).strftime("%Y%m%d")

    (tmp_path / "name.txt").write_text("", encoding="utf-8")
    (tmp_path / "name_archive_notes.txt").write_text("", encoding="utf-8")
    (tmp_path / f"name_{today}_final.txt").write_text("", encoding="utf-8")
    (tmp_path / "name_20250101_99.tar.gz").write_text("", encoding="utf-8")
    (tmp_path / "unrelated_name_20260101_7.txt").write_text("", encoding="utf-8")

    first = compression.generate_archive_name("name", tmp_path)
    assert first == f"name_{today}_1"

    (tmp_path / f"{first}.tar.gz").write_text("", encoding="utf-8")
    second = compression.generate_archive_name("name", tmp_path)
    assert second == f"name_{today}_2"


def test_tar_path_traversal_is_blocked(tmp_path: Path) -> None:
    payload = b"escaped content\n"
    tar_path = tmp_path / "malicious.tar"
    with tarfile.open(tar_path, "w") as archive:
        member = tarfile.TarInfo("../escape.txt")
        member.size = len(payload)
        archive.addfile(member, io.BytesIO(payload))

    archive_path = tmp_path / "malicious.tar.gz"
    archive_path.write_bytes(gzip.compress(tar_path.read_bytes()))

    extraction_root = tmp_path / "extraction-root"
    with pytest.raises(UnsafeArchiveError):
        backup.decompress(archive_path, extraction_root)

    assert not (tmp_path / "escape.txt").exists()
    assert not (extraction_root / "escape.txt").exists()
