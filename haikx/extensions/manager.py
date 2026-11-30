# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Plugin manager: discovery, install and removal, enable and disable, runtime load and unload.

Built-in plugins live in ``plugins/<category>/<name>.py`` and are trusted.
Third-party plugins live in the external directory (``external-plugins`` by
default), must carry a ``__plugin__`` manifest and are only imported after every
capability the static scan finds has been declared in the manifest and granted
by the owner. State (enabled flag, granted permissions, configuration, source
and checksum) is kept in the database under the ``extensions:`` namespace, apart
from account data and from each plugin's own ``plugin:<name>:`` store.
"""

from __future__ import annotations

import asyncio
import hashlib
import importlib
import importlib.util
import inspect
import logging
import sys
import time
from collections.abc import Awaitable, Callable, Iterable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from haikx.core.version import haikx_version
from haikx.database.namespaces import NamespacedStore, PluginStore
from haikx.extensions.manifest import (
    PERMISSIONS,
    ManifestError,
    PluginManifest,
    coerce_config_value,
    read_manifest,
    scan_capabilities,
    version_at_least,
)

LOGS = logging.getLogger("haikx.extensions")
STATE_PREFIX = "extensions:"
MAX_PLUGIN_BYTES = 512 * 1024
ROOT = Path(__file__).resolve().parent.parent.parent

Fetcher = Callable[[str], Awaitable[bytes]]


class PluginError(Exception):
    """A plugin operation was refused; the message is meant for the user."""


@dataclass
class PluginRecord:
    manifest: PluginManifest
    loaded: bool = False
    module: Any = None
    handlers: list[tuple[Any, Any, Any]] = field(default_factory=list)
    error: str | None = None
    load_time: float = 0.0
    failures: int = 0

    @property
    def name(self) -> str:
        return self.manifest.name


class PluginContext:
    """What a plugin's ``setup`` and ``teardown`` hooks receive."""

    def __init__(self, manager: PluginManager, name: str) -> None:
        self._manager = manager
        self.name = name
        self.store = PluginStore(manager.db, name)
        self.logger = logging.getLogger(f"haikx.plugins.{name}")

    def config(self, key: str) -> Any:
        return self._manager.get_config(self.name, key)


async def _default_fetch(url: str) -> bytes:
    import aiohttp

    timeout = aiohttp.ClientTimeout(total=30)
    async with aiohttp.ClientSession(timeout=timeout) as session, session.get(url) as resp:
        if resp.status != 200:
            raise PluginError(f"دریافت از {url} با کد {resp.status} ناموفق بود.")
        data = await resp.content.read(MAX_PLUGIN_BYTES + 1)
    return data


