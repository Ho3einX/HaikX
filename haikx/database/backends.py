# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Key-value database backends.

Every backend stores string values under string keys and exposes the same small
API (``get_key``, ``set_key``, ``del_key``, ``keys``). Values are written with
``str()`` and read back with ``ast.literal_eval`` so lists, dicts and numbers keep
their type, exactly as the existing data on Redis, MongoDB and PostgreSQL expects.
"""

from __future__ import annotations

import ast
import json
import logging
import os
import re
import sqlite3
import threading
from pathlib import Path
from typing import Any, Iterable

from haikx.core.settings import Settings

LOGS = logging.getLogger("haikx.database")
_SQL_IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]{0,62}$")


class _BaseDatabase:
    """Shared caching and value (de)serialisation for all backends."""

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        self._cache: dict[str, Any] = {}

    @property
    def name(self) -> str:
        return type(self).__name__

    def get(self, key: str) -> Any:
        raise NotImplementedError

    def set(self, key: str, value: str) -> Any:
        raise NotImplementedError

    def delete(self, key: str) -> Any:
        raise NotImplementedError

    def get_key(self, key: str) -> Any:
        if key in self._cache:
            return self._cache[key]
        value = self._get_data(key)
        self._cache[key] = value
        return value

    def re_cache(self) -> None:
        self._cache.clear()
        for key in self.keys():
            self._cache[key] = self.get_key(key)

    def ping(self) -> bool:
        return True

    @property
    def usage(self) -> int:
        return 0

    def keys(self) -> list[str]:
        return []

    def del_key(self, key: str) -> bool:
        self._cache.pop(key, None)
        self.delete(key)
        return True

    def _get_data(self, key: str | None = None, data: Any = None) -> Any:
        if key:
            data = self.get(str(key))
        if data and isinstance(data, str):
            try:
                data = ast.literal_eval(data)
            except (ValueError, SyntaxError, MemoryError, RecursionError, TypeError):
                pass
        return data

    def set_key(self, key: str, value: Any, cache_only: bool = False) -> Any:
        value = self._get_data(data=value)
        self._cache[key] = value
        if cache_only:
            return None
        return self.set(str(key), str(value))

    def rename(self, key1: str, key2: str) -> int:
        value = self.get_key(key1)
        if value:
            self.del_key(key1)
            self.set_key(key2, value)
            return 0
        return 1

    def flushall(self) -> bool:
        for key in list(self.keys()):
            self.del_key(key)
        self._cache.clear()
        return True

    def __repr__(self) -> str:
        return f"<HaikX.{self.name} keys={len(self.keys())}>"


class SQLiteDB(_BaseDatabase):
    """Default backend: one local file, no server, safe for concurrent access from threads."""

    def __init__(self, path: str | os.PathLike[str]) -> None:
        super().__init__()
        self.path = Path(path)
        if str(path) != ":memory:":
            self.path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(str(path), check_same_thread=False, isolation_level=None)
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("CREATE TABLE IF NOT EXISTS kv (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        if str(path) != ":memory:":
            try:
                os.chmod(self.path, 0o600)
            except OSError:
                pass

    @property
    def name(self) -> str:
        return "SQLite"

    def get(self, key: str) -> str | None:
        with self._lock:
            row = self._conn.execute("SELECT value FROM kv WHERE key = ?", (key,)).fetchone()
        return row[0] if row else None

    def set(self, key: str, value: str) -> bool:
        with self._lock:
            self._conn.execute(
                "INSERT INTO kv (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
                (key, value),
            )
        return True

    def delete(self, key: str) -> bool:
        with self._lock:
            cur = self._conn.execute("DELETE FROM kv WHERE key = ?", (key,))
        return cur.rowcount > 0

    def keys(self) -> list[str]:
        with self._lock:
            return [r[0] for r in self._conn.execute("SELECT key FROM kv ORDER BY key")]

    @property
    def usage(self) -> int:
        try:
            return self.path.stat().st_size
        except OSError:
            return 0

    def close(self) -> None:
        with self._lock:
            self._conn.close()


class MongoDB(_BaseDatabase):
    def __init__(self, uri: str, dbname: str = "haikx") -> None:
        from pymongo import MongoClient

        super().__init__()
        self.client = MongoClient(uri, serverSelectionTimeoutMS=5000)
        self.db = self.client[dbname]
        self._dbname = dbname

    @property
    def name(self) -> str:
        return "Mongo"

    @property
    def usage(self) -> int:
        return self.db.command("dbstats")["dataSize"]

    def ping(self) -> bool:
        return bool(self.client.server_info())

    def keys(self) -> list[str]:
        return self.db.list_collection_names()

    def set(self, key: str, value: str) -> bool:
        self.db[key].replace_one({"_id": key}, {"_id": key, "value": str(value)}, upsert=True)
        return True

    def delete(self, key: str) -> None:
        self.db.drop_collection(key)

    def get(self, key: str) -> Any:
        if doc := self.db[key].find_one({"_id": key}):
            return doc["value"]
        return None

    def flushall(self) -> bool:
        self.client.drop_database(self._dbname)
        self._cache.clear()
        return True


class SqlDB(_BaseDatabase):
    """PostgreSQL layout kept from earlier releases: one table, one column per key."""

    def __init__(self, url: str, table: str = "haikx") -> None:
        import psycopg2

        if not _SQL_IDENT.match(table):
            raise ValueError("invalid SQL table name")
        super().__init__()
        self._psycopg2 = psycopg2
        self.table = table
        self._connection = psycopg2.connect(dsn=url)
        self._connection.autocommit = True
        self._cursor = self._connection.cursor()
        self._cursor.execute(f'CREATE TABLE IF NOT EXISTS "{table}" (haikx_cli varchar(70))')

    @staticmethod
    def _column(key: str) -> str:
        return '"' + key.replace('"', '""') + '"'

    @property
    def name(self) -> str:
        return "SQL"

    @property
    def usage(self) -> int:
        self._cursor.execute("SELECT pg_relation_size(%s)", (f'"{self.table}"',))
        return int(self._cursor.fetchone()[0])

    def keys(self) -> list[str]:
        self._cursor.execute(
            "SELECT column_name FROM information_schema.columns WHERE table_schema = 'public' AND table_name = %s",
            (self.table,),
        )
        return [r[0] for r in self._cursor.fetchall() if r[0] != "haikx_cli"]

    def get(self, key: str) -> Any:
        try:
            self._cursor.execute(f'SELECT {self._column(key)} FROM "{self.table}"')
        except self._psycopg2.errors.UndefinedColumn:
            return None
        for row in self._cursor.fetchall():
            if row[0]:
                return row[0]
        return None

    def set(self, key: str, value: str) -> bool:
        self._cursor.execute(f'ALTER TABLE "{self.table}" DROP COLUMN IF EXISTS {self._column(key)}')
        self._cursor.execute(f'ALTER TABLE "{self.table}" ADD {self._column(key)} TEXT')
        self._cursor.execute(f'INSERT INTO "{self.table}" ({self._column(key)}) VALUES (%s)', (str(value),))
        return True

    def delete(self, key: str) -> bool:
        try:
            self._cursor.execute(f'ALTER TABLE "{self.table}" DROP COLUMN {self._column(key)}')
        except self._psycopg2.errors.UndefinedColumn:
            return False
        return True

    def flushall(self) -> bool:
        self._cache.clear()
        self._cursor.execute(f'DROP TABLE "{self.table}"')
        self._cursor.execute(f'CREATE TABLE IF NOT EXISTS "{self.table}" (haikx_cli varchar(70))')
        return True


class RedisDB(_BaseDatabase):
    def __init__(self, host: str | None, port: Any = None, password: str | None = None, platform: str = "", **kwargs: Any) -> None:
        from redis import Redis

        if platform.startswith("qovery") and not host:
            prefix = next((v for v in os.environ if v.startswith("QOVERY_REDIS_") and v.endswith("_HOST")), "")
            if prefix:
                stem = prefix[: -len("_HOST")]
                host = os.environ.get(stem + "_HOST")
                port = os.environ.get(stem + "_PORT")
                password = os.environ.get(stem + "_PASSWORD")
        if host and host.startswith(("redis://", "rediss://")):
            self.db = Redis.from_url(host, password=password, **kwargs)
        else:
            if host and ":" in host:
                host, _, port = host.rpartition(":")
            if not host or not port:
                raise ValueError("REDIS_URI باید به شکل host:port باشد.")
            self.db = Redis(host=host, port=int(port), password=password, **kwargs)
        super().__init__()
        self.set = self.db.set
        self.get = self.db.get
        self.delete = self.db.delete

    @property
    def name(self) -> str:
        return "Redis"

    def keys(self) -> list[str]:
        return [k.decode() if isinstance(k, bytes) else k for k in self.db.keys()]

    def ping(self) -> bool:
        return bool(self.db.ping())

    @property
    def usage(self) -> int:
        return sum(self.db.memory_usage(x) or 0 for x in self.keys())


class LocalJsonDB(_BaseDatabase):
    """Plain JSON file. Kept for deployments that already use a local file database."""

    def __init__(self, name: str = "haikx", directory: str | os.PathLike[str] = ".") -> None:
        super().__init__()
        self.path = Path(directory) / f"{name}.json"
        self._lock = threading.RLock()
        self._data: dict[str, str] = {}
        if self.path.exists():
            self._data = json.loads(self.path.read_text(encoding="utf-8") or "{}")

    @property
    def name(self) -> str:
        return "LocalDB"

    def _flush(self) -> None:
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self._data, ensure_ascii=False), encoding="utf-8")
        tmp.replace(self.path)

    def get(self, key: str) -> str | None:
        return self._data.get(key)

    def set(self, key: str, value: str) -> bool:
        with self._lock:
            self._data[key] = value
            self._flush()
        return True

    def delete(self, key: str) -> bool:
        with self._lock:
            existed = self._data.pop(key, None) is not None
            self._flush()
        return existed

    def keys(self) -> list[str]:
        return list(self._data)


def create_database(settings: Settings, platform: str = "") -> _BaseDatabase:
    """Build the configured backend. Missing optional drivers raise a clear error instead of being pip-installed at runtime."""
    backend = settings.resolved_backend()
    try:
        if backend == "redis":
            return RedisDB(
                host=settings.redis_uri or settings.redis_host,
                port=settings.redis_port,
                password=settings.redis_password,
                platform=platform,
                decode_responses=True,
                socket_timeout=5,
                retry_on_timeout=True,
            )
        if backend == "mongo":
            return MongoDB(settings.mongo_uri or "", settings.mongo_db_name)
        if backend == "postgres":
            return SqlDB(settings.database_url or "", settings.sql_table)
        if backend == "localjson":
            return LocalJsonDB(settings.localdb_name)
        return SQLiteDB(settings.sqlite_path)
    except ImportError as exc:
        from haikx.core.exceptions import DependencyMissingError

        raise DependencyMissingError(
            f"درایور پایگاه‌داده برای «{backend}» نصب نیست. فایل requirements/database.txt را نصب کنید. ({exc.name})"
        ) from exc


def copy_all(source: _BaseDatabase, target: _BaseDatabase, keys: Iterable[str] | None = None) -> int:
    """Copy raw values between backends; used by the migration command."""
    count = 0
    for key in keys if keys is not None else source.keys():
        value = source.get(key)
        if value is None:
            continue
        target.set(key, value if isinstance(value, str) else str(value))
        count += 1
    target._cache.clear()
    return count


def HaikXDatabase(settings: Settings | None = None, platform: str = "") -> _BaseDatabase:
    from haikx.core.settings import get_settings

    return create_database(settings or get_settings(), platform)
