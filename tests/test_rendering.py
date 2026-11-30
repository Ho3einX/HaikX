# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Rendering tests. Every Bot API call goes to a recording fake transport; nothing reaches Telegram."""

import json
import os
import re
import zlib

import pytest
from fakes import FakeClient, FakeMessageEvent
from telethon.tl import types

from haikx.core.settings import Settings
from haikx.database.backends import SQLiteDB
from haikx.rendering import (
    BotAPIClient,
    BotAPIError,
    RichMessage,
    RichValidationError,
    WidgetQueryRouter,
    WidgetService,
    WidgetStateStore,
    WidgetValidationError,
    detect_format,
    get_companion,
    html_to_entities,
    markdown_to_html,
    render_entities,
    sanitize_report,
    send_template,
    split_message,
)
from haikx.rendering import reset_companion
from haikx.rendering.entities import utf16_len
from haikx.rendering.widgets import TEMPLATES

TOKEN = "123456:" + "A" * 35


class FakeTransport:
    def __init__(self):
        self.calls = []
        self.results = {}
        self.errors = {}
        self.next_id = 100

    async def __call__(self, method, payload):
        self.calls.append((method, json.loads(json.dumps(payload))))
        if method in self.errors:
            return {"ok": False, "error_code": 400, "description": self.errors[method]}
        if method in self.results:
            result = self.results[method]
            return {"ok": True, "result": result(payload) if callable(result) else result}
        if method in ("sendRichMessage", "sendWidget"):
            self.next_id += 1
            message = {"message_id": self.next_id, "chat": {"id": payload["chat_id"], "type": "private"}}
            if method == "sendWidget" and payload.get("is_shared"):
                message["widget"] = {"id": "w77", "html": payload["html"]}
            return {"ok": True, "result": message}
        return {"ok": True, "result": True}

    def methods(self):
        return [m for m, _ in self.calls]


def entity_spans(text, entities):
    raw = text.encode("utf-16-le")
    return [(type(e).__name__, raw[e.offset * 2:(e.offset + e.length) * 2].decode("utf-16-le")) for e in entities]


def test_sanitizer_removes_dangerous_markup():
    html, removed = sanitize_report(
        '<b onclick="x()">ok</b><script>alert(1)</script><a href="javascript:alert(1)">l</a>'
        '<a href="https://t.me">t</a><img src=x onerror=y><style>p{}</style><!-- c -->'
    )
    assert html == '<b>ok</b>l<a href="https://t.me">t</a>'
    assert "script" in removed and "a[href]" in removed and "img" in removed


def test_rich_profile_keeps_rich_tags():
    html, _ = sanitize_report('<h1>t</h1><table bordered><tr><td colspan="2">x</td></tr></table><tg-math>x^2</tg-math><iframe src="https://a"></iframe>', "rich")
    assert html == '<h1>t</h1><table bordered><tr><td colspan="2">x</td></tr></table><tg-math>x^2</tg-math>'


def test_unclosed_tags_are_closed():
    html, _ = sanitize_report("<b><i>x")
    assert html == "<b><i>x</i></b>"


def test_entities_nested_and_utf16():
    text, entities = html_to_entities("<b>سلام <i>دنیا 👋</i></b> <tg-spoiler>راز</tg-spoiler> <code>c</code>")
    spans = entity_spans(text, entities)
    assert ("MessageEntityBold", "سلام دنیا 👋") in spans
    assert ("MessageEntityItalic", "دنیا 👋") in spans
    assert ("MessageEntitySpoiler", "راز") in spans
    assert ("MessageEntityCode", "c") in spans
    assert utf16_len("👋") == 2


def test_pre_with_language_and_blockquote():
    text, entities = html_to_entities('<pre><code class="language-python">print(1)</code></pre><blockquote expandable>q</blockquote>')
    pre = [e for e in entities if isinstance(e, types.MessageEntityPre)][0]
    assert pre.language == "python"
    assert not any(isinstance(e, types.MessageEntityCode) for e in entities)
    quote = [e for e in entities if isinstance(e, types.MessageEntityBlockquote)][0]
    assert quote.collapsed is True


