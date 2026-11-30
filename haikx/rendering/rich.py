# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Bot API rich messages: building ``InputRichMessage`` and checking it against Telegram's limits.

Limits from https://core.telegram.org/bots/api#rich-message-limits: 32768 UTF-8
characters, 500 blocks (nested blocks, list items, table rows, quotations and
details included), 16 levels of nesting, 50 media attachments and 20 table columns.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from html.parser import HTMLParser
from typing import Any

from markdown_it import MarkdownIt

from haikx.rendering.markdown import detect_format
from haikx.rendering.sanitize import sanitize_report

MAX_CHARS = 32768
MAX_BLOCKS = 500
MAX_DEPTH = 16
MAX_MEDIA = 50
MAX_COLUMNS = 20
MEDIA_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
MEDIA_TYPES = ("animation", "audio", "document", "photo", "video", "voice_note")
_RTL_RE = re.compile(r"[\u0590-\u08FF\uFB1D-\uFDFF\uFE70-\uFEFF]")
_LTR_RE = re.compile(r"[A-Za-z]")

BLOCK_TAGS = frozenset({
    "p", "h1", "h2", "h3", "h4", "h5", "h6", "pre", "footer", "hr", "ul", "ol", "li", "blockquote", "aside",
    "figure", "tg-collage", "tg-slideshow", "table", "tr", "details", "tg-math-block", "tg-button-row", "tg-map",
    "tg-thinking",
})
MEDIA_TAGS = frozenset({"video", "audio", "tg-document"})


class RichValidationError(ValueError):
    """The rich message breaks one of Telegram's limits; the message is in Persian."""


@dataclass
class RichStats:
    chars: int = 0
    blocks: int = 0
    depth: int = 0
    media: int = 0
    columns: int = 0
    removed: list[str] = field(default_factory=list)

    def problems(self) -> list[str]:
        out = []
        if self.chars > MAX_CHARS:
            out.append(f"متن {self.chars} نویسه است؛ سقف {MAX_CHARS} نویسه است.")
        if self.blocks > MAX_BLOCKS:
            out.append(f"{self.blocks} بلوک دارد؛ سقف {MAX_BLOCKS} بلوک است.")
        if self.depth > MAX_DEPTH:
            out.append(f"{self.depth} سطح تودرتو دارد؛ سقف {MAX_DEPTH} سطح است.")
        if self.media > MAX_MEDIA:
            out.append(f"{self.media} رسانه دارد؛ سقف {MAX_MEDIA} رسانه است.")
        if self.columns > MAX_COLUMNS:
            out.append(f"جدولی با {self.columns} ستون دارد؛ سقف {MAX_COLUMNS} ستون است.")
        return out


