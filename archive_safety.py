from __future__ import annotations

import tarfile
from pathlib import Path, PurePosixPath


class UnsafeArchiveError(ValueError):
    """Raised when an archive member would be written outside the target root."""


def ensure_relative_member(member_name: str) -> PurePosixPath:
    """Return a normalized member path, rejecting absolute and traversal names."""
    normalized = PurePosixPath(member_name.replace("\\", "/"))
    if not member_name or normalized.is_absolute() or ".." in normalized.parts:
        raise UnsafeArchiveError(f"Blocked unsafe archive member: {member_name!r}")
    return normalized


def resolve_member_path(root: str | Path, member_name: str) -> Path:
    """Resolve a member path and verify it stays inside the extraction root."""
    root_path = Path(root).resolve()
    candidate = (root_path / ensure_relative_member(member_name)).resolve()
    if candidate != root_path and root_path not in candidate.parents:
        raise UnsafeArchiveError(f"Blocked archive member outside target directory: {member_name!r}")
    return candidate


def safe_extract_tar(archive_path: str | Path, output_dir: str | Path) -> Path:
    """Extract a tar archive after validating every member destination path."""
    root = Path(output_dir).expanduser().resolve()
    root.mkdir(parents=True, exist_ok=True)

    with tarfile.open(archive_path, "r:*") as archive:
        members = archive.getmembers()
        for member in members:
            if member.issym() or member.islnk():
                raise UnsafeArchiveError(f"Blocked link archive member: {member.name!r}")
            resolve_member_path(root, member.name)

        # IMPORTANT: the data filter adds a second layer of defence on runtimes that support it.
        if hasattr(tarfile, "data_filter"):
            archive.extractall(root, members=members, filter="data")
        else:
            archive.extractall(root, members=members)

    return root
