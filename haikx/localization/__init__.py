# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Central localization.

Every user-facing string lives in ``locales/<code>.yml`` and is looked up by key.
Persian (``fa``) is the default and the complete catalogue; a missing key falls
back to Persian, then English, so the interface never shows a raw key to the user.
Plugin authors can ship their own catalogue with :func:`register_catalog`.
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

import yaml

LOGS = logging.getLogger("haikx.localization")
LOCALES_DIR = Path(__file__).resolve().parent / "locales"
DEFAULT_LANGUAGE = "fa"
FALLBACK_CHAIN = ("fa", "en")
META_KEYS = ("name", "natively", "authors")

languages: dict[str, dict[str, Any]] = {}
_extra_catalogs: dict[str, dict[str, Any]] = {}


def _read(code: str) -> dict[str, Any]:
    path = LOCALES_DIR / f"{code}.yml"
    if not path.is_file():
        return {}
    try:
        with path.open(encoding="utf-8") as fh:
            data = yaml.safe_load(fh) or {}
    except yaml.YAMLError as er:
        LOGS.error("پروندهٔ زبان %s خوانده نشد: %s", path.name, er)
        return {}
    return data


def load(code: str) -> dict[str, Any]:
    if code not in languages:
        languages[code] = _read(code)
        for catalog in _extra_catalogs.values():
            languages[code].update(catalog.get(code, {}))
    return languages[code]


def current_language() -> str:
    try:
        from haikx import HaikXConfig

        return HaikXConfig.lang or DEFAULT_LANGUAGE
    except ImportError:
        return DEFAULT_LANGUAGE


def set_language(code: str) -> None:
    from haikx import HaikXConfig

    if not (LOCALES_DIR / f"{code}.yml").is_file():
        raise ValueError(code)
    HaikXConfig.lang = code
    load(code)


def lookup(key: str, lang: str | None = None) -> str | None:
    for code in (lang or current_language(), *FALLBACK_CHAIN):
        value = load(code).get(key)
        if value is not None:
            return value
    return None


def get_string(key: str, _res: bool = True) -> Any:
    value = lookup(key)
    if value is None:
        if not _res:
            return None
        LOGS.warning("کلید ترجمه پیدا نشد: %s", key)
        return key
    return value


def tr(key: str, **kwargs: Any) -> str:
    """Look up ``key`` and fill ``{name}`` placeholders. Missing placeholders are left visible rather than raising."""
    text = get_string(key)

    # Catalogue entries escape literal braces as {{ }}, so formatting always runs, even without arguments.
    class _Safe(dict):
        def __missing__(self, k: str) -> str:
            return "{" + k + "}"

    try:
        return text.format_map(_Safe(kwargs))
    except (ValueError, IndexError):
        return text


def get_help(key: str) -> str | None:
    """Help text of a plugin; accepts the plugin name with or without the ``help_`` prefix."""
    doc = get_string(f"help_{key.removeprefix('help_')}", _res=False)
    if doc:
        return get_string("cmda") + doc
    return None


def register_catalog(owner: str, catalog: dict[str, dict[str, Any]]) -> None:
    """Merge a plugin's ``{lang: {key: text}}`` catalogue into the loaded languages."""
    _extra_catalogs[owner] = catalog
    for code, strings in catalog.items():
        load(code).update(strings)


def unregister_catalog(owner: str) -> None:
    catalog = _extra_catalogs.pop(owner, None)
    if not catalog:
        return
    for code, strings in catalog.items():
        base = _read(code)
        for key in strings:
            if key in base:
                languages[code][key] = base[key]
            else:
                languages.get(code, {}).pop(key, None)


def get_languages() -> dict[str, dict[str, Any]]:
    out: dict[str, dict[str, Any]] = {}
    for path in sorted(LOCALES_DIR.glob("*.yml")):
        data = load(path.stem)
        out[path.stem] = {k: data.get(k) for k in META_KEYS}
    return out


def _initial_language() -> str:
    lang = os.environ.get("LANGUAGE") or DEFAULT_LANGUAGE
    try:
        from haikx.core.settings import get_settings

        lang = get_settings().language or lang
    except Exception:
        pass
    try:
        from haikx import kvdb

        if kvdb is not None and kvdb.get_key("language"):
            lang = kvdb.get_key("language")
    except ImportError:
        pass
    return lang if (LOCALES_DIR / f"{lang}.yml").is_file() else DEFAULT_LANGUAGE


try:
    from haikx import HaikXConfig as _Config

    _Config.lang = _initial_language()
except ImportError:
    pass
load(DEFAULT_LANGUAGE)
