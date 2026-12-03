from __future__ import annotations

import lzma
import shutil
from pathlib import Path


def compress_file(source_file_path: str | Path, out_file_path: str | Path) -> Path:
    """Compress a file with LZMA."""
    source = Path(source_file_path)
    destination = Path(out_file_path)
    if destination.suffix.lower() != ".xz":
        raise ValueError("Wrong extension, expected .xz")

    destination.parent.mkdir(parents=True, exist_ok=True)
    with source.open("rb") as source_file, lzma.open(destination, "wb") as target_file:
        shutil.copyfileobj(source_file, target_file)

    return destination
