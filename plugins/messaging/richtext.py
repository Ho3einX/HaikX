# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import get_help, tr
from haikx.rendering import (
    TEMPLATES,
    BotAPIError,
    RichMessage,
    RichValidationError,
    WidgetValidationError,
    get_companion,
    render_entities,
    send_template,
    split_message,
)

from .. import HNDLR, haikx_cmd, kvdb

__doc__ = get_help("richtext")


async def _source_text(event) -> str | None:
    text = event.pattern_match.group(1)
    if text:
        return text
    reply = await event.get_reply_message()
    if reply and reply.raw_text:
        return reply.raw_text
    return None


async def _render(event, fmt: str) -> None:
    text = await _source_text(event)
    if not text:
        await event.eor(tr("rnd_need_text", p0=HNDLR))
        return
    plain, entities = render_entities(text, fmt)
    if not plain:
        await event.eor(tr("rnd_empty"))
        return
    parts = split_message(plain, entities)
    first, first_entities = parts[0]
    await event.edit(first, formatting_entities=first_entities, link_preview=False)
    for chunk, chunk_entities in parts[1:]:
        await event.client.send_message(event.chat_id, chunk, formatting_entities=chunk_entities, link_preview=False)


@haikx_cmd(pattern="md(?: ([\\s\\S]+)|$)")
async def render_markdown(event):
    await _render(event, "markdown")


@haikx_cmd(pattern="html(?: ([\\s\\S]+)|$)")
async def render_html(event):
    await _render(event, "html")


@haikx_cmd(pattern="fmt(?: ([\\s\\S]+)|$)")
async def render_auto(event):
    await _render(event, "auto")


def _stats_text(rich: RichMessage) -> str:
    stats = rich.stats()
    lines = [
        tr("rnd_stats", p0="HTML" if rich.html else "Markdown", p1=stats.chars, p2=stats.blocks, p3=stats.depth, p4=stats.media, p5=stats.columns),
    ]
    if stats.removed:
        lines.append(tr("rnd_removed", p0="، ".join(stats.removed)))
    problems = stats.problems()
    lines.append(tr("rnd_problems", p0=" ".join(problems)) if problems else tr("rnd_valid"))
    return "\n".join(lines)


@haikx_cmd(pattern="richcheck(?: ([\\s\\S]+)|$)")
async def rich_check(event):
    text = await _source_text(event)
    if not text:
        await event.eor(tr("rnd_need_text", p0=HNDLR))
        return
    await event.eor(_stats_text(RichMessage.from_text(text)))


def _owner_chat() -> int | None:
    owner = kvdb.get_key("OWNER_ID")
    return int(owner) if owner else None


@haikx_cmd(pattern="rich(?: ([\\s\\S]+)|$)", owner_only=True)
async def rich_send(event):
    companion = get_companion()
    if companion is None:
        await event.eor(tr("rnd_no_companion"))
        return
    text = await _source_text(event)
    if not text:
        await event.eor(tr("rnd_need_text", p0=HNDLR))
        return
    edit_id = None
    if text.startswith("edit "):
        head, _, rest = text[5:].partition(" ")
        if not head.isdigit() or not rest.strip():
            await event.eor(tr("rnd_edit_usage", p0=HNDLR))
            return
        edit_id, text = int(head), rest
    rich = RichMessage.from_text(text)
    try:
        if edit_id:
            await companion.client.edit_rich_message(rich, chat_id=_owner_chat(), message_id=edit_id)
            await event.eor(tr("rnd_rich_edited", p0=edit_id))
        else:
            message = await companion.client.send_rich_message(_owner_chat(), rich)
            await event.eor(tr("rnd_rich_sent", p0=message.get("message_id")))
    except RichValidationError as exc:
        await event.eor(tr("rnd_invalid", p0=exc))
    except BotAPIError as exc:
        await event.eor(tr("rnd_api_error", p0=exc.description))


def _parse_widget_args(raw: str) -> tuple[str, list[str]]:
    template, _, rest = raw.strip().partition(" ")
    parts = [p.strip() for p in rest.split("|")] if rest.strip() else []
    return template.lower(), [p for p in parts if p]


@haikx_cmd(pattern="widget(?: ([\\s\\S]+)|$)", owner_only=True)
async def widget_send(event):
    raw = event.pattern_match.group(1) or ""
    template, parts = _parse_widget_args(raw)
    if not template or template == "list" or template not in TEMPLATES:
        await event.eor(tr("rnd_widget_usage", i=HNDLR))
        return
    companion = get_companion()
    if companion is None:
        await event.eor(tr("rnd_no_companion"))
        return
    try:
        if template == "card":
            if len(parts) < 2:
                raise ValueError(tr("rnd_widget_card_args"))
            spec = TEMPLATES["card"](parts[0], " | ".join(parts[1:]))
        elif template == "counter":
            spec = TEMPLATES["counter"](parts[0] if parts else tr("rnd_counter_default"))
        elif template == "poll":
            if len(parts) < 3:
                raise ValueError(tr("rnd_widget_poll_args"))
            spec = TEMPLATES["poll"](parts[0], parts[1:])
        else:
            if len(parts) < 2:
                raise ValueError(tr("rnd_widget_list_args"))
            spec = TEMPLATES["checklist"](parts[0], parts[1:])
        message = await send_template(companion.client, companion.store, _owner_chat(), spec)
    except (ValueError, WidgetValidationError) as exc:
        await event.eor(tr("rnd_invalid", p0=exc))
        return
    except BotAPIError as exc:
        await event.eor(tr("rnd_api_error", p0=exc.description))
        return
    await event.eor(tr("rnd_widget_sent", p0=template, p1=message.get("message_id")))
