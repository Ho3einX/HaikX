# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Back up, restore or copy the HaikX database without starting the bot.

python scripts/db_tool.py backup [--scope all|account|plugins] [--secrets]
python scripts/db_tool.py restore FILE [--wipe] --yes
python scripts/db_tool.py copy --to sqlite|redis|mongo|postgres|localjson --yes

The database is chosen from .env exactly as at startup. ``copy`` writes every key
into another backend configured in the same .env, for moving between backends.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import replace
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def main(argv: list[str] | None = None) -> int:
    from haikx.core.settings import get_settings
    from haikx.database.backends import copy_all, create_database
    from haikx.database.backup import read_backup, restore_data, write_backup

    parser = argparse.ArgumentParser(description="ابزار پایگاه‌دادهٔ HaikX")
    sub = parser.add_subparsers(dest="command", required=True)
    b = sub.add_parser("backup", help="ساخت پشتیبان")
    b.add_argument("--scope", choices=("all", "account", "plugins"), default="all")
    b.add_argument("--secrets", action="store_true", help="کلیدهای محرمانه هم ذخیره شوند")
    r = sub.add_parser("restore", help="بازگردانی پشتیبان")
    r.add_argument("file")
    r.add_argument("--wipe", action="store_true")
    r.add_argument("--yes", action="store_true")
    c = sub.add_parser("copy", help="کپی همهٔ کلیدها به پایگاه‌دادهٔ دیگر")
    c.add_argument("--to", required=True, choices=("sqlite", "redis", "mongo", "postgres", "localjson"))
    c.add_argument("--yes", action="store_true")
    args = parser.parse_args(argv)

    settings = get_settings()
    db = create_database(settings, "")
    if args.command == "backup":
        path = write_backup(db, ROOT / settings.backup_dir, include_secrets=args.secrets, scope=args.scope)
        print(f"پشتیبان در {path} ذخیره شد.")
        return 0
    if not args.yes:
        print("این کار مقدارهای موجود را بازنویسی می‌کند. برای ادامه --yes را اضافه کنید.", file=sys.stderr)
        return 2
    if args.command == "restore":
        count = restore_data(db, read_backup(args.file), confirm=True, wipe=args.wipe)
        print(f"{count} کلید بازگردانی شد.")
        return 0
    target = create_database(replace(settings, database_backend=args.to), "")
    print(f"{copy_all(db, target)} کلید از {db.name} به {target.name} کپی شد. DATABASE_BACKEND را در .env به {args.to} تغییر دهید.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
