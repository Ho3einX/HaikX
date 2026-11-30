# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""The Persian catalogue must cover every key the code looks up, with matching placeholders and no emojis."""

import re
from pathlib import Path

import yaml

from haikx import localization

ROOT = Path(__file__).resolve().parent.parent
LOCALES = ROOT / "haikx" / "localization" / "locales"
EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")
PLACEHOLDER = re.compile(r"(?<!\{)\{([A-Za-z_][A-Za-z0-9_]*)\}(?!\})")


def _catalog(code: str) -> dict:
    return yaml.safe_load((LOCALES / f"{code}.yml").read_text(encoding="utf-8"))


def _used_keys() -> set[str]:
    keys: set[str] = set()
    pattern = re.compile(r"\b(?:tr|get_string)\(\s*[\"']([A-Za-z0-9_]+)[\"']")
    for base in ("haikx", "plugins"):
        for path in (ROOT / base).rglob("*.py"):
            keys.update(pattern.findall(path.read_text(encoding="utf-8")))
    return keys


def test_persian_covers_every_used_key():
    fa = _catalog("fa")
    missing = sorted(k for k in _used_keys() if k not in fa)
    assert not missing, missing


def test_english_covers_every_used_key():
    en = _catalog("en")
    missing = sorted(k for k in _used_keys() if k not in en)
    assert not missing, missing


def test_placeholders_match_between_languages():
    fa, en = _catalog("fa"), _catalog("en")
    bad = [
        k
        for k, v in en.items()
        if isinstance(v, str) and isinstance(fa.get(k), str) and not k.startswith("help_")
        and set(PLACEHOLDER.findall(v)) != set(PLACEHOLDER.findall(fa[k]))
    ]
    assert not bad, bad


def test_persian_has_no_emoji():
    fa = _catalog("fa")
    assert not [k for k, v in fa.items() if isinstance(v, str) and EMOJI.search(v)]


def test_persian_is_default_and_formats():
    assert localization.DEFAULT_LANGUAGE == "fa"
    assert localization.tr("s_loader_1", p0="demo") == "demo با موفقیت بارگذاری شد."


def test_missing_placeholder_stays_visible():
    assert "{p1}" in localization.tr("s_loader_2", p0="x")


def test_get_help_accepts_both_key_forms():
    from haikx.localization import get_help

    assert get_help("afk") and get_help("help_afk") == get_help("afk")
    assert get_help("compressor") and "compress" in get_help("compressor")