class PluginManager:
    def __init__(
        self,
        db: Any,
        clients: Iterable[Any] = (),
        builtin_dir: str | Path = ROOT / "plugins",
        external_dir: str | Path = "external-plugins",
        fetch: Fetcher | None = None,
        current_version: str = haikx_version,
    ) -> None:
        self.db = db
        self.clients = [c for c in clients if c is not None]
        self.builtin_dir = Path(builtin_dir)
        self.external_dir = Path(external_dir)
        self.fetch = fetch or _default_fetch
        self.current_version = current_version
        self.state = NamespacedStore(db, STATE_PREFIX)
        self.records: dict[str, PluginRecord] = {}
        self.discovery_errors: dict[str, str] = {}

    def _state(self, name: str) -> dict[str, Any]:
        data = self.state.get(name) or {}
        return dict(data) if isinstance(data, dict) else {}

    def _save_state(self, name: str, **changes: Any) -> dict[str, Any]:
        data = self._state(name)
        data.update(changes)
        self.state.set(name, data)
        return data

    def discover(self) -> dict[str, PluginRecord]:
        """Scan both plugin directories. Loaded plugins keep their runtime state."""
        found: dict[str, PluginRecord] = {}
        self.discovery_errors = {}
        candidates: list[tuple[Path, bool, str, str | None]] = []
        if self.builtin_dir.is_dir():
            for path in sorted(self.builtin_dir.glob("*/*.py")):
                if path.name == "__init__.py":
                    continue
                rel = path.relative_to(self.builtin_dir.parent).with_suffix("")
                candidates.append((path, True, ".".join(rel.parts), path.parent.name))
        if self.external_dir.is_dir():
            for path in sorted(self.external_dir.glob("*.py")):
                if path.name.startswith("__"):
                    continue
                candidates.append((path, False, f"haikx_external.{path.stem}", None))
        for path, builtin, module, category in candidates:
            try:
                manifest = read_manifest(path, builtin=builtin, module=module, category=category)
            except (ManifestError, OSError, UnicodeDecodeError) as exc:
                self.discovery_errors[path.stem] = str(exc)
                continue
            if manifest.name in found:
                self.discovery_errors[manifest.name] = f"نام تکراری: {path}"
                continue
            old = self.records.get(manifest.name)
            if old and old.loaded:
                old.manifest = manifest
                found[manifest.name] = old
            else:
                found[manifest.name] = PluginRecord(manifest)
        self.records = found
        return found

    def get(self, name: str) -> PluginRecord:
        if not self.records:
            self.discover()
        record = self.records.get(name) or self.records.get(name.lstrip("_"))
        if not record:
            raise PluginError(f"افزونه‌ای با نام «{name}» پیدا نشد.")
        return record

    def is_enabled(self, name: str) -> bool:
        record = self.get(name)
        default = record.manifest.builtin
        return bool(self._state(record.name).get("enabled", default))

    def granted(self, name: str) -> list[str]:
        record = self.get(name)
        if record.manifest.builtin:
            return sorted(PERMISSIONS)
        return sorted(self._state(record.name).get("granted", []))

    def required_permissions(self, name: str) -> dict[str, list[int]]:
        record = self.get(name)
        return scan_capabilities(Path(record.manifest.path).read_text(encoding="utf-8"))

    def check(self, name: str) -> list[str]:
        """Every reason this plugin cannot be loaded right now; empty when it can."""
        record = self.get(name)
        manifest = record.manifest
        problems: list[str] = []
        if not manifest.compatible(self.current_version):
            problems.append(f"به HaikX نسخهٔ {manifest.min_haikx} یا بالاتر نیاز دارد؛ نسخهٔ فعلی {self.current_version} است.")
        for dep in manifest.dependencies:
            module = dep.split("[")[0].split(">")[0].split("=")[0].split("<")[0].strip().replace("-", "_")
            if importlib.util.find_spec(module) is None:
                problems.append(f"بستهٔ پایتون «{dep}» نصب نیست.")
        for req in manifest.requires:
            other = self.records.get(req)
            if not other:
                problems.append(f"به افزونهٔ «{req}» نیاز دارد که نصب نیست.")
            elif not other.loaded:
                problems.append(f"به افزونهٔ «{req}» نیاز دارد که بارگذاری نشده است.")
        if not manifest.builtin:
            needed = set(self.required_permissions(name))
            undeclared = sorted(needed - set(manifest.permissions))
            if undeclared:
                problems.append("این قابلیت‌ها در کد هست ولی در __plugin__ اعلام نشده: " + "، ".join(undeclared))
            missing = sorted(set(manifest.permissions) - set(self.granted(name)))
            if missing:
                problems.append("این مجوزها هنوز تأیید نشده‌اند: " + "، ".join(missing))
            digest = self._state(manifest.name).get("sha256")
            if digest and digest != _sha256(Path(manifest.path).read_bytes()):
                problems.append("فایل افزونه پس از نصب تغییر کرده است. دوباره نصب یا تأییدش کنید.")
        return problems

    def load_order(self, names: Iterable[str]) -> list[str]:
        wanted = list(dict.fromkeys(names))
        order: list[str] = []
        visiting: set[str] = set()

        def visit(name: str, chain: tuple[str, ...]) -> None:
            if name in order:
                return
            if name in visiting:
                raise PluginError("وابستگی چرخه‌ای بین افزونه‌ها: " + " ← ".join((*chain, name)))
            visiting.add(name)
            record = self.records.get(name)
            for req in record.manifest.requires if record else []:
                if req in self.records:
                    visit(req, (*chain, name))
            visiting.discard(name)
            order.append(name)

        for name in wanted:
            visit(name, ())
        return order

    def _snapshot(self) -> dict[tuple[int, int, int], tuple[Any, Any, Any]]:
        snap = {}
        for idx, client in enumerate(self.clients):
            for callback, event in client.list_event_handlers():
                snap[(idx, id(callback), id(event))] = (client, callback, event)
        return snap

    def _import(self, record: PluginRecord) -> Any:
        manifest = record.manifest
        if manifest.builtin:
            if manifest.module in sys.modules:
                return importlib.reload(sys.modules[manifest.module])
            return importlib.import_module(manifest.module)
        spec = importlib.util.spec_from_file_location(manifest.module, manifest.path)
        if spec is None or spec.loader is None:
            raise PluginError("فایل افزونه قابل بارگذاری نیست.")
        module = importlib.util.module_from_spec(spec)
        sys.modules[manifest.module] = module
        try:
            spec.loader.exec_module(module)
        except BaseException:
            sys.modules.pop(manifest.module, None)
            raise
        return module

    async def _hook(self, module: Any, hook: str, name: str) -> None:
        func = getattr(module, hook, None)
        if not callable(func):
            return
        result = func(PluginContext(self, name))
        if inspect.isawaitable(result):
            await asyncio.wait_for(result, timeout=30)

    async def load(self, name: str, force: bool = False) -> PluginRecord:
        record = self.get(name)
        if record.loaded:
            return record
        if not force and not self.is_enabled(record.name):
            raise PluginError(f"افزونهٔ «{record.name}» غیرفعال است.")
        problems = self.check(record.name)
        if problems:
            record.error = " ".join(problems)
            raise PluginError(record.error)
        before = self._snapshot()
        started = time.perf_counter()
        try:
            module = self._import(record)
            await self._hook(module, "setup", record.name)
        except Exception as exc:
            self._drop_new_handlers(before)
            if not record.manifest.builtin:
                sys.modules.pop(record.manifest.module, None)
            record.error = f"{type(exc).__name__}: {exc}"
            record.failures += 1
            LOGS.error("بارگذاری افزونهٔ %s ناموفق بود: %s", record.name, record.error)
            raise PluginError(f"بارگذاری «{record.name}» ناموفق بود: {record.error}") from exc
        after = self._snapshot()
        record.handlers = [after[k] for k in after.keys() - before.keys()]
        record.module = module
        record.loaded = True
        record.error = None
        record.load_time = time.perf_counter() - started
        self._register_help(record)
        return record

    def _drop_new_handlers(self, before: dict) -> None:
        for key, (client, callback, event) in self._snapshot().items():
            if key not in before:
                client.remove_event_handler(callback, event)

    def _register_help(self, record: PluginRecord) -> None:
        from haikx.database.stores.registry import HELP

        doc = record.module.__doc__ if record.module else None
        if record.manifest.builtin or not doc:
            return
        HELP.setdefault("Addons", {})[record.name] = doc

    async def unload(self, name: str) -> PluginRecord:
        record = self.get(name)
        if not record.loaded:
            return record
        dependants = [r.name for r in self.records.values() if r.loaded and record.name in r.manifest.requires]
        if dependants:
            raise PluginError("ابتدا این افزونه‌ها را خارج کنید: " + "، ".join(dependants))
        try:
            await self._hook(record.module, "teardown", record.name)
        except Exception as exc:
            LOGS.warning("teardown افزونهٔ %s خطا داد: %s", record.name, exc)
        for client, callback, event in record.handlers:
            client.remove_event_handler(callback, event)
        from haikx.database.stores.registry import HELP, LIST, LOADED

        stem = Path(record.manifest.path).stem
        for registry in (LIST, LOADED):
            registry.pop(stem, None)
        for section in HELP.values():
            if isinstance(section, dict):
                section.pop(stem, None)
                section.pop(record.name, None)
        sys.modules.pop(record.manifest.module, None)
        record.loaded = False
        record.module = None
        record.handlers = []
        return record

    async def reload(self, name: str) -> PluginRecord:
        await self.unload(name)
        return await self.load(name)

    async def enable(self, name: str) -> PluginRecord:
        record = self.get(name)
        self._save_state(record.name, enabled=True)
        return await self.load(record.name)

    async def disable(self, name: str) -> PluginRecord:
        record = self.get(name)
        if record.manifest.name in ("pluginmanager",):
            raise PluginError("مدیر افزونه‌ها را نمی‌شود غیرفعال کرد.")
        await self.unload(record.name)
        self._save_state(record.name, enabled=False)
        return record

    async def load_all(self, exclude: Iterable[str] = (), include_only: Iterable[str] = ()) -> dict[str, str | None]:
        """Load every enabled plugin; one failure never stops the others."""
        self.discover()
        exclude, include_only = set(exclude), set(include_only)
        names = []
        for name, record in self.records.items():
            stem = Path(record.manifest.path).stem
            if not self.is_enabled(name) or stem in exclude or name in exclude:
                continue
            if include_only and record.manifest.builtin and not stem.startswith("_") and stem not in include_only and name not in include_only:
                continue
            names.append(name)
        results: dict[str, str | None] = {}
        try:
            ordered = self.load_order(names)
        except PluginError as exc:
            LOGS.error("%s", exc)
            ordered = names
        for name in ordered:
            try:
                await self.load(name)
                results[name] = None
            except PluginError as exc:
                results[name] = str(exc)
        return results

    def grant(self, name: str, permissions: Iterable[str]) -> list[str]:
        record = self.get(name)
        perms = set(permissions)
        unknown = perms - set(PERMISSIONS)
        if unknown:
            raise PluginError("مجوز ناشناخته: " + "، ".join(sorted(unknown)))
        not_declared = perms - set(record.manifest.permissions)
        if not_declared:
            raise PluginError("این مجوزها در __plugin__ اعلام نشده‌اند: " + "، ".join(sorted(not_declared)))
        granted = sorted(set(self._state(record.name).get("granted", [])) | perms)
        self._save_state(record.name, granted=granted, sha256=_sha256(Path(record.manifest.path).read_bytes()))
        return granted

    async def revoke(self, name: str, permissions: Iterable[str]) -> list[str]:
        record = self.get(name)
        granted = sorted(set(self._state(record.name).get("granted", [])) - set(permissions))
        self._save_state(record.name, granted=granted)
        if record.loaded and not record.manifest.builtin:
            await self.unload(record.name)
        return granted

    def get_config(self, name: str, key: str | None = None) -> Any:
        record = self.get(name)
        stored = self._state(record.name).get("config", {})
        values = {k: stored.get(k, spec.get("default")) for k, spec in record.manifest.config.items()}
        if key is None:
            return values
        if key not in record.manifest.config:
            raise PluginError(f"افزونهٔ «{record.name}» تنظیمی به نام «{key}» ندارد.")
        return values[key]

    def set_config(self, name: str, key: str, raw: Any) -> Any:
        record = self.get(name)
        spec = record.manifest.config.get(key)
        if spec is None:
            raise PluginError(f"افزونهٔ «{record.name}» تنظیمی به نام «{key}» ندارد.")
        try:
            value = coerce_config_value(spec, raw)
        except ManifestError as exc:
            raise PluginError(str(exc)) from exc
        config = dict(self._state(record.name).get("config", {}))
        config[key] = value
        self._save_state(record.name, config=config)
        return value

    def _validate_source(self, data: bytes, filename: str) -> PluginManifest:
        if len(data) > MAX_PLUGIN_BYTES:
            raise PluginError("حجم فایل افزونه بیش از ۵۱۲ کیلوبایت است.")
        if not filename.endswith(".py"):
            raise PluginError("فایل افزونه باید پسوند .py داشته باشد.")
        try:
            data.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise PluginError("فایل افزونه باید با UTF-8 ذخیره شده باشد.") from exc
        staging = self.external_dir / ".staging"
        staging.mkdir(parents=True, exist_ok=True)
        tmp = staging / filename
        tmp.write_bytes(data)
        try:
            manifest = read_manifest(tmp, builtin=False)
        except ManifestError as exc:
            raise PluginError(str(exc)) from exc
        finally:
            tmp.unlink(missing_ok=True)
        if Path(filename).stem != manifest.name:
            raise PluginError(f"نام فایل باید {manifest.name}.py باشد.")
        builtin = self.records.get(manifest.name)
        if builtin and builtin.manifest.builtin:
            raise PluginError(f"افزونهٔ داخلی دیگری با نام «{manifest.name}» وجود دارد.")
        return manifest

    async def install(self, data: bytes, filename: str, source: str = "file") -> tuple[PluginManifest, dict[str, list[int]]]:
        """Store a third-party plugin disabled and unapproved; returns its manifest and detected capabilities."""
        if not self.records:
            self.discover()
        manifest = self._validate_source(data, filename)
        existing = self.records.get(manifest.name)
        if existing and existing.loaded:
            await self.unload(manifest.name)
        self.external_dir.mkdir(parents=True, exist_ok=True)
        target = self.external_dir / f"{manifest.name}.py"
        target.write_bytes(data)
        capabilities = scan_capabilities(data.decode("utf-8"))
        self.state.set(manifest.name, {
            "enabled": False,
            "granted": [],
            "config": self._state(manifest.name).get("config", {}),
            "source": source,
            "sha256": _sha256(data),
            "installed_at": int(time.time()),
            "version": manifest.version,
        })
        self.discover()
        return self.get(manifest.name).manifest, capabilities

    async def install_from_url(self, url: str) -> tuple[PluginManifest, dict[str, list[int]]]:
        if not url.startswith("https://"):
            raise PluginError("فقط نشانی‌های https پذیرفته می‌شوند.")
        data = await self.fetch(url)
        filename = url.split("?")[0].rstrip("/").rsplit("/", 1)[-1]
        return await self.install(data, filename, source=url)

    async def approve(self, name: str) -> PluginRecord:
        """Grant everything the manifest declares, enable and load."""
        record = self.get(name)
        if record.manifest.builtin:
            return await self.enable(name)
        self.grant(record.name, record.manifest.permissions)
        return await self.enable(record.name)

    async def remove(self, name: str, purge_data: bool = False) -> None:
        record = self.get(name)
        if record.manifest.builtin:
            raise PluginError("افزونه‌های داخلی حذف نمی‌شوند؛ می‌توانید غیرفعالشان کنید.")
        await self.unload(record.name)
        Path(record.manifest.path).unlink(missing_ok=True)
        self.state.delete(record.name)
        if purge_data:
            PluginStore(self.db, record.name).clear()
        self.records.pop(record.name, None)

    async def check_updates(self) -> dict[str, dict[str, str]]:
        """Compare each third-party plugin with its source URL. Nothing is changed."""
        out: dict[str, dict[str, str]] = {}
        for record in list(self.records.values()):
            if record.manifest.builtin:
                continue
            url = record.manifest.update_url or self._state(record.name).get("source")
            if not url or not str(url).startswith("https://"):
                continue
            try:
                data = await self.fetch(url)
                remote = self._validate_remote(data, record.name)
            except Exception as exc:
                out[record.name] = {"status": "error", "detail": str(exc)}
                continue
            if _sha256(data) == self._state(record.name).get("sha256"):
                out[record.name] = {"status": "current", "version": record.manifest.version}
            elif version_at_least(record.manifest.version, remote.version):
                out[record.name] = {"status": "changed", "version": remote.version, "current": record.manifest.version}
            else:
                out[record.name] = {"status": "available", "version": remote.version, "current": record.manifest.version}
        return out

    def _validate_remote(self, data: bytes, name: str) -> PluginManifest:
        manifest = self._validate_source(data, f"{name}.py")
        if manifest.name != name:
            raise PluginError("نام افزونه در نسخهٔ تازه تغییر کرده است.")
        return manifest

    async def update(self, name: str) -> tuple[PluginManifest, list[str]]:
        """Fetch the new version; it stays disabled when it asks for permissions not yet granted."""
        record = self.get(name)
        if record.manifest.builtin:
            raise PluginError("افزونه‌های داخلی همراه خود HaikX به‌روز می‌شوند.")
        url = record.manifest.update_url or self._state(record.name).get("source")
        if not url or not str(url).startswith("https://"):
            raise PluginError("برای این افزونه نشانی به‌روزرسانی ثبت نشده است.")
        old_granted = set(self._state(record.name).get("granted", []))
        was_enabled = self.is_enabled(record.name)
        data = await self.fetch(url)
        self._validate_remote(data, record.name)
        manifest, _caps = await self.install(data, f"{record.name}.py", source=str(url))
        new_perms = sorted(set(manifest.permissions) - old_granted)
        keep = sorted(old_granted & set(manifest.permissions))
        self._save_state(manifest.name, granted=keep)
        if not new_perms and was_enabled:
            await self.enable(manifest.name)
        return manifest, new_perms

    def health(self) -> list[dict[str, Any]]:
        rows = []
        for name, record in sorted(self.records.items()):
            rows.append({
                "name": name,
                "builtin": record.manifest.builtin,
                "enabled": self.is_enabled(name),
                "loaded": record.loaded,
                "handlers": len(record.handlers),
                "load_ms": round(record.load_time * 1000, 1),
                "failures": record.failures,
                "error": record.error,
            })
        return rows


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


_manager: PluginManager | None = None


def get_manager() -> PluginManager:
    """The process-wide manager bound to the running clients."""
    global _manager
    if _manager is None:
        import haikx

        _manager = PluginManager(
            haikx.kvdb,
            clients=[getattr(haikx, "user_client", None), getattr(haikx, "asst", None)],
            external_dir=haikx.kvdb.get_key("EXTERNAL_PLUGINS_DIR") or "external-plugins",
        )
    return _manager


def set_manager(manager: PluginManager | None) -> None:
    global _manager
    _manager = manager
