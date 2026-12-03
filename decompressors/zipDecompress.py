from __future__ import annotations

import shutil
import zipfile
from pathlib import Path

from archive_safety import ensure_relative_member


def decompress_file(compressed_file_path: str | Path, decompressed_file_path: str | Path) -> Path:
    """Extract the single payload file from a ZIP archive."""
    source = Path(compressed_file_path)
    destination = Path(decompressed_file_path)
    if source.suffix.lower() != ".zip":
        raise ValueError("Wrong extension, expected .zip archive")

    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(source, "r") as archive:
        members = [member for member in archive.infolist() if not member.is_dir()]
        if not members:
            raise ValueError("ZIP archive contains no files")

        payload = members[0]
        ensure_relative_member(payload.filename)
        with archive.open(payload) as source_file, destination.open("wb") as target_file:
            shutil.copyfileobj(source_file, target_file)

    return destination
