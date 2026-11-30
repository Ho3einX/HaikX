# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import get_help

__doc__ = get_help("nsfwfilter")

from haikx.localization import tr
import os

from .. import LOGS

try:
    from ProfanityDetector import detector
except ImportError:
    detector = None
    LOGS.error(tr("s_nsfwfilter_8"))
from haikx.database.stores.nsfw_db import is_nsfw, nsfw_chat, rem_nsfw

from .. import HNDLR, async_searcher, eor, events, kvdb, user_client, haikx_cmd


@haikx_cmd(pattern="addnsfw( (.*)|$)", admins_only=True)
async def addnsfw(e):
    if not kvdb.get_key("DEEP_API"):
        return await eor(
            e, tr("s_nsfwfilter_1", p0=HNDLR)
        )
    action = e.pattern_match.group(1).strip()
    if not action or ("ban" or "kick" or "mute") not in action:
        action = "mute"
    nsfw_chat(e.chat_id, action)
    user_client.add_handler(nsfw_check, events.NewMessage(incoming=True))
    await e.eor(tr("s_nsfwfilter_6"))


@haikx_cmd(pattern="remnsfw", admins_only=True)
async def remnsfw(e):
    rem_nsfw(e.chat_id)
    await e.eor(tr("s_nsfwfilter_7"))


NWARN = {}


async def nsfw_check(e):
    chat = e.chat_id
    action = is_nsfw(chat)
    if action and kvdb.get_key("DEEP_API") and e.media:
        pic, name, nsfw = "", "", 0
        try:
            pic = await e.download_media(thumb=-1)
        except BaseException:
            pass
        if e.file:
            name = e.file.name
        if detector and name:
            x, y = detector(name)
            if y:
                nsfw += 1
        if pic and not nsfw:
            r = await async_searcher(
                "https://api.deepai.org/api/nsfw-detector",
                data={
                    "image": open(pic, "rb"),
                },
                post=True,
                re_json=True,
                headers={"api-key": kvdb.get_key("DEEP_API")},
            )
            try:
                k = float((r["output"]["nsfw_score"]))
            except KeyError as er:
                LOGS.exception(er)
                LOGS.info(r)
                return
            score = int(k * 100)
            if score > 45:
                nsfw += 1
            os.remove(pic)
        if nsfw:
            await e.delete()
            if NWARN.get(e.sender_id):
                count = NWARN[e.sender_id] + 1
                if count < 3:
                    NWARN.update({e.sender_id: count})
                    return await user_client.send_message(
                        chat,
                        tr("s_nsfwfilter_2", p0=count, p1=e.sender.first_name, p2=e.sender_id, p3=action),
                    )
                if "mute" in action:
                    try:
                        await user_client.edit_permissions(
                            chat, e.sender_id, until_date=None, send_messages=False
                        )
                        await user_client.send_message(
                            chat,
                            tr("s_nsfwfilter_3", p0=e.sender.first_name, p1=e.sender_id, p2=action),
                        )
                    except BaseException:
                        await user_client.send_message(
                            chat,
                            tr("s_nsfwfilter_4", p0=e.sender.first_name, p1=e.sender_id, p2=action),
                        )
                elif "ban" in action:
                    try:
                        await user_client.edit_permissions(
                            chat, e.sender_id, view_messages=False
                        )
                        await user_client.send_message(
                            chat,
                            tr("s_nsfwfilter_3", p0=e.sender.first_name, p1=e.sender_id, p2=action),
                        )
                    except BaseException:
                        await user_client.send_message(
                            chat,
                            tr("s_nsfwfilter_4", p0=e.sender.first_name, p1=e.sender_id, p2=action),
                        )
                elif "kick" in action:
                    try:
                        await user_client.kick_participant(chat, e.sender_id)
                        await user_client.send_message(
                            chat,
                            tr("s_nsfwfilter_3", p0=e.sender.first_name, p1=e.sender_id, p2=action),
                        )
                    except BaseException:
                        await user_client.send_message(
                            chat,
                            tr("s_nsfwfilter_4", p0=e.sender.first_name, p1=e.sender_id, p2=action),
                        )
                NWARN.pop(e.sender_id)
            else:
                NWARN.update({e.sender_id: 1})
                return await user_client.send_message(
                    chat,
                    tr("s_nsfwfilter_5", p0=e.sender.first_name, p1=e.sender_id, p2=action),
                )


if kvdb.get_key("NSFW"):
    user_client.add_handler(nsfw_check, events.NewMessage(incoming=True))
