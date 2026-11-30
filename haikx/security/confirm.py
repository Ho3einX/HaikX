# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Explicit confirmation for commands whose effect cannot be undone.

The first call only explains what will happen; the same command repeated with
``--yes`` (or the Persian word for "confirm") performs it.
"""

from __future__ import annotations

CONFIRM_WORDS = ("--yes", "تایید", "تأیید")


def split_confirmation(text: str) -> tuple[str, bool]:
    """Text without the confirmation word, and whether it was present."""
    words = text.split()
    confirmed = any(w in CONFIRM_WORDS for w in words)
    return " ".join(w for w in words if w not in CONFIRM_WORDS), confirmed


async def confirmed_or_warn(event, what: str, command: str) -> bool:
    """True when the command carries a confirmation; otherwise warn and return False."""
    from haikx.localization import tr

    _, confirmed = split_confirmation(event.text or "")
    if confirmed:
        return True
    await event.eor(tr("sec_confirm", p0=what, p1=command))
    return False
