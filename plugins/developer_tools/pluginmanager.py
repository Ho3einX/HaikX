# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from io import BytesIO

from haikx.extensions.docs import CATEGORY_NAMES, render
from haikx.extensions.manager import PluginError, get_manager
from haikx.extensions.manifest import PERMISSIONS
from haikx.localization import get_help, tr

from .. import HNDLR, haikx_cmd

__doc__ = get_help("pluginmanager")

CONFIRM_WORDS = ("--yes", "تایید", "تأیید")


def _status(manager, name: str) -> str:
    record = manager.records[name]
    if record.loaded:
        return tr("pmgr_state_loaded")
    if record.error:
        return tr("pmgr_state_error")
    if manager.is_enabled(name):
        return tr("pmgr_state_enabled")
    return tr("pmgr_state_disabled")


def _list_text(manager) -> str:
    manager.discover()
    groups: dict[str, list[str]] = {}
    for name, record in sorted(manager.records.items()):
        groups.setdefault(record.manifest.category, []).append(f"  `{name}` {record.manifest.version}  {_status(manager, name)}")
    lines = [tr("pmgr_list_title", p0=len(manager.records))]
    for category in sorted(groups):
        lines.append(f"\n**{CATEGORY_NAMES.get(category, category)}**")
        lines.extend(groups[category])
    if manager.discovery_errors:
        lines.append("\n" + tr("pmgr_discovery_errors"))
        lines.extend(f"  `{k}`: {v}" for k, v in manager.discovery_errors.items())
    return "\n".join(lines)


def _info_text(manager, name: str) -> str:
    record = manager.get(name)
    m = record.manifest
    perms = manager.granted(m.name) if not m.builtin else []
    lines = [
        tr("pmgr_info_title", p0=m.name, p1=m.version),
        tr("pmgr_info_category", p0=CATEGORY_NAMES.get(m.category, m.category)),
        tr("pmgr_info_kind", p0=tr("pmgr_builtin") if m.builtin else tr("pmgr_external")),
        tr("pmgr_info_state", p0=_status(manager, m.name)),
        tr("pmgr_info_handlers", p0=len(record.handlers)),
    ]
    if m.description:
        lines.append(m.description)
    if m.dependencies or m.requires:
        lines.append(tr("pmgr_info_deps", p0="، ".join(m.dependencies + m.requires)))
    if not m.builtin:
        lines.append(tr("pmgr_info_perms", p0="، ".join(m.permissions) or "-", p1="، ".join(perms) or "-"))
    problems = manager.check(m.name) if not record.loaded else []
    if problems:
        lines.append(tr("pmgr_info_problems") + "\n" + "\n".join(f"- {p}" for p in problems))
    if record.error:
        lines.append(tr("pmgr_info_error", p0=record.error))
    return "\n".join(lines)


def _install_report(manifest, caps) -> str:
    lines = [tr("pmgr_installed", p0=manifest.name, p1=manifest.version)]
    if manifest.permissions:
        lines.append(tr("pmgr_perms_requested"))
        lines.extend(f"- `{p}`: {PERMISSIONS[p]}" for p in manifest.permissions)
    undeclared = sorted(set(caps) - set(manifest.permissions))
    if undeclared:
        lines.append(tr("pmgr_perms_undeclared", p0="، ".join(undeclared)))
    lines.append(tr("pmgr_approve_hint", p0=HNDLR, p1=manifest.name))
    return "\n".join(lines)


@haikx_cmd(pattern="plugins$", owner_only=True)
async def list_plugins(event):
    await event.eor(_list_text(get_manager()))


@haikx_cmd(pattern="plugin(?: (.*)|$)", owner_only=True)
async def plugin_command(event):
    manager = get_manager()
    if not manager.records:
        manager.discover()
    args = (event.pattern_match.group(1) or "").split()
    if not args:
        return await event.eor(tr("pmgr_usage", i=HNDLR))
    action, rest = args[0].lower(), args[1:]
    try:
        await _dispatch(event, manager, action, rest)
    except PluginError as exc:
        await event.eor(tr("pmgr_failed", p0=exc))


