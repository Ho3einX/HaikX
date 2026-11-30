# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx import kvdb


def add_black_chat(chat_id):
    chat = kvdb.get_key("BLACKLIST_CHATS") or []
    if chat_id not in chat:
        chat.append(chat_id)
        return kvdb.set_key("BLACKLIST_CHATS", chat)


def rem_black_chat(chat_id):
    chat = kvdb.get_key("BLACKLIST_CHATS") or []
    if chat_id in chat:
        chat.remove(chat_id)
        return kvdb.set_key("BLACKLIST_CHATS", chat)
