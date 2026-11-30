# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import get_help

__doc__ = get_help("pmpermit")

from haikx.localization import tr
import asyncio
import re
from os import remove

from haikx.database.stores import DEVLIST

try:
    from tabulate import tabulate
except ImportError:
    tabulate = None
from telethon import events
from telethon.errors import MessageNotModifiedError
from telethon.tl.functions.contacts import BlockRequest, GetBlockedRequest, UnblockRequest
from telethon.tl.functions.messages import ReportSpamRequest
from telethon.utils import get_display_name, resolve_bot_file_id

from haikx.database.stores.base import KeyManager

from .. import *

# ========================= CONSTANTS =============================

COUNT_PM = {}
LASTMSG = {}
WARN_MSGS = {}
U_WARNS = {}
if isinstance(kvdb.get_key("PMPERMIT"), (int, str)):
    value = [kvdb.get_key("PMPERMIT")]
    kvdb.set_key("PMPERMIT", value)
keym = KeyManager("PMPERMIT", cast=list)
Logm = KeyManager("LOGUSERS", cast=list)
PMPIC = kvdb.get_key("PMPIC")
LOG_CHANNEL = kvdb.get_key("LOG_CHANNEL")
UND = get_string("pmperm_1")
UNS = get_string("pmperm_2")
NO_REPLY = get_string("pmperm_3")

UNAPPROVED_MSG = tr("s_pmpermit_47")
if kvdb.get_key("PM_TEXT"):
    UNAPPROVED_MSG = (
        tr("s_pmpermit_48", p0=kvdb.get_key("PM_TEXT"))
    )
# 1
WARNS = kvdb.get_key("PMWARNS") or 4
PMCMDS = [
    f"{HNDLR}a",
    f"{HNDLR}approve",
    f"{HNDLR}da",
    f"{HNDLR}disapprove",
    f"{HNDLR}block",
    f"{HNDLR}unblock",
]

_not_approved = {}
_to_delete = {}

my_bot = asst.me.username if asst.me else None


def update_pm(userid, message, warns_given):
    try:
        WARN_MSGS.update({userid: message})
    except KeyError:
        pass
    try:
        U_WARNS.update({userid: warns_given})
    except KeyError:
        pass


async def delete_pm_warn_msgs(chat: int):
    try:
        await _to_delete[chat].delete()
    except KeyError:
        pass


# =================================================================


if kvdb.get_key("PMLOG"):

    @haikx_cmd(
        pattern="logpm$",
    )
    async def _(e):
        if not e.is_private:
            return await e.eor(tr("s_pmpermit_33"), time=3)
        if not Logm.contains(e.chat_id):
            return await e.eor(tr("s_pmpermit_34"), time=3)

        Logm.remove(e.chat_id)
        return await e.eor(tr("s_pmpermit_35"), time=3)

    @haikx_cmd(
        pattern="nologpm$",
    )
    async def _(e):
        if not e.is_private:
            return await e.eor(tr("s_pmpermit_33"), time=3)
        if Logm.contains(e.chat_id):
            return await e.eor(tr("s_pmpermit_34"), time=3)

        Logm.add(e.chat_id)
        return await e.eor(tr("s_pmpermit_36"), time=3)

    @user_client.on(
        events.NewMessage(
            incoming=True,
            func=lambda e: e.is_private,
        ),
    )
    async def permitpm(event):
        user = await event.get_sender()
        if user.bot or user.is_self or user.verified or Logm.contains(user.id):
            return
        await event.forward_to(kvdb.get_key("PMLOGGROUP") or LOG_CHANNEL)


@haikx_cmd(pattern="pmpermit( (.*)|$)", fullsudo=True)
async def toggle_pmpermit(e):
    arg = e.pattern_match.group(1).strip().lower()
    if arg in ("on", "enable", "1"):
        kvdb.set_key("PMSETTING", True)
        await e.eor(tr("s_pmpermit_37"), time=5)
    elif arg in ("off", "disable", "0"):
        kvdb.del_key("PMSETTING")
        await e.eor(tr("s_pmpermit_38"), time=5)
    else:
        status = "enabled" if kvdb.get_key("PMSETTING") else "disabled"
        await e.eor(
            tr("s_pmpermit_39", p0=status, p1=HNDLR),
            time=8,
        )


