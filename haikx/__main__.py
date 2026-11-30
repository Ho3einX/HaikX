# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Process entry point: finish startup, load plugins and run until disconnected."""

from haikx import *  # noqa: F403


def main() -> None:
    import os
    import sys
    import time

    from haikx.core.lifecycle import WasItRestart, autopilot, customize, keep_redis_alive, plug, ready, startup_stuff
    from haikx.extensions.bootstrap import load_other_plugins
    from haikx.utilities.helper import bash, time_formatter, updater

    if kvdb.get_key("UPDATE_ON_RESTART") and os.path.exists(".git") and user_client.run_in_loop(updater()):
        user_client.run_in_loop(bash("bash scripts/install.sh"))
        os.execl(sys.executable, sys.executable, "-m", "haikx")

    user_client.run_in_loop(startup_stuff())

    user_client.me.phone = None

    if not user_client.me.bot:
        kvdb.set_key("OWNER_ID", user_client.uid)

    LOGS.info("در حال آماده‌سازی ...")

    user_client.run_in_loop(autopilot())
    user_client.loop.create_task(keep_redis_alive())

    pmbot = kvdb.get_key("PMBOT")
    manager = kvdb.get_key("MANAGER")
    addons = kvdb.get_key("ADDONS") or Var.ADDONS
    vcbot = kvdb.get_key("VCBOT") or Var.VCBOT
    if HOSTED_ON == "okteto":
        vcbot = False

    if (HOSTED_ON == "termux" or kvdb.get_key("LITE_DEPLOY")) and kvdb.get_key("EXCLUDE_OFFICIAL") is None:
        _plugins = "autopic audiotools compressor forcesubscribe gdrive glitch nsfwfilter nightmode pdftools profanityfilter writer youtube"
        kvdb.set_key("EXCLUDE_OFFICIAL", _plugins)

    load_other_plugins(addons=addons, pmbot=pmbot, manager=manager, vcbot=vcbot)

    user_client.run_in_loop(customize())

    if plugin_channels := kvdb.get_key("PLUGIN_CHANNEL"):
        user_client.run_in_loop(plug(plugin_channels))

    if not kvdb.get_key("LOG_OFF"):
        user_client.run_in_loop(ready())

    user_client.run_in_loop(WasItRestart(kvdb))

    try:
        kvdb.re_cache()
    except Exception as er:
        LOGS.warning("بارگذاری دوبارهٔ حافظهٔ موقت پایگاه‌داده انجام نشد: %s", er)

    from haikx.rendering import register_companion_service
    from haikx.services.runtime import start_services

    if register_companion_service():
        LOGS.info("ربات همراه برای پیام غنی و ویجت فعال شد.")

    user_client.run_in_loop(start_services())

    LOGS.info("راه‌اندازی در %s انجام شد.", time_formatter((time.time() - start_time) * 1000))
    LOGS.info("HaikX آماده است.")


if __name__ == "__main__":
    main()
    asst.run()
