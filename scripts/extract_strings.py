"""Move user-facing string literals out of source files into the locale catalogue.

Usage: python scripts/extract_strings.py [--apply] PATH...

Literals passed as the text argument of message-sending calls (eor, eod, edit,
reply, respond, send_message, answer), button labels and inline-result titles are
replaced with ``tr("<key>", name=value)`` calls, and the original English text is
written to haikx/localization/locales/en.yml. f-string expressions become named
placeholders. Without --apply the script only reports what it would change.
"""

from __future__ import annotations

import ast
import re
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
EN = ROOT / "haikx" / "localization" / "locales" / "en.yml"

TEXT_CALLS = {"eor": 1, "eod": 1, "edit": 0, "reply": 0, "respond": 0, "send_message": 1, "answer": 0}
BUTTON_CALLS = {"inline", "url", "switch_inline"}
KW_TEXT = {"text", "title", "description", "switch_pm", "caption", "message"}
MIN_LETTERS = 3


def _is_user_text(value: str) -> bool:
    letters = re.sub(r"[^A-Za-z]", "", value)
    if len(letters) < MIN_LETTERS:
        return False
    if re.fullmatch(r"[\w./:-]+", value) and ("/" in value or "." in value) and " " not in value:
        return False
    return True


def _func_name(call: ast.Call) -> str:
    f = call.func
    if isinstance(f, ast.Attribute):
        return f.attr
    if isinstance(f, ast.Name):
        return f.id
    return ""


def _owner(call: ast.Call) -> str:
    f = call.func
    if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name):
        return f.value.id
    return ""


class Candidate:
    def __init__(self, node: ast.expr, text: str, params: list[tuple[str, str]]):
        self.node = node
        self.text = text
        self.params = params


def _from_node(node: ast.expr, src: str) -> Candidate | None:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        if not _is_user_text(node.value):
            return None
        return Candidate(node, node.value.replace("{", "{{").replace("}", "}}"), [])
    if isinstance(node, ast.JoinedStr):
        parts: list[str] = []
        params: list[tuple[str, str]] = []
        for value in node.values:
            if isinstance(value, ast.Constant):
                parts.append(str(value.value).replace("{", "{{").replace("}", "}}"))
            elif isinstance(value, ast.FormattedValue):
                expr = ast.get_source_segment(src, value.value) or ast.unparse(value.value)
                name = f"p{len(params)}"
                spec = ""
                if value.format_spec is not None:
                    spec = ":" + "".join(str(v.value) for v in value.format_spec.values if isinstance(v, ast.Constant))
                conv = {115: "!s", 114: "!r", 97: "!a"}.get(value.conversion, "")
                parts.append("{" + name + conv + spec + "}")
                params.append((name, expr))
        text = "".join(parts)
        if not _is_user_text(re.sub(r"\{[^}]*\}", "", text)):
            return None
        return Candidate(node, text, params)
    return None


def candidates(src: str) -> list[Candidate]:
    tree = ast.parse(src)
    out: list[Candidate] = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = _func_name(node)
        targets: list[ast.expr] = []
        if name in TEXT_CALLS:
            index = TEXT_CALLS[name]
            if name in ("eor", "eod") and isinstance(node.func, ast.Attribute):
                index = 0
            if len(node.args) > index:
                targets.append(node.args[index])
        if name in BUTTON_CALLS and _owner(node) == "Button" and node.args:
            targets.append(node.args[0])
        for kw in node.keywords:
            if kw.arg in KW_TEXT:
                targets.append(kw.value)
        for t in targets:
            c = _from_node(t, src)
            if c:
                out.append(c)
    uniq: dict[tuple[int, int], Candidate] = {}
    for c in out:
        uniq[(c.node.lineno, c.node.col_offset)] = c
    return list(uniq.values())


def offsets(src: str) -> list[int]:
    lines = src.splitlines(keepends=True)
    acc = [0]
    for line in lines:
        acc.append(acc[-1] + len(line))
    return acc


def to_index(src: str, acc: list[int], lineno: int, col: int) -> int:
    line = src.splitlines(keepends=True)[lineno - 1]
    return acc[lineno - 1] + len(line.encode()[:col].decode(errors="ignore"))


def process(path: Path, prefix: str, catalog: dict[str, str], apply: bool, wide: bool = False) -> int:
    src = path.read_text(encoding="utf-8")
    cands = wide_candidates(src) if wide else candidates(src)
    if not cands:
        return 0
    acc = offsets(src)
    edits = []
    reverse = {v: k for k, v in catalog.items() if isinstance(v, str)}
    counter = sum(1 for k in catalog if k.startswith(prefix + "_")) + 1
    for c in sorted(cands, key=lambda c: (c.node.lineno, c.node.col_offset)):
        key = reverse.get(c.text) if reverse.get(c.text, "").startswith(prefix + "_") else None
        if key is None:
            key = f"{prefix}_{counter}"
            counter += 1
            catalog[key] = c.text
            reverse[c.text] = key
        args = "".join(f", {n}={e}" for n, e in c.params)
        start = to_index(src, acc, c.node.lineno, c.node.col_offset)
        end = to_index(src, acc, c.node.end_lineno, c.node.end_col_offset)
        edits.append((start, end, f'tr("{key}"{args})'))
    if apply:
        for start, end, new in sorted(edits, reverse=True):
            src = src[:start] + new + src[end:]
        if "from haikx.localization import tr" not in src:
            lines = src.split("\n")
            insert_at = 0
            for i, line in enumerate(lines):
                if line.startswith(("from ", "import ")):
                    insert_at = i
                    break
            lines.insert(insert_at, "from haikx.localization import tr")
            src = "\n".join(lines)
        ast.parse(src)
        path.write_text(src, encoding="utf-8")
    return len(edits)


