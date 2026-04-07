"""Parser for Aruba AOS-CX ``show images`` command output."""

from __future__ import annotations

import re

from aruba_firmware_sync.models import ImageInfo


class ParseError(Exception):
    """Raised when ``show images`` output cannot be parsed."""


# Regex patterns — handle real AOS-CX output which uses headers like
# "AOS-CX Primary Image" separated by dashed lines from the Version field.
_PRIMARY_VERSION_RE = re.compile(
    r"Primary\s+Image.*?Version\s*:\s*(\S+)", re.DOTALL | re.IGNORECASE
)
_SECONDARY_VERSION_RE = re.compile(
    r"Secondary\s+Image.*?Version\s*:\s*(\S+)", re.DOTALL | re.IGNORECASE
)
_DEFAULT_IMAGE_RE = re.compile(
    r"Default\s+Image\s*:\s*(\S+)", re.IGNORECASE
)


def parse_show_images(output: str) -> ImageInfo:
    """Parse ``show images`` output and extract image slot information.

    Returns an :class:`~aruba_firmware_sync.models.ImageInfo` with the
    primary version, secondary version, and default boot image.

    Raises :exc:`ParseError` if any required field cannot be extracted.
    """
    primary_match = _PRIMARY_VERSION_RE.search(output)
    if primary_match is None:
        raise ParseError("Could not extract primary image version from output")

    secondary_match = _SECONDARY_VERSION_RE.search(output)
    if secondary_match is None:
        raise ParseError("Could not extract secondary image version from output")

    default_match = _DEFAULT_IMAGE_RE.search(output)
    if default_match is None:
        raise ParseError("Could not extract default image from output")

    return ImageInfo(
        primary_version=primary_match.group(1),
        secondary_version=secondary_match.group(1),
        default_image=default_match.group(1).lower(),
    )
