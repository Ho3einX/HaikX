# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Message rendering.

* MTProto (the user account): Markdown or HTML is sanitized and converted to
  plain text plus entities; headings, lists and tables fall back to formatting
  an ordinary message can show.
* Bot API (the optional companion bot set by ``WIDGET_BOT_TOKEN``): rich
  messages and HTML widgets, which only bots can send.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from haikx.rendering.botapi import BotAPIClient, BotAPIError, WidgetValidationError
from haikx.rendering.entities import html_to_entities, split_message
from haikx.rendering.markdown import detect_format, markdown_to_html, to_telegram_html
from haikx.rendering.rich import RichMessage, RichValidationError
from haikx.rendering.sanitize import sanitize_html, sanitize_report
from haikx.rendering.widgets import TEMPLATES, WidgetQueryRouter, WidgetService, WidgetStateStore, send_template

__all__ = [
    "BotAPIClient", "BotAPIError", "Companion", "RichMessage", "RichValidationError", "TEMPLATES", "WidgetQueryRouter",
    "WidgetService", "WidgetStateStore", "WidgetValidationError", "detect_format", "get_companion", "html_to_entities",
    "markdown_to_html", "render_entities", "sanitize_html", "sanitize_report", "send_template", "split_message",
    "to_telegram_html",
]


def render_entities(text: str, fmt: str = "auto") -> tuple[str, list[Any]]:
    """Text and MTProto entities for ``text`` written in Markdown, HTML or plain text."""
    return html_to_entities(to_telegram_html(text, fmt), sanitize=fmt != "markdown")


@dataclass
class Companion:
    client: BotAPIClient
    store: WidgetStateStore
    router: WidgetQueryRouter


_companion: Companion | None = None


def get_companion(settings: Any = None, db: Any = None, transport: Any = None) -> Companion | None:
    """The companion bot, or ``None`` when ``WIDGET_BOT_TOKEN`` is not set."""
    global _companion
    if _companion is not None and settings is None:
        return _companion
    if settings is None:
        from haikx.core.settings import get_settings

        settings = get_settings()
    if not settings.widget_bot_token:
        return None
    if db is None:
        import haikx

        db = haikx.kvdb
    client = BotAPIClient(settings.widget_bot_token, settings.bot_api_base_url, transport=transport)
    store = WidgetStateStore(db)
    owner = db.get_key("OWNER_ID")
    router = WidgetQueryRouter(client, store, owner_only={int(owner)} if owner else None)
    _companion = Companion(client, store, router)
    return _companion


def reset_companion() -> None:
    global _companion
    _companion = None


def register_companion_service() -> bool:
    from haikx.services.runtime import register_service

    companion = get_companion()
    if companion is None:
        return False
    register_service("widget-queries", WidgetService(companion.router).run)
    return True
