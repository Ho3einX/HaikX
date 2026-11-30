# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Every module must import against the offline runtime; plugins may only fail on a missing optional dependency."""

import importlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _modules(base: str) -> list[str]:
    out = []
    for path in sorted((ROOT / base).rglob("*.py")):
        if path.name == "__main__.py":
            continue
        parts = path.relative_to(ROOT).with_suffix("").parts
        if parts[-1] == "__init__":
            parts = parts[:-1]
        out.append(".".join(parts))
    return out


@pytest.mark.parametrize("module", _modules("haikx") + _modules("plugins"))
def test_module_imports(module):
    try:
        importlib.import_module(module)
    except ModuleNotFoundError as er:
        own = er.name and er.name.split(".")[0] in ("haikx", "plugins")
        if own:
            raise
        pytest.skip(f"optional dependency {er.name} not installed")
