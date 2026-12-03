from __future__ import annotations

import gzip
import shutil
from pathlib import Path


def compress_file(source_file_path: str | Path, compressed_file_path: str | Path) -> Path:
    """Compress a file with gzip."""
    source = Path(source_file_path)
    destination = Path(compressed_file_path)
    if destination.suffix.lower() != ".gz":
        raise ValueError("Wrong extension, expected .gz")

    destination.parent.mkdir(parents=True, exist_ok=True)
    with source.open("rb") as source_file, gzip.open(destination, "wb") as target_file:
        shutil.copyfileobj(source_file, target_file)

    return destination
