# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Start one HaikX process per configured account profile.

Profile N (1-4) is read from variables with the suffix N, for example API_ID1 and SESSION1.
Credentials are passed to each child through its environment, never on the command line,
so they do not show up in the process list.
"""

from __future__ import annotations

import os
import subprocess
import sys

REQUIRED = ("API_ID", "API_HASH", "SESSION")
OPTIONAL = ("REDIS_URI", "REDIS_PASSWORD", "DATABASE_URL", "MONGO_URI", "BOT_TOKEN", "SQLITE_PATH")


def profile_environment(suffix: str, index: int, base: dict[str, str]) -> dict[str, str] | None:
    env = dict(base)
    for name in REQUIRED:
        value = base.get(name + suffix)
        if not value:
            return None
        env[name] = value
    for name in OPTIONAL:
        if base.get(name + suffix):
            env[name] = base[name + suffix]
    env["HAIKX_INSTANCE"] = str(index)
    env.setdefault("SQLITE_PATH", f"haikx-data/haikx-{index}.sqlite3")
    if suffix:
        env["SQLITE_PATH"] = base.get("SQLITE_PATH" + suffix, f"haikx-data/haikx-{index}.sqlite3")
    return env


def main() -> int:
    procs = []
    for index in range(1, 6):
        suffix = "" if index == 1 else str(index - 1)
        env = profile_environment(suffix, index, dict(os.environ))
        if env:
            procs.append(subprocess.Popen([sys.executable, "-m", "haikx"], env=env))
    if not procs:
        print("هیچ حسابی تنظیم نشده است. متغیرهای " + "، ".join(REQUIRED) + " را تنظیم کنید (برای حساب‌های بیشتر با پسوند ۱ تا ۴).")
        return 1
    for proc in procs:
        proc.wait()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
