# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Source comments explain decisions; decorative banners and separators are not allowed."""

import io
import re
import tokenize
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANNER = re.compile(r"^#\s*[-=~#*_\\]{2,}.*$|^#.*[-=~#*_]{3,}\s*#?\s*$")
CREDIT_ONLY = re.compile(r"^#\s*(@[\w-]+[\s,]*)+$")


def test_no_decorative_comments():
    offenders = []
    for path in sorted(ROOT.rglob("*.py")):
        if any(part in (".git", "venv", ".venv", "build") for part in path.parts):
            continue
        source = path.read_text(encoding="utf-8")
        for token in tokenize.generate_tokens(io.StringIO(source).readline):
            if token.type == tokenize.COMMENT and (BANNER.match(token.string) or CREDIT_ONLY.match(token.string)):
                offenders.append(f"{path.relative_to(ROOT)}:{token.start[0]}")
    assert not offenders, offenders
