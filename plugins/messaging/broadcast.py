# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import tr
from .. import get_help

__doc__ = get_help("help_broadcast")

import asyncio
import io

from telethon.utils import get_display_name

from haikx.database.stores.base import KeyManager

from .. import HNDLR, LOGS, eor, get_string, kvdb, user_client, haikx_cmd

KeyM = KeyManager("BROADCAST", cast=list)
BlackM = KeyManager("BROADCAST_BLACKLIST", cast=list)


@haikx_cmd(
    pattern=r"addchblacklist( (.*)|$)",
    allow_sudo=False,
)
async def broadcast_blacklist_add(event):
    msgg = event.pattern_match.group(1).strip()
    chat_id = int(msgg) if msgg and msgg.lstrip("-").isdigit() else event.chat_id
    if BlackM.contains(chat_id):
        return await event.eor(tr("s_broadcast_11"), time=5)
    BlackM.add(chat_id)
    await event.eor(tr("s_broadcast_12", p0=chat_id), time=5)


@haikx_cmd(
    pattern=r"remchblacklist( (.*)|$)",
    allow_sudo=False,
)
async def broadcast_blacklist_rem(event):
    msgg = event.pattern_match.group(1).strip()
    chat_id = int(msgg) if msgg and msgg.lstrip("-").isdigit() else event.chat_id
    if not BlackM.contains(chat_id):
        return await event.eor(tr("s_broadcast_13"), time=5)
    BlackM.remove(chat_id)
    await event.eor(tr("s_broadcast_14", p0=chat_id), time=5)


@haikx_cmd(
    pattern="listchblacklist$",
    allow_sudo=False,
)
async def broadcast_blacklist_list(event):
    bl = BlackM.get()
    if not bl:
        return await event.eor(tr("s_broadcast_15"), time=5)
    msg = tr("s_broadcast_16", p0="\n".join(f"• `{c}`" for c in bl))
    await event.eor(msg)


@haikx_cmd(
    pattern="addch( (.*)|$)",
    allow_sudo=False,
)
async def broadcast_adder(event):
    msgg = event.pattern_match.group(1).strip()
    x = await event.eor(get_string("bd_1"))
    if msgg == "all":
        await x.edit(get_string("bd_2"))
        chats = [
            e.entity
            for e in await event.client.get_dialogs()
            if (e.is_group or e.is_channel)
        ]
        new = 0
        for i in chats:
            try:
                if (
                    i.broadcast
                    and (i.creator or i.admin_rights)
                    and not KeyM.contains(i.id)
                ):
                    new += 1
                    cid = f"-100{i.id}"
                    KeyM.add(int(cid))
            except Exception as Ex:
                LOGS.exception(Ex)
        await x.edit(get_string("bd_3").format(KeyM.count(), new))
        return
    if event.reply_to_msg_id:
        previous_message = await event.get_reply_message()
        raw_text = previous_message.text
        lines = raw_text.split("\n")
        length = len(lines)
        for line_number in range(1, length - 2):
            channel_id = lines[line_number][4:-1]
            if not KeyM.contains(channel_id):
                KeyM.add(channel_id)
        await x.edit(get_string("bd_4"))
        await asyncio.sleep(3)
        await event.delete()
        return
    chat_id = event.chat_id
    if chat_id == kvdb.get_key("LOG_CHANNEL"):
        return
    if KeyM.contains(chat_id):
        await x.edit(get_string("bd_6"))
    elif xx := KeyM.add(chat_id):
        await x.edit(get_string("bd_5"))
    else:
        await x.edit(get_string("sf_8"))
    await asyncio.sleep(3)
    await x.delete()


@haikx_cmd(
    pattern="remch( (.*)|$)",
    allow_sudo=False,
)
async def broadcast_remover(event):
    chat_id = event.pattern_match.group(1).strip() or event.chat_id
    x = await event.eor(get_string("com_1"))
    if chat_id == "all":
        await x.edit(get_string("bd_8"))
        kvdb.del_key("BROADCAST")
        await x.edit(tr("s_broadcast_1"))
        return
    if KeyM.contains(chat_id):
        KeyM.remove(chat_id)
        await x.edit(get_string("bd_7"))
    else:
        await x.edit(get_string("bd_9"))
    await asyncio.sleep(3)
    await x.delete()