def test_markdown_gfm_fallbacks():
    md = (
        "# عنوان\n\nمتن **پررنگ** و ~~خط~~ و ||راز|| و $x^2$\n\n- یک\n  - دو\n- [x] تمام\n\n1. اول\n2. دوم\n\n"
        "| نام | مقدار |\n|---|---|\n| الف | 1 |\n\n> نقل\n\n```py\nx = 1\n```\n![تصویر](https://example.org/a.png)"
    )
    html = markdown_to_html(md)
    assert "<b><u>عنوان</u></b>" in html
    assert "<s>خط</s>" in html and "<tg-spoiler>راز</tg-spoiler>" in html and "<code>x^2</code>" in html
    assert "• یک" in html and "    • دو" in html and "[x] تمام" in html and "1. اول" in html
    assert "<pre>نام | مقدار\n----+------\nالف | 1</pre>" in html
    assert '<pre><code class="language-py">x = 1</code></pre>' in html
    assert '<a href="https://example.org/a.png">تصویر</a>' in html
    assert "<blockquote>نقل</blockquote>" in html


def test_markdown_raw_html_is_escaped():
    text, entities = render_entities("**x** <script>alert(1)</script>", "markdown")
    assert "<script>" in text and len(entities) == 1


def test_detect_format():
    assert detect_format("<b>x</b>") == "html"
    assert detect_format("## title") == "markdown"
    assert detect_format("| a | b |") == "markdown"
    assert detect_format("سلام دوست من") == "plain"
    assert render_entities("a < b", "auto") == ("a < b", [])


def test_split_long_message_keeps_entities_valid():
    text, entities = html_to_entities("<b>" + "خط\n" * 3000 + "</b>")
    parts = split_message(text, entities, limit=4096)
    assert len(parts) == 3
    for chunk, chunk_entities in parts:
        assert utf16_len(chunk) <= 4096
        for e in chunk_entities:
            assert 0 <= e.offset and e.offset + e.length <= utf16_len(chunk)


def test_rich_message_from_markdown_and_html():
    rich = RichMessage.from_text("# سلام\n\n| a | b |\n|---|---|\n| 1 | 2 |")
    data = rich.to_dict()
    assert data["markdown"].startswith("# سلام") and data["is_rtl"] is True
    stats = rich.stats()
    assert stats.columns == 2 and stats.blocks >= 3
    rich = RichMessage.from_text('<p>x</p><script>bad()</script><img src="https://a/b.png">')
    assert rich.to_dict() == {"html": '<p>x</p><img src="https://a/b.png"/>'}
    assert "script" in rich.removed


def test_rich_limits():
    wide = "<table><tr>" + "<td>x</td>" * 21 + "</tr></table>"
    with pytest.raises(RichValidationError):
        RichMessage(html=wide).validate()
    deep = "<blockquote>" * 17 + "x" + "</blockquote>" * 17
    with pytest.raises(RichValidationError):
        RichMessage(html=deep).validate()
    with pytest.raises(RichValidationError):
        RichMessage(markdown="x" * 32769).validate()
    with pytest.raises(RichValidationError):
        RichMessage(html="".join("<p>x</p>" for _ in range(501))).validate()
    with pytest.raises(RichValidationError):
        RichMessage(html="".join('<figure><img src="https://a/x.png"/></figure>' for _ in range(51))).validate()
    with pytest.raises(RichValidationError):
        RichMessage(html="<p>x</p>", markdown="x").validate()
    md = "\n\n".join(f"- item {i}" for i in range(260))
    with pytest.raises(RichValidationError):
        RichMessage(markdown=md).validate()


def test_rich_media_and_blocks():
    rich = RichMessage(html="<p>x</p>")
    link = rich.add_media("pic_1", "photo", "AgACAgQ")
    assert link == "tg://photo?id=pic_1"
    assert rich.to_dict()["media"] == [{"id": "pic_1", "media": {"type": "photo", "media": "AgACAgQ"}}]
    with pytest.raises(RichValidationError):
        rich.add_media("bad id", "photo", "x")
    blocks = [{"type": "paragraph", "text": "a"}, {"type": "list", "items": [{"blocks": [{"type": "paragraph", "text": "b"}]}]}]
    assert RichMessage(blocks=blocks).stats().blocks == 4


