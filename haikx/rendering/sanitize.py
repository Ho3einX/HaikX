# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Allowlist HTML sanitizer.

Two profiles exist because the two targets accept different markup:

* ``mtproto``: the inline formatting an ordinary user-account message can carry
  as entities.
* ``rich``: the tags and attributes of Bot API rich messages
  (https://core.telegram.org/bots/api#rich-message-formatting-options).

Anything outside the profile is dropped. The text of unknown tags is kept, the
content of ``script``, ``style`` and similar tags is removed, and every URL goes
through :func:`safe_url`.
"""

from __future__ import annotations

from html import escape
from html.parser import HTMLParser

DROP_WITH_CONTENT = frozenset({"script", "style", "iframe", "object", "embed", "template", "noscript", "head", "title", "svg", "math", "textarea", "select"})
VOID_TAGS = frozenset({"br", "hr", "img", "input"})
URL_SCHEMES = ("http://", "https://", "tg://", "mailto:", "tel:")
URL_ATTRS = frozenset({"href", "src", "url"})

MTPROTO_TAGS: dict[str, frozenset[str]] = {
    "b": frozenset(), "strong": frozenset(), "i": frozenset(), "em": frozenset(),
    "u": frozenset(), "ins": frozenset(), "s": frozenset(), "strike": frozenset(), "del": frozenset(),
    "code": frozenset({"class"}), "pre": frozenset({"language"}), "a": frozenset({"href"}),
    "blockquote": frozenset({"expandable"}), "tg-spoiler": frozenset(), "span": frozenset({"class"}),
    "tg-emoji": frozenset({"emoji-id"}), "br": frozenset(),
}

_TEXT = frozenset({"b", "strong", "i", "em", "u", "ins", "s", "strike", "del", "code", "mark", "sub", "sup", "tg-spoiler", "br"})
RICH_TAGS: dict[str, frozenset[str]] = {
    **{tag: frozenset() for tag in _TEXT},
    "a": frozenset({"href", "name"}),
    "tg-reference": frozenset({"name"}),
    "tg-emoji": frozenset({"emoji-id"}),
    "img": frozenset({"src", "alt", "tg-spoiler"}),
    "tg-time": frozenset({"unix", "format"}),
    "tg-math": frozenset(),
    "tg-math-block": frozenset(),
    **{f"h{n}": frozenset() for n in range(1, 7)},
    "p": frozenset(), "pre": frozenset(), "footer": frozenset(), "hr": frozenset(),
    "ul": frozenset(), "ol": frozenset({"start", "type", "reversed"}), "li": frozenset({"value", "type"}),
    "input": frozenset({"type", "checked"}),
    "blockquote": frozenset({"expandable"}), "cite": frozenset(), "aside": frozenset(),
    "figure": frozenset(), "figcaption": frozenset(),
    "video": frozenset({"src", "tg-spoiler"}), "audio": frozenset({"src"}),
    "tg-document": frozenset({"src"}), "tg-map": frozenset({"lat", "long", "zoom"}),
    "tg-collage": frozenset(), "tg-slideshow": frozenset(),
    "table": frozenset({"bordered", "striped", "compact"}), "caption": frozenset(), "tr": frozenset(),
    "th": frozenset({"colspan", "rowspan", "align", "valign"}), "td": frozenset({"colspan", "rowspan", "align", "valign"}),
    "details": frozenset({"open"}), "summary": frozenset(),
    "tg-button": frozenset({"type", "style", "url", "data", "query", "text"}),
    "tg-button-row": frozenset({"align"}),
    "tg-thinking": frozenset(),
}

PROFILES = {"mtproto": MTPROTO_TAGS, "rich": RICH_TAGS}


def safe_url(value: str | None, allow_fragment: bool = True) -> str | None:
    """Return the URL when its scheme is allowed; ``javascript:``, ``data:`` and the like give ``None``."""
    if value is None:
        return None
    url = "".join(ch for ch in value.strip() if ch >= " ")
    lowered = url.lower()
    if allow_fragment and url.startswith("#"):
        return url
    if lowered.startswith(URL_SCHEMES):
        return url
    return None


class _Sanitizer(HTMLParser):
    def __init__(self, allowed: dict[str, frozenset[str]]) -> None:
        super().__init__(convert_charrefs=True)
        self.allowed = allowed
        self.out: list[str] = []
        self.stack: list[str] = []
        self.drop_depth = 0
        self.removed: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in DROP_WITH_CONTENT:
            self.removed.add(tag)
            if tag not in VOID_TAGS:
                self.drop_depth += 1
            return
        if self.drop_depth:
            return
        if tag not in self.allowed:
            self.removed.add(tag)
            return
        parts = [tag]
        for name, value in attrs:
            if name not in self.allowed[tag]:
                if name.startswith("on") or name in ("style", "srcdoc"):
                    self.removed.add(f"{tag}[{name}]")
                continue
            if name in URL_ATTRS:
                allow_fragment = name == "href"
                value = safe_url(value, allow_fragment=allow_fragment)
                if value is None:
                    self.removed.add(f"{tag}[{name}]")
                    continue
            if value is None:
                parts.append(name)
            else:
                parts.append(f'{name}="{escape(value, quote=True)}"')
        if tag == "a" and len(parts) == 1:
            return
        self.out.append("<" + " ".join(parts) + ("/>" if tag in VOID_TAGS else ">"))
        if tag not in VOID_TAGS:
            self.stack.append(tag)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in VOID_TAGS or tag in DROP_WITH_CONTENT:
            self.handle_starttag(tag, attrs)
            if tag in DROP_WITH_CONTENT and tag not in VOID_TAGS:
                self.drop_depth -= 1
            return
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_endtag(self, tag: str) -> None:
        if tag in DROP_WITH_CONTENT:
            self.drop_depth = max(0, self.drop_depth - 1)
            return
        if self.drop_depth or tag not in self.allowed or tag in VOID_TAGS or tag not in self.stack:
            return
        while self.stack:
            top = self.stack.pop()
            self.out.append(f"</{top}>")
            if top == tag:
                break

    def handle_data(self, data: str) -> None:
        if not self.drop_depth:
            self.out.append(escape(data, quote=False))

    def handle_comment(self, data: str) -> None:
        self.removed.add("comment")

    def close_all(self) -> str:
        self.close()
        while self.stack:
            self.out.append(f"</{self.stack.pop()}>")
        return "".join(self.out)


def sanitize_html(markup: str, profile: str = "mtproto") -> str:
    return sanitize_report(markup, profile)[0]


def sanitize_report(markup: str, profile: str = "mtproto") -> tuple[str, list[str]]:
    """Sanitized markup and a sorted list of what was removed."""
    parser = _Sanitizer(PROFILES[profile])
    parser.feed(markup.replace("\x00", ""))
    return parser.close_all(), sorted(parser.removed)
