# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import get_help

__doc__ = get_help("mute")
from haikx.localization import tr
from telethon import events
from telethon.utils import get_display_name

from haikx.database.stores.mute_db import is_muted, mute, unmute
from haikx.utilities.admins import ban_time

from .. import asst, eod, get_string, inline_mention, user_client, haikx_cmd


@user_client.on(events.NewMessage(incoming=True))
async def watcher(event):
    if is_muted(event.chat_id, event.sender_id):
        await event.delete()
    if event.via_bot and is_muted(event.chat_id, event.via_bot_id):
        await event.delete()


@haikx_cmd(
    pattern="dmute( (.*)|$)",
)
async def startmute(event):
    xx = await event.eor(tr("s_mute_4"))
    if input_ := event.pattern_match.group(1).strip():
        try:
            userid = await event.client.parse_id(input_)
        except Exception as x:
            return await xx.edit(str(x))
    elif event.reply_to_msg_id:
        reply = await event.get_reply_message()
        userid = reply.sender_id
        if reply.out or userid in [user_client.me.id, asst.me.id]:
            return await xx.eor(tr("s_mute_5"))
    elif event.is_private:
        userid = event.chat_id
    else:
        return await xx.eor(tr("s_mute_6"), time=5)
    chat = await event.get_chat()
    if "admin_rights" in vars(chat) and vars(chat)["admin_rights"] is not None:
        if not chat.admin_rights.delete_messages:
            return await xx.eor(tr("s_mute_7"), time=5)
    elif "creator" not in vars(chat) and not event.is_private:
        return await xx.eor(tr("s_mute_7"), time=5)
    if is_muted(event.chat_id, userid):
        return await xx.eor(tr("s_mute_8"), time=5)
    mute(event.chat_id, userid)
    await xx.eor(tr("s_mute_9"), time=3)


@haikx_cmd(
    pattern="undmute( (.*)|$)",
)
async def endmute(event):
    xx = await event.eor(tr("s_mute_10"))
    if input_ := event.pattern_match.group(1).strip():
        try:
            userid = await event.client.parse_id(input_)
        except Exception as x:
            return await xx.edit(str(x))
    elif event.reply_to_msg_id:
        userid = (await event.get_reply_message()).sender_id
    elif event.is_private:
        userid = event.chat_id
    else:
        return await xx.eor(tr("s_mute_6"), time=5)
    if not is_muted(event.chat_id, userid):
        return await xx.eor(tr("s_mute_11"), time=3)
    unmute(event.chat_id, userid)
    await xx.eor(tr("s_mute_12"), time=3)


@haikx_cmd(
    pattern="tmute",
    groups_only=True,
    manager=True,
)
async def _(e):
    xx = await e.eor(tr("s_mute_4"))
    huh = e.text.split()
    try:
        tme = huh[1]
    except IndexError:
        return await xx.eor(tr("s_mute_13"), time=5)
    try:
        input_ = huh[2]
    except IndexError:
        input_ = ""
    chat = await e.get_chat()
    if e.reply_to_msg_id:
        reply = await e.get_reply_message()
        userid = reply.sender_id
        name = (await reply.get_sender()).first_name
    elif input_:
        userid = await e.client.parse_id(input_)
        name = (await e.client.get_entity(userid)).first_name
    else:
        return await xx.eor(get_string("tban_1"), time=3)
    if userid == user_client.uid:
        return await xx.eor(tr("s_mute_14"), time=3)
    try:
        bun = ban_time(tme)
        await e.client.edit_permissions(
            chat.id,
            userid,
            until_date=bun,
            send_messages=False,
        )
        await eod(
            xx,
            tr("s_mute_1", p0=name, p1=userid, p2=chat.title, p3=tme),
            time=5,
        )
    except BaseException as m:
        await xx.eor(f"`{m}`", time=5)


@haikx_cmd(
    pattern="unmute( (.*)|$)",
    admins_only=True,
    manager=True,
)
async def _(e):
    xx = await e.eor(tr("s_mute_10"))
    input = e.pattern_match.group(1).strip()
    chat = await e.get_chat()
    if e.reply_to_msg_id:
        reply = await e.get_reply_message()
        userid = reply.sender_id
        name = (await reply.get_sender()).first_name
    elif input:
        userid = await e.client.parse_id(input)
        name = (await e.client.get_entity(userid)).first_name
    else:
        return await xx.eor(get_string("tban_1"), time=3)
    try:
        await e.client.edit_permissions(
            chat.id,
            userid,
            until_date=None,
            send_messages=True,
        )
        await eod(
            xx,
            tr("s_mute_2", p0=name, p1=userid, p2=chat.title),
            time=5,
        )
    except BaseException as m:
        await xx.eor(f"`{m}`", time=5)


@haikx_cmd(
    pattern="mute( (.*)|$)", admins_only=True, manager=True, require="ban_users"
)
async def _(e):
    xx = await e.eor(tr("s_mute_4"))
    input = e.pattern_match.group(1).strip()
    chat = await e.get_chat()
    if e.reply_to_msg_id:
        userid = (await e.get_reply_message()).sender_id
        name = get_display_name(await e.client.get_entity(userid))
    elif input:
        try:
            userid = await e.client.parse_id(input)
            name = inline_mention(await e.client.get_entity(userid))
        except Exception as x:
            return await xx.edit(str(x))
    else:
        return await xx.eor(get_string("tban_1"), time=3)
    if userid == user_client.uid:
        return await xx.eor(tr("s_mute_14"), time=3)
    try:
        await e.client.edit_permissions(
            chat.id,
            userid,
            until_date=None,
            send_messages=False,
        )
        await eod(
            xx,
            tr("s_mute_3", p0=name, p1=chat.title),
        )
    except BaseException as m:
        await xx.eor(f"`{m}`", time=5)