async def test_bot_api_rich_calls():
    transport = FakeTransport()
    client = BotAPIClient(TOKEN, transport=transport)
    assert TOKEN not in repr(client)
    message = await client.send_rich_message(1000, RichMessage(markdown="**x**"), disable_notification=True)
    assert message["message_id"] == 101
    method, payload = transport.calls[-1]
    assert method == "sendRichMessage" and payload == {"chat_id": 1000, "rich_message": {"markdown": "**x**"}, "disable_notification": True}
    await client.edit_rich_message(RichMessage(html="<p>y</p>"), chat_id=1000, message_id=101)
    assert transport.calls[-1] == ("editMessageText", {"chat_id": 1000, "message_id": 101, "rich_message": {"html": "<p>y</p>"}})
    await client.send_rich_message_draft(1000, 7, RichMessage(markdown="part"), can_stop=True)
    assert transport.calls[-1][0] == "sendRichMessageDraft" and transport.calls[-1][1]["draft_id"] == 7
    with pytest.raises(ValueError):
        await client.send_rich_message_draft(1000, 0, RichMessage(markdown="x"))
    with pytest.raises(ValueError):
        await client.edit_rich_message(RichMessage(markdown="x"), chat_id=1)
    transport.errors["sendRichMessage"] = "Bad Request: chat not found"
    with pytest.raises(BotAPIError) as err:
        await client.send_rich_message(5, RichMessage(markdown="x"))
    assert "chat not found" in err.value.description


async def test_widget_validation():
    client = BotAPIClient(TOKEN, transport=FakeTransport())
    with pytest.raises(WidgetValidationError):
        await client.send_widget(1, "")
    with pytest.raises(WidgetValidationError):
        await client.send_widget(1, "a\x00b")
    with pytest.raises(WidgetValidationError):
        await client.send_widget(1, "x" * 32769)
    noisy = os.urandom(6000).hex()
    with pytest.raises(WidgetValidationError):
        await client.send_widget(1, noisy)
    with pytest.raises(WidgetValidationError):
        await client.send_widget(1, "<b>x</b>", chat_data="ب" * 600)
    with pytest.raises(WidgetValidationError):
        await client.edit_shared_widget_data("w", "{}", cache_time=2)
    with pytest.raises(WidgetValidationError):
        await client.answer_widget_query("q", "x" * 1025)


def test_templates_fit_limits():
    for spec in (TEMPLATES["card"]("عنوان", "متن"), TEMPLATES["counter"]("شمارنده"),
                 TEMPLATES["poll"]("پرسش؟", ["الف", "ب", "ج"]), TEMPLATES["checklist"]("کارها", ["یک", "دو"])):
        assert len(zlib.compress(spec.html.encode(), 9)) <= 4096
        assert "<script" not in spec.html or "TelegramWidget" in spec.html
    spec = TEMPLATES["card"]("<script>x</script>", "a & b")
    assert "<script>x" not in spec.html and "&lt;script&gt;" in spec.html
    spec = TEMPLATES["poll"]("q", ["</script><b>", "b"])
    assert "</script><b>" not in spec.html
    with pytest.raises(ValueError):
        TEMPLATES["poll"]("q", ["only one"])


@pytest.fixture
def widget_env():
    transport = FakeTransport()
    client = BotAPIClient(TOKEN, transport=transport)
    store = WidgetStateStore(SQLiteDB(":memory:"))
    router = WidgetQueryRouter(client, store, owner_only={1000})
    return transport, client, store, router


def query(data, user=1000, chat=1000, message_id=101, widget_id=None, kind="widget_query", qid="q1"):
    body = {"id": qid, "from": {"id": user, "is_bot": False, "first_name": "u"}, "data": data, "type": {"type": "data"}}
    if kind == "widget_query":
        body.update({"chat": {"id": chat, "type": "private"}, "message_id": message_id, "chat_instance": "1"})
    if widget_id:
        body["widget_id"] = widget_id
    return {"update_id": 1, kind: body}


async def test_counter_widget_flow(widget_env):
    transport, client, store, router = widget_env
    message = await send_template(client, store, 1000, TEMPLATES["counter"]("شمارنده"))
    sent = transport.calls[-1][1]
    assert sent["allow_queries"] is True and json.loads(sent["chat_data"]) == {"n": 0}
    assert await router.process_update(query("inc", message_id=message["message_id"]))
    assert transport.calls[-2] == ("answerWidgetQuery", {"widget_query_id": "q1", "data": '{"n":1}'})
    assert transport.calls[-1] == ("editMessageWidgetData", {"chat_id": 1000, "message_id": message["message_id"], "chat_data": '{"n":1}'})
    await router.process_update(query("bogus", message_id=message["message_id"]))
    assert "error" in json.loads(transport.calls[-1][1]["data"])
    await router.process_update(query("inc", user=55, message_id=message["message_id"]))
    assert "error" in json.loads(transport.calls[-1][1]["data"])


