# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import tr
from telethon import events

from haikx.services.assistant.manager import *


@asst.on(events.ChatAction(func=lambda x: x.user_added))
async def dueha(e):
    user = await e.get_user()
    if not user.is_self:
        return
    sm = kvdb.get_key("ON_MNGR_ADD")
    if sm == "OFF":
        return
    if not sm:
        sm = tr("s_on_adds_1")
    await e.reply(sm, link_preview=False)
