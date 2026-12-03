from __future__ import annotations

import argparse
import logging
import random
import string
import tarfile
import zipfile
from collections.abc import Callable, Iterable
from pathlib import Path
from typing import Sequence

import compress as compression
import decompress as decompression
from archive_safety import UnsafeArchiveError, safe_extract_tar

DEFAULT_EXTENSIONS = ("txt",)
SUPPORTED_TYPES = compression.SUPPORTED_TYPES
RANDOM_SUFFIX_LENGTH = 10

LOGGER = logging.getLogger(__name__)


def gen_random_str(size: int = RANDOM_SUFFIX_LENGTH) -> str:
    """Generate a random lowercase alphanumeric string for temporary names."""
    alphabet = string.ascii_lowercase + string.digits
    return "".join(random.choices(alphabet, k=size))


def normalize_extensions(extensions: Iterable[str] | None) -> set[str] | None:
    """Normalize extension filters, returning None when no filter is requested."""
    if extensions is None:
        return None
    return {extension.lower().lstrip(".") for extension in extensions if extension}


def build_tar_filter(extensions: Iterable[str] | None = None) -> Callable[[tarfile.TarInfo], tarfile.TarInfo | None]:
    """Build a tarfile filter that keeps directories and selected file types."""
    normalized = normalize_extensions(extensions)

    def _filter(member: tarfile.TarInfo) -> tarfile.TarInfo | None:
        if member.isdir():
            return member
        if not member.isfile():
            return None
        if normalized is None:
            return member
        suffix = Path(member.name).suffix.lower().lstrip(".")
        return member if suffix in normalized else None

    return _filter


def create_tar_file(
    input_path: str | Path,
    target_file_path: str | Path,
    extensions: Iterable[str] | None = None,
) -> Path:
    """Create a tar archive from a directory, optionally filtering by extension."""
    source = Path(input_path)
    target = Path(target_file_path)
    target.parent.mkdir(parents=True, exist_ok=True)

    with tarfile.open(target, "w") as tar:
        tar.add(str(source), arcname=".", filter=build_tar_filter(extensions))

    return target


def delete_file(file_path: str | Path) -> None:
    """Remove a temporary file if it exists."""
    try:
        Path(file_path).unlink()
    except FileNotFoundError:
        pass


def unpack_tar_file(input_path: str | Path, output_path: str | Path) -> Path:
    """Extract a tar archive after validating every member path."""
    return safe_extract_tar(input_path, output_path)


def compress(
    input_path: str | Path,
    output_path: str | Path,
    archive_type: str,
    extensions: Iterable[str] | None = None,
) -> Path:
    """Create a filtered tar archive and compress it into the requested format."""
    source = Path(input_path).expanduser()
    if not source.is_dir():
        raise FileNotFoundError(f"Input directory does not exist: {source}")

    destination = Path(output_path).expanduser()
    destination.mkdir(parents=True, exist_ok=True)

    archive_base = source.name or "backup"
    archive_name = compression.generate_archive_name(archive_base, destination)
    tar_path = destination / f"{archive_name}.tar"
    archive_path = destination / f"{tar_path.name}{compression.get_ext(archive_type)}"

    try:
        create_tar_file(source, tar_path, extensions)
        compression.compress(tar_path, archive_path, archive_type)
    finally:
        delete_file(tar_path)

    return archive_path


def decompress(input_archive_path: str | Path, output_path: str | Path) -> Path:
    """Decompress an archive and extract its tar payload into the output directory."""
    archive = Path(input_archive_path).expanduser()
    if not archive.is_file():
        raise FileNotFoundError(f"Archive does not exist: {archive}")

    destination = Path(output_path).expanduser()
    destination.mkdir(parents=True, exist_ok=True)

    archive_name, extension = decompression.get_compressed_file_info(archive)
    compression_type = decompression.get_comp_type(extension)
    temp_path = destination / f"{archive_name}.{gen_random_str()}.tar"

    try:
        decompression.decompress(archive, temp_path, compression_type)
        unpack_tar_file(temp_path, destination)
    finally:
        delete_file(temp_path)

    return destination


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Backup utility for compressing and decompressing directories")
    parser.add_argument(
        "-m",
        "--mode",
        choices=["compress", "decompress", "c", "d"],
        required=True,
        help="Operation mode: compress/c or decompress/d",
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Input path (directory for compress, archive file for decompress)",
    )
    parser.add_argument("--output", required=True, help="Output directory path")
    parser.add_argument("--type", choices=SUPPORTED_TYPES, help="Compression type (required for compress mode)")
    parser.add_argument(
        "--extensions",
        nargs="+",
        default=list(DEFAULT_EXTENSIONS),
        help="File extensions to include (compress mode)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(name)s: %(message)s")
    parser = build_parser()
    args = parser.parse_args(argv)

    mode = {"c": "compress", "d": "decompress"}.get(args.mode, args.mode)
    if mode == "compress" and not args.type:
        parser.error("--type is required for compress mode")

    try:
        if mode == "compress":
            result = compress(args.input, args.output, args.type, args.extensions)
            LOGGER.info("Archive created: %s", result)
        else:
            result = decompress(args.input, args.output)
            LOGGER.info("Archive extracted to: %s", result)
    except FileNotFoundError as exc:
        LOGGER.error("%s", exc)
        return 1
    except (tarfile.TarError, zipfile.BadZipFile) as exc:
        LOGGER.error("Invalid archive: %s", exc)
        return 1
    except UnsafeArchiveError as exc:
        LOGGER.error("Security check failed: %s", exc)
        return 1
    except (ValueError, OSError) as exc:
        LOGGER.error("%s", exc)
        return 1
    except KeyboardInterrupt:
        LOGGER.error("Interrupted")
        return 130

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
