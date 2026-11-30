# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Process environment: logger, hosting platform and the startup banner."""

from __future__ import annotations

import logging
import os
import platform

from haikx import run_as_module
from haikx.core.compat import _ask_input

LOGS = logging.getLogger("haikx")
TelethonLogger = logging.getLogger("Telethon")


def where_hosted() -> str:
    if os.getenv("DYNO"):
        return "heroku"
    if os.getenv("RAILWAY_STATIC_URL"):
        return "railway"
    if os.getenv("OKTETO_TOKEN"):
        return "okteto"
    if os.getenv("KUBERNETES_PORT"):
        return "qovery | kubernetes"
    if os.getenv("RUNNER_USER") or os.getenv("HOSTNAME"):
        if os.getenv("USER") == "codespace":
            return "codespace"
        return "github actions"
    if os.getenv("ANDROID_ROOT"):
        return "termux"
    if os.getenv("FLY_APP_NAME"):
        return "fly.io"
    return "local"


HOSTED_ON = where_hosted()

if run_as_module:
    from telethon import __version__ as telethon_version
    from telethon.tl.alltlobjects import LAYER

    from haikx.core.config import INSTANCE, Var
    from haikx.core.logging import configure_logging
    from haikx.core.settings import get_settings
    from haikx.core.version import __version__ as __core_version__
    from haikx.core.version import haikx_version

    _settings = get_settings()
    log_file = f"haikx{INSTANCE}.log"
    if os.path.exists(log_file):
        os.remove(log_file)
    _ask_input()
    configure_logging(log_file, _settings.log_format, _settings.log_level)

    LOGS.info("راه‌اندازی HaikX آغاز شد.")
    LOGS.info("نسخهٔ پایتون: %s", platform.python_version())
    LOGS.info("نسخهٔ هسته: %s", __core_version__)
    LOGS.info("نسخهٔ Telethon: %s (لایهٔ %s)", telethon_version, LAYER)
    LOGS.info("نسخهٔ HaikX: %s، محل اجرا: %s", haikx_version, HOSTED_ON)
else:
    Var = None
