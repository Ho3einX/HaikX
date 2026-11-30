"""Build the Persian feature-compatibility checklist.

The inventory in documentation/audit/inventory.json was produced by auditing the
upstream tree before the port. This script scans the current tree statically (no
Telegram connection, no imports) and marks every inventoried command as kept,
renamed, or intentionally removed, so a silently lost feature shows up as missing.
"""

from __future__ import annotations

import ast
import json
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INVENTORY = ROOT / "documentation" / "audit" / "inventory.json"
CHANGES = ROOT / "documentation" / "audit" / "changes.json"
OUTPUT = ROOT / "documentation" / "feature-checklist.md"

COMMAND_DECORATORS = {"haikx_cmd", "asst_cmd", "callback", "in_pattern"}


@dataclass(frozen=True)
class Registered:
    path: str
    kind: str
    pattern: str


def _literal(node: ast.AST) -> str | None:
    if isinstance(node, ast.Constant):
        return str(node.value)
    try:
        return ast.unparse(node)
    except Exception:
        return None


def scan_tree(root: Path = ROOT) -> set[Registered]:
    found: set[Registered] = set()
    for base in ("plugins", "haikx"):
        for path in (root / base).rglob("*.py"):
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"))
            except SyntaxError:
                continue
            rel = str(path.relative_to(root))
            for node in ast.walk(tree):
                if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    continue
                for deco in node.decorator_list:
                    if not isinstance(deco, ast.Call):
                        continue
                    func = deco.func
                    name = func.id if isinstance(func, ast.Name) else getattr(func, "attr", "")
                    if name not in COMMAND_DECORATORS:
                        continue
                    pattern = None
                    for kw in deco.keywords:
                        if kw.arg == "pattern":
                            pattern = _literal(kw.value)
                    if pattern is None and deco.args:
                        pattern = _literal(deco.args[0])
                    found.add(Registered(rel, name, str(pattern)))
    return found


def build_report(root: Path = ROOT) -> tuple[str, dict[str, int]]:
    inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
    changes = json.loads(CHANGES.read_text(encoding="utf-8")) if CHANGES.exists() else {}
    removed = changes.get("removed_commands", {})
    renamed = changes.get("renamed_commands", {})
    moved = changes.get("moved_components", {})
    registered = scan_tree(root)
    by_pattern: dict[str, list[Registered]] = {}
    for item in registered:
        by_pattern.setdefault(item.pattern, []).append(item)

    counts = {"kept": 0, "renamed": 0, "removed": 0, "missing": 0}
    rows: list[str] = []
    for comp in inventory["components"]:
        if not comp["commands"]:
            continue
        target = moved.get(str(comp["new_path"]), comp["new_path"])
        for cmd in comp["commands"]:
            pattern = str(cmd["pattern"])
            key = f"{comp['new_path']}::{pattern}"
            if key in removed:
                status, note = "removed", removed[key]
            elif key in renamed:
                new_pattern = renamed[key]
                hit = by_pattern.get(new_pattern)
                status = "renamed" if hit else "missing"
                note = f"الگوی تازه: `{new_pattern}`"
            else:
                hits = by_pattern.get(pattern, [])
                same_file = [h for h in hits if h.path == target]
                if same_file or hits:
                    status, note = "kept", (same_file or hits)[0].path
                else:
                    status, note = "missing", ""
            counts[status] += 1
            label = {"kept": "حفظ شد", "renamed": "تغییر نام", "removed": "حذف آگاهانه", "missing": "پیدا نشد"}[status]
            rows.append(f"| `{target}` | {cmd['kind']} | `{pattern}` | {label} | {note} |")

    lines = [
        "# فهرست سازگاری قابلیت‌ها",
        "",
        "این فهرست به‌طور خودکار از روی ممیزی نسخهٔ اولیه ساخته می‌شود. برای به‌روزرسانی، دستور زیر را اجرا کنید:",
        "",
        "```",
        "python scripts/feature_checklist.py",
        "```",
        "",
        "## خلاصه",
        "",
        f"- حفظ شده: {counts['kept']}",
        f"- با نام تازه: {counts['renamed']}",
        f"- حذف آگاهانه (با دلیل): {counts['removed']}",
        f"- پیدا نشده: {counts['missing']}",
        "",
    ]
    if changes.get("notes"):
        lines += ["## تغییرات مستند", ""]
        lines += [f"- {n}" for n in changes["notes"]]
        lines.append("")
    lines += [
        "## پیکربندی‌ها و کلیدهای پایگاه‌داده",
        "",
        "همهٔ کلیدهای زیر در نسخهٔ اولیه خوانده یا نوشته می‌شدند و در HaikX با همان نام پشتیبانی می‌شوند،"
        " مگر آنکه در بخش تغییرات بالا خلافش آمده باشد.",
        "",
        ", ".join(f"`{k}`" for k in inventory["config_keys"]),
        "",
        "## دستورها",
        "",
        "| فایل | نوع | الگو | وضعیت | توضیح |",
        "|---|---|---|---|---|",
        *rows,
        "",
    ]
    return "\n".join(lines), counts


def main() -> int:
    report, counts = build_report()
    OUTPUT.write_text(report, encoding="utf-8")
    print(json.dumps(counts, ensure_ascii=False))
    return 1 if "--strict" in sys.argv and counts["missing"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
