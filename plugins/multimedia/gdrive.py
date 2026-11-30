# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import get_help

__doc__ = get_help("gdrive")

from haikx.localization import tr
import os
import time

from telethon.tl.types import Message

from haikx.integrations.google_drive import GDriveManager
from haikx.utilities.helper import time_formatter

from .. import HaikXConfig, asst, eod, eor, get_string, haikx_cmd


@haikx_cmd(
    pattern="gdown( (.*)|$)",
    fullsudo=True,
)
async def gdown(event):
    GDrive = GDriveManager()
    match = event.pattern_match.group(1).strip()
    if not match:
        return await eod(event, tr("s_gdrive_1"))
    filename = match.split(" | ")[1].strip() if " | " in match else None
    eve = await event.eor(get_string("com_1"))
    _start = time.time()
    status, response = await GDrive._download_file(eve, match, filename)
    if not status:
        return await eve.edit(response)
    await eve.edit(
        tr("s_gdrive_2", p0=response, p1=time_formatter((time.time() - _start)*1000))
    )


@haikx_cmd(
    pattern="gdlist$",
    fullsudo=True,
)
async def files(event):
    GDrive = GDriveManager()
    if not os.path.exists(GDrive.token_file):
        return await event.eor(get_string("gdrive_6").format(asst.me.username))
    eve = await event.eor(get_string("com_1"))
    msg = ""
    if files := GDrive._list_files:
        msg += tr("s_gdrive_12", p0=len(files.keys()))
        for _ in files:
            msg += f"> [{files[_]}]({_})\n"
    else:
        msg += tr("s_gdrive_13")
    if len(msg) < 4096:
        await eve.edit(msg, link_preview=False)
    else:
        with open("drive-files.txt", "w") as f:
            f.write(
                msg.replace("[", "File Name: ")
                .replace("](", "\n» Link: ")
                .replace(")\n", "\n\n")
            )
        try:
            await eve.delete()
        except BaseException:
            pass
        await event.client.send_file(
            event.chat_id,
            "drive-files.txt",
            thumb=HaikXConfig.thumb,
            reply_to=event,
        )
        os.remove("drive-files.txt")


@haikx_cmd(
    pattern="gdul( (.*)|$)",
    fullsudo=True,
)
async def _(event):
    GDrive = GDriveManager()
    if not os.path.exists(GDrive.token_file):
        return await eod(event, get_string("gdrive_6").format(asst.me.username))
    input_file = event.pattern_match.group(1).strip() or await event.get_reply_message()
    if not input_file:
        return await eod(event, tr("s_gdrive_3"))
    mone = await event.eor(get_string("com_1"))
    if isinstance(input_file, Message):
        location = "assets/downloads"
        if input_file.photo:
            filename = await input_file.download_media(location)
        else:
            filename = input_file.file.name
            if not filename:
                filename = str(round(time.time()))
            filename = f"{location}/{filename}"
            try:
                filename, downloaded_in = await event.client.fast_downloader(
                    file=input_file.media.document,
                    filename=filename,
                    show_progress=True,
                    event=mone,
                    message=get_string("com_5"),
                )
                filename = filename.name
            except Exception as e:
                return await eor(mone, str(e), time=10)
        await mone.edit(
            tr("s_gdrive_4", p0=filename),
        )
    else:
        filename = input_file.strip()
        if not os.path.exists(filename):
            return await eod(
                mone,
                tr("s_gdrive_5"),
                time=5,
            )
    folder_id = None
    if os.path.isdir(filename):
        files = os.listdir(filename)
        if not files:
            return await eod(
                mone, tr("s_gdrive_6")
            )
        folder_id = GDrive.create_directory(filename)
        c = 0
        for files in sorted(files):
            file = f"{filename}/{files}"
            if not os.path.isdir(file):
                try:
                    await GDrive._upload_file(mone, path=file, folder_id=folder_id)
                    c += 1
                except Exception as e:
                    return await mone.edit(
                        tr("s_gdrive_7", p0=e)
                    )
        return await mone.edit(
            tr("s_gdrive_8", p0=filename, p1=folder_id, p2=c)
        )
    try:
        g_drive_link = await GDrive._upload_file(
            mone,
            filename,
        )
        await mone.edit(
            get_string("gdrive_7").format(filename.split("/")[-1], g_drive_link)
        )
    except Exception as e:
        await mone.edit(tr("s_gdrive_7", p0=e))


@haikx_cmd(
    pattern="gdsearch( (.*)|$)",
    fullsudo=True,
)
async def _(event):
    GDrive = GDriveManager()
    if not os.path.exists(GDrive.token_file):
        return await event.eor(get_string("gdrive_6").format(asst.me.username))
    input_str = event.pattern_match.group(1).strip()
    if not input_str:
        return await event.eor(tr("s_gdrive_10"))
    eve = await event.eor(tr("s_gdrive_11", p0=input_str))
    files = GDrive.search(input_str)
    msg = ""
    if files:
        msg += (
            tr("s_gdrive_14", p0=len(files.keys()), p1=input_str)
        )
        for _ in files:
            msg += f"> [{files[_]}]({_})\n"
    else:
        msg += tr("s_gdrive_15", p0=input_str)
    if len(msg) < 4096:
        await eve.eor(msg, link_preview=False)
    else:
        with open("drive-files.txt", "w") as f:
            f.write(
                msg.replace("[", "File Name: ")
                .replace("](", "\n» Link: ")
                .replace(")\n", "\n\n")
            )
        try:
            await eve.delete()
        except BaseException:
            pass
        await event.client.send_file(
            event.chat_id,
            f"{input_str}.txt",
            thumb=HaikXConfig.thumb,
            reply_to=event,
        )
        os.remove(f"{input_str}.txt")


@haikx_cmd(
    pattern="gdfolder$",
    fullsudo=True,
)
async def _(event):
    GDrive = GDriveManager()
    if not os.path.exists(GDrive.token_file):
        return await event.eor(get_string("gdrive_6").format(asst.me.username))
    if GDrive.folder_id:
        await event.eor(
            tr("s_gdrive_16", p0=GDrive._create_folder_link(GDrive.folder_id))
        )
    else:
        await eod(event, tr("s_gdrive_9"))
