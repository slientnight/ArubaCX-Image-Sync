"""Sync orchestrator for Aruba AOS-CX firmware synchronization."""

from __future__ import annotations

import logging

from aruba_firmware_sync.connector import CommandError, ConnectionError, SSHConnector
from aruba_firmware_sync.inventory import load_inventory
from aruba_firmware_sync.logger import format_log_entry, print_summary, setup_logging
from aruba_firmware_sync.models import SwitchEntry, SyncResult
from aruba_firmware_sync.parser import ParseError, parse_show_images
from aruba_firmware_sync.version import compare_versions

logger = logging.getLogger("aruba_firmware_sync")


def sync_switch(
    entry: SwitchEntry,
    username: str,
    password: str,
    dry_run: bool = False,
    connector_factory=None,
) -> SyncResult:
    """Process a single switch and return a :class:`SyncResult`.

    Parameters
    ----------
    entry:
        Switch inventory entry (hostname + optional per-switch credentials).
    username:
        Default SSH username (used when *entry* has no username).
    password:
        Default SSH password (used when *entry* has no password).
    dry_run:
        When ``True``, no mutating commands are sent to the switch.
    connector_factory:
        Optional callable ``(hostname, username, password) -> connector``
        for dependency injection in tests.  Defaults to :class:`SSHConnector`.
    """
    effective_user = entry.username or username
    effective_pass = entry.password or password
    factory = connector_factory or SSHConnector

    connector = factory(entry.hostname, effective_user, effective_pass)
    try:
        connector.connect()

        # 1. Retrieve image information
        raw_output = connector.send_command("show images")
        image_info = parse_show_images(raw_output)

        primary_ver = image_info.primary_version
        secondary_ver = image_info.secondary_version

        # 2. Compare versions and determine action
        cmp = compare_versions(primary_ver, secondary_ver)

        if cmp == 0:
            # Already synchronised
            logger.info(
                "[%s] Firmware already synchronized (%s)", entry.hostname, primary_ver
            )
            return SyncResult(
                hostname=entry.hostname,
                status="already_synced",
                primary_version=primary_ver,
                secondary_version=secondary_ver,
                action="none",
            )

        if cmp > 0:
            copy_cmd = "copy primary secondary"
        else:
            copy_cmd = "copy secondary primary"

        # 3. Dry-run guard
        if dry_run:
            logger.info(
                "[%s] Dry-run: would execute '%s' and 'boot set-default primary'",
                entry.hostname,
                copy_cmd,
            )
            return SyncResult(
                hostname=entry.hostname,
                status="skipped_dry_run",
                primary_version=primary_ver,
                secondary_version=secondary_ver,
                action=copy_cmd,
            )

        # 4. Execute copy command (requires confirmation, long-running)
        logger.info("[%s] Executing: %s", entry.hostname, copy_cmd)
        connector.send_command_confirm(copy_cmd, confirm_response="y", read_timeout=300)

        # 5. Set default boot image to primary
        logger.info("[%s] Executing: boot set-default primary", entry.hostname)
        connector.send_command("boot set-default primary", read_timeout=60, expect_string=r"#")

        logger.info("[%s] Firmware sync completed successfully", entry.hostname)
        return SyncResult(
            hostname=entry.hostname,
            status="synced",
            primary_version=primary_ver,
            secondary_version=secondary_ver,
            action=copy_cmd,
        )

    except (ConnectionError, CommandError, ParseError, ValueError) as exc:
        logger.error("[%s] %s", entry.hostname, exc)
        return SyncResult(
            hostname=entry.hostname,
            status="failed",
            error=str(exc),
        )
    finally:
        connector.disconnect()



def run_sync(
    inventory_path: str,
    username: str,
    password: str,
    log_file: str = "firmware_sync.log",
    dry_run: bool = False,
) -> list[SyncResult]:
    """Run the full firmware sync across all switches in the inventory.

    Parameters
    ----------
    inventory_path:
        Path to the inventory file (plain-text or CSV).
    username:
        Default SSH username.
    password:
        Default SSH password.
    log_file:
        Path to the log file (default ``firmware_sync.log``).
    dry_run:
        When ``True``, no mutating commands are sent to switches.

    Returns
    -------
    list[SyncResult]
        One result per switch in the inventory.
    """
    setup_logging(log_file)

    entries = load_inventory(inventory_path)
    logger.info("Loaded %d switch(es) from %s", len(entries), inventory_path)

    results: list[SyncResult] = []
    for entry in entries:
        logger.info("Processing switch: %s", entry.hostname)
        result = sync_switch(entry, username, password, dry_run=dry_run)
        logger.info("%s", format_log_entry(result))
        results.append(result)

    print_summary(results)
    return results
