"""Allow running the package with ``python -m aruba_firmware_sync``."""

import sys

from aruba_firmware_sync.cli import main

sys.exit(main())
