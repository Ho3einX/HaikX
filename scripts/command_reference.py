# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Generate the Persian command reference and the README feature list from the real handlers.

Commands come from the decorators in the source (nothing is typed by hand);
descriptions come from the Persian help catalogue. Each plugin gets a status:

* کامل: works with the core requirements.
* اختیاری: needs a package from requirements/optional.txt or a switch that is off by default.
* سرویس بیرونی: calls a third-party web service, sometimes with an API key.
* ناقص: part of the original behaviour was removed on purpose (see documentation/audit/changes.json).

Usage: python scripts/command_reference.py [--check]
With --check nothing is written; the exit code says whether the files are current.
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

COMMANDS_MD = ROOT / "documentation" / "commands.md"
README = ROOT / "README.md"
START, END = "<!-- features:start -->", "<!-- features:end -->"

OPTIONAL_IMPORTS = {
    "akipy", "bs4", "googleapiclient", "oauth2client", "htmlwebshot", "lottie", "lxml", "numpy", "cv2", "PIL",
    "profanitydetector", "psutil", "PyPDF2", "pytz", "qrcode", "tabulate", "youtubesearchpython", "yt_dlp", "twikit",
    "heroku3", "black", "pytgcalls", "playwright",
}
NETWORK_CALLS = {"async_searcher", "requests", "aiohttp", "get_google_images", "webuploader", "get_chatbot_reply", "cloudscraper"}
IGNORED_HOSTS = {"t.me", "telegram.me", "github.com", "telegra.ph", "graph.org", "core.telegram.org", "my.telegram.org"}
PARTIAL = {
    "globaltools": "ارسال انبوه gcast و gucast به دلیل خطر اسپم حذف شد؛ بقیهٔ ابزارهای سراسری کار می‌کنند.",
}
SWITCHES = {
    "devtools": "eval، bash و cpp فقط با ALLOW_CODE_EXECUTION=true کار می‌کنند.",
    "richtext": "rich و widget به ربات همراه (WIDGET_BOT_TOKEN) نیاز دارند؛ md، html، fmt و richcheck همیشه کار می‌کنند.",
}
EXTERNAL = {
    "chatbot": "Gemini یا Claude با کلید خودتان، وگرنه سرویس‌های رایگان گفت‌وگو",
}
STATUS_LABEL = {"full": "کامل", "partial": "ناقص", "optional": "اختیاری", "external": "سرویس بیرونی"}


def _imports(tree: ast.AST) -> set[str]:
    found = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.update(a.name.split(".")[0] for a in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            found.add(node.module.split(".")[0])
    return found


def _names(tree: ast.AST) -> set[str]:
    out = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Name):
            out.add(node.id)
        elif isinstance(node, ast.Attribute):
            out.add(node.attr)
    return out


def _hosts(source: str) -> list[str]:
    hosts = []
    for url in re.findall(r"https://[A-Za-z0-9.-]+\.[a-z]{2,}(?=[/\"'`?:){\s]|$)", source):
        host = urlparse(url).hostname or ""
        host = host.removeprefix("www.").removeprefix("api.")
        if host and host not in IGNORED_HOSTS and host not in hosts:
            hosts.append(host)
    return hosts


def classify(stem: str, source: str) -> tuple[list[str], str]:
    tree = ast.parse(source)
    statuses, notes = [], []
    optional = sorted(_imports(tree) & OPTIONAL_IMPORTS)
    if stem in PARTIAL:
        statuses.append("partial")
        notes.append(PARTIAL[stem])
    if optional or stem in SWITCHES:
        statuses.append("optional")
        if optional:
            notes.append("بسته‌های اختیاری: " + "، ".join(optional))
        if stem in SWITCHES:
            notes.append(SWITCHES[stem])
    names = _names(tree) | _imports(tree)
    hosts = _hosts(source)
    if stem in EXTERNAL:
        statuses.append("external")
        notes.append("سرویس‌ها: " + EXTERNAL[stem])
    elif names & NETWORK_CALLS and hosts:
        statuses.append("external")
        notes.append("سرویس‌ها: " + "، ".join(hosts[:4]))
    return statuses or ["full"], ". ".join(notes)


