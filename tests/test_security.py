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
