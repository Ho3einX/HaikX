# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import tr
import asyncio
import os
import time
from random import choice

import requests
from telethon import Button, events
from telethon.tl import functions, types  # pylint:ignore

from haikx import *
from haikx.account.client import HaikXClient
from haikx.commands.assistant import asst_cmd, callback, in_pattern
from haikx.commands.decorators import haikx_cmd
from haikx.utilities.messages import eod, eor
from haikx.database.stores import DEVLIST, BRAND_IMAGES
from haikx.utilities.helper import *
from haikx.utilities.misc import *
from haikx.utilities.tools import *
from haikx.database.backends import _BaseDatabase as Database
from haikx.core.version import __version__, haikx_version
from haikx.localization import get_help, get_string
from catbox import CatboxUploader

kvdb: Database

Redis = kvdb.get_key
con = TgConverter
quotly = Quotly()
OWNER_NAME = user_client.full_name
OWNER_ID = user_client.uid

user_client: HaikXClient
asst: HaikXClient

LOG_CHANNEL = kvdb.get_key("LOG_CHANNEL")


def inline_pic():
    INLINE_PIC = kvdb.get_key("INLINE_PIC")
    if INLINE_PIC is None:
        INLINE_PIC = choice(BRAND_IMAGES)
    elif INLINE_PIC == False:
        INLINE_PIC = None
    return INLINE_PIC


Telegraph = telegraph_client()
cat_uploader = CatboxUploader()

upload_file = cat_uploader.upload_file

List = []
Dict = {}
InlinePlugin = {}
N = 0
cmd = haikx_cmd
STUFF = {}

# Chats, which needs to be ignore for some cases
# Considerably, there can be many
# Feel Free to Add Any other...

NOSPAM_CHAT = [
    -1001361294038,  # former project support chat
    -1001387666944,  # PyrogramChat
    -1001109500936,  # TelethonChat
    -1001050982793,  # Python
    -1001256902287,  # DurovsChat
    -1001473548283,  # SharingUserbot
]

KANGING_STR = [
    tr("s_init___2"),
    tr("s_init___3"),
    tr("s_init___4"),
    tr("s_init___5"),
    tr("s_init___6"),
    tr("s_init___7"),
    tr("s_init___8"),
    tr("s_init___9"),
    tr("s_init___10"),
    tr("s_init___11"),
]


ATRA_COL = [
    "DarkCyan",
    "DeepSkyBlue",
    "DarkTurquoise",
    "Cyan",
    "LightSkyBlue",
    "Turquoise",
    "MediumVioletRed",
    "Aquamarine",
    "Lightcyan",
    "Azure",
    "Moccasin",
    "PowderBlue",
]
