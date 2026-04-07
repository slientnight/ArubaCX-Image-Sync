"""Data models for Aruba firmware sync tool."""

from __future__ import annotations

import re
from dataclasses import dataclass, field

_VERSION_RE = re.compile(r"^(?:[A-Z]{2}\.)?(\d+)\.(\d+)\.(\d+)$")


@dataclass
class SwitchEntry:
    """A switch connection entry from the inventory."""

    hostname: str
    username: str | None = None
    password: str | None = None


@dataclass
class ImageInfo:
    """Parsed output of the ``show images`` command."""

    primary_version: str
    secondary_version: str
    default_image: str


@dataclass(frozen=True, order=True)
class FirmwareVersion:
    """Comparable firmware version parsed from a string like ``FL.10.16.1006``."""

    major: int
    minor: int
    patch: int
    raw: str = field(compare=False)

    @classmethod
    def parse(cls, version_str: str) -> FirmwareVersion:
        """Parse a version string into a :class:`FirmwareVersion`.

        Accepts formats like ``FL.10.16.1006`` or ``10.16.1006``.
        Raises :exc:`ValueError` when *version_str* does not match.
        """
        m = _VERSION_RE.match(version_str)
        if m is None:
            raise ValueError(f"Invalid firmware version string: {version_str!r}")
        return cls(
            major=int(m.group(1)),
            minor=int(m.group(2)),
            patch=int(m.group(3)),
            raw=version_str,
        )


@dataclass
class SyncResult:
    """Outcome of a firmware sync operation on a single switch."""

    hostname: str
    status: str  # "synced", "already_synced", "skipped_dry_run", "failed"
    primary_version: str | None = None
    secondary_version: str | None = None
    action: str | None = None
    error: str | None = None
