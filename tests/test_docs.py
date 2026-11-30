# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""The README and the Persian guides only link to files and headings that exist, and only mention real commands."""

import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = [ROOT / "README.md", *sorted((ROOT / "documentation").glob("*.md"))]
GENERATED = {"commands.md", "feature-checklist.md"}
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)\)")
NOT_COMMANDS = {"env", "gitignore", "py", "md", "yml", "json", "sqlite3", "session", "git", "venv"}


def github_slug(heading: str) -> str:
    """Anchor GitHub gives a heading: lower case, punctuation and format characters dropped, spaces to hyphens."""
    text = heading.strip().lower()
    kept = "".join(ch for ch in text if ch in " -_" or unicodedata.category(ch)[0] in "LMN")
    return kept.replace(" ", "-")


def anchors(path: Path) -> set[str]:
    out, seen = set(), {}
    in_code = False
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("```"):
            in_code = not in_code
        if in_code or not line.startswith("#"):
            continue
        slug = github_slug(line.lstrip("#"))
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        out.add(slug if count == 0 else f"{slug}-{count}")
    return out


def test_internal_links_resolve():
    broken = []
    for doc in DOCS:
        text = re.sub(r"```.*?```", "", doc.read_text(encoding="utf-8"), flags=re.S)
        for target in LINK_RE.findall(text):
            if target.startswith(("http://", "https://", "mailto:")):
                continue
            file_part, _, anchor = target.partition("#")
            dest = (doc.parent / file_part).resolve() if file_part else doc
            if not dest.exists():
                broken.append(f"{doc.name}: {target}")
            elif anchor and dest.suffix == ".md" and anchor not in anchors(dest):
                broken.append(f"{doc.name}: {target} (heading not found)")
    assert not broken, broken


def test_documented_commands_exist():
    sys.path.insert(0, str(ROOT / "scripts"))
    import command_reference

    plugins, _ = command_reference.collect()
    words = {c["word"] for p in plugins for c in p["commands"]}
    from haikx.extensions.manifest import collect_commands

    for example in (ROOT / "documentation" / "examples").glob("*.py"):
        for pattern in collect_commands(example.read_text(encoding="utf-8")):
            words.update(command_reference.command_words(pattern))
    unknown = []
    for doc in DOCS:
        if doc.name in GENERATED:
            continue
        text = doc.read_text(encoding="utf-8")
        spans = re.findall(r"`([^`\n]+)`", text)
        blocks = re.findall(r"```text\n(.*?)```", text, flags=re.S)
        candidates = spans + [line for block in blocks for line in block.splitlines()]
        for item in candidates:
            match = re.match(r"^\.([a-z][a-z0-9_]*)\b", item.strip())
            if match and match.group(1) not in NOT_COMMANDS and match.group(1) not in words:
                unknown.append(f"{doc.name}: {item.strip()}")
    assert not unknown, unknown