USAGE_RE = re.compile(r"`\{i\}([A-Za-z0-9_]+)([^`]*)`")
EXAMPLE_RE = re.compile(r"(?:مثال|Example)[^`]*((?:`\{i\}[^`]+`[^`]*)+)")


def _arguments(usage: str) -> tuple[list[str], list[str]]:
    """Split the placeholders of a usage line into required and optional arguments."""
    required, optional = [], []
    for token in re.findall(r"<[^<>]+>|\[[^\[\]]+\]|\([^()]+\)", usage):
        inner = token[1:-1].strip()
        if token[0] != "<" or "اختیاری" in inner or "یا خالی" in inner:
            optional.append(inner.replace("اختیاری", "").strip() or inner)
        else:
            required.append(inner)
    return required, optional


def parse_help(text: str | None) -> dict[str, dict]:
    """Map each command word in a help text to its usage, arguments, description and examples."""
    out: dict[str, dict] = {}
    if not text:
        return out
    lines = text.splitlines()
    pending: list[str] = []
    for line in lines:
        stripped = line.strip().lstrip("•").strip()
        indented = line.startswith("    ") or line.startswith("   ")
        matches = list(USAGE_RE.finditer(stripped)) if not indented else []
        if matches and stripped.startswith("`"):
            first = matches[0]
            word, rest = first.group(1), first.group(2).strip()
            tail = stripped[matches[-1].end():].strip(" :-")
            entry = out.setdefault(word, {"usage": f".{word}" + (f" {rest}" if rest else ""), "desc": "", "examples": []})
            if tail and not tail.startswith(("`", "/", "|", "یا ", "<")):
                if entry["usage"] == f".{word}" + (f" {rest}" if rest else "") and not entry["desc"]:
                    entry["desc"] = tail.split("؛ مثال")[0].strip()
                if rest:
                    entry["examples"].append(f".{word} {rest}")
            for extra in matches[1:]:
                out.setdefault(extra.group(1), {"usage": f".{extra.group(1)}" + (f" {extra.group(2).strip()}" if extra.group(2).strip() else ""), "desc": "", "examples": []})
            if tail.startswith("<"):
                for m in matches:
                    if not m.group(2).strip():
                        out[m.group(1)]["usage"] += " " + tail
            pending += [m.group(1) for m in matches]
            continue
        if indented and stripped and pending:
            for word in pending:
                if not out[word]["desc"]:
                    out[word]["desc"] = re.sub(r"\s*مثال:.*$", "", stripped).strip() or stripped
            for found in EXAMPLE_RE.finditer(stripped):
                for ex in re.findall(r"`\{i\}([^`]+)`", found.group(1)):
                    target = ex.split()[0]
                    if target in out:
                        out[target]["examples"].append("." + ex)
            continue
        if not stripped:
            pending = []
        for found in EXAMPLE_RE.finditer(stripped):
            for ex in re.findall(r"`\{i\}([^`]+)`", found.group(1)):
                target = ex.split()[0]
                if target in out:
                    out[target]["examples"].append("." + ex)
    for entry in out.values():
        entry["required"], entry["optional"] = _arguments(entry["usage"])
    return out


def command_words(pattern: str) -> list[str]:
    """Literal command names a decorator pattern accepts, expanding alternations such as yt(a|v) or (f|)save."""
    rest = pattern.lstrip("^")
    if rest.startswith("\\."):
        rest = rest[2:]
    prefixes = [""]
    while rest:
        literal = re.match(r"[A-Za-z0-9_]+", rest)
        if literal:
            prefixes = [p + literal.group(0) for p in prefixes]
            rest = rest[literal.end():]
            continue
        group = re.match(r"\(([A-Za-z0-9_|]+)\)", rest)
        if group:
            prefixes = [p + alt for p in prefixes for alt in group.group(1).split("|")]
            rest = rest[group.end():]
            continue
        break
    return [p for p in dict.fromkeys(prefixes) if p]


