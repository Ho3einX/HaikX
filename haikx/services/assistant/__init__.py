# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import tr
from telethon import Button, custom

from plugins import ATRA_COL, InlinePlugin
from haikx import *
from haikx import _runtime_cache
from haikx.security.access import owner_and_sudos
from haikx.commands.assistant import asst_cmd, callback, in_pattern
from haikx.utilities.helper import *
from haikx.utilities.tools import get_stored_file
from haikx.localization import get_languages, get_string

OWNER_NAME = user_client.full_name
OWNER_ID = user_client.uid

AST_PLUGINS = {}


async def setit(event, name, value):
    try:
        kvdb.set_key(name, value)
    except BaseException as er:
        LOGS.exception(er)
        return await event.edit(tr("s_init___1"))


def get_back_button(name):
    return [Button.inline(tr("ui_back"), data=f"{name}")]
