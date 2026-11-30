# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Attribute-style access to the validated settings, kept for the many call sites that read ``Var.X``.

Credentials are never given defaults here; see haikx.core.settings for validation.
"""

from __future__ import annotations

import os

from haikx.core.settings import Settings, get_settings


class _VarView:
    """Read-only view whose attribute names match the configuration keys used across plugins."""

    _MAP = {
        "API_ID": "api_id",
        "API_HASH": "api_hash",
        "SESSION": "session",
        "REDIS_URI": "redis_uri",
        "REDIS_PASSWORD": "redis_password",
        "BOT_TOKEN": "bot_token",
        "LOG_CHANNEL": "log_channel",
        "HEROKU_APP_NAME": "heroku_app_name",
        "HEROKU_API": "heroku_api",
        "VC_SESSION": "vc_session",
        "ADDONS": "addons",
        "VCBOT": "vcbot",
        "REDISPASSWORD": "redis_password",
        "REDISHOST": "redis_host",
        "REDISPORT": "redis_port",
        "REDISUSER": "redis_user",
        "DATABASE_URL": "database_url",
        "MONGO_URI": "mongo_uri",
        "TGDB_URL": "tgdb_url",
    }

    @property
    def settings(self) -> Settings:
        return get_settings()

    def __getattr__(self, name: str):
        attr = self._MAP.get(name)
        if attr is None:
            raise AttributeError(name)
        return getattr(get_settings(), attr)


Var = _VarView()
INSTANCE = os.environ.get("HAIKX_INSTANCE", "")
