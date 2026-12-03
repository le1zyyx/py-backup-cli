from __future__ import annotations

import bz2
import shutil
from pathlib import Path


def decompress_file(compressed_file_path: str | Path, decompressed_file_path: str | Path) -> Path:
    """Decompress a bzip2 archive."""
    source = Path(compressed_file_path)
    destination = Path(decompressed_file_path)
    if source.suffix.lower() != ".bz2":
        raise ValueError("Wrong extension, expected .bz2 archive")

    destination.parent.mkdir(parents=True, exist_ok=True)
    with bz2.open(source, "rb") as source_file, destination.open("wb") as target_file:
        shutil.copyfileobj(source_file, target_file)

    return destination
