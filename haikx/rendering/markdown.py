# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""GitHub Flavored Markdown (subset) to Telegram HTML for ordinary MTProto messages.

User-account messages have no headings, tables or lists, so these degrade:
headings become bold lines (level 1 and 2 also underlined), lists become
bullet or number prefixes with indentation, tables become an aligned
fixed-width block, images become links and task items get ``[x]`` or ``[ ]``.
``||text||`` is a spoiler and ``$...$`` is shown as inline code.
"""

from __future__ import annotations

import re
import unicodedata
from html import escape, unescape

from markdown_it import MarkdownIt
from markdown_it.token import Token

from haikx.rendering.sanitize import safe_url

_SPOILER_RE = re.compile(r"\|\|(.+?)\|\|", re.S)
_MATH_RE = re.compile(r"(?<![\\$])\$(?!\s)([^$\n]+?)(?<!\s)\$(?!\d)")
_TASK_RE = re.compile(r"^\[([ xX])\]\s+")
_HTML_HINT = re.compile(r"</?(b|strong|i|em|u|ins|s|del|code|pre|a|blockquote|tg-spoiler|tg-emoji|p|h[1-6]|ul|ol|li|table|br)\b[^>]*>", re.I)
_MD_HINT = re.compile(r"(^#{1,6}\s)|(\*\*[^*]+\*\*)|(__[^_]+__)|(~~[^~]+~~)|(^\s*[-*+]\s)|(^\s*\d+\.\s)|(`[^`]+`)|(\[[^\]]+\]\([^)]+\))|(^>\s)|(^\|.+\|\s*$)|(\|\|.+\|\|)", re.M)


def _parser() -> MarkdownIt:
    md = MarkdownIt("commonmark", {"html": False, "linkify": False, "typographer": False})
    md.enable(["table", "strikethrough"])
    return md


_MD = _parser()


def detect_format(text: str) -> str:
    """``html``, ``markdown`` or ``plain``."""
    if _HTML_HINT.search(text):
        return "html"
    if _MD_HINT.search(text):
        return "markdown"
    return "plain"


def _display_width(text: str) -> int:
    return sum(0 if unicodedata.combining(ch) else 2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in text)


class _Renderer:
    def __init__(self) -> None:
        self.out: list[str] = []
        self.lists: list[dict] = []
        self.table: list[list[str]] | None = None
        self.cell: list[str] | None = None
        self.quote_depth = 0
        self.links: list[bool] = []

    def render(self, tokens: list[Token]) -> str:
        for token in tokens:
            handler = getattr(self, "_" + token.type, None)
            if handler:
                handler(token)
        html = "".join(self.out)
        return re.sub(r"\n{3,}", "\n\n", html).strip()

    def _emit(self, text: str) -> None:
        if self.cell is not None:
            self.cell.append(text)
        else:
            self.out.append(text)

    def _block_end(self) -> None:
        if not self.lists:
            self.out.append("\n\n" if not self.quote_depth else "\n")

    def _heading_open(self, token: Token) -> None:
        self.out.append("<b><u>" if token.tag in ("h1", "h2") else "<b>")

    def _heading_close(self, token: Token) -> None:
        self.out.append("</u></b>" if token.tag in ("h1", "h2") else "</b>")
        self._block_end()

    def _paragraph_open(self, token: Token) -> None:
        pass

    def _paragraph_close(self, token: Token) -> None:
        if self.lists:
            self.out.append("\n")
        else:
            self._block_end()

    def _bullet_list_open(self, token: Token) -> None:
        self.lists.append({"ordered": False, "n": 0})

    def _ordered_list_open(self, token: Token) -> None:
        start = int(token.attrGet("start") or 1)
        self.lists.append({"ordered": True, "n": start - 1})

    def _bullet_list_close(self, token: Token) -> None:
        self.lists.pop()
        if not self.lists:
            self.out.append("\n")

    _ordered_list_close = _bullet_list_close

    def _list_item_open(self, token: Token) -> None:
        current = self.lists[-1]
        current["n"] += 1
        indent = "    " * (len(self.lists) - 1)
        marker = f"{current['n']}." if current["ordered"] else "•"
        if self.out and not self.out[-1].endswith("\n"):
            self.out.append("\n")
        self.out.append(f"{indent}{marker} ")

    def _list_item_close(self, token: Token) -> None:
        if self.out and not self.out[-1].endswith("\n"):
            self.out.append("\n")

    def _blockquote_open(self, token: Token) -> None:
        self.quote_depth += 1
        if self.quote_depth == 1:
            self.out.append("<blockquote>")

    def _blockquote_close(self, token: Token) -> None:
        self.quote_depth -= 1
        if self.quote_depth == 0:
            while self.out and self.out[-1] == "\n":
                self.out.pop()
            self.out.append("</blockquote>\n\n")

    def _fence(self, token: Token) -> None:
        lang = (token.info or "").strip().split(" ")[0]
        code = escape(token.content.rstrip("\n"), quote=False)
        if lang and re.match(r"^[\w+#.-]{1,32}$", lang):
            self.out.append(f'<pre><code class="language-{lang}">{code}</code></pre>')
        else:
            self.out.append(f"<pre>{code}</pre>")
        self._block_end()

    _code_block = _fence

    def _hr(self, token: Token) -> None:
        self.out.append("──────────")
        self._block_end()

    def _table_open(self, token: Token) -> None:
        self.table = []

    def _tr_open(self, token: Token) -> None:
        self.table.append([])

    def _th_open(self, token: Token) -> None:
        self.cell = []

    _td_open = _th_open

    def _th_close(self, token: Token) -> None:
        text = re.sub(r"<[^>]+>", "", "".join(self.cell or []))
        self.table[-1].append(text)
        self.cell = None

    _td_close = _th_close

    def _table_close(self, token: Token) -> None:
        rows = self.table or []
        self.table = None
        if not rows:
            return
        cols = max(len(r) for r in rows)
        widths = [max(_display_width(_unescape(r[i])) if i < len(r) else 0 for r in rows) for i in range(cols)]
        lines = []
        for index, row in enumerate(rows):
            cells = [(row[i] if i < len(row) else "") for i in range(cols)]
            padded = [c + " " * (widths[i] - _display_width(_unescape(c))) for i, c in enumerate(cells)]
            lines.append(" | ".join(padded).rstrip())
            if index == 0:
                lines.append("-+-".join("-" * w for w in widths))
        self.out.append("<pre>" + "\n".join(lines) + "</pre>")
        self._block_end()

    def _inline(self, token: Token) -> None:
        children = list(token.children or [])
        if self.lists and children and children[0].type == "text":
            match = _TASK_RE.match(children[0].content)
            if match:
                self._emit("[x] " if match.group(1).lower() == "x" else "[ ] ")
                children[0] = Token("text", "", 0, content=children[0].content[match.end():])
        for child in children:
            self._inline_token(child)

    def _inline_token(self, token: Token) -> None:
        kind = token.type
        if kind == "text":
            self._emit(_inline_text(token.content))
        elif kind == "code_inline":
            self._emit(f"<code>{escape(token.content, quote=False)}</code>")
        elif kind in ("softbreak", "hardbreak"):
            self._emit("\n")
        elif kind == "strong_open":
            self._emit("<b>")
        elif kind == "strong_close":
            self._emit("</b>")
        elif kind == "em_open":
            self._emit("<i>")
        elif kind == "em_close":
            self._emit("</i>")
        elif kind == "s_open":
            self._emit("<s>")
        elif kind == "s_close":
            self._emit("</s>")
        elif kind == "link_open":
            url = safe_url(token.attrGet("href"), allow_fragment=False)
            self.links.append(bool(url))
            if url:
                self._emit(f'<a href="{escape(url, quote=True)}">')
        elif kind == "link_close":
            if self.links.pop():
                self._emit("</a>")
        elif kind == "image":
            url = safe_url(token.attrGet("src"), allow_fragment=False)
            alt = escape(token.content or "تصویر", quote=False)
            self._emit(f'<a href="{escape(url, quote=True)}">{alt}</a>' if url else alt)


def _unescape(text: str) -> str:
    return unescape(text)


def _inline_text(text: str) -> str:
    escaped = escape(text, quote=False)
    escaped = _SPOILER_RE.sub(lambda m: f"<tg-spoiler>{m.group(1)}</tg-spoiler>", escaped)
    return _MATH_RE.sub(lambda m: f"<code>{m.group(1)}</code>", escaped)


def markdown_to_html(text: str) -> str:
    """Telegram HTML (the ``mtproto`` sanitizer profile) for a Markdown document."""
    return _Renderer().render(_MD.parse(text))


def to_telegram_html(text: str, fmt: str = "auto") -> str:
    from haikx.rendering.sanitize import sanitize_html

    if fmt == "auto":
        fmt = detect_format(text)
    if fmt == "markdown":
        return markdown_to_html(text)
    if fmt == "html":
        return sanitize_html(text, "mtproto")
    return escape(text, quote=False)
