# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Interactive setup for a local checkout on Linux, macOS or Windows.

Run from the project folder: ``python scripts/local_setup.py``. It installs the
requirements with the running interpreter, writes ``.env`` from ``.env.sample``
and can start HaikX at the end. Nothing is passed through a shell.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REQUIREMENTS = (
    ("requirements/base.txt", True, "وابستگی‌های اصلی"),
    ("requirements/database.txt", False, "درایورهای Redis، MongoDB و PostgreSQL (برای SQLite لازم نیست)"),
    ("requirements/optional.txt", False, "وابستگی‌های قابلیت‌های رسانه‌ای و جانبی (حجم زیاد)"),
)


def ask_yes_no(question: str, default: bool = True) -> bool:
    hint = "[Y/n]" if default else "[y/N]"
    answer = input(f"{question} {hint} ").strip().lower()
    if not answer:
        return default
    return answer in ("y", "yes", "بله", "آره")


def check_python() -> None:
    if sys.version_info < (3, 10):  # noqa: UP036  (the script may run under an older interpreter)
        sys.exit("HaikX به پایتون ۳.۱۰ یا بالاتر نیاز دارد. نسخهٔ فعلی: " + sys.version.split()[0])


def pip_install(requirement_file: str) -> bool:
    result = subprocess.run([sys.executable, "-m", "pip", "install", "-r", str(ROOT / requirement_file)], check=False)
    return result.returncode == 0


def install_requirements() -> None:
    for path, required, title in REQUIREMENTS:
        if not required and not ask_yes_no(f"{title} نصب شود؟", default=False):
            continue
        print(f"\nدر حال نصب {title} ...")
        if not pip_install(path) and required:
            sys.exit("نصب وابستگی‌های اصلی ناموفق بود. پیام خطای pip را بالا ببینید.")


def read_env(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                key, _, value = line.partition("=")
                values[key.strip()] = value.strip()
    return values


def write_env(values: dict[str, str]) -> Path:
    """Fill the keys in .env, keeping .env.sample's comments and order."""
    target = ROOT / ".env"
    template = target if target.exists() else ROOT / ".env.sample"
    lines = template.read_text(encoding="utf-8").splitlines()
    seen = set()
    out = []
    for line in lines:
        match = re.match(r"^([A-Z_][A-Z0-9_]*)=", line)
        if match and match.group(1) in values:
            out.append(f"{match.group(1)}={values[match.group(1)]}")
            seen.add(match.group(1))
        else:
            out.append(line)
    out += [f"{k}={v}" for k, v in values.items() if k not in seen]
    target.write_text("\n".join(out) + "\n", encoding="utf-8")
    if os.name != "nt":
        target.chmod(0o600)
    return target


def collect_settings() -> dict[str, str]:
    current = read_env(ROOT / ".env")
    values: dict[str, str] = {}
    print("\nمقدارهای API را از https://my.telegram.org بردارید.")
    while True:
        api_id = input(f"API_ID [{current.get('API_ID', '')}]: ").strip() or current.get("API_ID", "")
        if api_id.isdigit():
            values["API_ID"] = api_id
            break
        print("API_ID باید عدد باشد.")
    while True:
        api_hash = input("API_HASH: ").strip() or current.get("API_HASH", "")
        if re.fullmatch(r"[0-9a-f]{32}", api_hash):
            values["API_HASH"] = api_hash
            break
        print("API_HASH باید ۳۲ نویسه از اعداد و حروف a تا f باشد.")
    if not current.get("SESSION") and ask_yes_no("رشتهٔ نشست ندارید؟ الان ساخته شود؟"):
        subprocess.run([sys.executable, str(ROOT / "scripts" / "session_generator.py")], check=False)
    session = input("SESSION (رشته‌ای که در Saved Messages آمد): ").strip() or current.get("SESSION", "")
    if session:
        values["SESSION"] = session
    bot_token = input("BOT_TOKEN (اختیاری؛ خالی بگذارید تا ربات دستیار خودکار ساخته شود): ").strip()
    if bot_token:
        values["BOT_TOKEN"] = bot_token
    return values


def main() -> None:
    os.chdir(ROOT)
    check_python()
    print("راه‌اندازی HaikX\n")
    if ask_yes_no("وابستگی‌ها نصب شوند؟"):
        install_requirements()
    if not (ROOT / ".env").exists() or ask_yes_no("فایل .env وجود دارد. مقدارهایش به‌روز شوند؟", default=False):
        path = write_env(collect_settings())
        print(f"\nتنظیمات در {path.name} ذخیره شد. سایر گزینه‌ها را می‌توانید همان‌جا تغییر دهید.")
    if ask_yes_no("HaikX الان اجرا شود؟"):
        subprocess.run([sys.executable, "-m", "haikx"], check=False)
    else:
        print("برای اجرا بعدا بنویسید: python -m haikx")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nلغو شد.")
