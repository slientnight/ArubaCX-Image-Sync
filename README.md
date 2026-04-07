# Aruba CX Firmware Sync

A Python CLI tool that synchronizes firmware across Aruba AOS-CX switches via SSH. It connects to each switch, compares the primary and secondary image versions, copies the newer firmware to the older slot, and sets the default boot image to primary.

## Why SSH?

The AOS-CX REST API does not expose the `copy primary secondary` / `copy secondary primary` commands. Firmware slot synchronization can only be performed through the CLI, so this tool uses SSH via netmiko to automate it across a fleet.

## What it does

1. Connects to each switch in your inventory via SSH
2. Runs `show images` to check primary and secondary firmware versions
3. If versions differ, copies the newer image to the older slot (`copy secondary primary` or `copy primary secondary`)
4. Sets the default boot image to primary (`boot set-default primary`)
5. Logs everything to console and a log file

## Installation

```bash
pip install -r requirements.txt
```

Requires Python 3.10+.

## Usage

```bash
python -m aruba_firmware_sync --inventory switches.txt --username admin --password yourpassword
```

### Arguments

| Argument | Required | Default | Description |
|---|---|---|---|
| `--inventory` | Yes | — | Path to inventory file (plain text or CSV) |
| `--username` | No | — | Default SSH username |
| `--password` | No | — | Default SSH password |
| `--log-file` | No | `firmware_sync.log` | Path to log file |
| `--dry-run` | No | `False` | Log actions without executing them |

### Dry run

Preview what would happen without making changes:

```bash
python -m aruba_firmware_sync --inventory switches.txt --username admin --password yourpassword --dry-run
```

## Inventory formats

### Plain text

One hostname or IP per line. Lines starting with `#` are comments.

```
# Core switches
192.168.1.1
switch-core-01.example.com
10.0.0.5
```

### CSV

Columns: `hostname`, `username` (optional), `password` (optional). Per-switch credentials override the CLI defaults.

```csv
hostname,username,password
192.168.1.1,admin,secret123
switch-core-01.example.com,,
10.0.0.5,netops,pass456
```

## Running tests

```bash
pip install -r requirements.txt
python -m pytest tests/ -v
```

The test suite includes unit tests and property-based tests (via [Hypothesis](https://hypothesis.readthedocs.io/)) covering version comparison, image parsing, inventory loading, orchestration logic, and CLI argument parsing.

## Project structure

```
aruba_firmware_sync/
├── __init__.py
├── __main__.py        # python -m entry point
├── cli.py             # CLI argument parsing
├── connector.py       # SSH connection management (netmiko)
├── inventory.py       # Inventory file loading
├── logger.py          # Logging and summary reporting
├── models.py          # Data models (SwitchEntry, ImageInfo, etc.)
├── orchestrator.py    # Sync workflow coordination
├── parser.py          # show images output parser
└── version.py         # Firmware version comparison
```

## License

MIT