@user_client.on(
    events.NewMessage(
        outgoing=True,
        func=lambda e: e.is_private and e.out and bool(e.text) and not e.text.startswith(HNDLR),
    ),
)
async def autoappr(e):
    if not kvdb.get_key("PMSETTING") or not kvdb.get_key("AUTOAPPROVE"):
        return
    miss = await e.get_chat()
    if miss.bot or miss.is_self or miss.verified or miss.id in DEVLIST:
        return
    if keym.contains(miss.id):
        return
    keym.add(miss.id)
    await delete_pm_warn_msgs(miss.id)
    try:
        await user_client.edit_folder(miss.id, folder=0)
    except BaseException:
        pass
    _log_ch = kvdb.get_key("LOG_CHANNEL")
    if not _log_ch:
        return
    try:
        await asst.edit_message(
            _log_ch,
            _not_approved[miss.id],
            f"#AutoApproved : <b>OutGoing Message.\nUser : {inline_mention(miss, html=True)}</b> [<code>{miss.id}</code>]",
            parse_mode="html",
        )
    except KeyError:
        await asst.send_message(
            _log_ch,
            tr("s_pmpermit_1", p0=inline_mention(miss, html=True), p1=miss.id),
            parse_mode="html",
        )
    except MessageNotModifiedError:
        pass


@user_client.on(
    events.NewMessage(
        incoming=True,
        func=lambda e: e.is_private
        and e.sender_id not in DEVLIST
        and not e.out
        and e.sender is not None
        and not e.sender.bot
        and not e.sender.is_self
        and not e.sender.verified,
    )
)
async def permitpm(event):
    if not kvdb.get_key("PMSETTING"):
        return
    inline_pm = (Redis("INLINE_PM") and my_bot) or False
    user = event.sender
    if user is None:
        return
    cur_text = event.text or ""
    if not keym.contains(user.id) and cur_text != UND:
        if Redis("MOVE_ARCHIVE"):
            try:
                await user_client.edit_folder(user.id, folder=1)
            except BaseException as er:
                LOGS.info(er)
        if event.media and not kvdb.get_key("DISABLE_PMDEL"):
            await event.delete()
        name = user.first_name
        fullname = get_display_name(user)
        username = f"@{user.username}" if user.username else str(user.id)
        mention = inline_mention(user)
        count = keym.count()
        _log_ch = kvdb.get_key("LOG_CHANNEL")
        try:
            wrn = COUNT_PM[user.id] + 1
            if _log_ch:
                await asst.edit_message(
                    _log_ch,
                    _not_approved[user.id],
                    f"Incoming PM from **{mention}** [`{user.id}`] with **{wrn}/{WARNS}** warning!",
                    buttons=[
                        Button.inline(tr("s_pmpermit_2"), data=f"approve_{user.id}"),
                        Button.inline(tr("s_pmpermit_3"), data=f"block_{user.id}"),
                    ],
                )
        except KeyError:
            if _log_ch:
                _not_approved[user.id] = await asst.send_message(
                    _log_ch,
                    tr("s_pmpermit_4", p0=mention, p1=user.id, p2=WARNS),
                    buttons=[
                        Button.inline(tr("s_pmpermit_2"), data=f"approve_{user.id}"),
                        Button.inline(tr("s_pmpermit_3"), data=f"block_{user.id}"),
                    ],
                )
            wrn = 1
        except MessageNotModifiedError:
            wrn = 1

        async def _send_warn_msg():
            message_ = UNAPPROVED_MSG.format(
                ON=OWNER_NAME,
                warn=wrn,
                twarn=WARNS,
                UND=UND,
                name=name,
                fullname=fullname,
                username=username,
                count=count,
                mention=mention,
            )
            update_pm(user.id, message_, wrn)
            if inline_pm:
                try:
                    results = await user_client.inline_query(my_bot, f"ip_{user.id}")
                    _to_delete[user.id] = await results[0].click(
                        user.id, reply_to=event.id, hide_via=True
                    )
                except Exception as ex:
                    LOGS.info(str(ex))
            elif PMPIC:
                _to_delete[user.id] = await user_client.send_file(
                    user.id, PMPIC, caption=message_
                )
            else:
                _to_delete[user.id] = await user_client.send_message(user.id, message_)

        prevmsg = LASTMSG.get(user.id)
        if prevmsg is not None:
            if cur_text != prevmsg:
                if "PMSecurity" in cur_text:
                    return
                await delete_pm_warn_msgs(user.id)
                await _send_warn_msg()
            else:
                await delete_pm_warn_msgs(user.id)
                await _send_warn_msg()
        else:
            await delete_pm_warn_msgs(user.id)
            await _send_warn_msg()

        LASTMSG[user.id] = cur_text
        COUNT_PM[user.id] = COUNT_PM.get(user.id, 0) + 1
        if COUNT_PM[user.id] >= WARNS:
            await delete_pm_warn_msgs(user.id)
            _to_delete[user.id] = await event.respond(UNS)
            COUNT_PM.pop(user.id, None)
            LASTMSG.pop(user.id, None)
            await user_client(BlockRequest(user.id))
            await user_client(ReportSpamRequest(peer=user.id))
            if _log_ch:
                await asst.edit_message(
                    _log_ch,
                    _not_approved[user.id],
                    f"**{mention}** [`{user.id}`] was Blocked for spamming.",
                )


