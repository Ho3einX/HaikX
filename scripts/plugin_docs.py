# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Write a Persian Markdown page for every plugin the manager can discover.

Usage: python scripts/plugin_docs.py [output-dir] [--external DIR]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def main(argv: list[str] | None = None) -> int:
    from haikx.extensions.docs import render
    from haikx.extensions.manager import PluginManager

    parser = argparse.ArgumentParser(description="ساخت راهنمای فارسی افزونه‌ها")
    parser.add_argument("output", nargs="?", default=str(ROOT / "build" / "plugin-docs"))
    parser.add_argument("--external", default="external-plugins")
    parser.add_argument("--handler", default=".")
    args = parser.parse_args(argv)

    manager = PluginManager(db=_NullDB(), external_dir=args.external)
    records = manager.discover()
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    for name, record in sorted(records.items()):
        (out / f"{name}.md").write_text(render(record.manifest, args.handler), encoding="utf-8")
    for name, error in manager.discovery_errors.items():
        print(f"{name}: {error}", file=sys.stderr)
    print(f"{len(records)} راهنما در {out} نوشته شد.")
    return 1 if manager.discovery_errors else 0


class _NullDB:
    """Documentation needs no stored state."""

    def get_key(self, key):
        return None

    def set_key(self, key, value):
        return True

    def del_key(self, key):
        return True

    def keys(self):
        return []


if __name__ == "__main__":
    raise SystemExit(main())
