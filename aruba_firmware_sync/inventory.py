"""Inventory loader for Aruba firmware sync tool."""

from __future__ import annotations

import csv
import io
import os
from pathlib import Path

from aruba_firmware_sync.models import SwitchEntry


def _is_csv(filepath: str, first_line: str) -> bool:
    """Return True if the file should be parsed as CSV."""
    return filepath.endswith(".csv") or "," in first_line


def _load_plain_text(lines: list[str]) -> list[SwitchEntry]:
    """Parse plain-text inventory: one hostname/IP per line, # comments, blank lines skipped."""
    entries: list[SwitchEntry] = []
    for line in lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        entries.append(SwitchEntry(hostname=stripped))
    return entries


def _load_csv(text: str) -> list[SwitchEntry]:
    """Parse CSV inventory with columns: hostname, username (optional), password (optional)."""
    reader = csv.DictReader(io.StringIO(text))
    entries: list[SwitchEntry] = []
    for row in reader:
        hostname = row.get("hostname", "").strip()
        if not hostname:
            continue
        username = row.get("username", "").strip() or None
        password = row.get("password", "").strip() or None
        entries.append(SwitchEntry(hostname=hostname, username=username, password=password))
    return entries


def load_inventory(filepath: str) -> list[SwitchEntry]:
    """Load switch entries from a file.

    - Plain text: one hostname/IP per line (lines starting with ``#`` are
      comments, blank lines skipped).
    - CSV: columns ``hostname``, ``username`` (optional), ``password``
      (optional). Header row expected.

    CSV format is detected when the file extension is ``.csv`` **or** the
    first non-empty line contains a comma.

    Raises:
        FileNotFoundError: If *filepath* does not exist.
        ValueError: If no valid entries are found after parsing.
    """
    path = Path(filepath)
    if not path.exists():
        raise FileNotFoundError(f"Inventory file not found: {filepath}")

    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    # Determine first non-empty line for format detection
    first_line = ""
    for line in lines:
        if line.strip():
            first_line = line.strip()
            break

    if _is_csv(filepath, first_line):
        entries = _load_csv(text)
    else:
        entries = _load_plain_text(lines)

    if not entries:
        raise ValueError(f"No valid switch entries found in: {filepath}")

    return entries
