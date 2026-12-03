# py-backup-cli

A small Python command line utility for creating filtered directory backups and
handling single file archives. It supports ZIP, gzip, bzip2, and LZMA, and every
archive is validated before extraction.

## Overview

The project exposes three standalone scripts that also work as importable
modules:

- `backup.py` packs a directory into a temporary tar archive, applies an
  extension filter, compresses the result, and restores archives later.
- `compress.py` compresses one file into a timestamped archive.
- `decompress.py` restores one file from a ZIP, gzip, bzip2, or LZMA archive.

Generated backup names use UTC dates and a per day sequence, for example
`project_20261204_1.tar.gz`. The sequence counter only considers files that
match the exact naming pattern, so unrelated files with underscores in the
output directory are ignored.

## Features & Security

- Directory backups with case-insensitive extension filters. Directories are
  preserved while files outside the requested extensions are skipped.
- Four compression backends: `zip`, `gzip`, `bz2`, and `lzma` (`.xz`).
- Modern `pathlib.Path` based path handling across all modules.
- Path traversal and Zip Slip protection:
  - Every archive member is normalized and resolved against the extraction root.
  - Absolute member paths and paths containing `..` are rejected.
  - Symlink and hardlink members are rejected for tar archives.
  - Resolved destinations must stay strictly inside the output directory.
  - `tar.extractall` receives `filter="data"` when the runtime supports it, as a
    second validation layer.
  - ZIP payload names are validated before any bytes are written.
  - Unsafe input raises `UnsafeArchiveError` and never writes outside the target.
- Clean operational errors instead of tracebacks. Missing files, invalid tar or
  ZIP archives, and bad arguments are logged and reported through exit codes.
- No hidden global state. Extension filters are passed explicitly to the
  functions that need them.

## Project Structure

```
py-backup-cli/
  backup.py                  Directory backup and restore CLI
  compress.py                Single file compression CLI
  decompress.py              Single file decompression CLI
  archive_safety.py          Shared archive member validation
  compressors/               ZIP, gzip, bzip2, and LZMA writers
  decompressors/             ZIP, gzip, bzip2, and LZMA readers
  tests/test_backup.py       Pytest suite
  pyproject.toml             Packaging and pytest configuration
  .github/workflows/ci.yml   Python 3.11 and 3.12 CI pipeline
```

## Setup & Running Tests

```bash
git clone https://github.com/le1zyyx/py-backup-cli.git
cd py-backup-cli
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
pytest -v
```

The test suite covers round trips for all four formats, extension filtering,
subdirectory preservation, daily sequence numbering, and a malicious tar
archive that attempts to write outside the extraction root.

## CLI Usage

### Directory backup with `backup.py`

Compress a directory and keep only text and Markdown files:

```bash
python3 backup.py -m compress \
  --input ./data \
  --output ./backups \
  --type gzip \
  --extensions txt md
```

Restore the archive:

```bash
python3 backup.py -m decompress \
  --input ./backups/data_20261204_1.tar.gz \
  --output ./restore
```

The short mode aliases `c` and `d` are also accepted. `--extensions` defaults to
`txt` when omitted.

### Single file compression with `compress.py`

```bash
python3 compress.py \
  --input ./report.pdf \
  --output-dir ./archives \
  --type zip
```

This writes `archives/report_20261204_1.pdf.zip`.

### Single file decompression with `decompress.py`

```bash
python3 decompress.py \
  --input ./archives/report_20261204_1.pdf.zip \
  --output-dir ./restored
```

This restores `restored/report_20261204_1.pdf`.

### Installed entry point

Installing the package exposes the same directory backup interface as
`py-backup`:

```bash
py-backup -m compress --input ./data --output ./backups --type lzma --extensions txt
```

### Exit codes

- `0`: operation completed successfully
- `1`: input, archive, security, or filesystem error
- `2`: invalid command line arguments
- `130`: interrupted by the user
