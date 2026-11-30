# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Plugin manifests and the static capability scan.

A plugin describes itself with a module-level ``__plugin__`` dictionary. The
manifest is read from the source with :mod:`ast`, so a third-party plugin is
never imported before its manifest, permissions and dependencies are checked.
"""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from haikx.core.version import PLUGIN_API_VERSION, haikx_version

NAME_RE = re.compile(r"^[a-z][a-z0-9_]{0,47}$")
VERSION_RE = re.compile(r"^\d+(\.\d+){0,3}$")
CONFIG_TYPES = {"str": str, "int": int, "float": float, "bool": bool}

PERMISSIONS: dict[str, str] = {
    "network": "ارسال درخواست به اینترنت",
    "filesystem": "نوشتن، جابه‌جا کردن یا حذف فایل روی دیسک",
    "shell": "اجرای فرمان‌های سیستم‌عامل",
    "code_execution": "اجرای کد پویا مانند eval و exec یا وارد کردن پویای ماژول",
    "database": "خواندن و نوشتن پایگاه‌دادهٔ مشترک بیرون از فضای خود افزونه",
    "account": "تغییر نمایه، حریم خصوصی یا نشست‌های حساب",
    "secrets": "دسترسی به رشتهٔ نشست، API_HASH یا توکن‌ها",
}

_SHELL_CALLS = {
    "os.system", "os.popen", "os.execl", "os.execv", "os.execvp", "os.spawnl",
    "asyncio.create_subprocess_shell", "asyncio.create_subprocess_exec", "bash",
}
_CODE_CALLS = {"eval", "exec", "compile", "__import__", "importlib.import_module", "aexec", "runpy.run_path"}
_FS_CALLS = {
    "os.remove", "os.unlink", "os.rmdir", "os.rename", "os.replace", "os.makedirs", "os.mkdir",
    "shutil.rmtree", "shutil.move", "shutil.copy", "shutil.copyfile", "shutil.copytree",
}
_NETWORK_MODULES = {"requests", "aiohttp", "httpx", "urllib", "socket", "http", "cloudscraper", "websockets"}
_NETWORK_CALLS = {"async_searcher", "fetch", "download_file", "fast_download", "webuploader"}
_SHELL_MODULES = {"subprocess", "pty"}
_ACCOUNT_HINTS = {"UpdateProfileRequest", "UpdateUsernameRequest", "SetPrivacyRequest", "ResetAuthorizationRequest",
                  "UploadProfilePhotoRequest", "DeletePhotosRequest", "GetAuthorizationsRequest"}
_SECRET_HINTS = {"api_hash", "API_HASH", "SESSION", "StringSession", "BOT_TOKEN", "session"}
_DB_NAMES = {"kvdb", "udB"}


class ManifestError(ValueError):
    """The ``__plugin__`` dictionary is missing a field or has a wrong value."""


def parse_version(value: str) -> tuple[int, ...]:
    if not VERSION_RE.match(str(value)):
        raise ManifestError(f"نسخهٔ «{value}» معتبر نیست.")
    return tuple(int(p) for p in str(value).split("."))


def version_at_least(current: str, minimum: str) -> bool:
    cur, req = parse_version(current), parse_version(minimum)
    width = max(len(cur), len(req))
    return cur + (0,) * (width - len(cur)) >= req + (0,) * (width - len(req))


@dataclass
class PluginManifest:
    name: str
    version: str = "0.0.0"
    category: str = "other"
    description: str = ""
    author: str = ""
    dependencies: list[str] = field(default_factory=list)
    requires: list[str] = field(default_factory=list)
    permissions: list[str] = field(default_factory=list)
    min_haikx: str = "0.0.0"
    api_version: str = PLUGIN_API_VERSION
    config: dict[str, dict[str, Any]] = field(default_factory=dict)
    update_url: str | None = None
    builtin: bool = False
    path: str = ""
    module: str = ""

    def validate(self) -> PluginManifest:
        if not NAME_RE.match(self.name):
            raise ManifestError(f"نام افزونه «{self.name}» معتبر نیست. فقط حروف کوچک لاتین، عدد و زیرخط مجاز است.")
        parse_version(self.version)
        parse_version(self.min_haikx)
        unknown = [p for p in self.permissions if p not in PERMISSIONS]
        if unknown:
            raise ManifestError("مجوز ناشناخته: " + "، ".join(unknown))
        for dep in self.requires:
            if not NAME_RE.match(dep):
                raise ManifestError(f"نام وابستگی «{dep}» معتبر نیست.")
        for key, spec in self.config.items():
            if not re.match(r"^[a-z][a-z0-9_]{0,31}$", key):
                raise ManifestError(f"کلید تنظیم «{key}» معتبر نیست.")
            if not isinstance(spec, dict) or spec.get("type", "str") not in CONFIG_TYPES:
                raise ManifestError(f"نوع تنظیم «{key}» باید یکی از {', '.join(CONFIG_TYPES)} باشد.")
            if "default" in spec:
                coerce_config_value(spec, spec["default"])
        if self.update_url and not self.update_url.startswith("https://"):
            raise ManifestError("نشانی به‌روزرسانی باید با https:// شروع شود.")
        if self.api_version.split(".")[0] != PLUGIN_API_VERSION.split(".")[0]:
            raise ManifestError(f"این افزونه برای نسخهٔ {self.api_version} رابط افزونه نوشته شده است.")
        return self

    def compatible(self, current: str = haikx_version) -> bool:
        return version_at_least(current, self.min_haikx)

    def to_dict(self) -> dict[str, Any]:
        return {k: v for k, v in self.__dict__.items()}


def coerce_config_value(spec: dict[str, Any], raw: Any) -> Any:
    kind = spec.get("type", "str")
    if kind == "bool":
        if isinstance(raw, bool):
            return raw
        text = str(raw).strip().lower()
        if text in ("1", "true", "yes", "on", "بله", "روشن"):
            return True
        if text in ("0", "false", "no", "off", "خیر", "خاموش"):
            return False
        raise ManifestError(f"مقدار «{raw}» برای گزینهٔ بله/خیر معتبر نیست.")
    try:
        value = CONFIG_TYPES[kind](raw)
    except (TypeError, ValueError) as exc:
        raise ManifestError(f"مقدار «{raw}» از نوع {kind} نیست.") from exc
    choices = spec.get("choices")
    if choices and value not in choices:
        raise ManifestError("مقدار باید یکی از این‌ها باشد: " + "، ".join(map(str, choices)))
    return value


def _literal_manifest(tree: ast.Module) -> dict[str, Any] | None:
    for node in tree.body:
        targets = []
        if isinstance(node, ast.Assign):
            targets = [t for t in node.targets if isinstance(t, ast.Name)]
            value = node.value
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            targets = [node.target]
            value = node.value
        if any(t.id == "__plugin__" for t in targets):
            try:
                data = ast.literal_eval(value)
            except ValueError as exc:
                raise ManifestError("__plugin__ باید یک دیکشنری ثابت باشد، بدون محاسبه یا فراخوانی.") from exc
            if not isinstance(data, dict):
                raise ManifestError("__plugin__ باید دیکشنری باشد.")
            return data
    return None


def read_manifest(path: Path, *, builtin: bool, module: str = "", category: str | None = None) -> PluginManifest:
    """Build a manifest from the source file without importing it."""
    source = path.read_text(encoding="utf-8")
    try:
        tree = ast.parse(source, filename=str(path))
    except SyntaxError as exc:
        raise ManifestError(f"خطای نحوی در خط {exc.lineno}: {exc.msg}") from exc
    data = _literal_manifest(tree) or {}
    allowed = set(PluginManifest.__dataclass_fields__) - {"builtin", "path", "module"}
    extra = set(data) - allowed
    if extra:
        raise ManifestError("فیلد ناشناخته در __plugin__: " + "، ".join(sorted(extra)))
    if not builtin and not data:
        raise ManifestError("افزونهٔ بیرونی باید دیکشنری __plugin__ داشته باشد.")
    data.setdefault("name", path.stem.lstrip("_") or path.stem)
    if category:
        data.setdefault("category", category)
    if builtin:
        data.setdefault("version", haikx_version)
        doc = (ast.get_docstring(tree) or "").strip()
        data.setdefault("description", doc.splitlines()[0] if doc else "")
    for key in ("dependencies", "requires", "permissions"):
        data[key] = list(data.get(key) or [])
    data["config"] = dict(data.get("config") or {})
    manifest = PluginManifest(**data, builtin=builtin, path=str(path), module=module)
    return manifest.validate()


def _dotted(node: ast.AST) -> str:
    parts = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
    return ".".join(reversed(parts))


def scan_capabilities(source: str) -> dict[str, list[int]]:
    """Return the permissions a source file appears to need, each with the lines that need it.

    Static analysis cannot see through every indirection, so third-party plugins
    that use ``getattr`` on modules or build names at runtime are flagged as
    ``code_execution`` as well.
    """
    tree = ast.parse(source)
    found: dict[str, set[int]] = {}

    def mark(perm: str, node: ast.AST) -> None:
        found.setdefault(perm, set()).add(getattr(node, "lineno", 0))

    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
            for name in names:
                root = name.split(".")[0]
                if root in _SHELL_MODULES:
                    mark("shell", node)
                elif root in _NETWORK_MODULES:
                    mark("network", node)
                elif root in ("importlib", "runpy", "ctypes", "marshal", "pickle"):
                    mark("code_execution", node)
            if isinstance(node, ast.ImportFrom):
                for alias in node.names:
                    if alias.name in _ACCOUNT_HINTS:
                        mark("account", node)
                    if alias.name in _SECRET_HINTS:
                        mark("secrets", node)
                    if alias.name in _NETWORK_CALLS:
                        mark("network", node)
                    if alias.name in _DB_NAMES:
                        mark("database", node)
        elif isinstance(node, ast.Call):
            name = _dotted(node.func)
            short = name.split(".")[-1]
            if name in _SHELL_CALLS or short in ("create_subprocess_shell", "create_subprocess_exec"):
                mark("shell", node)
            if name in _CODE_CALLS or short in ("aexec",):
                mark("code_execution", node)
            if name in ("getattr", "setattr", "globals", "vars") and node.args:
                mark("code_execution", node)
            if name in _FS_CALLS:
                mark("filesystem", node)
            if short in _NETWORK_CALLS:
                mark("network", node)
            if short in _ACCOUNT_HINTS:
                mark("account", node)
            if name == "open" and _opens_for_write(node):
                mark("filesystem", node)
            if short in ("write_text", "write_bytes", "unlink", "rmdir", "mkdir"):
                mark("filesystem", node)
        elif isinstance(node, ast.Name):
            if node.id in _DB_NAMES:
                mark("database", node)
            if node.id in _SECRET_HINTS:
                mark("secrets", node)
        elif isinstance(node, ast.Attribute):
            if node.attr in ("api_hash", "session", "bot_token", "SESSION", "API_HASH", "BOT_TOKEN"):
                mark("secrets", node)
            if node.attr in ("_event_builders", "__globals__", "__builtins__", "__subclasses__", "f_globals"):
                mark("code_execution", node)
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            if node.value in _SECRET_HINTS - {"session"}:
                mark("secrets", node)
    return {perm: sorted(lines) for perm, lines in found.items()}


def _opens_for_write(node: ast.Call) -> bool:
    mode = node.args[1] if len(node.args) > 1 else next((k.value for k in node.keywords if k.arg == "mode"), None)
    if mode is None:
        return False
    if isinstance(mode, ast.Constant) and isinstance(mode.value, str):
        return any(c in mode.value for c in "wax+")
    return True


def collect_commands(source: str) -> list[str]:
    """Command patterns declared with the HaikX command decorators, in source order."""
    tree = ast.parse(source)
    patterns: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for deco in node.decorator_list:
                if not isinstance(deco, ast.Call):
                    continue
                name = _dotted(deco.func).split(".")[-1]
                if name not in ("haikx_cmd", "asst_cmd", "admin_cmd", "sudo_cmd"):
                    continue
                pattern = deco.args[0] if deco.args else next((k.value for k in deco.keywords if k.arg == "pattern"), None)
                if isinstance(pattern, ast.Constant) and isinstance(pattern.value, str):
                    patterns.append(pattern.value)
    return patterns


def command_name(pattern: str) -> str:
    """The literal command word at the start of a pattern, or the pattern itself when it starts with a group."""
    match = re.match(r"^\^?\.?([A-Za-z0-9_]+)", pattern)
    return match.group(1) if match else pattern