@haikx_cmd(pattern="(start|stop|clear)archive$", fullsudo=True)
async def _(e):
    x = e.pattern_match.group(1).strip()
    if x == "start":
        kvdb.set_key("MOVE_ARCHIVE", "True")
        await e.eor(tr("s_pmpermit_40"), time=5)
    elif x == "stop":
        kvdb.set_key("MOVE_ARCHIVE", "False")
        await e.eor(tr("s_pmpermit_41"), time=5)
    elif x == "clear":
        try:
            await e.client.edit_folder(unpack=1)
            await e.eor(tr("s_pmpermit_42"), time=5)
        except Exception as mm:
            await e.eor(str(mm), time=5)


@haikx_cmd(pattern="(a|approve)(?: |$)", fullsudo=True)
async def approvepm(apprvpm):
    if apprvpm.reply_to_msg_id:
        user = (await apprvpm.get_reply_message()).sender
    elif apprvpm.is_private:
        user = await apprvpm.get_chat()
    else:
        return await apprvpm.edit(NO_REPLY)
    if user.id in DEVLIST:
        return await eor(
            apprvpm,
            tr("s_pmpermit_5"),
        )
    if not keym.contains(user.id):
        keym.add(user.id)
        try:
            await delete_pm_warn_msgs(user.id)
            await apprvpm.client.edit_folder(user.id, folder=0)
        except BaseException:
            pass
        await eod(
            apprvpm,
            tr("s_pmpermit_6", p0=inline_mention(user, html=True)),
            parse_mode="html",
        )
        _log_ch = kvdb.get_key("LOG_CHANNEL")
        if _log_ch:
            try:
                await asst.edit_message(
                    _log_ch,
                    _not_approved[user.id],
                    f"#APPROVED\n\n<b>{inline_mention(user, html=True)}</b> [<code>{user.id}</code>] <code>was approved to PM you!</code>",
                    buttons=[
                        Button.inline(tr("s_pmpermit_7"), data=f"disapprove_{user.id}"),
                        Button.inline(tr("s_pmpermit_8"), data=f"block_{user.id}"),
                    ],
                    parse_mode="html",
                )
            except KeyError:
                _not_approved[user.id] = await asst.send_message(
                    _log_ch,
                    tr("s_pmpermit_9", p0=inline_mention(user, html=True), p1=user.id),
                    buttons=[
                        Button.inline(tr("s_pmpermit_7"), data=f"disapprove_{user.id}"),
                        Button.inline(tr("s_pmpermit_8"), data=f"block_{user.id}"),
                    ],
                    parse_mode="html",
                )
            except MessageNotModifiedError:
                pass
    else:
        await apprvpm.eor(tr("s_pmpermit_22"), time=5)