@haikx_cmd(
    pattern="listchannels$",
)
async def list_all(event):
    x = await event.eor(get_string("com_1"))
    channels = KeyM.get()
    num = KeyM.count()
    if not channels:
        return await eor(x, tr("s_broadcast_2"), time=5)
    msg = tr("s_broadcast_17")
    for channel in channels:
        name = ""
        try:
            name = get_display_name(await event.client.get_entity(channel))
        except ValueError:
            name = ""
        msg += f"=> **{name}** [`{channel}`]\n"
    msg += tr("s_broadcast_18", p0=num)
    if len(msg) > 4096:
        MSG = msg.replace("*", "").replace("`", "")
        with io.BytesIO(str.encode(MSG)) as out_file:
            out_file.name = "channels.txt"
            await event.reply(
                tr("s_broadcast_3"),
                file=out_file,
                force_document=True,
                allow_cache=False,
            )
            await x.delete()
    else:
        await x.edit(msg)


@haikx_cmd(
    pattern="forward$",
    allow_sudo=False,
)
async def forw(event):
    if not event.is_reply:
        return await event.eor(get_string("ex_1"))
    user_client = event.client
    channels = KeyM.get()
    x = await event.eor("Sending...")
    if not channels:
        return await x.edit(tr("s_broadcast_4", p0=HNDLR))
    error_count = 0
    sent_count = 0
    previous_message = await event.get_reply_message()
    error_count = 0
    blacklist = BlackM.get() or []
    for channel in channels:
        if channel in blacklist:
            continue
        try:
            await user_client.forward_messages(channel, previous_message)
            sent_count += 1
            await x.edit(
                tr("s_broadcast_5", p0=sent_count, p1=error_count, p2=len(channels)),
            )
        except Exception:
            try:
                await user_client.send_message(
                    kvdb.get_key("LOG_CHANNEL"),
                    tr("s_broadcast_6", p0=channel),
                )
            except Exception as Em:
                LOGS.info(Em)
            error_count += 1
            await x.edit(
                tr("s_broadcast_5", p0=sent_count, p1=error_count, p2=len(channels)),
            )
    await x.edit(tr("s_broadcast_7", p0=sent_count, p1=error_count))
    if error_count > 0:
        await user_client.send_message(
            kvdb.get_key("LOG_CHANNEL"), tr("s_broadcast_8", p0=error_count)
        )


@haikx_cmd(
    pattern="broadcast( (.*)|$)",
    allow_sudo=False,
)
async def sending(event):
    x = await event.eor(get_string("com_1"))
    if not event.is_reply:
        return await x.edit(get_string("ex_1"))
    channels = KeyM.get()
    if not channels:
        return await x.edit(tr("s_broadcast_4", p0=HNDLR))
    await x.edit("Sending....")
    if event.reply_to_msg_id:
        previous_message = await event.get_reply_message()
        if previous_message.poll:
            return await x.edit(tr("s_broadcast_9", p0=HNDLR))
        if previous_message:
            error_count = 0
            sent_count = 0
            blacklist = BlackM.get() or []
            for channel in channels:
                if channel in blacklist:
                    continue
                try:
                    await user_client.send_message(channel, previous_message)
                    sent_count += 1
                    await x.edit(
                        tr("s_broadcast_5", p0=sent_count, p1=error_count, p2=len(channels)),
                    )
                except Exception as error:
                    await user_client.send_message(
                        kvdb.get_key("LOG_CHANNEL"),
                        tr("s_broadcast_10", p0=channel, p1=error),
                    )
                    error_count += 1
                    await x.edit(
                        tr("s_broadcast_5", p0=sent_count, p1=error_count, p2=len(channels)),
                    )
            await x.edit(tr("s_broadcast_7", p0=sent_count, p1=error_count))
            if error_count > 0:
                await user_client.send_message(
                    kvdb.get_key("LOG_CHANNEL"),
                    tr("s_broadcast_8", p0=error_count),
                )
