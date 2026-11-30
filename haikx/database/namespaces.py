# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Namespaced views over the shared store, keeping account data apart from plugin data.

Existing top-level keys (HNDLR, SUDOS, ...) stay where they are so older data keeps
working; new account-level data goes under ``account:`` and every plugin gets its
own ``plugin:<name>:`` space that it cannot read outside of.
"""

from __future__ import annotations

import re
from typing import Any, Iterator

ACCOUNT_PREFIX = "account:"
PLUGIN_PREFIX = "plugin:"
_NAME_RE = re.compile(r"^[a-z0-9_][a-z0-9_.-]{0,63}$")


class NamespacedStore:
    def __init__(self, db, prefix: str) -> None:
        self._db = db
        self.prefix = prefix

    def _key(self, key: str) -> str:
        if not key or ":" in key:
            raise ValueError("کلید نباید خالی باشد یا دونقطه داشته باشد.")
        return self.prefix + key

    def get(self, key: str, default: Any = None) -> Any:
        value = self._db.get_key(self._key(key))
        return default if value is None else value

    def set(self, key: str, value: Any) -> None:
        self._db.set_key(self._key(key), value)

    def delete(self, key: str) -> None:
        self._db.del_key(self._key(key))

    def keys(self) -> list[str]:
        return [k[len(self.prefix):] for k in self._db.keys() if k.startswith(self.prefix)]

    def items(self) -> Iterator[tuple[str, Any]]:
        for key in self.keys():
            yield key, self.get(key)

    def clear(self) -> int:
        keys = self.keys()
        for key in keys:
            self.delete(key)
        return len(keys)


class AccountStore(NamespacedStore):
    def __init__(self, db) -> None:
        super().__init__(db, ACCOUNT_PREFIX)


class PluginStore(NamespacedStore):
    def __init__(self, db, plugin: str) -> None:
        if not _NAME_RE.match(plugin):
            raise ValueError("نام افزونه معتبر نیست.")
        super().__init__(db, f"{PLUGIN_PREFIX}{plugin}:")
        self.plugin = plugin


def is_plugin_key(key: str) -> bool:
    return key.startswith(PLUGIN_PREFIX)
