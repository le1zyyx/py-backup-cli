from __future__ import annotations

import zipfile
from pathlib import Path


def compress_file(source_file_path: str | Path, compressed_file_path: str | Path) -> Path:
    """Compress a single file into a ZIP archive."""
    source = Path(source_file_path)
    destination = Path(compressed_file_path)
    if destination.suffix.lower() != ".zip":
        raise ValueError("Wrong extension, expected .zip")

    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.write(source, arcname=source.name)

    return destination
