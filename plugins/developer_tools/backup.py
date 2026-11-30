# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

import json

from haikx.core.exceptions import HaikXError
from haikx.core.settings import get_settings
from haikx.database.backup import read_backup, restore_data, validate_backup, write_backup
from haikx.localization import get_help, tr
from haikx.security.confirm import confirmed_or_warn, split_confirmation

from .. import HNDLR, haikx_cmd, kvdb

__doc__ = get_help("backup")

SCOPES = ("all", "account", "plugins")


@haikx_cmd(pattern="backup( (.*)|$)", owner_only=True)
async def backup_cmd(event):
    args, _ = split_confirmation(event.pattern_match.group(1) or "")
    words = args.split()
    scope = next((w for w in words if w in SCOPES), "all")
    secrets = "secrets" in words
    if secrets and not await confirmed_or_warn(event, tr("bk_secrets_warning"), f"{HNDLR}backup {scope} secrets --yes"):
        return
    path = write_backup(kvdb, get_settings().backup_dir, include_secrets=secrets, scope=scope)
    doc = read_backup(path)
    caption = tr("bk_done", p0=len(doc["payload"]["keys"]), p1=len(doc["skipped_secret_keys"]), p2=scope)
    await event.client.send_file("me", str(path), caption=caption, force_document=True)
    await event.eor(tr("bk_sent"))


@haikx_cmd(pattern="restore( (.*)|$)", owner_only=True)
async def restore_cmd(event):
    reply = await event.get_reply_message()
    if not (reply and reply.file and (reply.file.name or "").endswith(".json")):
        return await event.eor(tr("bk_restore_usage", p0=HNDLR))
    args, _ = split_confirmation(event.pattern_match.group(1) or "")
    wipe = "wipe" in args.split()
    raw = await reply.download_media(file=bytes)
    try:
        doc = json.loads(raw.decode("utf-8"))
        validate_backup(doc)
    except (ValueError, KeyError, HaikXError) as exc:
        return await event.eor(tr("bk_invalid", p0=exc))
    what = tr("bk_restore_what", p0=len(doc["payload"]["keys"])) + (" " + tr("bk_wipe_what") if wipe else "")
    if not await confirmed_or_warn(event, what, f"{HNDLR}restore{' wipe' if wipe else ''} --yes"):
        return
    count = restore_data(kvdb, doc, confirm=True, wipe=wipe)
    await event.eor(tr("bk_restored", p0=count))
