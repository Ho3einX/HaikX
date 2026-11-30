# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Setup for Termux on Android: ``python scripts/termux_setup.py`` from the project folder.

Termux has no MongoDB, no voice-chat support and limited resources, so only the
core requirements are installed by default. HaikX notices Termux at startup and
skips the heaviest plugins unless EXCLUDE_OFFICIAL is set.
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from local_setup import ROOT, ask_yes_no, check_python, collect_settings, pip_install, write_env  # noqa: E402

PKG_BINARIES = ("git", "ffmpeg", "mediainfo")
LIGHT_OPTIONAL = ("pillow", "psutil", "qrcode", "bs4", "yt-dlp")


def install_packages() -> None:
    if not shutil.which("pkg"):
        print("فرمان pkg پیدا نشد؛ به نظر نمی‌رسد در Termux باشید. از scripts/local_setup.py استفاده کنید.")
        return
    missing = [p for p in PKG_BINARIES if not shutil.which(p)]
    packages = [*missing, "libjpeg-turbo"]
    if ask_yes_no("بسته‌های سیستمی " + "، ".join(packages) + " نصب شوند؟"):
        subprocess.run(["pkg", "install", "-y", *packages], check=False)


def main() -> None:
    os.chdir(ROOT)
    check_python()
    print("راه‌اندازی HaikX روی Termux\n")
    print("روی Termux ربات تماس صوتی و MongoDB در دسترس نیست و برخی افزونه‌های سنگین به‌طور پیش‌فرض بارگذاری نمی‌شوند.\n")
    install_packages()
    print("\nدر حال نصب وابستگی‌های اصلی ...")
    if not pip_install("requirements/base.txt"):
        sys.exit("نصب وابستگی‌های اصلی ناموفق بود. پیام خطای pip را بالا ببینید.")
    if ask_yes_no("بسته‌های سبک اختیاری (" + "، ".join(LIGHT_OPTIONAL) + ") هم نصب شوند؟"):
        subprocess.run([sys.executable, "-m", "pip", "install", *LIGHT_OPTIONAL], check=False)
    if not (ROOT / ".env").exists() or ask_yes_no("فایل .env وجود دارد. مقدارهایش به‌روز شوند؟", default=False):
        write_env(collect_settings())
        print("\nتنظیمات در .env ذخیره شد.")
    print("\nبرای اجرا بنویسید: python -m haikx")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nلغو شد.")
