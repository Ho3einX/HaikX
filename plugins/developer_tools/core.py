# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Short forms of the plugin manager commands, kept for users of the original command names.

Every path goes through haikx.extensions.manager, so a third-party plugin is
never imported before its manifest, permissions and checksum are checked.
"""

from haikx.extensions.manager import PluginError, get_manager
from haikx.localization import get_help, tr
from haikx.security.confirm import confirmed_or_warn

from .. import HNDLR, get_string, haikx_cmd
from .pluginmanager import _install, _install_report

__doc__ = get_help("core")


def _manager():
    manager = get_manager()
    if not manager.records:
        manager.discover()
    return manager


@haikx_cmd(pattern="install( (.*)|$)", owner_only=True)
async def install(event):
    try:
        await _install(event, _manager(), (event.pattern_match.group(1) or "").split())
    except PluginError as exc:
        await event.eor(tr("pmgr_failed", p0=exc))


@haikx_cmd(pattern="getaddons( (.*)|$)", owner_only=True)
async def get_addon(event):
    url = (event.pattern_match.group(1) or "").strip()
    if not url.startswith("https://") or not url.split("?")[0].endswith(".py"):
        return await event.eor(get_string("gas_1"), time=10)
    msg = await event.eor(tr("pmgr_downloading"))
    try:
        manifest, caps = await _manager().install_from_url(url)
    except PluginError as exc:
        return await msg.edit(tr("pmgr_failed", p0=exc))
    await msg.edit(_install_report(manifest, caps))


@haikx_cmd(pattern=r"load( (.*)|$)", owner_only=True)
async def load(event):
    name = (event.pattern_match.group(1) or "").strip()
    if not name:
        return await event.eor(get_string("core_16"))
    try:
        await _manager().load(name, force=True)
    except PluginError as exc:
        return await event.eor(tr("pmgr_failed", p0=exc))
    await event.eor(tr("pmgr_loaded", p0=name), time=3)


@haikx_cmd(pattern=r"unload( (.*)|$)", owner_only=True)
async def unload(event):
    name = (event.pattern_match.group(1) or "").strip()
    if not name:
        return await event.eor(get_string("core_9"))
    try:
        await _manager().unload(name)
    except PluginError as exc:
        return await event.eor(tr("pmgr_failed", p0=exc))
    await event.eor(tr("s_core_3", p0=name), time=3)


@haikx_cmd(pattern=r"uninstall( (.*)|$)", owner_only=True)
async def uninstall(event):
    from haikx.security.confirm import split_confirmation

    name, _ = split_confirmation((event.pattern_match.group(1) or "").strip())
    if not name:
        return await event.eor(get_string("core_13"))
    if not await confirmed_or_warn(event, tr("sec_what_uninstall", p0=name), f"{HNDLR}uninstall {name} --yes"):
        return
    try:
        await _manager().remove(name)
    except PluginError as exc:
        return await event.eor(tr("pmgr_failed", p0=exc))
    await event.eor(tr("s_core_5", p0=name), time=3)