@haikx_cmd(pattern="(da|disapprove)(?: |$)", fullsudo=True)
async def disapprovepm(e):
    if e.reply_to_msg_id:
        user = (await e.get_reply_message()).sender
    elif e.is_private:
        user = await e.get_chat()
    else:
        return await e.edit(NO_REPLY)
    if user.id in DEVLIST:
        return await eor(
            e,
            tr("s_pmpermit_10"),
        )
    if keym.contains(user.id):
        keym.remove(user.id)
        await eod(
            e,
            tr("s_pmpermit_11", p0=inline_mention(user, html=True)),
            parse_mode="html",
        )
        _log_ch = kvdb.get_key("LOG_CHANNEL")
        if _log_ch:
            try:
                await asst.edit_message(
                    _log_ch,
                    _not_approved[user.id],
                    f"#DISAPPROVED\n\n<b>{inline_mention(user, html=True)}</b> [<code>{user.id}</code>] <code>was disapproved to PM you.</code>",
                    buttons=[
                        Button.inline(tr("s_pmpermit_2"), data=f"approve_{user.id}"),
                        Button.inline(tr("s_pmpermit_8"), data=f"block_{user.id}"),
                    ],
                    parse_mode="html",
                )
            except KeyError:
                _not_approved[user.id] = await asst.send_message(
                    _log_ch,
                    tr("s_pmpermit_12", p0=inline_mention(user, html=True), p1=user.id),
                    buttons=[
                        Button.inline(tr("s_pmpermit_2"), data=f"approve_{user.id}"),
                        Button.inline(tr("s_pmpermit_8"), data=f"block_{user.id}"),
                    ],
                    parse_mode="html",
                )
            except MessageNotModifiedError:
                pass
    else:
        await eod(
            e,
            tr("s_pmpermit_13", p0=inline_mention(user, html=True)),
            parse_mode="html",
        )


@haikx_cmd(pattern="block( (.*)|$)", fullsudo=True)
async def blockpm(block):
    match = block.pattern_match.group(1).strip()
    if block.reply_to_msg_id:
        user = (await block.get_reply_message()).sender_id
    elif match:
        try:
            user = await block.client.parse_id(match)
        except Exception as er:
            return await block.eor(str(er))
    elif block.is_private:
        user = block.chat_id
    else:
        return await eor(block, NO_REPLY, time=10)

    await block.client(BlockRequest(user))
    aname = await block.client.get_entity(user)
    await block.eor(tr("s_pmpermit_43", p0=inline_mention(aname), p1=user))
    try:
        keym.remove(user)
    except AttributeError:
        pass
    try:
        await asst.edit_message(
            kvdb.get_key("LOG_CHANNEL"),
            _not_approved[user],
            f"#BLOCKED\n\n{inline_mention(aname)} [`{user}`] has been **blocked**.",
            buttons=[
                Button.inline(tr("s_pmpermit_14"), data=f"unblock_{user}"),
            ],
        )
    except KeyError:
        _not_approved[user] = await asst.send_message(
            kvdb.get_key("LOG_CHANNEL"),
            tr("s_pmpermit_15", p0=inline_mention(aname), p1=user),
            buttons=[
                Button.inline(tr("s_pmpermit_14"), data=f"unblock_{user}"),
            ],
        )
    except MessageNotModifiedError:
        pass


@haikx_cmd(pattern="unblock( (.*)|$)", fullsudo=True)
async def unblockpm(event):
    match = event.pattern_match.group(1).strip()
    reply = await event.get_reply_message()
    if reply:
        user = reply.sender_id
    elif match:
        if match == "all":
            msg = await event.eor(get_string("com_1"))
            u_s = await event.client(GetBlockedRequest(0, 0))
            count = len(u_s.users)
            if not count:
                return await eor(msg, tr("s_pmpermit_16"))
            for user in u_s.users:
                await asyncio.sleep(1)
                await event.client(UnblockRequest(user.id))
            # GetBlockedRequest return 20 users at most.
            if count < 20:
                return await eor(msg, tr("s_pmpermit_17", p0=count))
            while u_s.users:
                u_s = await event.client(GetBlockedRequest(0, 0))
                for user in u_s.users:
                    await asyncio.sleep(3)
                    await event.client(UnblockRequest(user.id))
                count += len(u_s.users)
            return await eor(msg, tr("s_pmpermit_18", p0=count))

        try:
            user = await event.client.parse_id(match)
        except Exception as er:
            return await event.eor(str(er))
    elif event.is_private:
        user = event.chat_id
    else:
        return await event.eor(NO_REPLY, time=10)
    try:
        await event.client(UnblockRequest(user))
        aname = await event.client.get_entity(user)
        await event.eor(tr("s_pmpermit_44", p0=inline_mention(aname), p1=user))
    except Exception as et:
        return await event.eor(tr("s_pmpermit_45", p0=et))
    try:
        await asst.edit_message(
            kvdb.get_key("LOG_CHANNEL"),
            _not_approved[user],
            f"#UNBLOCKED\n\n{inline_mention(aname)} [`{user}`] has been **unblocked**.",
            buttons=[
                Button.inline(tr("s_pmpermit_8"), data=f"block_{user}"),
            ],
        )
    except KeyError:
        _not_approved[user] = await asst.send_message(
            kvdb.get_key("LOG_CHANNEL"),
            tr("s_pmpermit_19", p0=inline_mention(aname), p1=user),
            buttons=[
                Button.inline(tr("s_pmpermit_8"), data=f"block_{user}"),
            ],
        )
    except MessageNotModifiedError:
        pass


