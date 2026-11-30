# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Convenience launcher: ``python main.py`` is equivalent to ``python -m haikx``."""

import os
import runpy

if __name__ == "__main__":
    os.environ["HAIKX_RUNTIME"] = "1"
    runpy.run_module("haikx", run_name="__main__", alter_sys=True)
