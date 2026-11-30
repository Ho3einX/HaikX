# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
import re

from fakes import FakeClient, FakeMessageEvent

from haikx.core.settings import Settings, get_settings, set_settings


def _handler(runtime, pattern):
    for callback, event in runtime.user_client.handlers:
        regex = getattr(getattr(event, "pattern", None), "__self__", None)
        if regex is not None and regex.pattern.endswith(pattern):
            return callback, regex
    raise LookupError(pattern)


async def test_code_execution_is_off_by_default(runtime, monkeypatch):
    import haikx.utilities.messages as messages

    async def no_sleep(_):
        return None

    monkeypatch.setattr(messages, "sleep", no_sleep)
    import plugins.developer_tools.devtools  # noqa: F401

    assert Settings.from_sources(environ={}, dotenv_path=None).allow_code_execution is False
    previous = get_settings()
    set_settings(Settings())
    try:
        callback, event_filter = _handler(runtime, "eval")
        event = FakeMessageEvent(text=".eval 1+1", client=FakeClient())
        event.pattern_match = event_filter.match(event.text)
        await callback(event)
        assert "ALLOW_CODE_EXECUTION" in event.edits[-1]

        set_settings(Settings(allow_code_execution=True))
        sudo_client = FakeClient()
        sudo_event = FakeMessageEvent(text=".eval 1+1", client=sudo_client, out=False, sender_id=1000)
        await callback(sudo_event)
        assert "sudo" in sudo_client.sent[-1][1]
    finally:
        set_settings(previous)


def test_secrets_are_redacted():
    settings = Settings(api_hash="a" * 32, widget_bot_token="123456:" + "A" * 35, twitter_bearer_token="t", session="s")
    redacted = settings.redacted()
    for key in ("api_hash", "widget_bot_token", "twitter_bearer_token", "session"):
        assert redacted[key] == "***"


def test_no_bearer_tokens_in_source():
    from pathlib import Path

    root = Path(__file__).resolve().parent.parent
    pattern = re.compile(r"AAAAAAAAAAAAAAAAAAAAA[A-Za-z0-9%]{20,}")
    offenders = [str(p) for p in root.rglob("*.py") if pattern.search(p.read_text(encoding="utf-8", errors="ignore"))]
    assert not offenders


def test_split_confirmation():
    from haikx.security.confirm import split_confirmation

    assert split_confirmation("all --yes") == ("all", True)
    assert split_confirmation("-m a b") == ("-m a b", False)
    assert split_confirmation("تایید") == ("", True)


async def test_destructive_command_needs_confirmation(runtime):
    from plugins.account import profile

    event = FakeMessageEvent(text=".delpfp all", client=FakeClient())
    await profile.remove_profilepic(event)
    assert "--yes" in event.edits[-1]


def test_db_tool_backup_and_restore(tmp_path, monkeypatch):
    import json
    import sys

    from haikx.core.settings import Settings, set_settings

    sys.path.insert(0, "scripts")
    import db_tool

    db_path = tmp_path / "x.sqlite3"
    previous = get_settings()
    set_settings(Settings(database_backend="sqlite", sqlite_path=str(db_path), backup_dir=str(tmp_path / "b")))
    try:
        from haikx.database.backends import SQLiteDB

        db = SQLiteDB(db_path)
        db.set_key("HNDLR", ".")
        db.set_key("BOT_TOKEN", "secret")
        assert db_tool.main(["backup"]) == 0
        files = list((tmp_path / "b").glob("*.json"))
        doc = json.loads(files[0].read_text())
        assert "HNDLR" in doc["payload"]["keys"] and "BOT_TOKEN" not in doc["payload"]["keys"]
        db.set_key("HNDLR", "!")
        assert db_tool.main(["restore", str(files[0])]) == 2
        assert db_tool.main(["restore", str(files[0]), "--yes"]) == 0
        assert SQLiteDB(db_path).get_key("HNDLR") == "."
    finally:
        set_settings(previous)