@haikx_cmd(pattern="listapproved$", owner=True)
async def list_approved(event):
    xx = await event.eor(get_string("com_1"))
    all = keym.get()
    if not all:
        return await xx.eor(tr("s_pmpermit_46"), time=5)
    users = []
    for i in all:
        try:
            name = get_display_name(await user_client.get_entity(i))
        except BaseException:
            name = ""
        users.append([name.strip(), str(i)])
    with open("approved_pms.txt", "w") as list_appr:
        if tabulate:
            list_appr.write(
                tabulate(users, headers=["UserName", "UserID"], showindex="always")
            )
        else:
            text = "".join(f"[{user[-1]}] - {user[0]}" for user in users)
            list_appr.write(text)
    await event.reply(
        tr("s_pmpermit_20", p0=OWNER_NAME, p1=OWNER_ID),
        file="approved_pms.txt",
    )

    await xx.delete()
    remove("approved_pms.txt")


@callback(
    re.compile(
        b"approve_(.*)",
    ),
    from_users=[user_client.uid],
)
async def apr_in(event):
    uid = int(event.data_match.group(1).decode("UTF-8"))
    if uid in DEVLIST:
        await event.edit(tr("s_pmpermit_21"))
    if not keym.contains(uid):
        keym.add(uid)
        try:
            await user_client.edit_folder(uid, folder=0)
        except BaseException:
            pass
        try:
            user = await user_client.get_entity(uid)
        except BaseException:
            return await event.delete()
        await event.edit(
            tr("s_pmpermit_9", p0=inline_mention(user, html=True), p1=user.id),
            buttons=[
                [
                    Button.inline(tr("s_pmpermit_7"), data=f"disapprove_{uid}"),
                    Button.inline(tr("s_pmpermit_8"), data=f"block_{uid}"),
                ],
            ],
            parse_mode="html",
        )
        await delete_pm_warn_msgs(uid)
        await event.answer("Approved.", alert=True)
    else:
        await event.edit(
            tr("s_pmpermit_22"),
            buttons=[
                [
                    Button.inline(tr("s_pmpermit_7"), data=f"disapprove_{uid}"),
                    Button.inline(tr("s_pmpermit_8"), data=f"block_{uid}"),
                ],
            ],
        )


@callback(
    re.compile(
        b"disapprove_(.*)",
    ),
    from_users=[user_client.uid],
)
async def disapr_in(event):
    uid = int(event.data_match.group(1).decode("UTF-8"))
    if keym.contains(uid):
        keym.remove(uid)
        try:
            user = await user_client.get_entity(uid)
        except BaseException:
            return await event.delete()
        await event.edit(
            tr("s_pmpermit_23", p0=inline_mention(user, html=True), p1=user.id),
            buttons=[
                [
                    Button.inline(tr("s_pmpermit_2"), data=f"approve_{uid}"),
                    Button.inline(tr("s_pmpermit_8"), data=f"block_{uid}"),
                ],
            ],
            parse_mode="html",
        )
        await event.answer("Disapproved.", alert=True)
    else:
        await event.edit(
            tr("s_pmpermit_24"),
            buttons=[
                [
                    Button.inline(tr("s_pmpermit_7"), data=f"disapprove_{uid}"),
                    Button.inline(tr("s_pmpermit_8"), data=f"block_{uid}"),
                ],
            ],
        )


@callback(
    re.compile(
        b"block_(.*)",
    ),
    from_users=[user_client.uid],
)
async def blck_in(event):
    uid = int(event.data_match.group(1).decode("UTF-8"))
    try:
        await user_client(BlockRequest(uid))
    except BaseException:
        pass
    try:
        user = await user_client.get_entity(uid)
    except BaseException:
        return await event.delete()
    await event.edit(
        tr("s_pmpermit_25", p0=inline_mention(user, html=True), p1=user.id),
        buttons=Button.inline(tr("s_pmpermit_14"), data=f"unblock_{uid}"),
        parse_mode="html",
    )
    await event.answer("Blocked.", alert=True)


