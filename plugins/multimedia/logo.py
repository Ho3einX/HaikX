# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import get_help

__doc__ = get_help("logo")
from haikx.localization import tr
import glob
import os
import random

from telethon.tl.types import InputMessagesFilterPhotos

try:
    from PIL import Image
except ImportError:
    Image = None
from haikx.utilities.misc import unsplashsearch
from haikx.utilities.tools import LogoHelper

from .. import OWNER_ID, OWNER_NAME, download_file, get_string, mediainfo, haikx_cmd


@haikx_cmd(pattern="logo( (.*)|$)")
async def logo_gen(event):
    xx = await event.eor(get_string("com_1"))
    name = event.pattern_match.group(1).strip()
    if not name:
        return await xx.eor(tr("s_logo_3"), time=5)
    bg_, font_ = None, None
    if event.reply_to_msg_id:
        temp = await event.get_reply_message()
        if temp.media:
            if hasattr(temp.media, "document") and (
                ("font" in temp.file.mime_type)
                or (".ttf" in temp.file.name)
                or (".otf" in temp.file.name)
            ):
                font_ = await temp.download_media("assets/fonts/")
            elif "pic" in mediainfo(temp.media):
                bg_ = await temp.download_media()
    if not bg_:
        SRCH = [
                "background",
                "neon",
                "anime",
                "art",
                "bridges",
                "streets",
                "computer",
                "cyberpunk",
                "nature",
                "abstract",
                "exoplanet",
                "magic",
                "3d render",
            ]
        res = await unsplashsearch(random.choice(SRCH), limit=1)
        bg_, _ = await download_file(res[0], "assets/downloads/logo.png")
        newimg = "assets/downloads/unsplash-temp.jpg"
        img_ = Image.open(bg_)
        img_.save(newimg)
        os.remove(bg_)
        bg_ = newimg

    if not font_:
        fpath_ = glob.glob("assets/fonts/*")
        font_ = random.choice(fpath_)
    if len(name) <= 8:
        strke = 10
    elif len(name) >= 9:
        strke = 5
    else:
        strke = 20
    name = LogoHelper.make_logo(
        bg_,
        name,
        font_,
        fill="white",
        stroke_width=strke,
        stroke_fill="black",
    )
    await xx.edit(tr("s_logo_1"))
    await event.client.send_file(
        event.chat_id,
        file=name,
        caption=tr("s_logo_2", p0=OWNER_NAME, p1=OWNER_ID),
        force_document=True,
    )
    os.remove(name)
    await xx.delete()
    if os.path.exists(bg_):
        os.remove(bg_)
