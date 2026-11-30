"""Central, validated configuration.

Values come from (in order of precedence) explicit overrides, process environment
variables and an optional ``.env`` file. Nothing secret has a default in source.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass, field, fields
from pathlib import Path
from typing import Any, Mapping

from haikx.core.exceptions import ConfigurationError

_API_HASH_RE = re.compile(r"^[0-9a-f]{32}$")
_BOT_TOKEN_RE = re.compile(r"^\d{5,}:[A-Za-z0-9_-]{30,}$")
DATABASE_BACKENDS = ("auto", "sqlite", "redis", "mongo", "postgres", "localjson")
SECRET_FIELDS = frozenset(
    {
        "api_hash",
        "session",
        "bot_token",
        "redis_password",
        "database_url",
        "mongo_uri",
        "vc_session",
        "heroku_api",
        "backup_passphrase",
        "widget_bot_token",
        "twitter_bearer_token",
        "redis_uri",
        "tg_proxy",
    }
)


def _load_dotenv(path: Path) -> dict[str, str]:
    """Parse a minimal KEY=VALUE file without touching os.environ."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        value = value.strip()
        if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
            value = value[1:-1]
        values[key.strip()] = value
    return values


def _as_bool(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    return str(value).strip().lower() in {"1", "true", "yes", "on"}


def _as_int(name: str, value: Any, default: int | None = None) -> int | None:
    if value in (None, ""):
        return default
    try:
        return int(str(value).strip())
    except ValueError as exc:
        raise ConfigurationError(name, "باید یک عدد صحیح باشد.") from exc


@dataclass(frozen=True)
class Settings:
    api_id: int | None = None
    api_hash: str | None = None
    session: str | None = None
    bot_token: str | None = None
    log_channel: int = 0
    language: str = "fa"
    database_backend: str = "auto"
    sqlite_path: str = "haikx-data/haikx.sqlite3"
    redis_uri: str | None = None
    redis_password: str | None = None
    redis_host: str | None = None
    redis_port: str | None = None
    redis_user: str | None = None
    database_url: str | None = None
    sql_table: str = "haikx"
    mongo_uri: str | None = None
    mongo_db_name: str = "haikx"
    localdb_name: str = "haikx"
    tgdb_url: str | None = None
    vc_session: str | None = None
    heroku_app_name: str | None = None
    heroku_api: str | None = None
    addons: bool = False
    addons_repo: str | None = None
    vcbot: bool = False
    vcbot_repo: str | None = None
    upstream_repo: str = "https://github.com/Ho3einX/HaikX"
    log_format: str = "text"
    log_level: str = "INFO"
    backup_dir: str = "backups"
    backup_passphrase: str | None = None
    bot_api_base_url: str = "https://api.telegram.org"
    widget_bot_token: str | None = None
    twitter_bearer_token: str | None = None
    allow_code_execution: bool = False
    tg_proxy: str | None = None
    extra: Mapping[str, str] = field(default_factory=dict)

    @classmethod
    def from_sources(
        cls,
        environ: Mapping[str, str] | None = None,
        dotenv_path: str | os.PathLike[str] | None = ".env",
        overrides: Mapping[str, Any] | None = None,
    ) -> Settings:
        source: dict[str, str] = {}
        if dotenv_path:
            source.update(_load_dotenv(Path(dotenv_path)))
        source.update(dict(os.environ if environ is None else environ))
        if overrides:
            source.update({k: v for k, v in overrides.items() if v is not None})

        def get(*names: str, default: Any = None) -> Any:
            for name in names:
                if source.get(name) not in (None, ""):
                    return source[name]
            return default

        backend = str(get("DATABASE_BACKEND", default="auto")).lower()
        settings = cls(
            api_id=_as_int("API_ID", get("API_ID")),
            api_hash=get("API_HASH"),
            session=get("SESSION"),
            bot_token=get("BOT_TOKEN"),
            log_channel=_as_int("LOG_CHANNEL", get("LOG_CHANNEL"), 0) or 0,
            language=str(get("LANGUAGE", default="fa")).lower(),
            database_backend=backend,
            sqlite_path=get("SQLITE_PATH", default="haikx-data/haikx.sqlite3"),
            redis_uri=get("REDIS_URI", "REDIS_URL"),
            redis_password=get("REDIS_PASSWORD", "REDISPASSWORD"),
            redis_host=get("REDISHOST"),
            redis_port=get("REDISPORT"),
            redis_user=get("REDISUSER"),
            database_url=get("DATABASE_URL"),
            sql_table=get("SQL_TABLE", default="haikx"),
            mongo_uri=get("MONGO_URI"),
            mongo_db_name=get("MONGO_DB_NAME", default="haikx"),
            localdb_name=get("LOCALDB_NAME", default="haikx"),
            tgdb_url=get("TGDB_URL"),
            vc_session=get("VC_SESSION"),
            heroku_app_name=get("HEROKU_APP_NAME"),
            heroku_api=get("HEROKU_API"),
            addons=_as_bool(get("ADDONS", default=False)),
            addons_repo=get("ADDONS_REPO", "ADDONS_URL"),
            vcbot=_as_bool(get("VCBOT", default=False)),
            vcbot_repo=get("VCBOT_REPO"),
            upstream_repo=get("UPSTREAM_REPO", default="https://github.com/Ho3einX/HaikX"),
            log_format=str(get("LOG_FORMAT", default="text")).lower(),
            log_level=str(get("LOG_LEVEL", default="INFO")).upper(),
            backup_dir=get("BACKUP_DIR", default="backups"),
            backup_passphrase=get("BACKUP_PASSPHRASE"),
            bot_api_base_url=get("BOT_API_BASE_URL", default="https://api.telegram.org"),
            widget_bot_token=get("WIDGET_BOT_TOKEN"),
            twitter_bearer_token=get("TWITTER_BEARER_TOKEN"),
            allow_code_execution=_as_bool(get("ALLOW_CODE_EXECUTION", default=False)),
            tg_proxy=get("TG_PROXY"),
            extra={k: v for k, v in source.items() if k.startswith("HAIKX_")},
        )
        settings.validate()
        return settings

    def validate(self, require_credentials: bool = False) -> None:
        if self.api_hash is not None and not _API_HASH_RE.match(self.api_hash):
            raise ConfigurationError("API_HASH", "باید رشته‌ای ۳۲ نویسه‌ای از اعداد و حروف a تا f باشد.")
        if self.api_id is not None and self.api_id <= 0:
            raise ConfigurationError("API_ID", "باید عددی مثبت باشد.")
        for name, token in (("BOT_TOKEN", self.bot_token), ("WIDGET_BOT_TOKEN", self.widget_bot_token)):
            if token and not _BOT_TOKEN_RE.match(token):
                raise ConfigurationError(name, "قالب توکن ربات درست نیست.")
        if self.database_backend not in DATABASE_BACKENDS:
            raise ConfigurationError("DATABASE_BACKEND", "یکی از " + "، ".join(DATABASE_BACKENDS) + " را وارد کنید.")
        if not re.match(r"^[A-Za-z_][A-Za-z0-9_]{0,62}$", self.sql_table):
            raise ConfigurationError("SQL_TABLE", "فقط حروف لاتین، عدد و زیرخط مجاز است.")
        if self.log_format not in ("text", "json"):
            raise ConfigurationError("LOG_FORMAT", "مقدار text یا json را وارد کنید.")
        if self.log_level not in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
            raise ConfigurationError("LOG_LEVEL", "سطح ثبت رویداد معتبر نیست.")
        if self.tg_proxy:
            from haikx.account.proxy import parse_proxy

            parse_proxy(self.tg_proxy)
        if require_credentials:
            if not self.api_id:
                raise ConfigurationError("API_ID", "این مقدار الزامی است. آن را از my.telegram.org بگیرید.")
            if not self.api_hash:
                raise ConfigurationError("API_HASH", "این مقدار الزامی است. آن را از my.telegram.org بگیرید.")

    def resolved_backend(self) -> str:
        if self.database_backend != "auto":
            return self.database_backend
        if self.redis_uri or self.redis_host:
            return "redis"
        if self.mongo_uri:
            return "mongo"
        if self.database_url:
            return "postgres"
        return "sqlite"

    def redacted(self) -> dict[str, Any]:
        """Settings as a dict that is safe to show in a chat or a log."""
        out: dict[str, Any] = {}
        for f in fields(self):
            value = getattr(self, f.name)
            if f.name in SECRET_FIELDS and value:
                out[f.name] = "***"
            elif f.name == "extra":
                out[f.name] = sorted(value)
            else:
                out[f.name] = value
        return out


_current: Settings | None = None


def get_settings(reload: bool = False) -> Settings:
    global _current
    if _current is None or reload:
        _current = Settings.from_sources()
    return _current


def set_settings(settings: Settings) -> None:
    """Replace the process-wide settings; used by tests and by multi-account startup."""
    global _current
    _current = settings
