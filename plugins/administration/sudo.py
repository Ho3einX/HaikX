# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import tr
from haikx.localization import get_help

__doc__ = get_help("sudo")

from telethon.tl.types import User

from haikx.security.access import sudoers

from .. import get_string, inline_mention, kvdb, user_client, haikx_cmd


@haikx_cmd(pattern="addsudo( (.*)|$)", fullsudo=True)
async def _(ult):
    inputs = ult.pattern_match.group(1).strip()
    if ult.reply_to_msg_id:
        replied_to = await ult.get_reply_message()
        id = replied_to.sender_id
        name = await replied_to.get_sender()
    elif inputs:
        try:
            id = await ult.client.parse_id(inputs)
        except ValueError:
            try:
                id = int(inputs)
            except ValueError:
                id = inputs
        try:
            name = await ult.client.get_entity(int(id))
        except BaseException:
            name = None
    elif ult.is_private:
        id = ult.chat_id
        name = await ult.get_chat()
    else:
        return await ult.eor(get_string("sudo_1"), time=5)
    if name and isinstance(name, User) and (name.bot or name.verified):
        return await ult.eor(get_string("sudo_4"))
    name = inline_mention(name) if name else f"`{id}`"
    if id == user_client.uid:
        mmm = get_string("sudo_2")
    elif id in sudoers():
        mmm = tr("s_sudo_2", p0=name)
    else:
        kvdb.set_key("SUDO", "True")
        key = sudoers()
        key.append(id)
        kvdb.set_key("SUDOS", key)
        mmm = tr("s_sudo_3", p0=name)
    await ult.eor(mmm, time=5)


@haikx_cmd(pattern="delsudo( (.*)|$)", fullsudo=True)
async def _(ult):
    inputs = ult.pattern_match.group(1).strip()
    if ult.reply_to_msg_id:
        replied_to = await ult.get_reply_message()
        id = replied_to.sender_id
        name = await replied_to.get_sender()
    elif inputs:
        try:
            id = await ult.client.parse_id(inputs)
        except ValueError:
            try:
                id = int(inputs)
            except ValueError:
                id = inputs
        try:
            name = await ult.client.get_entity(int(id))
        except BaseException:
            name = None
    elif ult.is_private:
        id = ult.chat_id
        name = await ult.get_chat()
    else:
        return await ult.eor(get_string("sudo_1"), time=5)
    name = inline_mention(name) if name else f"`{id}`"
    if id not in sudoers():
        mmm = tr("s_sudo_4", p0=name)
    else:
        key = sudoers()
        key.remove(id)
        kvdb.set_key("SUDOS", key)
        mmm = tr("s_sudo_5", p0=name)
    await ult.eor(mmm, time=5)


@haikx_cmd(
    pattern="listsudo$",
)
async def _(ult):
    sudos = sudoers()
    if not sudos:
        return await ult.eor(get_string("sudo_3"), time=5)
    msg = ""
    for i in sudos:
        try:
            name = await ult.client.get_entity(int(i))
        except BaseException:
            name = None
        if name:
            msg += f"• {inline_mention(name)} ( `{i}` )\n"
        else:
            msg += tr("s_sudo_6", p0=i)
    m = kvdb.get_key("SUDO") or True
    if not m:
        m = "[False](https://github.com/Ho3einX/HaikX/tree/main/documentation)"
    return await ult.eor(
        tr("s_sudo_1", p0=m, p1=msg), link_preview=False
    )