class _HTMLStats(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stats = RichStats()
        self.stack: list[str] = []
        self.row_columns = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attr = dict(attrs)
        if tag in BLOCK_TAGS:
            self.stats.blocks += 1
        if tag in MEDIA_TAGS or (tag == "img" and not str(attr.get("src") or "").startswith("tg://emoji")):
            self.stats.media += 1
        if tag == "tr":
            self.row_columns = 0
        if tag in ("td", "th"):
            try:
                span = int(attr.get("colspan") or 1)
            except ValueError:
                span = 1
            self.row_columns += max(1, span)
            self.stats.columns = max(self.stats.columns, self.row_columns)
        if tag not in ("br", "hr", "img", "input"):
            self.stack.append(tag)
            self.stats.depth = max(self.stats.depth, len(self.stack))

    def handle_endtag(self, tag: str) -> None:
        if tag in self.stack:
            while self.stack and self.stack.pop() != tag:
                pass

    def handle_data(self, data: str) -> None:
        self.stats.chars += len(data)


def html_stats(markup: str) -> RichStats:
    parser = _HTMLStats()
    parser.feed(markup)
    parser.close()
    return parser.stats


_MD = MarkdownIt("commonmark", {"html": True}).enable(["table", "strikethrough"])


def markdown_stats(text: str) -> RichStats:
    stats = RichStats(chars=len(text))
    row = 0
    for token in _MD.parse(text):
        if token.nesting == 1 and token.block and token.type not in ("thead_open", "tbody_open", "th_open", "td_open"):
            stats.blocks += 1
        if token.type in ("fence", "code_block", "hr", "math_block"):
            stats.blocks += 1
        stats.depth = max(stats.depth, token.level + 1)
        if token.type == "tr_open":
            row = 0
        if token.type in ("th_open", "td_open"):
            row += 1
            stats.columns = max(stats.columns, row)
        for child in token.children or []:
            if child.type == "image":
                stats.media += 1
            stats.depth = max(stats.depth, token.level + child.level + 2)
        if token.type == "html_block":
            inner = html_stats(token.content)
            stats.blocks += inner.blocks
            stats.media += inner.media
            stats.columns = max(stats.columns, inner.columns)
    return stats


def is_rtl_text(text: str) -> bool:
    return len(_RTL_RE.findall(text)) > len(_LTR_RE.findall(text))


@dataclass
class RichMessage:
    """An ``InputRichMessage``. Exactly one of ``html``, ``markdown`` or ``blocks`` is set."""

    html: str | None = None
    markdown: str | None = None
    blocks: list[dict[str, Any]] | None = None
    media: list[dict[str, Any]] = field(default_factory=list)
    is_rtl: bool | None = None
    skip_entity_detection: bool = False
    removed: list[str] = field(default_factory=list)

    @classmethod
    def from_text(cls, text: str, fmt: str = "auto", is_rtl: bool | None = None) -> RichMessage:
        if fmt == "auto":
            fmt = detect_format(text)
        rtl = is_rtl_text(text) if is_rtl is None else is_rtl
        if fmt == "html":
            clean, removed = sanitize_report(text, "rich")
            return cls(html=clean, is_rtl=rtl, removed=removed)
        return cls(markdown=text, is_rtl=rtl)

    def add_media(self, media_id: str, kind: str, media: str) -> str:
        """Register media referenced as ``tg://<kind>?id=<media_id>`` in the text; ``media`` is a file_id or URL."""
        if not MEDIA_ID_RE.match(media_id):
            raise RichValidationError("شناسهٔ رسانه فقط می‌تواند ۱ تا ۶۴ نویسه از حروف لاتین، عدد، - و _ باشد.")
        if kind not in MEDIA_TYPES:
            raise RichValidationError("نوع رسانه باید یکی از این‌ها باشد: " + "، ".join(MEDIA_TYPES))
        self.media.append({"id": media_id, "media": {"type": kind, "media": media}})
        scheme = {"animation": "video", "voice_note": "audio"}.get(kind, kind)
        return f"tg://{scheme}?id={media_id}"

    def stats(self) -> RichStats:
        if self.html is not None:
            stats = html_stats(self.html)
        elif self.markdown is not None:
            stats = markdown_stats(self.markdown)
        else:
            stats = RichStats(blocks=_count_blocks(self.blocks or []), depth=_block_depth(self.blocks or []))
        stats.media = max(stats.media, len(self.media))
        stats.removed = list(self.removed)
        return stats

    def validate(self) -> RichStats:
        filled = [x for x in (self.html, self.markdown, self.blocks) if x]
        if len(filled) != 1:
            raise RichValidationError("پیام غنی باید دقیقا یکی از html، markdown یا blocks را داشته باشد و خالی هم نباشد.")
        ids = [m["id"] for m in self.media]
        if len(ids) != len(set(ids)):
            raise RichValidationError("شناسهٔ رسانه‌ها نباید تکراری باشد.")
        stats = self.stats()
        problems = stats.problems()
        if problems:
            raise RichValidationError(" ".join(problems))
        return stats

    def to_dict(self) -> dict[str, Any]:
        self.validate()
        out: dict[str, Any] = {}
        if self.html:
            out["html"] = self.html
        elif self.markdown:
            out["markdown"] = self.markdown
        else:
            out["blocks"] = self.blocks
        if self.media:
            out["media"] = self.media
        if self.is_rtl:
            out["is_rtl"] = True
        if self.skip_entity_detection:
            out["skip_entity_detection"] = True
        return out


def _count_blocks(blocks: list[dict[str, Any]]) -> int:
    total = 0
    for block in blocks:
        total += 1
        total += _count_blocks(block.get("blocks") or [])
        for item in block.get("items") or []:
            total += 1 + _count_blocks(item.get("blocks") or [])
        total += len(block.get("cells") or [])
    return total


def _block_depth(blocks: list[dict[str, Any]], level: int = 1) -> int:
    depth = level if blocks else 0
    for block in blocks:
        depth = max(depth, _block_depth(block.get("blocks") or [], level + 1))
        for item in block.get("items") or []:
            depth = max(depth, _block_depth(item.get("blocks") or [], level + 2))
    return depth
