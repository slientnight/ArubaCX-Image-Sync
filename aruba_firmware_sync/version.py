"""Firmware version comparison utilities."""

from aruba_firmware_sync.models import FirmwareVersion


def compare_versions(primary: str, secondary: str) -> int:
    """Compare two version strings.

    Parses both strings via :meth:`FirmwareVersion.parse` and compares the
    numeric tuples (major, minor, patch), ignoring any prefix.

    Returns:
        -1 if *primary* < *secondary*, 0 if equal, 1 if *primary* > *secondary*.
    """
    p = FirmwareVersion.parse(primary)
    s = FirmwareVersion.parse(secondary)
    p_tuple = (p.major, p.minor, p.patch)
    s_tuple = (s.major, s.minor, s.patch)
    if p_tuple < s_tuple:
        return -1
    elif p_tuple > s_tuple:
        return 1
    return 0
