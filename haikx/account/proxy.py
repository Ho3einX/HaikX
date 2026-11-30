# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Turn the TG_PROXY setting into the keyword arguments Telethon expects.

Accepted forms:

* ``socks5://user:pass@host:port``, ``socks4://host:port`` and ``http://host:port``,
  which Telethon hands to the python-socks package;
* ``mtproxy://SECRET@host:port`` for an MTProto proxy, which needs no extra package.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any
from urllib.parse import unquote, urlsplit

from haikx.core.exceptions import ConfigurationError

SOCKS_SCHEMES = ("socks5", "socks4", "http")
_SECRET_RE = re.compile(r"^(?:[0-9a-fA-F]{32}|(?:dd|ee)[0-9a-fA-F]{32,}|[A-Za-z0-9_-]{22,}={0,2})$")


@dataclass(frozen=True)
class ProxyConfig:
    scheme: str
    host: str
    port: int
    username: str | None = None
    password: str | None = None
    secret: str | None = None

    def telethon_kwargs(self) -> dict[str, Any]:
        if self.scheme == "mtproxy":
            from telethon.network.connection import ConnectionTcpMTProxyRandomizedIntermediate

            return {
                "connection": ConnectionTcpMTProxyRandomizedIntermediate,
                "proxy": (self.host, self.port, self.secret),
            }
        proxy: dict[str, Any] = {"proxy_type": self.scheme, "addr": self.host, "port": self.port, "rdns": True}
        if self.username:
            proxy["username"] = self.username
        if self.password:
            proxy["password"] = self.password
        return {"proxy": proxy}

    def describe(self) -> str:
        """Proxy address without the password or secret, safe for logs."""
        return f"{self.scheme}://{self.host}:{self.port}"


def parse_proxy(value: str | None) -> ProxyConfig | None:
    if not value:
        return None
    parts = urlsplit(value.strip())
    scheme = parts.scheme.lower()
    if scheme not in SOCKS_SCHEMES + ("mtproxy",):
        raise ConfigurationError("TG_PROXY", "نوع پراکسی باید socks5، socks4، http یا mtproxy باشد.")
    try:
        port = parts.port
    except ValueError as exc:
        raise ConfigurationError("TG_PROXY", "شمارهٔ درگاه پراکسی معتبر نیست.") from exc
    if not parts.hostname or not port:
        raise ConfigurationError("TG_PROXY", "نشانی باید میزبان و درگاه داشته باشد، مثل socks5://127.0.0.1:1080")
    if scheme == "mtproxy":
        secret = unquote(parts.username or "")
        if not _SECRET_RE.match(secret):
            raise ConfigurationError("TG_PROXY", "رمز MTProxy را قبل از @ بنویسید، مثل mtproxy://SECRET@host:443")
        return ProxyConfig(scheme, parts.hostname, port, secret=secret)
    return ProxyConfig(
        scheme,
        parts.hostname,
        port,
        username=unquote(parts.username) if parts.username else None,
        password=unquote(parts.password) if parts.password else None,
    )
