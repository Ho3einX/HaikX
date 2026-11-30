# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import tr
from .. import get_help

__doc__ = get_help("help_fileshare")

import os

from haikx.database.stores.filestore_db import del_stored, get_stored_msg, list_all_stored_msgs
from haikx.utilities.tools import get_file_link

from .. import HNDLR, asst, get_string, in_pattern, kvdb, user_client, haikx_cmd


@haikx_cmd(pattern="store$")
async def filestoreplg(event):
    msg = await event.get_reply_message()
    if not msg:
        return await event.eor(get_string("fsh_3"), time=10)
    # allow storing both messages and media.
    filehash = await get_file_link(msg)
    link_to_file = f"https://t.me/{asst.me.username}?start={filehash}"
    await event.eor(
        get_string("fsh_2").format(link_to_file),
        link_preview=False,
    )


@haikx_cmd("delstored ?(.*)")
async def _(event):
    match = event.pattern_match.group(1)
    if not match:
        return await event.eor(tr("s_fileshare_2"), time=5)
    match = match.split("?start=")
    botusername = match[0].split("/")[-1]
    if botusername != asst.me.username:
        return await event.eor(
            tr("s_fileshare_3"), time=5
        )
    msg_id = get_stored_msg(match[1])
    if not msg_id:
        return await event.eor(
            tr("s_fileshare_4"), time=5
        )
    del_stored(match[1])
    await user_client.delete_messages(kvdb.get_key("LOG_CHANNEL"), int(msg_id))
    await event.eor(tr("s_fileshare_5"))


@haikx_cmd("liststored$")
async def liststored(event):
    files = list_all_stored_msgs()
    if not files:
        return await event.eor(get_string("fsh_4"), time=5)
    msg = tr("s_fileshare_6")
    for c, i in enumerate(files, start=1):
        msg += tr("s_fileshare_7", p0=c, p1=asst.me.username, p2=i)
    if len(msg) > 4095:
        with open("liststored.txt", "w") as f:
            f.write(msg.replace("**", "").replace("`", ""))
        await event.reply(get_string("fsh_1"), file="liststored.txt")
        os.remove("liststored.txt")
        return
    await event.eor(msg, link_preview=False)


@in_pattern("filestore", owner=True)
async def file_short(event):
    all_ = list_all_stored_msgs()
    res = []
    if all_:
        LOG_CHA = kvdb.get_key("LOG_CHANNEL")
        for msg in all_[:50]:
            m_id = get_stored_msg(msg)
            if not m_id:
                continue
            message = await asst.get_messages(LOG_CHA, ids=m_id)
            if not message:
                continue
            if message.media:
                res.append(await event.builder.document(title=msg, file=message.media))
            elif message.text:
                res.append(
                    await event.builder.article(title=message.text, text=message.text)
                )
    if not res:
        title = tr("s_fileshare_8")
        text = tr("s_fileshare_9", p0=title, p1=HNDLR)
        return await event.answer([await event.builder.article(title=title, text=text)])
    await event.answer(res, switch_pm=tr("s_fileshare_1"), switch_pm_param="start")
