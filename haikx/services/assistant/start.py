# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import tr
from datetime import datetime

try:
    from pytz import timezone as tz
except ImportError:
    tz = None
from telethon import Button, events
from telethon.errors.rpcerrorlist import MessageDeleteForbiddenError
from telethon.utils import get_display_name

from haikx.security.access import SUDO_M, owner_and_sudos
from haikx.database.stores.base import KeyManager
from haikx.utilities.helper import inline_mention
from haikx.localization import get_string

from haikx.services.assistant import *

Owner_info_msg = kvdb.get_key("BOT_INFO_START")
custom_info = True
if Owner_info_msg is None:
    custom_info = False
    Owner_info_msg = tr("s_start_17", p0=OWNER_NAME, p1=OWNER_ID, p2=kvdb.get_key("PMBOT"))


_settings = [
    [
        Button.inline(tr("s_start_1"), data="cbs_apiset"),
        Button.inline(tr("s_start_2"), data="cbs_chatbot"),
    ],
    [
        Button.inline(tr("s_start_3"), data="cbs_alvcstm"),
        Button.inline(tr("s_start_4"), data="cbs_ppmset"),
    ],
    [
        Button.inline(tr("s_start_5"), data="cbs_otvars"),
        Button.inline(tr("s_start_6"), data="cbs_vcb"),
    ],
    [Button.inline(tr("s_start_7"), data="mainmenu")],
]

_start = [
    [
        Button.inline(tr("s_start_8"), data="lang"),
        Button.inline(tr("s_start_9"), data="setter"),
    ],
    [
        Button.inline("Sᴛᴀᴛs ✨", data="stat"),
        Button.inline("Bʀᴏᴀᴅᴄᴀsᴛ 📻", data="bcast"),
    ],
    [Button.inline("TɪᴍᴇZᴏɴᴇ 🌎", data="tz")],
]


@callback("ownerinfo")
async def own(event):
    msg = Owner_info_msg.format(
        mention=event.sender.mention, me=inline_mention(user_client.me)
    )
    if custom_info:
        msg += ""
    await event.edit(
        msg,
        buttons=[Button.inline(tr("s_start_10"), data="closeit")],
        link_preview=False,
    )


@callback("closeit")
async def closet(lol):
    try:
        await lol.delete()
    except MessageDeleteForbiddenError:
        await lol.answer(tr("s_start_11"), alert=True)


@asst_cmd(pattern="start( (.*)|$)", forwards=False, func=lambda x: not x.is_group)
async def assistant_start(event):
    args = event.pattern_match.group(1).strip()
    keym = KeyManager("BOT_USERS", cast=list)
    if not keym.contains(event.sender_id) and event.sender_id not in owner_and_sudos():
        keym.add(event.sender_id)
        kak_uiw = kvdb.get_key("OFF_START_LOG")
        if not kak_uiw or kak_uiw != True:
            msg = tr("s_start_18", p0=inline_mention(event.sender), p1=event.sender_id, p2=asst.me.username)
            buttons = [[Button.inline(tr("s_start_12"), "itkkstyo")]]
            if event.sender.username:
                buttons[0].append(
                    Button.mention(
                        "User", await event.client.get_input_entity(event.sender_id)
                    )
                )
            await event.client.send_message(
                kvdb.get_key("LOG_CHANNEL"), msg, buttons=buttons
            )
    if event.sender_id not in SUDO_M.fullsudos:
        ok = ""
        me = inline_mention(user_client.me)
        mention = inline_mention(event.sender)
        if args and args != "set":
            await get_stored_file(event, args)
        if not kvdb.get_key("STARTMSG"):
            if kvdb.get_key("PMBOT"):
                ok = tr("s_start_19")
            await event.reply(
                tr("s_start_13", p0=mention, p1=me, p2=ok),
                file=kvdb.get_key("STARTMEDIA"),
                buttons=[Button.inline("Info.", data="ownerinfo")]
                if Owner_info_msg
                else None,
            )
        else:
            await event.reply(
                kvdb.get_key("STARTMSG").format(me=me, mention=mention),
                file=kvdb.get_key("STARTMEDIA"),
                buttons=[Button.inline("Info.", data="ownerinfo")]
                if Owner_info_msg
                else None,
            )
    else:
        name = get_display_name(event.sender)
        if args == "set":
            await event.reply(
                tr("s_start_14"),
                buttons=_settings,
            )
        elif args:
            await get_stored_file(event, args)
        else:
            await event.reply(
                get_string("ast_3").format(name),
                buttons=_start,
            )


@callback("itkkstyo", owner=True)
async def ekekdhdb(e):
    text = tr("s_start_20", p0=HNDLR)
    await e.answer(text, alert=True)


@callback("mainmenu", owner=True, func=lambda x: not x.is_group)
async def assistant_stats(event):
    await event.edit(
        get_string("ast_3").format(OWNER_NAME),
        buttons=_start,
    )


@callback("stat", owner=True)
async def botstat(event):
    ok = len(kvdb.get_key("BOT_USERS") or [])
    msg = """HaikX Assistant - Stats
Total Users - {}""".format(
        ok,
    )
    await event.answer(msg, cache_time=0, alert=True)


@callback("bcast", owner=True)
async def bdcast(event):
    keym = KeyManager("BOT_USERS", cast=list)
    total = keym.count()
    await event.edit(tr("s_start_15", p0=total))
    async with event.client.conversation(OWNER_ID) as conv:
        await conv.send_message(
            tr("s_start_21"),
        )
        response = await conv.get_response()
        if response.message == "/cancel":
            return await conv.send_message(tr("ui_cancelled"))
        success = 0
        fail = 0
        await conv.send_message(tr("s_start_22", p0=total))
        start = datetime.now()
        for i in keym.get():
            try:
                await asst.send_message(int(i), response)
                success += 1
            except BaseException:
                fail += 1
        end = datetime.now()
        time_taken = (end - start).seconds
        await conv.send_message(
            tr("s_start_23", p0=time_taken, p1=total, p2=success, p3=fail),
        )


@callback("setter", owner=True)
async def setting(event):
    await event.edit(
        tr("s_start_14"),
        buttons=_settings,
    )


@callback("tz", owner=True)
async def timezone_(event):
    await event.delete()
    if tz is None:
        return await event.client.send_message(
            event.sender_id,
            tr("s_start_16", p0=HNDLR, p1=HNDLR),
        )
    pru = event.sender_id
    var = "TIMEZONE"
    name = "Timezone"
    async with event.client.conversation(pru) as conv:
        await conv.send_message(
            tr("s_start_24")
        )
        response = conv.wait_event(events.NewMessage(chats=pru))
        response = await response
        themssg = response.message.message
        if themssg == "/cancel":
            return await conv.send_message(
                tr("ui_cancelled"),
                buttons=get_back_button("mainmenu"),
            )
        try:
            tz(themssg)
            await setit(event, var, themssg)
            await conv.send_message(
                tr("s_start_25", p0=name, p1=themssg),
                buttons=get_back_button("mainmenu"),
            )
        except BaseException:
            await conv.send_message(
                tr("s_start_26"),
                buttons=get_back_button("mainmenu"),
            )
