from __future__ import annotations

import bz2
import shutil
from pathlib import Path


def compress_file(source_file_path: str | Path, out_file_path: str | Path) -> Path:
    """Compress a file with bzip2."""
    source = Path(source_file_path)
    destination = Path(out_file_path)
    if destination.suffix.lower() != ".bz2":
        raise ValueError("Wrong extension, expected .bz2")

    destination.parent.mkdir(parents=True, exist_ok=True)
    with source.open("rb") as source_file, bz2.open(destination, "wb") as target_file:
        shutil.copyfileobj(source_file, target_file)

    return destination
