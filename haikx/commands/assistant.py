# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import tr
import inspect
import re
from traceback import format_exc

from telethon import Button
from telethon.errors import QueryIdInvalidError
from telethon.events import CallbackQuery, InlineQuery, NewMessage
from telethon.tl.types import InputWebDocument

from haikx import LOGS, asst, kvdb, user_client
from haikx.utilities.admins import admin_check
from haikx.security.access import append_or_update, owner_and_sudos

OWNER = user_client.full_name

MSG = tr("s_assistant_10", p0=OWNER, p1=user_client.uid)

IN_BTTS = [
    [
        Button.url(
            tr("s_assistant_1"),
            url="https://github.com/Ho3einX/HaikX",
        ),
        Button.url(tr("s_assistant_2"), url="https://github.com/Ho3einX/HaikX/issues"),
    ]
]


# decorator for assistant


def asst_cmd(pattern=None, load=None, owner=False, **kwargs):
    """Decorator for assistant's command"""
    name = inspect.stack()[1].filename.split("/")[-1].replace(".py", "")
    kwargs["forwards"] = False

    def ult(func):
        if pattern:
            kwargs["pattern"] = re.compile(f"^/{pattern}")

        async def handler(event):
            if owner and event.sender_id not in owner_and_sudos():
                return
            try:
                await func(event)
            except Exception as er:
                LOGS.exception(er)

        asst.add_event_handler(handler, NewMessage(**kwargs))
        if load is not None:
            append_or_update(load, func, name, kwargs)

    return ult


def callback(data=None, from_users=None, admins=False, owner=False, **kwargs):
    """Assistant's callback decorator"""
    if from_users is None:
        from_users = []
    if "me" in from_users:
        from_users.remove("me")
        from_users.append(user_client.uid)

    def ultr(func):
        async def wrapper(event):
            if admins and not await admin_check(event):
                return
            if from_users and event.sender_id not in from_users:
                return await event.answer(tr("s_assistant_3"), alert=True)
            if owner and event.sender_id not in owner_and_sudos():
                return await event.answer(tr("s_assistant_4", p0=OWNER))
            try:
                await func(event)
            except Exception as er:
                LOGS.exception(er)

        asst.add_event_handler(wrapper, CallbackQuery(data=data, **kwargs))

    return ultr


def in_pattern(pattern=None, owner=False, **kwargs):
    """Assistant's inline decorator."""

    def don(func):
        async def wrapper(event):
            if owner and event.sender_id not in owner_and_sudos():
                res = [
                    await event.builder.article(
                        title=tr("s_assistant_5"),
                        url="https://github.com/Ho3einX/HaikX",
                        description=tr("s_assistant_6"),
                        text=MSG,
                        thumb=InputWebDocument(
                            "https://graph.org/file/dde85d441fa051a0d7d1d.jpg",
                            0,
                            "image/jpeg",
                            [],
                        ),
                        buttons=IN_BTTS,
                    )
                ]
                return await event.answer(
                    res,
                    switch_pm=tr("s_assistant_7", p0=OWNER),
                    switch_pm_param="start",
                )
            try:
                await func(event)
            except QueryIdInvalidError:
                pass
            except Exception as er:
                err = format_exc()

                def error_text():
                    return tr("s_assistant_11", p0=asst.me.username, p1=pattern, p2=format_exc())

                LOGS.exception(er)
                try:
                    await event.answer(
                        [
                            await event.builder.article(
                                title=tr("s_assistant_8"),
                                text=error_text(),
                                buttons=Button.url(
                                    tr("s_assistant_9"), "https://github.com/Ho3einX/HaikX/issues"
                                ),
                            )
                        ]
                    )
                except QueryIdInvalidError:
                    LOGS.exception(err)
                except Exception as er:
                    LOGS.exception(er)
                    await asst.send_message(kvdb.get_key("LOG_CHANNEL"), error_text())

        asst.add_event_handler(wrapper, InlineQuery(pattern=pattern, **kwargs))

    return don
