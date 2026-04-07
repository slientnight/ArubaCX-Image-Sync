"""CLI entry point for Aruba AOS-CX firmware synchronization tool."""

from __future__ import annotations

import argparse
import sys

from aruba_firmware_sync.orchestrator import run_sync


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Parse CLI arguments.

    Returns namespace with inventory, username, password, log_file, dry_run.
    """
    parser = argparse.ArgumentParser(
        description="Synchronize firmware across Aruba AOS-CX switches.",
    )
    parser.add_argument(
        "--inventory",
        required=True,
        help="Path to the switch inventory file (plain-text or CSV).",
    )
    parser.add_argument(
        "--username",
        default=None,
        help="Default SSH username (applied to all switches unless overridden in inventory).",
    )
    parser.add_argument(
        "--password",
        default=None,
        help="Default SSH password (applied to all switches unless overridden in inventory).",
    )
    parser.add_argument(
        "--log-file",
        default="firmware_sync.log",
        help="Path to the output log file (default: firmware_sync.log).",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        default=False,
        help="Log what actions would be taken without executing copy or boot commands.",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """Entry point. Returns 0 on success, 1 on fatal error."""
    try:
        args = parse_args(argv)
        run_sync(
            inventory_path=args.inventory,
            username=args.username or "",
            password=args.password or "",
            log_file=args.log_file,
            dry_run=args.dry_run,
        )
        return 0
    except SystemExit as exc:
        # argparse calls sys.exit on parse errors; propagate the code
        return exc.code if isinstance(exc.code, int) else 1
    except Exception:
        return 1


if __name__ == "__main__":
    sys.exit(main())
