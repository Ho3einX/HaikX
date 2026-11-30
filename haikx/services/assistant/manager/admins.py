# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import tr
import re

from telethon.errors.rpcerrorlist import UserNotParticipantError

from haikx import _runtime_cache

from haikx.services.assistant.manager import *


@haikx_cmd(pattern="d(kick|ban)", manager=True, require="ban_users")
async def dowj(e):
    replied = await e.get_reply_message()
    if replied:
        user = replied.sender_id
    else:
        return await e.eor(tr("s_admins_7"))
    try:
        await replied.delete()
        if e.pattern_match.group(1).strip() == "kick":
            await e.client.kick_participant(e.chat_id, user)
            te = "Kicked"
        else:
            await e.client.edit_permissions(e.chat_id, user, view_messages=False)
            te = "Banned"
        await e.eor(tr("s_admins_8", p0=te))
    except Exception as E:
        await e.eor(str(E))


@callback(re.compile("cc_(.*)"), func=_runtime_cache.get("admin_callback"))
async def callback_(event):
    data = event.data_match.group(1).decode("utf-8")
    if data not in _runtime_cache.get("admin_callback", {}):
        return
    try:
        perm = await event.client.get_permissions(event.chat_id, event.sender_id)
    except UserNotParticipantError:
        return await event.answer(tr("s_admins_1"), alert=True)
    if not perm.is_admin:
        return await event.answer(tr("s_admins_2"), alert=True)
    _runtime_cache["admin_callback"].update({data: (event.sender, perm)})
    await event.answer(tr("s_admins_3"))
    await event.delete()