async def _dispatch(event, manager, action: str, rest: list[str]) -> None:
    name = rest[0] if rest else None
    needs_name = {"info", "enable", "disable", "load", "unload", "reload", "approve", "revoke", "remove", "config", "doc", "update"}
    if action in needs_name and not name:
        await event.eor(tr("pmgr_need_name"))
        return
    if action == "list":
        await event.eor(_list_text(manager))
    elif action == "info":
        await event.eor(_info_text(manager, name))
    elif action == "enable":
        await manager.enable(name)
        await event.eor(tr("pmgr_enabled", p0=name))
    elif action == "disable":
        await manager.disable(name)
        await event.eor(tr("pmgr_disabled", p0=name))
    elif action == "load":
        await manager.load(name, force=True)
        await event.eor(tr("pmgr_loaded", p0=name))
    elif action == "unload":
        await manager.unload(name)
        await event.eor(tr("pmgr_unloaded", p0=name))
    elif action == "reload":
        await manager.reload(name)
        await event.eor(tr("pmgr_reloaded", p0=name))
    elif action == "install":
        await _install(event, manager, rest)
    elif action == "approve":
        record = await manager.approve(name)
        await event.eor(tr("pmgr_approved", p0=record.name, p1="، ".join(record.manifest.permissions) or "-"))
    elif action == "revoke":
        perms = rest[1:] or manager.granted(name)
        left = await manager.revoke(name, perms)
        await event.eor(tr("pmgr_revoked", p0=name, p1="، ".join(left) or "-"))
    elif action == "remove":
        if not any(w in rest for w in CONFIRM_WORDS):
            await event.eor(tr("pmgr_remove_confirm", p0=name, p1=HNDLR))
            return
        await manager.remove(name, purge_data="purge" in rest)
        await event.eor(tr("pmgr_removed", p0=name))
    elif action == "config":
        await _config(event, manager, name, rest[1:])
    elif action == "doc":
        record = manager.get(name)
        with BytesIO(render(record.manifest, HNDLR).encode("utf-8")) as fh:
            fh.name = f"{record.name}.md"
            await event.client.send_file(event.chat_id, fh, caption=tr("pmgr_doc_caption", p0=record.name))
    elif action == "updates":
        await _updates(event, manager)
    elif action == "update":
        manifest, new_perms = await manager.update(name)
        if new_perms:
            await event.eor(tr("pmgr_update_needs_approval", p0=manifest.name, p1=manifest.version, p2="، ".join(new_perms), p3=HNDLR))
        else:
            await event.eor(tr("pmgr_updated", p0=manifest.name, p1=manifest.version))
    elif action == "health":
        rows = manager.health()
        bad = [r for r in rows if r["error"] or r["failures"]]
        loaded = sum(r["loaded"] for r in rows)
        lines = [tr("pmgr_health", p0=loaded, p1=len(rows))]
        lines += [f"- `{r['name']}`: {r['error'] or tr('pmgr_failures', p0=r['failures'])}" for r in bad]
        await event.eor("\n".join(lines))
    else:
        await event.eor(tr("pmgr_usage", i=HNDLR))


async def _install(event, manager, rest: list[str]) -> None:
    if rest and rest[0].startswith("https://"):
        msg = await event.eor(tr("pmgr_downloading"))
        manifest, caps = await manager.install_from_url(rest[0])
        await msg.edit(_install_report(manifest, caps))
        return
    reply = await event.get_reply_message()
    if not (reply and reply.file and reply.file.name and reply.file.name.endswith(".py")):
        await event.eor(tr("pmgr_install_usage", p0=HNDLR))
        return
    data = await reply.download_media(file=bytes)
    manifest, caps = await manager.install(data, reply.file.name, source="telegram")
    await event.eor(_install_report(manifest, caps))


async def _config(event, manager, name: str, rest: list[str]) -> None:
    record = manager.get(name)
    if not rest:
        values = manager.get_config(record.name)
        if not values:
            await event.eor(tr("pmgr_no_config", p0=record.name))
            return
        lines = [tr("pmgr_config_title", p0=record.name)]
        for key, value in values.items():
            desc = record.manifest.config[key].get("description", "")
            lines.append(f"`{key}` = `{value}`  {desc}")
        await event.eor("\n".join(lines))
    elif len(rest) == 1:
        await event.eor(f"`{rest[0]}` = `{manager.get_config(record.name, rest[0])}`")
    else:
        value = manager.set_config(record.name, rest[0], " ".join(rest[1:]))
        await event.eor(tr("pmgr_config_set", p0=rest[0], p1=value))


async def _updates(event, manager) -> None:
    msg = await event.eor(tr("pmgr_checking_updates"))
    results = await manager.check_updates()
    if not results:
        await msg.edit(tr("pmgr_no_external"))
        return
    lines = [tr("pmgr_updates_title")]
    for name, info in results.items():
        status = info["status"]
        if status == "available":
            lines.append(tr("pmgr_update_available", p0=name, p1=info["current"], p2=info["version"]))
        elif status == "changed":
            lines.append(tr("pmgr_update_changed", p0=name))
        elif status == "current":
            lines.append(tr("pmgr_update_current", p0=name))
        else:
            lines.append(tr("pmgr_update_error", p0=name, p1=info.get("detail", "")))
    await msg.edit("\n".join(lines))
