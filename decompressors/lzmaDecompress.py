from __future__ import annotations

import lzma
import shutil
from pathlib import Path


def decompress_file(compressed_file_path: str | Path, decompressed_file_path: str | Path) -> Path:
    """Decompress an LZMA archive."""
    source = Path(compressed_file_path)
    destination = Path(decompressed_file_path)
    if source.suffix.lower() != ".xz":
        raise ValueError("Wrong extension, expected .xz archive")

    destination.parent.mkdir(parents=True, exist_ok=True)
    with lzma.open(source, "rb") as source_file, destination.open("wb") as target_file:
        shutil.copyfileobj(source_file, target_file)

    return destination
