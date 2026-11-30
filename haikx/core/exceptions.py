# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Exceptions raised by HaikX itself."""


class HaikXError(Exception):
    """Base class for every HaikX-specific error."""


class DependencyMissingError(ImportError):
    """An optional dependency needed by a command is not installed."""


class RunningAsFunctionLibError(HaikXError):
    """Runtime objects were requested while HaikX was imported as a library."""


class ConfigurationError(HaikXError):
    """A configuration value is missing or invalid."""

    def __init__(self, key: str, reason: str) -> None:
        self.key = key
        self.reason = reason
        super().__init__(f"{key}: {reason}")


class PluginError(HaikXError):
    """A plugin could not be discovered, validated, loaded or unloaded."""


class PermissionDeniedError(PluginError):
    """A plugin asked for a capability it was not granted."""


class ConfirmationRequired(HaikXError):
    """A destructive operation was attempted without explicit confirmation."""
