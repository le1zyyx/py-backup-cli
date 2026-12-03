# Project State

## Purpose

`py-backup-cli` is a portfolio backup utility that packages directories into
filtered tar archives, compresses them with ZIP, gzip, bzip2, or LZMA, and
restores them safely.

## Architecture

- `backup.py` owns directory backup orchestration and the main CLI.
- `compress.py` and `decompress.py` own single file operations.
- `compressors/` and `decompressors/` provide thin format backends.
- `archive_safety.py` centralizes extraction path validation.
- `tests/test_backup.py` covers formats, filtering, naming, and traversal.

## Decisions

- Flat top level modules preserve the original CLI entry points.
- Extension filters are explicit function arguments, not module globals.
- Archive names are parsed with an anchored regular expression.
- Tar members are validated before extraction and links are rejected.
- Runtime detection enables `filter="data"` when available.
- Operational errors are logged and mapped to non-zero exit codes.

## Verification

- `pytest -v`
- `python3 backup.py --help`
- `python3 compress.py --help`
- `python3 decompress.py --help`
