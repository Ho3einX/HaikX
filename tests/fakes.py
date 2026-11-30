# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Offline stand-ins for the Telegram runtime.

No test talks to Telegram: authentication cannot be exercised without real
credentials, so the clients below record what would have been sent instead.
"""

from __future__ import annotations

import asyncio
import re
import types
from dataclasses import dataclass, field
from typing import Any

import haikx
from haikx.database.backends import SQLiteDB


@dataclass
class FakeMe:
    id: int = 1000
    first_name: str = "Owner"
    last_name: str | None = None
    username: str | None = "owner"
    bot: bool = False
    phone: str | None = None
    photo: Any = None
    bot_inline_placeholder: str | None = "search"

    def to_dict(self) -> dict[str, Any]:
        return {"id": self.id, "first_name": self.first_name}


class FakeClient:
    def __init__(self, bot: bool = False, uid: int = 1000) -> None:
        self.me = FakeMe(id=uid, bot=bot, username="assistant_bot" if bot else "owner")
        self._bot = bot
        self.uid = uid
        self.full_name = self.me.first_name
        self.handlers: list[tuple[Any, Any]] = []
        self.sent: list[tuple[Any, Any, dict[str, Any]]] = []
        self.loop = asyncio.new_event_loop()
        self.dc_id = 2
        self.requests: list[Any] = []

    def add_event_handler(self, callback, event=None):
        self.handlers.append((callback, event))

    def remove_event_handler(self, callback, event=None):
        before = len(self.handlers)
        self.handlers = [(c, e) for c, e in self.handlers if c is not callback]
        return before - len(self.handlers)

    def list_event_handlers(self):
        return list(self.handlers)

    def on(self, event):
        def deco(func):
            self.add_event_handler(func, event)
            return func

        return deco

    add_handler = add_event_handler

    async def send_message(self, entity, message="", **kwargs):
        self.sent.append((entity, message, kwargs))
        async def delete():
            return None

        return types.SimpleNamespace(id=len(self.sent), text=message, media=None, message_link="https://t.me/c/1/1", delete=delete)

    async def __call__(self, request, *args, **kwargs):
        self.requests.append(request)
        return None

    def run_in_loop(self, coro):
        return self.loop.run_until_complete(coro)

    async def get_entity(self, peer):
        return types.SimpleNamespace(id=peer, title="chat", username=None, first_name="x")


def install_fake_runtime(db_path: str = ":memory:") -> types.SimpleNamespace:
    """Populate the ``haikx`` module with the attributes the real startup would create."""
    kvdb = SQLiteDB(db_path)
    user = FakeClient(bot=False, uid=1000)
    bot = FakeClient(bot=True, uid=2000)
    values = dict(
        kvdb=kvdb,
        user_client=user,
        asst=bot,
        vcClient=user,
        HNDLR=".",
        DUAL_HNDLR="/",
        SUDO_HNDLR=".",
        BOT_MODE=None,
        DUAL_MODE=None,
        USER_MODE=None,
        _runtime_cache={},
        _ignore_eval=[],
        start_time=0.0,
        HOSTED_ON="tests",
    )
    for key, value in values.items():
        setattr(haikx, key, value)
    from haikx.core.config import Var

    haikx.Var = Var
    kvdb.set_key("OWNER_ID", user.uid)
    return types.SimpleNamespace(**values)


@dataclass
class FakeMessageEvent:
    """Just enough of a Telethon NewMessage event for command handlers."""

    text: str
    client: FakeClient
    out: bool = True
    sender_id: int = 1000
    chat_id: int = 1000
    is_private: bool = True
    is_reply: bool = False
    via_bot_id: int | None = None
    reply_to_msg_id: int | None = None
    id: int = 1
    edits: list[str] = field(default_factory=list)
    replies: list[str] = field(default_factory=list)
    pattern_match: Any = None

    @property
    def chat(self):
        return types.SimpleNamespace(id=self.chat_id, title=None, admin_rights=None, creator=True)

    @property
    def message(self):
        return self

    @property
    def raw_text(self):
        return self.text

    async def edit(self, text, **kwargs):
        self.edits.append(text)
        return self

    async def eor(self, text, **kwargs):
        self.edits.append(text)
        return self

    async def reply(self, text, **kwargs):
        self.replies.append(text)
        return self

    async def respond(self, text, **kwargs):
        self.replies.append(text)
        return self

    async def delete(self):
        return None

    async def get_reply_message(self):
        return None

    def match(self, regex: re.Pattern[str]) -> bool:
        self.pattern_match = regex.match(self.text)
        return self.pattern_match is not None
