# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Database backup and restore.

A backup is a JSON document with a SHA-256 checksum of its payload. Secrets (tokens,
keys, passwords, session strings) are left out unless explicitly requested, so a
backup file shared by mistake does not leak account access. Restoring is destructive
and needs an explicit ``confirm=True``.
"""

from __future__ import annotations

import hashlib
import json
import re
import time
from pathlib import Path
from typing import Any

from haikx.core.exceptions import ConfirmationRequired, HaikXError
from haikx.core.version import haikx_version
from haikx.database.namespaces import PLUGIN_PREFIX

FORMAT = "haikx-backup"
FORMAT_VERSION = 1
SECRET_KEY_RE = re.compile(r"(TOKEN|API_?KEY|_KEY$|PASS|SECRET|SESSION|COOKIE|AUTH)", re.IGNORECASE)


def is_secret_key(key: str) -> bool:
    return bool(SECRET_KEY_RE.search(key))


def _checksum(payload: dict[str, Any]) -> str:
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False).encode()
    return hashlib.sha256(raw).hexdigest()


def export_data(db, include_secrets: bool = False, scope: str = "all") -> dict[str, Any]:
    """Return a backup document. ``scope`` is all, account or plugins."""
    data: dict[str, Any] = {}
    skipped: list[str] = []
    for key in db.keys():
        if scope == "plugins" and not key.startswith(PLUGIN_PREFIX):
            continue
        if scope == "account" and key.startswith(PLUGIN_PREFIX):
            continue
        if not include_secrets and is_secret_key(key):
            skipped.append(key)
            continue
        value = db.get(key)
        if isinstance(value, bytes):
            value = value.decode()
        data[key] = value if isinstance(value, str) else str(value)
    payload = {"keys": data}
    return {
        "format": FORMAT,
        "format_version": FORMAT_VERSION,
        "app_version": haikx_version,
        "created_at": int(time.time()),
        "backend": db.name,
        "scope": scope,
        "secrets_included": include_secrets,
        "skipped_secret_keys": sorted(skipped),
        "checksum": _checksum(payload),
        "payload": payload,
    }


def write_backup(db, directory: str | Path, include_secrets: bool = False, scope: str = "all") -> Path:
    doc = export_data(db, include_secrets=include_secrets, scope=scope)
    path = Path(directory)
    path.mkdir(parents=True, exist_ok=True)
    out = path / time.strftime(f"haikx-backup-{scope}-%Y%m%d-%H%M%S.json")
    out.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    try:
        out.chmod(0o600)
    except OSError:
        pass
    return out


def validate_backup(doc: dict[str, Any]) -> None:
    if doc.get("format") != FORMAT:
        raise HaikXError("این فایل پشتیبان HaikX نیست.")
    if int(doc.get("format_version", 0)) > FORMAT_VERSION:
        raise HaikXError("این پشتیبان با نسخهٔ جدیدتری ساخته شده است. ابتدا HaikX را به‌روز کنید.")
    if _checksum(doc["payload"]) != doc.get("checksum"):
        raise HaikXError("فایل پشتیبان آسیب دیده یا تغییر کرده است.")


def restore_data(db, doc: dict[str, Any], confirm: bool = False, wipe: bool = False) -> int:
    validate_backup(doc)
    if not confirm:
        raise ConfirmationRequired("بازگردانی پشتیبان مقادیر فعلی را بازنویسی می‌کند و باید تأیید شود.")
    if wipe:
        for key in list(db.keys()):
            if not is_secret_key(key):
                db.del_key(key)
    count = 0
    for key, value in doc["payload"]["keys"].items():
        db.set(key, value)
        count += 1
    db._cache.clear()
    return count


def read_backup(path: str | Path) -> dict[str, Any]:
    return json.loads(Path(path).read_text(encoding="utf-8"))