@callback(
    re.compile(
        b"unblock_(.*)",
    ),
    from_users=[user_client.uid],
)
async def unblck_in(event):
    uid = int(event.data_match.group(1).decode("UTF-8"))
    try:
        await user_client(UnblockRequest(uid))
    except BaseException:
        pass
    try:
        user = await user_client.get_entity(uid)
    except BaseException:
        return await event.delete()
    await event.edit(
        tr("s_pmpermit_26", p0=inline_mention(user, html=True), p1=user.id),
        buttons=Button.inline(tr("s_pmpermit_8"), data=f"block_{uid}"),
        parse_mode="html",
    )
    await event.answer("Unblocked.", alert=True)


@callback("deletedissht")
async def ytfuxist(e):
    try:
        await e.answer("Deleted.")
        await e.delete()
    except BaseException:
        await user_client.delete_messages(e.chat_id, e.id)


@in_pattern(re.compile("ip_(.*)"), owner=True)
async def in_pm_ans(event):
    from_user = int(event.pattern_match.group(1).strip())
    try:
        warns = U_WARNS[from_user]
    except Exception as e:
        LOGS.info(e)
        warns = "?"
    try:
        msg_ = WARN_MSGS[from_user]
    except KeyError:
        msg_ = tr("s_pmpermit_49")
    wrns = f"{warns}/{WARNS}"
    buttons = [
        [
            Button.inline(tr("s_pmpermit_27"), data=f"admin_only{from_user}"),
            Button.inline(wrns, data=f"don_{wrns}"),
        ]
    ]
    include_media = True
    mime_type, res = None, None
    cont = None
    try:
        ext = PMPIC.split(".")[-1].lower()
    except (AttributeError, IndexError):
        ext = None
    if ext in ["img", "jpg", "png"]:
        _type = "photo"
        mime_type = "image/jpg"
    elif ext in ["mp4", "mkv", "gif"]:
        mime_type = "video/mp4"
        _type = "gif"
    else:
        try:
            res = resolve_bot_file_id(PMPIC)
        except ValueError:
            pass
        if res:
            res = [
                await event.builder.document(
                    res,
                    title=tr("s_pmpermit_28"),
                    description=tr("s_pmpermit_29"),
                    text=msg_,
                    buttons=buttons,
                    link_preview=False,
                )
            ]
        else:
            _type = "article"
            include_media = False
    if not res:
        if include_media:
            cont = types.InputWebDocument(PMPIC, 0, mime_type, [])
        res = [
            event.builder.article(
                title=tr("s_pmpermit_30"),
                type=_type,
                text=msg_,
                description=tr("s_pmpermit_29"),
                include_media=include_media,
                buttons=buttons,
                thumb=cont,
                content=cont,
            )
        ]
    await event.answer(res, switch_pm=tr("s_pmpermit_31"), switch_pm_param="start")


@callback(re.compile("admin_only(.*)"), from_users=[user_client.uid])
async def _admin_tools(event):
    chat = int(event.pattern_match.group(1).strip())
    await event.edit(
        buttons=[
            [
                Button.inline(tr("s_pmpermit_2"), data=f"approve_{chat}"),
                Button.inline(tr("s_pmpermit_3"), data=f"block_{chat}"),
            ],
            [Button.inline(tr("s_pmpermit_32"), data=f"pmbk_{chat}")],
        ],
    )


@callback(re.compile("don_(.*)"))
async def _mejik(e):
    data = e.pattern_match.group(1).strip().decode("utf-8").split("/")
    text = tr("s_pmpermit_50", p0=data[0])
    text += tr("s_pmpermit_51", p0=data[1])
    await e.answer(text, alert=True)


@callback(re.compile("pmbk_(.*)"))
async def edt(event):
    from_user = int(event.pattern_match.group(1).strip())
    try:
        warns = U_WARNS[from_user]
    except Exception as e:
        LOGS.info(str(e))
        warns = "0"
    wrns = f"{warns}/{WARNS}"
    await event.edit(
        buttons=[
            [
                Button.inline(tr("s_pmpermit_27"), data=f"admin_only{from_user}"),
                Button.inline(wrns, data=f"don_{wrns}"),
            ]
        ],
    )