def collect():
    from haikx.extensions.docs import CATEGORY_NAMES, help_text
    from haikx.extensions.manager import PluginManager
    from haikx.extensions.manifest import collect_commands

    class _NullDB:
        def get_key(self, key):
            return None

        def keys(self):
            return []

    manager = PluginManager(db=_NullDB(), external_dir=ROOT / "build" / "no-external")
    plugins = []
    for name, record in sorted(manager.discover().items()):
        path = Path(record.manifest.path)
        source = path.read_text(encoding="utf-8")
        statuses, note = classify(path.stem, source)
        helps = parse_help(help_text(record.manifest))
        commands = []
        for pattern in collect_commands(source):
            for word in command_words(pattern) or [pattern]:
                if word in (c["word"] for c in commands):
                    continue
                info = helps.get(word, {})
                commands.append({
                    "word": word,
                    "desc": info.get("desc", ""),
                    "usage": info.get("usage", f".{word}"),
                    "required": info.get("required", []),
                    "optional": info.get("optional", []),
                    "examples": list(dict.fromkeys(info.get("examples", []))),
                })
        plugins.append({
            "name": name, "stem": path.stem, "category": record.manifest.category,
            "category_name": CATEGORY_NAMES.get(record.manifest.category, record.manifest.category),
            "statuses": statuses, "note": note, "commands": commands, "path": path.relative_to(ROOT).as_posix(),
        })
    assistant = []
    for path in sorted((ROOT / "haikx" / "services" / "assistant").rglob("*.py")):
        tree_src = path.read_text(encoding="utf-8")
        for node in ast.walk(ast.parse(tree_src)):
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                for deco in node.decorator_list:
                    if isinstance(deco, ast.Call) and getattr(deco.func, "id", "") == "asst_cmd":
                        pat = next((k.value for k in deco.keywords if k.arg == "pattern"), deco.args[0] if deco.args else None)
                        if isinstance(pat, ast.Constant):
                            for word in command_words(pat.value):
                                assistant.append((word, path.relative_to(ROOT).as_posix()))
    return plugins, sorted(set(assistant))


def catalog_problems(plugins) -> list[str]:
    """Differences between the hand-written catalogue and the plugins and files that really exist."""
    from feature_catalog import CATEGORIES, CORE, PLUGINS

    keys = {k for k, _ in CATEGORIES}
    names = {p["name"] for p in plugins}
    words = {c["word"] for p in plugins for c in p["commands"]}
    problems = [f"افزونهٔ {n} در feature_catalog.py نیست" for n in sorted(names - PLUGINS.keys())]
    problems += [f"افزونهٔ {n} در feature_catalog.py هست ولی در کد نیست" for n in sorted(PLUGINS.keys() - names)]
    problems += [f"دستهٔ ناشناخته برای {n}: {c}" for n, (c, _) in PLUGINS.items() if c not in keys]
    for item in CORE:
        problems += [f"{item['name']}: فایل {p} نیست" for p in item["paths"] if not (ROOT / p).exists()]
        problems += [f"{item['name']}: دستور {w} نیست" for w in item.get("commands", []) if w not in words]
        if item["category"] not in keys:
            problems.append(f"دستهٔ ناشناخته برای {item['name']}")
    return problems


def _cell(text: str) -> str:
    return text.replace("{i}", ".").replace("\\|", "|").replace("|", "\\|").replace("\n", " ").strip()


def _code(text: str) -> str:
    return "`" + text.replace("`", "") + "`"


