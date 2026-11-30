# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Small runtime adjustments applied at startup."""

import builtins


def _ask_input() -> None:
    """Make any interactive ``input()`` fail fast; a headless deployment would otherwise hang forever."""

    def no_input(*args, **kwargs):
        raise EOFError("args=" + str(args) + ", kwargs=" + str(kwargs))

    builtins.input = no_input
