"""SSH connector for Aruba AOS-CX switches using netmiko."""

from __future__ import annotations

import logging
from typing import Any

from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoAuthenticationException,
    NetmikoTimeoutException,
)

logger = logging.getLogger(__name__)


class ConnectionError(Exception):
    """Raised when an SSH connection cannot be established."""


class CommandError(Exception):
    """Raised when a command fails to execute over SSH."""


class SSHConnector:
    """Manage an SSH session to an Aruba AOS-CX switch via netmiko."""

    def __init__(
        self,
        hostname: str,
        username: str,
        password: str,
        timeout: int = 30,
    ) -> None:
        self.hostname = hostname
        self.username = username
        self.password = password
        self.timeout = timeout
        self._connection: Any | None = None

    # -- context manager support ------------------------------------------

    def __enter__(self) -> SSHConnector:
        self.connect()
        return self

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        self.disconnect()

    # -- public API -------------------------------------------------------

    def connect(self) -> None:
        """Establish an SSH connection. Raises ``ConnectionError`` on failure."""
        try:
            self._connection = ConnectHandler(
                device_type="aruba_aoscx",
                host=self.hostname,
                username=self.username,
                password=self.password,
                timeout=self.timeout,
            )
        except NetmikoTimeoutException as exc:
            raise ConnectionError(
                f"[{self.hostname}] SSH connection timed out: {exc}"
            ) from exc
        except NetmikoAuthenticationException as exc:
            raise ConnectionError(
                f"[{self.hostname}] SSH authentication failed: {exc}"
            ) from exc
        except Exception as exc:
            raise ConnectionError(
                f"[{self.hostname}] SSH connection failed: {exc}"
            ) from exc

    def send_command(
        self,
        command: str,
        read_timeout: int = 30,
        expect_string: str | None = None,
    ) -> str:
        """Send a command and return its output.

        Parameters
        ----------
        command:
            The CLI command to execute.
        read_timeout:
            Seconds to wait for output (increase for long-running commands).
        expect_string:
            Optional regex pattern to wait for instead of the default prompt.

        Raises ``CommandError`` on failure.
        """
        if self._connection is None:
            raise CommandError(
                f"[{self.hostname}] Not connected – call connect() first"
            )
        try:
            kwargs: dict[str, Any] = {"read_timeout": read_timeout}
            if expect_string is not None:
                kwargs["expect_string"] = expect_string
            output: str = self._connection.send_command(command, **kwargs)
            return output
        except Exception as exc:
            raise CommandError(
                f"[{self.hostname}] Command '{command}' failed: {exc}"
            ) from exc

    def send_command_confirm(
        self,
        command: str,
        confirm_response: str = "y",
        read_timeout: int = 300,
    ) -> str:
        """Send a command that requires interactive confirmation.

        Sends *command*, waits for a confirmation prompt (e.g. ``[y/n]``),
        replies with *confirm_response*, then waits for the final prompt.

        Parameters
        ----------
        command:
            The CLI command to execute.
        confirm_response:
            The text to send at the confirmation prompt (default ``"y"``).
        read_timeout:
            Seconds to wait for the operation to complete.

        Raises ``CommandError`` on failure.
        """
        if self._connection is None:
            raise CommandError(
                f"[{self.hostname}] Not connected – call connect() first"
            )
        try:
            # Send command and wait for the confirmation prompt
            output = self._connection.send_command_timing(
                command,
                read_timeout=read_timeout,
            )
            # If there's a confirmation prompt, send the response
            if "y/n" in output.lower() or "confirm" in output.lower():
                output += self._connection.send_command_timing(
                    confirm_response,
                    read_timeout=read_timeout,
                )
            return output
        except Exception as exc:
            raise CommandError(
                f"[{self.hostname}] Command '{command}' failed: {exc}"
            ) from exc

    def disconnect(self) -> None:
        """Close the SSH connection (safe to call even if not connected)."""
        if self._connection is not None:
            try:
                self._connection.disconnect()
            except Exception:
                logger.debug(
                    "[%s] Error during disconnect (ignored)", self.hostname
                )
            finally:
                self._connection = None
