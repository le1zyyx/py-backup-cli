from __future__ import annotations

import argparse
import logging
from pathlib import Path
from typing import Sequence

from decompressors import bz2Decompress, gzipDecompress, lzmaDecompress, zipDecompress

ZIP_COMPRESSION = "zip"
GZIP_COMPRESSION = "gzip"
BZ2_COMPRESSION = "bz2"
LZMA_COMPRESSION = "lzma"

LOGGER = logging.getLogger(__name__)


def get_comp_type(extension: str) -> str:
    """Return the compression type associated with a file extension."""
    extension = extension.lower()
    types = {
        ".zip": ZIP_COMPRESSION,
        ".gz": GZIP_COMPRESSION,
        ".bz2": BZ2_COMPRESSION,
        ".xz": LZMA_COMPRESSION,
    }
    try:
        return types[extension]
    except KeyError as exc:
        raise ValueError(f"Unsupported compression extension: {extension}") from exc


def decompress(
    compressed_file_path: str | Path,
    decompressed_file_path: str | Path,
    compression_type: str,
) -> Path:
    """Decompress a single file using the requested backend."""
    source = Path(compressed_file_path)
    destination = Path(decompressed_file_path)
    destination.parent.mkdir(parents=True, exist_ok=True)

    if compression_type == ZIP_COMPRESSION:
        zipDecompress.decompress_file(source, destination)
    elif compression_type == GZIP_COMPRESSION:
        gzipDecompress.decompress_file(source, destination)
    elif compression_type == BZ2_COMPRESSION:
        bz2Decompress.decompress_file(source, destination)
    elif compression_type == LZMA_COMPRESSION:
        lzmaDecompress.decompress_file(source, destination)
    else:
        raise ValueError(f"Unknown decompression type: {compression_type}")

    return destination


def get_compressed_file_info(compressed_file_path: str | Path) -> tuple[str, str]:
    """Return the stem and suffix of a compressed file path."""
    path = Path(compressed_file_path)
    return path.stem, path.suffix


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Decompress a single archive file")
    parser.add_argument("--input", required=True, help="Input compressed file path")
    parser.add_argument("--output-dir", required=True, help="Output directory path")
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

        archive_name, extension = get_compressed_file_info(source)
        destination = output_dir / archive_name
        decompress(source, destination, get_comp_type(extension))
    except (OSError, ValueError) as exc:
        LOGGER.error("%s", exc)
        return 1

    LOGGER.info("Decompressed file saved to: %s", destination)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