def main(argv: list[str]) -> int:
    apply = "--apply" in argv
    paths = [Path(a) for a in argv if not a.startswith("--")]
    catalog: dict[str, str] = yaml.safe_load(EN.read_text(encoding="utf-8")) or {}
    total = 0
    for base in paths:
        files = [base] if base.is_file() else sorted(base.rglob("*.py"))
        for f in files:
            prefix = "s_" + f.stem.lstrip("_")
            n = process(f, prefix, catalog, apply, "--wide" in argv)
            if n:
                print(f"{f}: {n}")
            total += n
    if apply:
        EN.write_text(yaml.safe_dump(catalog, allow_unicode=True, sort_keys=False, width=1000), encoding="utf-8")
    print("total", total)
    return 0



NON_TEXT_CALLS = {
    "bash", "run", "Popen", "system", "check_output", "compile", "match", "search", "sub", "findall", "split",
    "rsplit", "replace", "startswith", "endswith", "get_key", "set_key", "del_key", "get", "open", "join", "strip",
    "format_exc", "getenv", "execl", "remove", "exists", "makedirs", "mkdir", "find", "index", "count", "encode",
    "decode", "loads", "dumps", "Image", "ImageFont", "truetype", "info", "debug", "warning", "error", "exception",
    "critical", "add_job", "inline_query", "send_read_acknowledge", "async_searcher", "SearchRequest", "on",
    "NewMessage", "CallbackQuery", "InlineQuery", "haikx_cmd", "asst_cmd", "callback", "in_pattern", "Button",
    "headers", "post", "fullmatch", "lstrip", "rstrip", "tr", "get_string", "upload_file", "download_file",
}


_NOT_PROSE = re.compile(
    r"^(ffmpeg|curl|glitch_me|g\+\+|wget|zip|unzip|git|pip|python|lottie)\b|Mozilla/|^[A-Z0-9_]+$|^CAAD|^AAAA|"
    r"^https?://\S*$|^tg://|^[\w./{}-]+$|^You are |^async def |^def |^-|_NOT_FOUND|application/|^#include"
)


def _looks_like_prose(text: str) -> bool:
    bare = re.sub(r"\{[^}]*\}", "", text).strip()
    if not bare or _NOT_PROSE.search(bare):
        return False
    words = re.findall(r"[A-Za-z]{2,}", bare)
    return len(words) >= 2 and " " in bare.strip("` *_\n")


def wide_candidates(src: str) -> list[Candidate]:
    """Standalone user-facing literals: concatenation chains and assignments, outside non-text contexts."""
    tree = ast.parse(src)
    parents: dict[int, ast.AST] = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            parents[id(child)] = node

    def excluded(node: ast.AST) -> bool:
        cur = node
        while id(cur) in parents:
            par = parents[id(cur)]
            if isinstance(par, (ast.Compare, ast.Subscript, ast.JoinedStr, ast.FormattedValue)):
                return True
            if isinstance(par, ast.Dict) and cur in par.keys:
                return True
            if isinstance(par, ast.Expr) and isinstance(cur, ast.Constant):
                return True
            if isinstance(par, ast.keyword) and par.arg in ("pattern", "data", "query", "parse_mode", "file", "func"):
                return True
            if isinstance(par, ast.Call) and cur is not par.func:
                name = _func_name(par)
                if name in NON_TEXT_CALLS or (name in TEXT_CALLS):
                    return True
            if isinstance(par, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Module, ast.ClassDef)):
                return False
            cur = par
        return False

    out: list[Candidate] = []
    seen: set[int] = set()

    def leaves(node: ast.expr) -> list[ast.expr]:
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            return leaves(node.left) + leaves(node.right)
        return [node]

    for node in ast.walk(tree):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
            par = parents.get(id(node))
            if isinstance(par, ast.BinOp) and isinstance(par.op, ast.Add):
                continue
            parts = leaves(node)
            texts = [p for p in parts if isinstance(p, ast.Constant) and isinstance(p.value, str)]
            if not texts or not any(_looks_like_prose(t.value) for t in texts) or excluded(node):
                continue
            if any(isinstance(p, ast.JoinedStr) for p in parts):
                continue
            pieces: list[str] = []
            params: list[tuple[str, str]] = []
            for p in parts:
                if isinstance(p, ast.Constant) and isinstance(p.value, str):
                    pieces.append(p.value.replace("{", "{{").replace("}", "}}"))
                else:
                    name = f"p{len(params)}"
                    expr = ast.get_source_segment(src, p) or ast.unparse(p)
                    params.append((name, expr))
                    pieces.append("{" + name + "}")
            for sub in ast.walk(node):
                seen.add(id(sub))
            out.append(Candidate(node, "".join(pieces), params))
    for node in ast.walk(tree):
        if id(node) in seen:
            continue
        if isinstance(node, (ast.Constant, ast.JoinedStr)):
            par = parents.get(id(node))
            if not isinstance(par, (ast.Assign, ast.AugAssign, ast.Return, ast.IfExp, ast.List, ast.Tuple, ast.Dict, ast.keyword, ast.Call)):
                continue
            if isinstance(par, ast.Call) and _func_name(par) not in ("eor", "eod", "edit", "reply", "respond", "answer", "send_message", "send_file", "article"):
                continue
            if isinstance(par, ast.keyword) and par.arg not in KW_TEXT:
                continue
            c = _from_node(node, src)
            if c is None or excluded(node):
                continue
            if not _looks_like_prose(c.text):
                continue
            if isinstance(node, ast.Constant) and re.search(r"[|\\^$]{2,}|\(\?|%\(|https?://\S+$", node.value):
                continue
            out.append(c)
    return out


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
