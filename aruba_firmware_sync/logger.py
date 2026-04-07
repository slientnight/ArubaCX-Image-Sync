"""Logging configuration and summary reporting for Aruba firmware sync."""

from __future__ import annotations

import logging
from collections import Counter

from aruba_firmware_sync.models import SyncResult

LOG_FORMAT = "%(asctime)s [%(levelname)s] %(message)s"
LOGGER_NAME = "aruba_firmware_sync"


def setup_logging(log_file: str) -> logging.Logger:
    """Configure logger with console (INFO) and file (DEBUG) handlers.

    Both handlers use a timestamped format.

    Parameters
    ----------
    log_file:
        Path to the log file for the DEBUG-level file handler.

    Returns
    -------
    logging.Logger
        Configured logger instance.
    """
    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(logging.DEBUG)

    # Avoid adding duplicate handlers if called multiple times
    if logger.handlers:
        logger.handlers.clear()

    formatter = logging.Formatter(LOG_FORMAT)

    # Console handler – INFO and above
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File handler – DEBUG and above
    file_handler = logging.FileHandler(log_file)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


def format_log_entry(result: SyncResult) -> str:
    """Format a *SyncResult* into a human-readable log string.

    The returned string contains the hostname, primary version, secondary
    version, action, and outcome so that property tests can verify all
    required fields are present.
    """
    parts: list[str] = [f"host={result.hostname}"]

    parts.append(f"primary={result.primary_version or 'N/A'}")
    parts.append(f"secondary={result.secondary_version or 'N/A'}")
    parts.append(f"action={result.action or 'none'}")

    if result.status == "failed":
        outcome = f"FAILED: {result.error or 'unknown error'}"
    elif result.status == "already_synced":
        outcome = "SUCCESS: already synchronized"
    elif result.status == "skipped_dry_run":
        outcome = "SKIPPED: dry-run mode"
    else:
        outcome = f"SUCCESS: {result.status}"

    parts.append(f"outcome={outcome}")
    return " | ".join(parts)


# ---------------------------------------------------------------------------
# Status buckets used by print_summary
# ---------------------------------------------------------------------------
_SUCCEEDED_STATUSES = {"synced", "already_synced"}
_SKIPPED_STATUSES = {"skipped_dry_run"}
_FAILED_STATUSES = {"failed"}


def print_summary(results: list[SyncResult]) -> None:
    """Print a summary of sync results to the module logger (INFO level).

    Outputs total processed, succeeded, failed, and skipped counts.
    """
    logger = logging.getLogger(LOGGER_NAME)

    counts: Counter[str] = Counter(r.status for r in results)

    total = len(results)
    succeeded = sum(counts[s] for s in _SUCCEEDED_STATUSES)
    failed = sum(counts[s] for s in _FAILED_STATUSES)
    skipped = sum(counts[s] for s in _SKIPPED_STATUSES)

    logger.info("=" * 50)
    logger.info("Firmware Sync Summary")
    logger.info("-" * 50)
    logger.info("Total processed : %d", total)
    logger.info("Succeeded       : %d", succeeded)
    logger.info("Failed          : %d", failed)
    logger.info("Skipped         : %d", skipped)
    logger.info("=" * 50)
