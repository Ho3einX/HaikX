# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""HaikX core package.

Importing ``haikx`` as a library is side-effect free. When the process is started
with ``python -m haikx`` (or ``main.py``, which sets HAIKX_RUNTIME=1) the runtime is
built here: settings, database, the user client, the assistant bot and the
voice-chat client. Plugins import these runtime objects from this module.
"""

import os
import sys

from haikx.core.version import __version__

run_as_module = os.environ.get("HAIKX_RUNTIME") == "1" or __package__ in sys.argv or sys.argv[0] == "-m"


def runtime_ready() -> bool:
    """True once the runtime objects (database and clients) exist, in a real run or under the test harness."""
    return globals().get("kvdb") is not None


class HaikXConfig:
    """Mutable UI defaults shared by plugins."""

    lang = "fa"
    thumb = "assets/extras/haikx.jpg"


if run_as_module:
    import asyncio
    import time

    import telethonpatch  # noqa: F401  (patches Telethon in place)

    # Python 3.14 no longer creates a loop on demand, and Telethon expects one when a client is built.
    asyncio.set_event_loop(asyncio.new_event_loop())

    from haikx.account.client import HaikXClient
    from haikx.account.session import validate_session, vc_connection
    from haikx.core.config import Var
    from haikx.core.environment import *  # noqa: F403
    from haikx.core.environment import HOSTED_ON, LOGS
    from haikx.core.exceptions import ConfigurationError
    from haikx.core.lifecycle import _version_changes, autobot, enable_inline, update_envs
    from haikx.core.settings import get_settings
    from haikx.core.version import haikx_version
    from haikx.database.backends import HaikXDatabase
    from haikx.database.migrations import migrate

    if not os.path.exists("./plugins"):
        LOGS.error("پوشهٔ plugins پیدا نشد. HaikX را از پوشهٔ اصلی پروژه اجرا کنید.")
        sys.exit(1)

    try:
        get_settings().validate(require_credentials=True)
    except ConfigurationError as err:
        LOGS.critical("پیکربندی نادرست است: %s", err)
        sys.exit(1)

    start_time = time.time()
    _runtime_cache = {}
    _ignore_eval = []

    kvdb = HaikXDatabase(platform=HOSTED_ON)
    update_envs()

    LOGS.info("در حال اتصال به پایگاه‌داده %s ...", kvdb.name)
    if kvdb.ping():
        LOGS.info("اتصال به پایگاه‌داده %s برقرار شد.", kvdb.name)
    migrate(kvdb)

    BOT_MODE = kvdb.get_key("BOTMODE")
    DUAL_MODE = kvdb.get_key("DUAL_MODE")

    USER_MODE = kvdb.get_key("USER_MODE")
    if USER_MODE:
        DUAL_MODE = False

    if BOT_MODE:
        if DUAL_MODE:
            kvdb.del_key("DUAL_MODE")
            DUAL_MODE = False
        user_client = None

        if not kvdb.get_key("BOT_TOKEN"):
            LOGS.critical("برای حالت ربات، مقدار BOT_TOKEN لازم است.")
            sys.exit(1)
    else:
        user_client = HaikXClient(
            validate_session(Var.SESSION, LOGS),
            kvdb=kvdb,
            app_version=haikx_version,
            device_model="HaikX",
        )
        user_client.run_in_loop(autobot())

    if USER_MODE:
        asst = user_client
    else:
        asst = HaikXClient("asst", bot_token=kvdb.get_key("BOT_TOKEN"), kvdb=kvdb)

    if BOT_MODE:
        user_client = asst
        if kvdb.get_key("OWNER_ID"):
            try:
                user_client.me = user_client.run_in_loop(user_client.get_entity(kvdb.get_key("OWNER_ID")))
            except Exception as er:
                LOGS.exception(er)
    elif not asst.me.bot_inline_placeholder and asst._bot:
        user_client.run_in_loop(enable_inline(user_client, asst.me.username))

    vcClient = vc_connection(kvdb, user_client)

    _version_changes(kvdb)

    HNDLR = kvdb.get_key("HNDLR") or "."
    DUAL_HNDLR = kvdb.get_key("DUAL_HNDLR") or "/"
    SUDO_HNDLR = kvdb.get_key("SUDO_HNDLR") or HNDLR
else:
    from logging import getLogger

    LOGS = getLogger("haikx")
    HOSTED_ON = "library"
    user_client = asst = kvdb = vcClient = None
