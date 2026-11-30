# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
import pytest

from haikx.account.proxy import parse_proxy
from haikx.core.exceptions import ConfigurationError
from haikx.core.settings import Settings


def test_socks_proxy_kwargs():
    proxy = parse_proxy("socks5://user:p%40ss@127.0.0.1:1080")
    assert proxy.telethon_kwargs() == {
        "proxy": {"proxy_type": "socks5", "addr": "127.0.0.1", "port": 1080, "rdns": True, "username": "user", "password": "p@ss"}
    }
    assert proxy.describe() == "socks5://127.0.0.1:1080"


def test_mtproxy_kwargs():
    from telethon.network.connection import ConnectionTcpMTProxyRandomizedIntermediate

    secret = "dd" + "0123456789abcdef" * 2
    kwargs = parse_proxy(f"mtproxy://{secret}@proxy.example.org:443").telethon_kwargs()
    assert kwargs["connection"] is ConnectionTcpMTProxyRandomizedIntermediate
    assert kwargs["proxy"] == ("proxy.example.org", 443, secret)


@pytest.mark.parametrize("value", ["ftp://h:1", "socks5://hostonly", "mtproxy://short@h:443", "socks5://h:notaport"])
def test_invalid_proxy_rejected(value):
    with pytest.raises(ConfigurationError):
        Settings.from_sources(environ={"TG_PROXY": value}, dotenv_path=None)


def test_proxy_is_redacted():
    settings = Settings.from_sources(environ={"TG_PROXY": "http://u:secret@10.0.0.1:8080"}, dotenv_path=None)
    assert settings.redacted()["tg_proxy"] == "***"
    assert parse_proxy(None) is None