def render_commands(plugins, assistant) -> str:
    total = sum(len(p["commands"]) for p in plugins)
    lines = [
        "# فهرست دستورها",
        "",
        "این فایل خودکار از روی کد ساخته می‌شه و دستی ویرایش نمی‌شه. برای به‌روزرسانی:",
        "",
        "```bash",
        "python scripts/command_reference.py",
        "```",
        "",
        f"پیشوند پیش‌فرض دستورها نقطه‌ست (`.`) و با کلید `HNDLR` عوض می‌شه. روی هم {len(plugins)} افزونه و {total} دستور.",
        "",
        "وضعیت‌ها: **کامل** یعنی با وابستگی‌های اصلی کار می‌کنه؛ **اختیاری** یعنی بستهٔ اختیاری یا یه کلید روشن‌کردنی لازم داره؛"
        " **سرویس بیرونی** یعنی به یه وب‌سرویس دیگه وصل می‌شه؛ **ناقص** یعنی بخشی از رفتار قبلی آگاهانه حذف شده.",
        "",
        "ستون‌های ورودی از متن راهنمای خود دستور خونده می‌شن. «پاسخ به پیام» یعنی دستور رو روی همون پیام ریپلای کنی.",
        "",
    ]
    by_cat: dict[str, list[dict]] = {}
    for plugin in plugins:
        by_cat.setdefault(plugin["category_name"], []).append(plugin)
    for category in sorted(by_cat):
        lines += [f"## {category}", ""]
        for plugin in by_cat[category]:
            status = "، ".join(STATUS_LABEL[s] for s in plugin["statuses"])
            lines += [f"### {plugin['name']}", "", f"وضعیت: {status}" + (f". {plugin['note']}" if plugin["note"] else ""), ""]
            if plugin["commands"]:
                lines += ["| دستور | کار | ورودی لازم | ورودی اختیاری | نمونه |", "| --- | --- | --- | --- | --- |"]
                for c in plugin["commands"]:
                    example = c["examples"][0] if c["examples"] else c["usage"]
                    lines.append(
                        f"| `.{c['word']}` | {_cell(c['desc']) or '-'} | {_cell('، '.join(c['required'])) or '-'}"
                        f" | {_cell('، '.join(c['optional'])) or '-'} | {_code(_cell(example))} |"
                    )
            else:
                lines.append("دستوری نداره و با رویدادها کار می‌کنه.")
            lines.append("")
    lines += ["## دستورهای ربات دستیار", "", "این دستورها رو توی گفت‌وگو با ربات دستیار با `/` می‌فرستی.", ""]
    lines += [f"- `/{w}` ({p})" for w, p in assistant]
    return "\n".join(lines).rstrip() + "\n"


def render_features(plugins) -> str:
    from feature_catalog import CATEGORIES, CORE, PLUGINS

    total = sum(len(p["commands"]) for p in plugins)
    rows: dict[str, list[str]] = {k: [] for k, _ in CATEGORIES}
    for plugin in plugins:
        category, summary = PLUGINS[plugin["name"]]
        status = "، ".join(STATUS_LABEL[s] for s in plugin["statuses"])
        if plugin["commands"]:
            first = next((c for c in plugin["commands"] if c["examples"]), plugin["commands"][0])
            example = _code(_cell(first["examples"][0] if first["examples"] else first["usage"]))
        else:
            example = "خودکار"
        rows[category].append(f"| `{plugin['name']}` | {summary} | {example} | {status} |")
    for item in CORE:
        example = "، ".join(f"`.{w}`" for w in item.get("commands", [])) or "-"
        rows[item["category"]].append(f"| {item['name']} | {item['summary']} | {example} | {STATUS_LABEL[item['status']]} |")
    lines = [START, "", f"روی هم {len(plugins)} افزونه و {total} دستور.", ""]
    for key, title in CATEGORIES:
        if not rows[key]:
            continue
        lines += [f"### {title}", "", "| قابلیت | چه کار می‌کنه | نمونه | وضعیت |", "| --- | --- | --- | --- |", *rows[key], ""]
    lines.append(END)
    return "\n".join(lines)


def main() -> int:
    plugins, assistant = collect()
    problems = catalog_problems(plugins)
    if problems:
        print("\n".join(problems), file=sys.stderr)
        return 1
    commands_md = render_commands(plugins, assistant)
    features = render_features(plugins)
    readme = README.read_text(encoding="utf-8")
    if START in readme and END in readme:
        new_readme = readme[: readme.index(START)] + features + readme[readme.index(END) + len(END):]
    else:
        new_readme = readme
    if "--check" in sys.argv:
        stale = COMMANDS_MD.read_text(encoding="utf-8") != commands_md if COMMANDS_MD.exists() else True
        stale = stale or new_readme != readme
        print("به‌روز نیست" if stale else "به‌روز است")
        return 1 if stale else 0
    COMMANDS_MD.write_text(commands_md, encoding="utf-8")
    README.write_text(new_readme, encoding="utf-8")
    print(f"{len(plugins)} افزونه، {sum(len(p['commands']) for p in plugins)} دستور.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
