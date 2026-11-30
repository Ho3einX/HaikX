# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import tr
import asyncio
import inspect
import re
import sys
from io import BytesIO
from pathlib import Path
from time import gmtime, strftime
from traceback import format_exc

from telethon import Button
from telethon import __version__ as telever
from telethon import events
from telethon.errors.common import AlreadyInConversationError
from telethon.errors.rpcerrorlist import AuthKeyDuplicatedError, BotInlineDisabledError, BotMethodInvalidError, ChatSendInlineForbiddenError, ChatSendMediaForbiddenError, ChatSendStickersForbiddenError, FloodWaitError, MessageDeleteForbiddenError, MessageIdInvalidError, MessageNotModifiedError, UserIsBotError
from telethon.events import MessageEdited, NewMessage
from telethon.utils import get_display_name

from haikx.core.exceptions import DependencyMissingError
from haikx.localization import get_string

from haikx import *
from haikx import _ignore_eval
from haikx.database.stores import DEVLIST
from haikx.database.stores.registry import LIST, LOADED
from haikx.utilities.admins import admin_check
from haikx.utilities.helper import bash
from haikx.utilities.helper import time_formatter as tf
from haikx.core.version import __version__ as pyver
from haikx.core.version import haikx_version as ult_ver
from haikx.security.access import SUDO_M, owner_and_sudos
from haikx.utilities.messages import eod

MANAGER = kvdb.get_key("MANAGER")
TAKE_EDITS = kvdb.get_key("TAKE_EDITS")
black_list_chats = kvdb.get_key("BLACKLIST_CHATS")
allow_sudo = SUDO_M.should_allow_sudo


def compile_pattern(data, hndlr):
    if data.startswith("^"):
        data = data[1:]
    if data.startswith("."):
        data = data[1:]
    if hndlr in [" ", "NO_HNDLR"]:
        # No Hndlr Feature
        return re.compile("^" + data)
    return re.compile("\\" + hndlr + data)


