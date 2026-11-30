# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Telegram HTML to plain text plus MTProto message entities.

Telethon's own HTML parser has no spoiler support and keeps no record of what it
skipped, so HaikX converts the sanitized markup itself. Offsets and lengths are
counted in UTF-16 code units, as MTProto requires.
"""

from __future__ import annotations

from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Any

from telethon.tl import types

from haikx.rendering.sanitize import safe_url, sanitize_html

MAX_MESSAGE_LENGTH = 4096


def utf16_len(text: str) -> int:
    return len(text.encode("utf-16-le")) // 2


@dataclass
class _Open:
    tag: str
    start: int
    attrs: dict[str, str | None]


class _EntityParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.length = 0
        self.stack: list[_Open] = []
        self.entities: list[Any] = []

    def _append(self, text: str) -> None:
        self.parts.append(text)
        self.length += utf16_len(text)

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "br":
            self._append("\n")
            return
        self.stack.append(_Open(tag, self.length, dict(attrs)))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "br":
            self._append("\n")

    def handle_endtag(self, tag: str) -> None:
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index].tag == tag:
                item = self.stack.pop(index)
                self._close(item)
                return

    def handle_data(self, data: str) -> None:
        self._append(data)

    def _close(self, item: _Open) -> None:
        length = self.length - item.start
        if length <= 0:
            return
        offset, tag, attrs = item.start, item.tag, item.attrs
        entity: Any = None
        if tag in ("b", "strong"):
            entity = types.MessageEntityBold(offset, length)
        elif tag in ("i", "em"):
            entity = types.MessageEntityItalic(offset, length)
        elif tag in ("u", "ins"):
            entity = types.MessageEntityUnderline(offset, length)
        elif tag in ("s", "strike", "del"):
            entity = types.MessageEntityStrike(offset, length)
        elif tag == "tg-spoiler" or (tag == "span" and attrs.get("class") == "tg-spoiler"):
            entity = types.MessageEntitySpoiler(offset, length)
        elif tag == "blockquote":
            entity = types.MessageEntityBlockquote(offset, length, collapsed="expandable" in attrs or None)
        elif tag == "pre":
            language = attrs.get("language") or ""
            for prev in self.entities:
                if isinstance(prev, types.MessageEntityCode) and prev.offset == offset and prev.length == length:
                    language = getattr(prev, "_language", "") or language
                    self.entities.remove(prev)
                    break
            entity = types.MessageEntityPre(offset, length, language)
        elif tag == "code":
            entity = types.MessageEntityCode(offset, length)
            css = attrs.get("class") or ""
            entity._language = css[9:] if css.startswith("language-") else ""
        elif tag == "a":
            url = safe_url(attrs.get("href"), allow_fragment=False)
            if url:
                entity = types.MessageEntityTextUrl(offset, length, url)
        elif tag == "tg-emoji":
            emoji_id = attrs.get("emoji-id") or ""
            if emoji_id.isdigit():
                entity = types.MessageEntityCustomEmoji(offset, length, int(emoji_id))
        if entity is not None:
            self.entities.append(entity)


def html_to_entities(markup: str, sanitize: bool = True) -> tuple[str, list[Any]]:
    """Plain text and entities for an MTProto message. Leading and trailing whitespace is trimmed."""
    if sanitize:
        markup = sanitize_html(markup, "mtproto")
    parser = _EntityParser()
    parser.feed(markup)
    parser.close()
    while parser.stack:
        parser._close(parser.stack.pop())
    text = "".join(parser.parts)
    entities = sorted(parser.entities, key=lambda e: (e.offset, -e.length))
    for entity in entities:
        if hasattr(entity, "_language"):
            del entity._language
    return _strip(text, entities)


def _strip(text: str, entities: list[Any]) -> tuple[str, list[Any]]:
    lead = len(text) - len(text.lstrip())
    stripped = text.strip()
    shift = utf16_len(text[:lead])
    total = utf16_len(stripped)
    kept = []
    for entity in entities:
        start = max(0, entity.offset - shift)
        end = min(total, entity.offset - shift + entity.length)
        if end > start:
            entity.offset, entity.length = start, end - start
            kept.append(entity)
    return stripped, kept


def split_message(text: str, entities: list[Any], limit: int = MAX_MESSAGE_LENGTH) -> list[tuple[str, list[Any]]]:
    """Split a long message at line breaks, cutting and shifting entities so each part stays valid."""
    if utf16_len(text) <= limit:
        return [(text, entities)]
    chunks: list[tuple[str, list[Any]]] = []
    start = 0
    while start < len(text):
        end = start
        width = 0
        cut = None
        while end < len(text):
            step = utf16_len(text[end])
            if width + step > limit:
                break
            width += step
            if text[end] == "\n":
                cut = end + 1
            end += 1
        if end < len(text) and cut and cut > start:
            end = cut
        chunk = text[start:end]
        base = utf16_len(text[:start])
        size = utf16_len(chunk)
        part = []
        for entity in entities:
            a = max(entity.offset, base)
            b = min(entity.offset + entity.length, base + size)
            if b > a:
                copy = _copy_entity(entity)
                copy.offset, copy.length = a - base, b - a
                part.append(copy)
        chunks.append((chunk, part))
        start = end
    return chunks


def _copy_entity(entity: Any) -> Any:
    data = entity.to_dict()
    data.pop("_")
    return type(entity)(**data)
