# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Versioned, idempotent schema migrations for the key-value store.

The store is schemaless, so a "migration" is a function that reshapes keys. The
applied version is kept under ``SCHEMA_KEY``; each step runs once, in order.
"""

from __future__ import annotations

import logging
import time
from dataclasses import dataclass
from typing import Callable

from haikx.database.namespaces import ACCOUNT_PREFIX, PLUGIN_PREFIX

LOGS = logging.getLogger("haikx.database.migrations")
SCHEMA_KEY = "_HAIKX_SCHEMA"
META_KEY = "_HAIKX_META"


@dataclass(frozen=True)
class Migration:
    version: int
    description: str
    apply: Callable[[object], None]


def _init_meta(db) -> None:
    meta = db.get_key(META_KEY) or {}
    if not isinstance(meta, dict):
        meta = {}
    meta.setdefault("created_at", int(time.time()))
    db.set_key(META_KEY, meta)


def _normalise_list_keys(db) -> None:
    """Older releases stored some id lists as space-separated strings; store them as lists."""
    for key in ("SUDOS", "BLACKLIST_CHATS", "VC_SUDOS"):
        value = db.get_key(key)
        if isinstance(value, str):
            items = [int(x) if x.lstrip("-").isdigit() else x for x in value.split()]
            db.set_key(key, items)
        elif isinstance(value, int):
            db.set_key(key, [value])


def _namespace_registry(db) -> None:
    """Record the account and plugin namespaces so backups can tell them apart."""
    meta = db.get_key(META_KEY) or {}
    meta["namespaces"] = {"account": ACCOUNT_PREFIX, "plugin": PLUGIN_PREFIX}
    db.set_key(META_KEY, meta)


def _move_plugin_state(db) -> None:
    """Plugin enable/disable state used to live in EXCLUDE_OFFICIAL only; mirror it into plugin namespaces."""
    excluded = db.get_key("EXCLUDE_OFFICIAL")
    if isinstance(excluded, str):
        for name in excluded.split():
            db.set_key(f"{PLUGIN_PREFIX}{name}:enabled", False)


MIGRATIONS: tuple[Migration, ...] = (
    Migration(1, "metadata record", _init_meta),
    Migration(2, "list values stored as lists", _normalise_list_keys),
    Migration(3, "account and plugin namespaces", _namespace_registry),
    Migration(4, "plugin enable state", _move_plugin_state),
)
LATEST = MIGRATIONS[-1].version


def current_version(db) -> int:
    value = db.get_key(SCHEMA_KEY)
    return int(value) if isinstance(value, int) or (isinstance(value, str) and value.isdigit()) else 0


def migrate(db, target: int = LATEST) -> list[int]:
    applied: list[int] = []
    version = current_version(db)
    for step in MIGRATIONS:
        if version < step.version <= target:
            LOGS.info("اجرای مهاجرت پایگاه‌داده %s: %s", step.version, step.description)
            step.apply(db)
            db.set_key(SCHEMA_KEY, step.version)
            applied.append(step.version)
    return applied
