# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

# -----------------Random Stuff--------------

from haikx.localization import tr
import math

from telethon.tl import functions, types

from haikx import LOGS

# -----------
# @buddhhu


async def get_uinfo(e):
    user, data = None, None
    reply = await e.get_reply_message()
    if reply:
        user = await e.client.get_entity(reply.sender_id)
        data = e.pattern_match.group(1)
    else:
        ok = e.pattern_match.group(1).split(maxsplit=1)
        if len(ok) > 1:
            data = ok[1]
        try:
            user = await e.client.get_entity(await e.client.parse_id(ok[0]))
        except IndexError:
            pass
        except ValueError as er:
            await e.eor(str(er))
            return None, None
    return user, data


# Random stuffs dk who added


async def get_chat_info(chat, event):
    if isinstance(chat, types.Channel):
        chat_info = await event.client(functions.channels.GetFullChannelRequest(chat))
    elif isinstance(chat, types.Chat):
        chat_info = await event.client(functions.messages.GetFullChatRequest(chat))
    else:
        return await event.eor(tr("s_info_1"))
    full = chat_info.full_chat
    chat_photo = full.chat_photo
    broadcast = getattr(chat, "broadcast", False)
    chat_type = "Channel" if broadcast else "Group"
    chat_title = chat.title
    try:
        msg_info = await event.client(
            functions.messages.GetHistoryRequest(
                peer=chat.id,
                offset_id=0,
                offset_date=None,
                add_offset=-0,
                limit=0,
                max_id=0,
                min_id=0,
                hash=0,
            )
        )
    except Exception as er:
        msg_info = None
        if not event.client._bot:
            LOGS.exception(er)
    first_msg_valid = bool(
        msg_info and msg_info.messages and msg_info.messages[0].id == 1
    )

    creator_valid = bool(first_msg_valid and msg_info.users)
    creator_id = msg_info.users[0].id if creator_valid else None
    creator_firstname = (
        msg_info.users[0].first_name
        if creator_valid and msg_info.users[0].first_name is not None
        else tr("s_info_2")
    )
    creator_username = (
        msg_info.users[0].username
        if creator_valid and msg_info.users[0].username is not None
        else None
    )
    created = msg_info.messages[0].date if first_msg_valid else None
    if not isinstance(chat.photo, types.ChatPhotoEmpty):
        dc_id = chat.photo.dc_id
    else:
        dc_id = "Null"

    restricted_users = getattr(full, "banned_count", None)
    members = getattr(full, "participants_count", chat.participants_count)
    admins = getattr(full, "admins_count", None)
    banned_users = getattr(full, "kicked_count", None)
    members_online = getattr(full, "online_count", 0)
    group_stickers = (
        full.stickerset.title if getattr(full, "stickerset", None) else None
    )
    messages_viewable = msg_info.count if msg_info else None
    messages_sent = getattr(full, "read_inbox_max_id", None)
    messages_sent_alt = getattr(full, "read_outbox_max_id", None)
    exp_count = getattr(full, "pts", None)
    supergroup = "<b>Yes</b>" if getattr(chat, "megagroup", None) else "No"
    creator_username = "@{}".format(creator_username) if creator_username else None

    if admins is None:
        try:
            participants_admins = await event.client(
                functions.channels.GetParticipantsRequest(
                    channel=chat.id,
                    filter=types.ChannelParticipantsAdmins(),
                    offset=0,
                    limit=0,
                    hash=0,
                )
            )
            admins = participants_admins.count if participants_admins else None
        except Exception as e:
            LOGS.info(f"Exception: {e}")
    caption = tr("s_info_3")
    caption += tr("s_info_4", p0=chat.id)
    if chat_title is not None:
        caption += tr("s_info_5", p0=chat_type, p1=chat_title)
    if chat.username:
        caption += f"🔗 <b>Link:</b> @{chat.username}\n"
    else:
        caption += tr("s_info_6", p0=chat_type)
    if creator_username:
        caption += f"🖌 <b>Creator:</b> {creator_username}\n"
    elif creator_valid:
        caption += tr("s_info_7", p0=creator_id, p1=creator_firstname)
    if created:
        caption += tr("s_info_8", p0=created.date().strftime('%b %d, %Y'), p1=created.time())
    else:
        caption += tr("s_info_9", p0=chat.date.date().strftime('%b %d, %Y'), p1=chat.date.time())
    caption += tr("s_info_10", p0=dc_id)
    if exp_count is not None:
        chat_level = int((1 + math.sqrt(1 + 7 * exp_count / 14)) / 2)
        caption += tr("s_info_11", p0=chat_type, p1=chat_level)
    if messages_viewable is not None:
        caption += tr("s_info_12", p0=messages_viewable)
    if messages_sent:
        caption += tr("s_info_13", p0=messages_sent)
    elif messages_sent_alt:
        caption += tr("s_info_14", p0=messages_sent_alt)
    if members is not None:
        caption += tr("s_info_15", p0=members)
    if admins:
        caption += tr("s_info_16", p0=admins)
    if full.bot_info:
        caption += tr("s_info_17", p0=len(full.bot_info))
    if members_online:
        caption += tr("s_info_18", p0=members_online)
    if restricted_users is not None:
        caption += tr("s_info_19", p0=restricted_users)
    if banned_users:
        caption += tr("s_info_20", p0=banned_users)
    if group_stickers:
        caption += tr("s_info_21", p0=chat_type, p1=full.stickerset.short_name, p2=group_stickers)
    if not broadcast:
        if getattr(chat, "slowmode_enabled", None):
            caption += tr("s_info_22")
            caption += tr("s_info_23", p0=full.slowmode_seconds)
        else:
            caption += f"🦸‍♂ <b>Supergroup:</b> {supergroup}\n"
    if getattr(chat, "restricted", None):
        caption += f"🎌 <b>Restricted:</b> {chat.restricted}\n"
        rist = chat.restriction_reason[0]
        caption += f"> Platform: {rist.platform}\n"
        caption += f"> Reason: {rist.reason}\n"
        caption += f"> Text: {rist.text}\n\n"
    if getattr(chat, "scam", None):
        caption += tr("s_info_24")
    if getattr(chat, "verified", None):
        caption += tr("s_info_25")
    if full.about:
        caption += tr("s_info_26", p0=full.about)
    return chat_photo, caption
