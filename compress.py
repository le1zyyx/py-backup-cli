from __future__ import annotations

import argparse
import logging
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence

from compressors import bz2Compress, gzipCompress, lzmaCompress, zipCompress

ZIP_COMPRESSION = "zip"
GZIP_COMPRESSION = "gzip"
BZ2_COMPRESSION = "bz2"
LZMA_COMPRESSION = "lzma"
SUPPORTED_TYPES = (ZIP_COMPRESSION, GZIP_COMPRESSION, BZ2_COMPRESSION, LZMA_COMPRESSION)

LOGGER = logging.getLogger(__name__)


def _archive_sequence_pattern(filename: str) -> re.Pattern[str]:
    """Build a strict matcher for archive names produced by this module."""
    return re.compile(rf"^{re.escape(filename)}_(\d{{8}})_(\d+)(?:\..*)?$")


def generate_archive_name(filename: str, out_directory: str | Path | None) -> str:
    """Return a unique archive name in the form filename_YYYYMMDD_N.

    Only files that exactly match the generated pattern are considered, so
    unrelated names containing underscores are ignored instead of parsed.
    """
    formatted_date = datetime.now(timezone.utc).strftime("%Y%m%d")
    pattern = _archive_sequence_pattern(filename)
    highest_sequence = 0

    if out_directory is not None:
        directory = Path(out_directory)
        if directory.is_dir():
            for entry in directory.iterdir():
                match = pattern.match(entry.name)
                if match is None:
                    continue
                entry_date, sequence = match.groups()
                if entry_date == formatted_date:
                    highest_sequence = max(highest_sequence, int(sequence))

    return f"{filename}_{formatted_date}_{highest_sequence + 1}"


def compress(source_file_path: str | Path, destination_file_path: str | Path, compression_type: str) -> Path:
    """Compress a single file using the requested backend."""
    source = Path(source_file_path)
    destination = Path(destination_file_path)
    destination.parent.mkdir(parents=True, exist_ok=True)

    if compression_type == ZIP_COMPRESSION:
        zipCompress.compress_file(source, destination)
    elif compression_type == GZIP_COMPRESSION:
        gzipCompress.compress_file(source, destination)
    elif compression_type == BZ2_COMPRESSION:
        bz2Compress.compress_file(source, destination)
    elif compression_type == LZMA_COMPRESSION:
        lzmaCompress.compress_file(source, destination)
    else:
        raise ValueError(f"Unknown compression type: {compression_type}")

    return destination


def get_ext(compression_type: str) -> str:
    """Return the file extension associated with a compression type."""
    extensions = {
        ZIP_COMPRESSION: ".zip",
        GZIP_COMPRESSION: ".gz",
        BZ2_COMPRESSION: ".bz2",
        LZMA_COMPRESSION: ".xz",
    }
    try:
        return extensions[compression_type]
    except KeyError as exc:
        raise ValueError(f"Unknown compression type: {compression_type}") from exc


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Compress a single file into an archive")
    parser.add_argument("--input", required=True, help="Input file path")
    parser.add_argument("--output-dir", required=True, help="Output directory path")
    parser.add_argument("--type", choices=SUPPORTED_TYPES, required=True, help="Compression type")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    args = build_parser().parse_args(argv)

    try:
        source = Path(args.input).expanduser()
        if not source.is_file():
            raise FileNotFoundError(f"Input file does not exist: {source}")

        output_dir = Path(args.output_dir).expanduser()
        output_dir.mkdir(parents=True, exist_ok=True)

        archive_name = generate_archive_name(source.stem, output_dir)
        destination = output_dir / f"{archive_name}{source.suffix}{get_ext(args.type)}"
        compress(source, destination, args.type)
    except (OSError, ValueError) as exc:
        LOGGER.error("%s", exc)
        return 1

    LOGGER.info("Compressed file saved to: %s", destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