async def test_shared_poll_one_vote_per_user(widget_env):
    transport, client, store, router = widget_env
    await send_template(client, store, 1000, TEMPLATES["poll"]("کدام؟", ["الف", "ب"]))
    assert transport.calls[-1][1]["is_shared"] is True
    await router.process_update(query("vote:0", user=7, widget_id="w77", kind="shared_widget_query"))
    assert transport.calls[-1] == ("editSharedWidgetData", {"widget_id": "w77", "public_data": '{"c":[1,0]}'})
    await router.process_update(query("vote:0", user=7, widget_id="w77", kind="shared_widget_query"))
    assert transport.methods()[-1] == "answerWidgetQuery"
    await router.process_update(query("vote:1", user=7, widget_id="w77", kind="shared_widget_query"))
    assert transport.calls[-1][1]["public_data"] == '{"c":[0,1]}'
    await router.process_update(query("vote:9", user=8, widget_id="w77", kind="shared_widget_query"))
    assert "error" in json.loads(transport.calls[-1][1]["data"])


async def test_checklist_and_unknown_widget(widget_env):
    transport, client, store, router = widget_env
    message = await send_template(client, store, 1000, TEMPLATES["checklist"]("کارها", ["یک", "دو"]))
    await router.process_update(query("t:1", message_id=message["message_id"]))
    assert json.loads(transport.calls[-1][1]["chat_data"]) == {"d": [0, 1]}
    await router.process_update(query("t:1", message_id=999))
    assert transport.methods()[-1] == "answerWidgetQuery" and "error" in transport.calls[-1][1]["data"]
    assert not await router.process_update({"update_id": 3, "message": {}})


async def test_widget_service_polls_and_advances_offset(widget_env):
    transport, client, store, router = widget_env
    message = await send_template(client, store, 1000, TEMPLATES["counter"]("c"))
    updates = [query("inc", message_id=message["message_id"])]
    updates[0]["update_id"] = 41
    transport.results["getUpdates"] = lambda payload: updates if payload.get("offset") is None else []
    service = WidgetService(router, poll_timeout=0)
    assert await service.poll_once() == 1 and service.offset == 42
    assert transport.calls[0][0] == "sendWidget"
    poll_call = [p for m, p in transport.calls if m == "getUpdates"][0]
    assert poll_call["allowed_updates"] == ["widget_query", "shared_widget_query"]
    assert await service.poll_once() == 0


def test_companion_requires_token():
    reset_companion()
    assert get_companion(Settings()) is None
    companion = get_companion(Settings(widget_bot_token=TOKEN), db=SQLiteDB(":memory:"), transport=FakeTransport())
    assert companion is not None
    reset_companion()


async def test_render_commands(runtime, monkeypatch):
    from plugins.messaging import richtext

    event = FakeMessageEvent(text=".md **سلام** ||راز||", client=FakeClient())
    event.pattern_match = re.match(r"\.md(?: ([\s\S]+)|$)", event.text)
    captured = {}

    async def edit(text, **kwargs):
        captured["text"], captured["entities"] = text, kwargs.get("formatting_entities")
        return event

    monkeypatch.setattr(event, "edit", edit)
    await richtext.render_markdown(event)
    assert captured["text"] == "سلام راز"
    assert [type(e).__name__ for e in captured["entities"]] == ["MessageEntityBold", "MessageEntitySpoiler"]

    reset_companion()
    monkeypatch.setattr(richtext, "get_companion", lambda: None)
    event = FakeMessageEvent(text=".rich # x", client=FakeClient())
    event.pattern_match = re.match(r"\.rich(?: ([\s\S]+)|$)", event.text)
    await richtext.rich_send(event)
    assert "WIDGET_BOT_TOKEN" in event.edits[-1]

    transport = FakeTransport()
    companion = get_companion(Settings(widget_bot_token=TOKEN), db=runtime.kvdb, transport=transport)
    monkeypatch.setattr(richtext, "get_companion", lambda: companion)
    await richtext.rich_send(event)
    assert transport.calls[-1] == ("sendRichMessage", {"chat_id": 1000, "rich_message": {"markdown": "# x"}})

    event = FakeMessageEvent(text=".widget poll پرسش | الف | ب", client=FakeClient())
    event.pattern_match = re.match(r"\.widget(?: ([\s\S]+)|$)", event.text)
    await richtext.widget_send(event)
    assert transport.calls[-1][0] == "sendWidget" and "poll" in event.edits[-1]

    event = FakeMessageEvent(text=".richcheck <table><tr>" + "<td>x</td>" * 21 + "</tr></table>", client=FakeClient())
    event.pattern_match = re.match(r"\.richcheck(?: ([\s\S]+)|$)", event.text)
    await richtext.rich_check(event)
    assert "21" in event.edits[-1]
    reset_companion()