def haikx_cmd(
    pattern=None, manager=False, user_client=user_client, asst=asst, **kwargs
):
    owner_only = kwargs.get("owner_only", False)
    groups_only = kwargs.get("groups_only", False)
    admins_only = kwargs.get("admins_only", False)
    fullsudo = kwargs.get("fullsudo", False)
    only_devs = kwargs.get("only_devs", False)
    code_execution = kwargs.get("code_execution", False)
    func = kwargs.get("func", lambda e: not e.via_bot_id)

    def decor(dec):
        async def wrapp(ult):
            if kvdb.get_key("COMMAND_LOGGER"):
                user_id = ult.sender_id
                chat_id = ult.chat_id
                command_name = pattern if pattern else ult.text.split()[0].lstrip(HNDLR)
                chat_name = get_display_name(ult.chat)
                LOGS.info(f"Command '{command_name}' executed by user ID {user_id} in chat {chat_id} ({chat_name})")
                log_channel = kvdb.get_key("LOG_CHANNEL")
                if log_channel:
                    try:
                        await asst.send_message(
                            log_channel,
                            tr("s_decorators_1", p0=command_name, p1=user_id, p2=chat_id, p3=chat_name)
                        )
                    except Exception as e:
                        LOGS.warning(tr("s_decorators_21", p0=log_channel, p1=e))
            if not ult.out:
                if owner_only:
                    return
                if ult.sender_id not in owner_and_sudos():
                    return
                if ult.sender_id in _ignore_eval:
                    return await eod(
                        ult,
                        get_string("py_d1"),
                    )
                if fullsudo and ult.sender_id not in SUDO_M.fullsudos:
                    return await eod(ult, get_string("py_d2"), time=15)
            chat = ult.chat
            if getattr(chat, "title", None):
                if (
                    "#noub" in chat.title.lower()
                    and not (chat.admin_rights or chat.creator)
                    and ult.sender_id not in DEVLIST
                ):
                    return
            if ult.is_private and (groups_only or admins_only):
                return await eod(ult, get_string("py_d3"))
            elif admins_only and not (chat.admin_rights or chat.creator):
                return await eod(ult, get_string("py_d5"))
            if code_execution:
                from haikx.core.settings import get_settings

                if not ult.out:
                    return await eod(ult, tr("sec_code_owner_only"), time=15)
                if not get_settings().allow_code_execution:
                    return await eod(ult, tr("sec_code_disabled"), time=30)
            elif only_devs and not kvdb.get_key("I_DEV"):
                return await eod(
                    ult,
                    get_string("py_d4").format(HNDLR),
                    time=10,
                )
            try:
                await dec(ult)
            except FloodWaitError as fwerr:
                _log_ch = kvdb.get_key("LOG_CHANNEL")
                if _log_ch:
                    await asst.send_message(
                        _log_ch,
                        tr("s_decorators_2", p0=str(fwerr), p1=tf((fwerr.seconds + 10)*1000)),
                    )
                await user_client.disconnect()
                await asyncio.sleep(fwerr.seconds + 10)
                await user_client.connect()
                if _log_ch:
                    await asst.send_message(
                        _log_ch,
                        tr("s_decorators_3"),
                    )
                return
            except ChatSendInlineForbiddenError:
                return await eod(ult, tr("s_decorators_4"))
            except (ChatSendMediaForbiddenError, ChatSendStickersForbiddenError):
                return await eod(ult, get_string("py_d8"))
            except (BotMethodInvalidError, UserIsBotError):
                return await eod(ult, get_string("py_d6"))
            except AlreadyInConversationError:
                return await eod(
                    ult,
                    get_string("py_d7"),
                )
            except (BotInlineDisabledError, DependencyMissingError) as er:
                return await eod(ult, f"`{er}`")
            except (
                MessageIdInvalidError,
                MessageNotModifiedError,
                MessageDeleteForbiddenError,
            ) as er:
                LOGS.exception(er)
            except AuthKeyDuplicatedError as er:
                LOGS.exception(er)
                await asst.send_message(
                    kvdb.get_key("LOG_CHANNEL"),
                    tr("s_decorators_5"),
                    buttons=[
                        Button.url(tr("s_decorators_6"), "t.me/SessionGeneratorBot?start="),
                        Button.url(
                            tr("s_decorators_7"),
                            "https://github.com/Ho3einX/HaikX/blob/main/scripts/session_generator.py",
                        ),
                    ],
                )
                sys.exit()
            except events.StopPropagation:
                raise
            except KeyboardInterrupt:
                pass
            except Exception as e:
                LOGS.exception(e)
                date = strftime("%Y-%m-%d %H:%M:%S", gmtime())
                naam = get_display_name(chat)
                ftext = tr("s_decorators_8")
                ftext += tr("s_decorators_10", p0=str(pyver))
                ftext += tr("s_decorators_11", p0=str(ult_ver))
                ftext += tr("s_decorators_12", p0=str(telever))
                ftext += tr("s_decorators_13", p0=HOSTED_ON)
                ftext += "--------START HAIKX CRASH LOG--------"
                ftext += "\n**Date:** `" + date
                ftext += "`\n**Group:** `" + str(ult.chat_id) + "` " + str(naam)
                ftext += tr("s_decorators_14", p0=str(ult.sender_id))
                ftext += "`\n**Replied:** `" + str(ult.is_reply)
                ftext += tr("s_decorators_15")
                ftext += str(ult.text)
                ftext += tr("s_decorators_16")
                ftext += str(format_exc())
                ftext += tr("s_decorators_17")
                ftext += str(sys.exc_info()[1])
                ftext += tr("s_decorators_18")
                ftext += tr("s_decorators_19")

                stdout, stderr = await bash('git log --pretty=format:"%an: %s" -5')
                result = stdout + (stderr or "")

                ftext += f"{result}`"

                _log_ch = kvdb.get_key("LOG_CHANNEL")
                error_log = None
                if _log_ch:
                    if len(ftext) > 4096:
                        with BytesIO(ftext.encode()) as file:
                            file.name = "logs.txt"
                            error_log = await asst.send_file(
                                _log_ch,
                                file,
                                caption=tr("s_decorators_8"),
                            )
                    else:
                        error_log = await asst.send_message(
                            _log_ch,
                            ftext,
                        )
                if ult.out and error_log:
                    await ult.edit(
                        tr("s_decorators_9", p0=error_log.message_link),
                        link_preview=False,
                        parse_mode="html",
                    )

        cmd = None
        blacklist_chats = False
        chats = None
        if black_list_chats:
            blacklist_chats = True
            chats = list(black_list_chats)
        _add_new = allow_sudo and HNDLR != SUDO_HNDLR
        if _add_new:
            if pattern:
                cmd = compile_pattern(pattern, SUDO_HNDLR)
            user_client.add_event_handler(
                wrapp,
                NewMessage(
                    pattern=cmd,
                    incoming=True,
                    forwards=False,
                    func=func,
                    chats=chats,
                    blacklist_chats=blacklist_chats,
                ),
            )
        if pattern:
            cmd = compile_pattern(pattern, HNDLR)
        user_client.add_event_handler(
            wrapp,
            NewMessage(
                outgoing=True if _add_new else None,
                pattern=cmd,
                forwards=False,
                func=func,
                chats=chats,
                blacklist_chats=blacklist_chats,
            ),
        )
        if TAKE_EDITS:

            def func_(x):
                return not x.via_bot_id and not (x.is_channel and x.chat.broadcast)

            user_client.add_event_handler(
                wrapp,
                MessageEdited(
                    pattern=cmd,
                    forwards=False,
                    func=func_,
                    chats=chats,
                    blacklist_chats=blacklist_chats,
                ),
            )
        if manager and MANAGER:
            allow_all = kwargs.get("allow_all", False)
            allow_pm = kwargs.get("allow_pm", False)
            require = kwargs.get("require", None)

            async def manager_cmd(ult):
                if not allow_all and not (await admin_check(ult, require=require)):
                    return
                if not allow_pm and ult.is_private:
                    return
                try:
                    await dec(ult)
                except Exception as er:
                    if chat := kvdb.get_key("MANAGER_LOG"):
                        text = f"**#MANAGER_LOG\n\nChat:** `{get_display_name(ult.chat)}` `{ult.chat_id}`"
                        text += tr("s_decorators_20", p0=ult.is_reply, p1=ult.text, p2=er)
                        try:
                            return await asst.send_message(
                                chat, text, link_preview=False
                            )
                        except Exception as er:
                            LOGS.exception(er)
                    LOGS.info(f"• MANAGER [{ult.chat_id}]:")
                    LOGS.exception(er)

            if pattern:
                cmd = compile_pattern(pattern, "/")
            asst.add_event_handler(
                manager_cmd,
                NewMessage(
                    pattern=cmd,
                    forwards=False,
                    incoming=True,
                    func=func,
                    chats=chats,
                    blacklist_chats=blacklist_chats,
                ),
            )
        if DUAL_MODE and not (manager and DUAL_HNDLR == "/"):
            if pattern:
                cmd = compile_pattern(pattern, DUAL_HNDLR)
            asst.add_event_handler(
                wrapp,
                NewMessage(
                    pattern=cmd,
                    incoming=True,
                    forwards=False,
                    func=func,
                    chats=chats,
                    blacklist_chats=blacklist_chats,
                ),
            )
        file = Path(inspect.stack()[1].filename)
        if "addons/" in str(file):
            if LOADED.get(file.stem):
                LOADED[file.stem].append(wrapp)
            else:
                LOADED.update({file.stem: [wrapp]})
        if pattern:
            if LIST.get(file.stem):
                LIST[file.stem].append(pattern)
            else:
                LIST.update({file.stem: [pattern]})
        return wrapp

    return decor
