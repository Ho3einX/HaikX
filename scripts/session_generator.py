# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Create a Telethon or Pyrogram string session for HaikX.

The session is sent to the account's own Saved Messages and is never written
to disk or printed, because anyone holding it controls the account.
"""

from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

BANNER = "HaikX - ساخت رشتهٔ نشست"


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def ask_credentials() -> tuple[int, str]:
    print("API_ID و API_HASH را از https://my.telegram.org بردارید (بخش API development tools).\n")
    raw_id = input("API_ID: ").strip()
    if not raw_id.isdigit():
        sys.exit("API_ID باید عدد باشد.")
    api_hash = input("API_HASH: ").strip()
    if len(api_hash) != 32:
        sys.exit("API_HASH باید ۳۲ نویسه باشد.")
    return int(raw_id), api_hash


def proxy_kwargs() -> dict:
    """Telethon proxy arguments from TG_PROXY in the environment or .env, so login works behind a proxy too."""
    sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from haikx.account.proxy import parse_proxy
    from haikx.core.exceptions import ConfigurationError
    from haikx.core.settings import _load_dotenv

    value = os.environ.get("TG_PROXY") or _load_dotenv(Path(".env")).get("TG_PROXY")
    try:
        proxy = parse_proxy(value)
    except ConfigurationError as exc:
        sys.exit(str(exc))
    if proxy:
        print(f"اتصال از طریق پراکسی {proxy.describe()}\n")
        return proxy.telethon_kwargs()
    return {}


def telethon_session() -> None:
    try:
        from telethon.errors.rpcerrorlist import ApiIdInvalidError, PhoneNumberInvalidError, UserIsBotError
        from telethon.sessions import StringSession
        from telethon.sync import TelegramClient
    except ImportError:
        sys.exit("Telethon نصب نیست. ابتدا این را اجرا کنید: pip install -r requirements/base.txt")

    api_id, api_hash = ask_credentials()
    print("\nشماره تلفن را با کد کشور وارد کنید، مثلا +98912xxxxxxx. سپس کدی را که تلگرام فرستاد بنویسید.\n")
    try:
        with TelegramClient(StringSession(), api_id, api_hash, **proxy_kwargs()) as client:
            session = client.session.save()
            try:
                client.send_message(
                    "me",
                    f"**رشتهٔ نشست HaikX (Telethon)**\n\n`{session}`\n\nاین رشته را با هیچ‌کس به اشتراک نگذارید.",
                )
            except UserIsBotError:
                sys.exit("این حساب ربات است. HaikX به نشست یک حساب کاربری نیاز دارد.")
    except ApiIdInvalidError:
        sys.exit("API_ID و API_HASH با هم جور نیستند.")
    except PhoneNumberInvalidError:
        sys.exit("شماره تلفن درست نیست.")
    print("\nنشست ساخته شد و در Saved Messages همین حساب فرستاده شد. آن را در SESSION فایل .env بگذارید.")


def pyrogram_session() -> None:
    try:
        from pyrogram import Client
    except ImportError:
        sys.exit("Pyrogram نصب نیست. ابتدا این را اجرا کنید: pip install pyrogram tgcrypto")

    api_id, api_hash = ask_credentials()
    with Client(name="haikx", api_id=api_id, api_hash=api_hash, in_memory=True) as client:
        session = client.export_session_string()
        client.send_message("me", f"`{session}`\n\nرشتهٔ نشست HaikX (Pyrogram). این رشته را با هیچ‌کس به اشتراک نگذارید.")
    print("\nنشست ساخته شد و در Saved Messages همین حساب فرستاده شد.")


def main() -> None:
    # Python 3.14 no longer creates an event loop on demand, and both libraries expect one.
    asyncio.set_event_loop(asyncio.new_event_loop())
    clear_screen()
    print(BANNER + "\n")
    print("کدام نوع نشست را می‌خواهید؟\n1. Telethon (پیشنهادی)\n2. Pyrogram\n")
    choice = input("شمارهٔ گزینه: ").strip()
    if choice == "1":
        telethon_session()
    elif choice == "2":
        pyrogram_session()
    else:
        sys.exit("گزینه درست نیست؛ ۱ یا ۲ را وارد کنید.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nلغو شد.")
