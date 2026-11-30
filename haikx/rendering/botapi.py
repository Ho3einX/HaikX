# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Minimal async Bot API client for the features only bots have: rich messages and HTML widgets.

A user-account (MTProto) session cannot send either, so HaikX talks to them
through an optional companion bot whose token is ``WIDGET_BOT_TOKEN``. The
transport is injectable; tests pass a fake one and never reach the network.
"""

from __future__ import annotations

import json
import logging
import zlib
from collections.abc import Awaitable, Callable
from typing import Any

from haikx.rendering.rich import RichMessage

LOGS = logging.getLogger("haikx.botapi")

WIDGET_HTML_MAX = 32768
WIDGET_HTML_COMPRESSED_MAX = 4096
WIDGET_DATA_MAX = 1024
WIDGET_ANSWER_MAX = 1024
WIDGET_HEIGHT_RANGE = (50, 600)
WIDGET_MIN_WIDTH = 200
CACHE_TIME_RANGE = (5, 3600)
CAPTION_MAX = 1024

Transport = Callable[[str, dict[str, Any]], Awaitable[dict[str, Any]]]


class BotAPIError(Exception):
    def __init__(self, method: str, description: str, code: int | None = None) -> None:
        super().__init__(f"{method}: {description}")
        self.method = method
        self.description = description
        self.code = code


class WidgetValidationError(ValueError):
    """A widget or its state breaks a Telegram limit; the message is in Persian."""


def compressed_size(html: str) -> int:
    return len(zlib.compress(html.encode("utf-8"), 9))


def validate_widget_html(html: str) -> dict[str, int]:
    raw = html.encode("utf-8")
    if not raw:
        raise WidgetValidationError("کد HTML ویجت خالی است.")
    if "\x00" in html:
        raise WidgetValidationError("کد HTML ویجت نباید نویسهٔ NUL داشته باشد.")
    if len(raw) > WIDGET_HTML_MAX:
        raise WidgetValidationError(f"کد HTML ویجت {len(raw)} بایت است؛ سقف {WIDGET_HTML_MAX} بایت است.")
    packed = compressed_size(html)
    if packed > WIDGET_HTML_COMPRESSED_MAX:
        raise WidgetValidationError(f"کد HTML ویجت پس از فشرده‌سازی {packed} بایت است؛ سقف {WIDGET_HTML_COMPRESSED_MAX} بایت است.")
    return {"bytes": len(raw), "compressed": packed}


def validate_widget_data(name: str, value: str | None, limit: int = WIDGET_DATA_MAX) -> None:
    if value is None:
        return
    if "\x00" in value:
        raise WidgetValidationError(f"{name} نباید نویسهٔ NUL داشته باشد.")
    size = len(value.encode("utf-8"))
    if size > limit:
        raise WidgetValidationError(f"{name} {size} بایت است؛ سقف {limit} بایت است.")


async def aiohttp_transport_factory(token: str, base_url: str) -> Transport:
    import aiohttp

    async def transport(method: str, payload: dict[str, Any]) -> dict[str, Any]:
        url = f"{base_url.rstrip('/')}/bot{token}/{method}"
        timeout = aiohttp.ClientTimeout(total=max(40, int(payload.get("timeout", 0)) + 10))
        async with aiohttp.ClientSession(timeout=timeout) as session, session.post(url, json=payload) as resp:
            return await resp.json(content_type=None)

    return transport


class BotAPIClient:
    def __init__(self, token: str, base_url: str = "https://api.telegram.org", transport: Transport | None = None) -> None:
        self._token = token
        self.base_url = base_url
        self._transport = transport

    def __repr__(self) -> str:
        return f"BotAPIClient(base_url={self.base_url!r})"

    async def call(self, method: str, **params: Any) -> Any:
        payload = {k: v for k, v in params.items() if v is not None}
        if self._transport is None:
            self._transport = await aiohttp_transport_factory(self._token, self.base_url)
        data = await self._transport(method, payload)
        if not isinstance(data, dict) or not data.get("ok"):
            description = data.get("description", "پاسخ نامعتبر") if isinstance(data, dict) else "پاسخ نامعتبر"
            raise BotAPIError(method, description, data.get("error_code") if isinstance(data, dict) else None)
        return data.get("result")

    async def get_me(self) -> dict[str, Any]:
        return await self.call("getMe")

    async def get_updates(self, offset: int | None = None, timeout: int = 30, allowed_updates: list[str] | None = None) -> list[dict[str, Any]]:
        return await self.call("getUpdates", offset=offset, timeout=timeout, allowed_updates=allowed_updates)

    async def send_rich_message(self, chat_id: int | str, rich: RichMessage, **options: Any) -> dict[str, Any]:
        return await self.call("sendRichMessage", chat_id=chat_id, rich_message=rich.to_dict(), **options)

    async def send_rich_message_draft(self, chat_id: int, draft_id: int, rich: RichMessage, can_stop: bool | None = None,
                                      keep_on_stop: bool | None = None, message_thread_id: int | None = None) -> bool:
        if not draft_id:
            raise ValueError("draft_id باید غیرصفر باشد.")
        return await self.call("sendRichMessageDraft", chat_id=chat_id, draft_id=draft_id, rich_message=rich.to_dict(),
                               can_stop=can_stop, keep_on_stop=keep_on_stop, message_thread_id=message_thread_id)

    async def edit_rich_message(self, rich: RichMessage, chat_id: int | str | None = None, message_id: int | None = None,
                                inline_message_id: str | None = None, reply_markup: dict[str, Any] | None = None) -> Any:
        _require_target(chat_id, message_id, inline_message_id)
        return await self.call("editMessageText", chat_id=chat_id, message_id=message_id, inline_message_id=inline_message_id,
                               rich_message=rich.to_dict(), reply_markup=reply_markup)

    async def send_widget(self, chat_id: int | str, html: str, *, width: int | None = None, height: int | None = None,
                          public_data: str | None = None, chat_data: str | None = None, caption: str | None = None,
                          parse_mode: str | None = None, allow_queries: bool = False, is_shared: bool = False,
                          **options: Any) -> dict[str, Any]:
        validate_widget_html(html)
        validate_widget_data("public_data", public_data)
        validate_widget_data("chat_data", chat_data)
        if caption is not None and len(caption) > CAPTION_MAX:
            raise WidgetValidationError(f"عنوان ویجت بیش از {CAPTION_MAX} نویسه است.")
        if width is not None and width <= 0:
            raise WidgetValidationError("عرض ویجت باید عددی مثبت باشد.")
        if height is not None and height <= 0:
            raise WidgetValidationError("ارتفاع ویجت باید عددی مثبت باشد.")
        if height is not None:
            height = min(max(height, WIDGET_HEIGHT_RANGE[0]), WIDGET_HEIGHT_RANGE[1])
        return await self.call("sendWidget", chat_id=chat_id, html=html, width=width, height=height, public_data=public_data,
                               chat_data=chat_data, caption=caption, parse_mode=parse_mode,
                               allow_queries=allow_queries or None, is_shared=is_shared or None, **options)

    async def send_shared_widget(self, chat_id: int | str, widget_id: str, chat_data: str | None = None,
                                 caption: str | None = None, **options: Any) -> dict[str, Any]:
        validate_widget_data("chat_data", chat_data)
        return await self.call("sendSharedWidget", chat_id=chat_id, widget_id=widget_id, chat_data=chat_data, caption=caption, **options)

    async def answer_widget_query(self, widget_query_id: str, data: str | None = None) -> bool:
        validate_widget_data("data", data, WIDGET_ANSWER_MAX)
        return await self.call("answerWidgetQuery", widget_query_id=widget_query_id, data=data)

    async def edit_message_widget_data(self, chat_id: int | str | None = None, message_id: int | None = None,
                                       inline_message_id: str | None = None, public_data: str | None = None,
                                       chat_data: str | None = None) -> bool:
        _require_target(chat_id, message_id, inline_message_id)
        validate_widget_data("public_data", public_data)
        validate_widget_data("chat_data", chat_data)
        return await self.call("editMessageWidgetData", chat_id=chat_id, message_id=message_id,
                               inline_message_id=inline_message_id, public_data=public_data, chat_data=chat_data)

    async def edit_shared_widget_data(self, widget_id: str, public_data: str, cache_time: int | None = None) -> bool:
        validate_widget_data("public_data", public_data)
        if cache_time is not None and not CACHE_TIME_RANGE[0] <= cache_time <= CACHE_TIME_RANGE[1]:
            raise WidgetValidationError("cache_time باید بین ۵ تا ۳۶۰۰ ثانیه باشد.")
        return await self.call("editSharedWidgetData", widget_id=widget_id, public_data=public_data, cache_time=cache_time)


def _require_target(chat_id: Any, message_id: Any, inline_message_id: Any) -> None:
    if inline_message_id is None and (chat_id is None or message_id is None):
        raise ValueError("chat_id و message_id یا inline_message_id لازم است.")


def dumps(data: Any) -> str:
    """Compact JSON for widget state, which is limited in bytes."""
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))
