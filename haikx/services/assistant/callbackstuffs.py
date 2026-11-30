# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import tr
import ast
import asyncio
import re
import sys
import time
from asyncio.exceptions import TimeoutError as AsyncTimeOut
from os import execl, remove
from random import choice

from bs4 import BeautifulSoup as bs

try:
    from haikx.integrations.google_drive import GDriveManager
except ImportError:
    GDriveManager = None
from telethon import Button, events
from catbox import CatboxUploader
from telethon.tl.types import MessageMediaWebPage
from telethon.utils import get_peer_id

from haikx.utilities.helper import fast_download, progress
from haikx.utilities.tools import Carbon, async_searcher, get_paste, telegraph_client
from haikx.extensions.bootstrap import Loader

from haikx.services.assistant import *

# --------------------------------------------------------------------#
telegraph = telegraph_client()
GDrive = GDriveManager() if GDriveManager else None
uploader = CatboxUploader()
# --------------------------------------------------------------------#

def text_to_url(event):
    """function to get media url (with|without) Webpage"""
    if isinstance(event.media, MessageMediaWebPage):
        webpage = event.media.webpage
        if not isinstance(webpage, types.WebPageEmpty) and webpage.type in ["photo"]:
            return webpage.display_url
    return event.text


# --------------------------------------------------------------------#

_buttons = {
    "otvars": {
        "text": tr("s_callbackstuffs_89"),
        "buttons": [
            [
                Button.inline("Tᴀɢ Lᴏɢɢᴇʀ", data="taglog"),
                Button.inline("SᴜᴘᴇʀFʙᴀɴ", data="cbs_sfban"),
            ],
            [
                Button.inline(tr("s_callbackstuffs_1"), data="sudo"),
                Button.inline(tr("s_callbackstuffs_2"), data="hhndlr"),
            ],
            [
                Button.inline(tr("s_callbackstuffs_3"), data="plg"),
                Button.inline(tr("s_callbackstuffs_4"), data="eaddon"),
            ],
            [
                Button.inline(tr("s_callbackstuffs_5"), data="emoj"),
                Button.inline(tr("s_callbackstuffs_6"), data="gdrive"),
            ],
            [
                Button.inline(tr("s_callbackstuffs_7"), data="inli_pic"),
                Button.inline(tr("s_callbackstuffs_8"), data="shndlr"),
            ],
            [Button.inline(tr("s_callbackstuffs_9"), "cbs_oofdm")],
            [Button.inline(tr("s_callbackstuffs_10"), data="setter")],
        ],
    },
    "sfban": {
        "text": tr("s_callbackstuffs_90"),
        "buttons": [
            [Button.inline(tr("s_callbackstuffs_11"), data="sfgrp")],
            [Button.inline(tr("s_callbackstuffs_12"), data="abs_sfexf")],
            [Button.inline(tr("ui_back"), data="cbs_otvars")],
        ],
    },
    "apauto": {
        "text": tr("s_callbackstuffs_91"),
        "buttons": [
            [Button.inline(tr("s_callbackstuffs_13"), data="apon")],
            [Button.inline(tr("s_callbackstuffs_14"), data="apof")],
            [Button.inline(tr("ui_back"), data="cbs_pmcstm")],
        ],
    },
    "alvcstm": {
        "text": tr("s_callbackstuffs_92", p0=HNDLR),
        "buttons": [
            [Button.inline(tr("s_callbackstuffs_15"), data="abs_alvtx")],
            [Button.inline("Aʟɪᴠᴇ ᴍᴇᴅɪᴀ", data="alvmed")],
            [Button.inline(tr("s_callbackstuffs_16"), data="delmed")],
            [Button.inline(tr("ui_back"), data="setter")],
        ],
    },
    "pmcstm": {
        "text": tr("s_callbackstuffs_93"),
        "buttons": [
            [
                Button.inline(tr("s_callbackstuffs_17"), data="pmtxt"),
                Button.inline("Pᴍ Mᴇᴅɪᴀ", data="pmmed"),
            ],
            [
                Button.inline("Aᴜᴛᴏ Aᴘᴘʀᴏᴠᴇ", data="cbs_apauto"),
                Button.inline(tr("s_callbackstuffs_18"), data="pml"),
            ],
            [
                Button.inline(tr("s_callbackstuffs_19"), data="swarn"),
                Button.inline(tr("s_callbackstuffs_20"), data="delpmmed"),
            ],
            [Button.inline(tr("s_callbackstuffs_21"), data="cbs_pmtype")],
            [Button.inline(tr("ui_back"), data="cbs_ppmset")],
        ],
    },
    "pmtype": {
        "text": tr("s_callbackstuffs_94"),
        "buttons": [
            [Button.inline(tr("s_callbackstuffs_22"), data="inpm_in")],
            [Button.inline(tr("s_callbackstuffs_23"), data="inpm_no")],
            [Button.inline(tr("ui_back"), data="cbs_pmcstm")],
        ],
    },
    "ppmset": {
        "text": tr("s_callbackstuffs_95"),
        "buttons": [
            [Button.inline(tr("s_callbackstuffs_24"), data="pmon")],
            [Button.inline(tr("s_callbackstuffs_25"), data="pmoff")],
            [Button.inline(tr("s_callbackstuffs_26"), data="cbs_pmcstm")],
            [Button.inline(tr("ui_back"), data="setter")],
        ],
    },
    "chatbot": {
        "text": "From This Feature U can chat with ppls Via ur Assistant Bot.\n[More info](https://github.com/Ho3einX/HaikX/tree/main/documentation)",
        "buttons": [
            [
                Button.inline(tr("s_callbackstuffs_27"), data="onchbot"),
                Button.inline(tr("s_callbackstuffs_28"), data="ofchbot"),
            ],
            [
                Button.inline("Bᴏᴛ Wᴇʟᴄᴏᴍᴇ", data="bwel"),
                Button.inline(tr("s_callbackstuffs_29"), data="botmew"),
            ],
            [Button.inline(tr("s_callbackstuffs_30"), data="botinfe")],
            [Button.inline(tr("s_callbackstuffs_31"), data="pmfs")],
            [Button.inline(tr("ui_back"), data="setter")],
        ],
    },
    "vcb": {
        "text": "From This Feature U can play songs in group voice chat\n\n[moreinfo](https://github.com/Ho3einX/HaikX/tree/main/documentation)",
        "buttons": [
            [Button.inline(tr("s_callbackstuffs_32"), data="abs_vcs")],
            [Button.inline(tr("ui_back"), data="setter")],
        ],
    },
    "oofdm": {
        "text": "About [Dual Mode](https://github.com/Ho3einX/HaikX/tree/main/documentation)",
        "buttons": [
            [
                Button.inline(tr("s_callbackstuffs_33"), "dmof"),
                Button.inline(tr("s_callbackstuffs_34"), "dmof"),
            ],
            [Button.inline(tr("s_callbackstuffs_35"), "dmhn")],
            [Button.inline(tr("s_callbackstuffs_10"), data="cbs_otvars")],
        ],
    },
    "apiset": {
        "text": get_string("ast_1"),
        "buttons": [
            [Button.inline(tr("s_callbackstuffs_36"), data="abs_rmbg")],
            [Button.inline(tr("s_callbackstuffs_37"), data="abs_dapi")],
            [Button.inline(tr("s_callbackstuffs_38"), data="abs_oapi")],
            [Button.inline(tr("s_callbackstuffs_10"), data="setter")],
        ],
    },
}

_convo = {
    "rmbg": {
        "var": "RMBG_API",
        "name": tr("s_callbackstuffs_96"),
        "text": get_string("ast_2"),
        "back": "cbs_apiset",
    },
    "dapi": {
        "var": "DEEP_AI",
        "name": tr("s_callbackstuffs_97"),
        "text": tr("s_callbackstuffs_98"),
        "back": "cbs_apiset",
    },
    "oapi": {
        "var": "OCR_API",
        "name": tr("s_callbackstuffs_99"),
        "text": tr("s_callbackstuffs_100"),
        "back": "cbs_apiset",
    },
    "pmlgg": {
        "var": "PMLOGGROUP",
        "name": tr("s_callbackstuffs_101"),
        "text": tr("s_callbackstuffs_102"),
        "back": "pml",
    },
    "vcs": {
        "var": "VC_SESSION",
        "name": tr("s_callbackstuffs_103"),
        "text": tr("s_callbackstuffs_104"),
        "back": "cbs_vcb",
    },
    "settag": {
        "var": "TAG_LOG",
        "name": tr("s_callbackstuffs_105"),
        "text": tr("s_callbackstuffs_106", p0=HNDLR),
        "back": "taglog",
    },
    "alvtx": {
        "var": "ALIVE_TEXT",
        "name": tr("s_callbackstuffs_107"),
        "text": tr("s_callbackstuffs_108"),
        "back": "cbs_alvcstm",
    },
    "sfexf": {
        "var": "EXCLUDE_FED",
        "name": tr("s_callbackstuffs_109"),
        "text": tr("s_callbackstuffs_110"),
        "back": "cbs_sfban",
    },
}


TOKEN_FILE = "assets/auths/auth_token.txt"


@callback(
    re.compile(
        "sndplug_(.*)",
    ),
    owner=True,
)
async def send(eve):
    key, name = (eve.data_match.group(1)).decode("UTF-8").split("_")
    thumb = "assets/extras/inline.jpg"
    await eve.answer(tr("s_callbackstuffs_39"))
    data = f"uh_{key}_"
    index = None
    if "|" in name:
        name, index = name.split("|")
    key = "plugins" if key == "Official" else key.lower()
    plugin = f"{key}/{name}.py"
    _ = f"pasta-{plugin}"
    if index is not None:
        data += f"|{index}"
        _ += f"|{index}"
    buttons = [
        [
            Button.inline(
                "« Pᴀsᴛᴇ »",
                data=_,
            )
        ],
        [
            Button.inline(tr("ui_back"), data=data),
        ],
    ]
    try:
        await eve.edit(file=plugin, thumb=thumb, buttons=buttons)
    except Exception as er:
        await eve.answer(str(er), alert=True)


heroku_api, app_name = Var.HEROKU_API, Var.HEROKU_APP_NAME


@callback("updatenow", owner=True)
async def update(eve):
    repo = Repo()
    ac_br = repo.active_branch
    ups_rem = repo.remote("upstream")
    if heroku_api:
        import heroku3

        try:
            heroku = heroku3.from_key(heroku_api)
            heroku_app = None
            heroku_applications = heroku.apps()
        except BaseException as er:
            LOGS.exception(er)
            return await eve.edit(tr("s_callbackstuffs_40"))
        for app in heroku_applications:
            if app.name == app_name:
                heroku_app = app
        if not heroku_app:
            await eve.edit(tr("s_callbackstuffs_41"))
            repo.__del__()
            return
        await eve.edit(get_string("clst_1"))
        ups_rem.fetch(ac_br)
        repo.git.reset("--hard", "FETCH_HEAD")
        heroku_git_url = heroku_app.git_url.replace(
            "https://", f"https://api:{heroku_api}@"
        )

        if "heroku" in repo.remotes:
            remote = repo.remote("heroku")
            remote.set_url(heroku_git_url)
        else:
            remote = repo.create_remote("heroku", heroku_git_url)
        try:
            remote.push(refspec=f"HEAD:refs/heads/{ac_br}", force=True)
        except GitCommandError as error:
            await eve.edit(tr("s_callbackstuffs_42", p0=error))
            repo.__del__()
            return
        await eve.edit(tr("s_callbackstuffs_43"))
    else:
        await eve.edit(get_string("clst_1"))
        call_back()
        await bash("git pull && pip3 install -r requirements.txt")
        await bash("pip3 install -r requirements.txt --break-system-packages")
        execl(sys.executable, sys.executable, "-m", "haikx")

@callback(re.compile("changes(.*)"), owner=True)
async def changes(okk):
    match = okk.data_match.group(1).decode("utf-8")
    await okk.answer(get_string("clst_3"))
    repo = Repo.init()
    button = [[Button.inline(tr("s_callbackstuffs_44"), data="updatenow")]]
    changelog, tl_chnglog = await gen_chlog(
        repo, f"HEAD..upstream/{repo.active_branch}"
    )
    cli = tr("s_callbackstuffs_111")
    if not match:
        try:
            if len(tl_chnglog) > 700:
                tl_chnglog = f"{tl_chnglog[:700]}..."
                button.append([Button.inline(tr("s_callbackstuffs_45"), "changesall")])
            await okk.edit(tr("s_callbackstuffs_46"))
            img = await Carbon(
                file_name="changelog",
                code=tl_chnglog,
                backgroundColor=choice(ATRA_COL),
                language="md",
            )
            return await okk.edit(
                tr("s_callbackstuffs_47", p0=cli), file=img, buttons=button
            )
        except Exception as er:
            LOGS.exception(er)
    changelog_str = changelog + cli
    if len(changelog_str) > 1024:
        await okk.edit(get_string("upd_4"))
        await asyncio.sleep(2)
        with open("haikx_updates.txt", "w+") as file:
            file.write(tl_chnglog)
        await okk.edit(
            get_string("upd_5"),
            file="haikx_updates.txt",
            buttons=button,
        )
        remove("haikx_updates.txt")
        return
    await okk.edit(
        changelog_str,
        buttons=button,
        parse_mode="html",
    )


@callback(
    re.compile(
        "pasta-(.*)",
    ),
    owner=True,
)
async def _(e):
    ok = (e.data_match.group(1)).decode("UTF-8")
    index = None
    if "|" in ok:
        ok, index = ok.split("|")
    with open(ok, "r") as hmm:
        _, data = await get_paste(hmm.read())
    if not data.get("link"):
        return await e.answer((data.get("error") or tr("s_callbackstuffs_165"))[:200], alert=True)
    link, raw = data["link"], data["raw"]
    if ok.startswith("addons"):
        key = "Addons"
    elif ok.startswith("vcbot"):
        key = "VCBot"
    else:
        key = "Official"
    data = f"uh_{key}_"
    if index is not None:
        data += f"|{index}"
    await e.edit(
        "",
        buttons=[
            [Button.url("Lɪɴᴋ", link), Button.url("Rᴀᴡ", raw)],
            [Button.inline(tr("ui_back"), data=data)],
        ],
    )


@callback(re.compile("cbs_(.*)"), owner=True)
async def _edit_to(event):
    match = event.data_match.group(1).decode("utf-8")
    data = _buttons.get(match)
    if not data:
        return
    await event.edit(data["text"], buttons=data["buttons"], link_preview=False)


@callback(re.compile("abs_(.*)"), owner=True)
async def convo_handler(event: events.CallbackQuery):
    match = event.data_match.group(1).decode("utf-8")
    if not _convo.get(match):
        return
    await event.delete()
    get_ = _convo[match]
    back = get_["back"]
    async with event.client.conversation(event.sender_id) as conv:
        await conv.send_message(get_["text"])
        response = await conv.get_response()
        themssg = response.message
        try:
            themssg = ast.literal_eval(themssg)
        except Exception:
            pass
        if themssg == "/cancel":
            return await conv.send_message(
                tr("ui_cancelled"),
                buttons=get_back_button(back),
            )
        await setit(event, get_["var"], themssg)
        await conv.send_message(
            tr("s_callbackstuffs_126", p0=get_['name'], p1=themssg),
            buttons=get_back_button(back),
        )


@callback("authorise", owner=True)
async def _(e):
    if not e.is_private:
        return
    url = GDrive._create_token_file()
    await e.edit(tr("s_callbackstuffs_48"))
    async with asst.conversation(e.sender_id) as conv:
        await conv.send_message(url)
        code = await conv.get_response()
        if GDrive._create_token_file(code=code.text):
            await conv.send_message(
                tr("s_callbackstuffs_149"),
                buttons=Button.inline(tr("s_callbackstuffs_49"), data="setter"),
            )
        else:
            await conv.send_message(tr("s_callbackstuffs_150"))


@callback("folderid", owner=True, func=lambda x: x.is_private)
async def _(e):
    if not e.is_private:
        return
    msg = (
        tr("s_callbackstuffs_112")
    )
    await e.delete()
    async with asst.conversation(e.sender_id, timeout=150) as conv:
        await conv.send_message(msg)
        repl = await conv.get_response()
        id = repl.text
        if id.startswith("https"):
            id = id.split("?id=")[-1]
        kvdb.set_key("GDRIVE_FOLDER_ID", id)
        await repl.reply(
            tr("s_callbackstuffs_50"),
            buttons=get_back_button("gdrive"),
        )


@callback("gdrive", owner=True)
async def _(e):
    if not e.is_private:
        return
    await e.edit(
        tr("s_callbackstuffs_51"),
        buttons=[
            [
                Button.inline(tr("s_callbackstuffs_52"), data="folderid"),
                Button.inline(tr("s_callbackstuffs_53"), data="authorise"),
            ],
            [Button.inline(tr("s_callbackstuffs_10"), data="cbs_otvars")],
        ],
        link_preview=False,
    )


@callback("dmof", owner=True)
async def rhwhe(e):
    if kvdb.get_key("DUAL_MODE"):
        kvdb.del_key("DUAL_MODE")
        key = "Off"
    else:
        kvdb.set_key("DUAL_MODE", "True")
        key = "On"
    Msg = tr("s_callbackstuffs_113", p0=key)
    await e.edit(Msg, buttons=get_back_button("cbs_otvars"))


@callback("dmhn", owner=True)
async def hndlrr(event):
    await event.delete()
    pru = event.sender_id
    var = "DUAL_HNDLR"
    name = tr("s_callbackstuffs_114")
    CH = kvdb.get_key(var) or "/"
    async with event.client.conversation(pru) as conv:
        await conv.send_message(
            tr("s_callbackstuffs_127", p0=CH),
        )
        response = conv.wait_event(events.NewMessage(chats=pru))
        response = await response
        themssg = response.message.message
        if themssg == "/cancel":
            await conv.send_message(
                tr("ui_cancelled"),
                buttons=get_back_button("cbs_otvars"),
            )
        elif len(themssg) > 1:
            await conv.send_message(
                tr("s_callbackstuffs_152"),
                buttons=get_back_button("cbs_otvars"),
            )
        else:
            await setit(event, var, themssg)
            await conv.send_message(
                tr("s_callbackstuffs_153", p0=name, p1=themssg),
                buttons=get_back_button("cbs_otvars"),
            )


@callback("emoj", owner=True)
async def emoji(event):
    await event.delete()
    pru = event.sender_id
    var = "EMOJI_IN_HELP"
    name = tr("s_callbackstuffs_115", p0=HNDLR)
    async with event.client.conversation(pru) as conv:
        await conv.send_message(tr("s_callbackstuffs_128"))
        response = conv.wait_event(events.NewMessage(chats=pru))
        response = await response
        themssg = response.message.message
        if themssg == "/cancel":
            await conv.send_message(
                tr("ui_cancelled"),
                buttons=get_back_button("cbs_otvars"),
            )
        elif themssg.startswith(("/", HNDLR)):
            await conv.send_message(
                tr("s_callbackstuffs_154"),
                buttons=get_back_button("cbs_otvars"),
            )
        else:
            await setit(event, var, themssg)
            await conv.send_message(
                tr("s_callbackstuffs_155", p0=name, p1=themssg),
                buttons=get_back_button("cbs_otvars"),
            )


@callback("plg", owner=True)
async def pluginch(event):
    await event.delete()
    pru = event.sender_id
    var = "PLUGIN_CHANNEL"
    name = tr("s_callbackstuffs_116")
    async with event.client.conversation(pru) as conv:
        await conv.send_message(
            tr("s_callbackstuffs_129"),
        )
        response = conv.wait_event(events.NewMessage(chats=pru))
        response = await response
        themssg = response.message.message
        if themssg == "/cancel":
            await conv.send_message(
                tr("ui_cancelled"),
                buttons=get_back_button("cbs_otvars"),
            )
        elif themssg.startswith(("/", HNDLR)):
            await conv.send_message(
                tr("s_callbackstuffs_156"),
                buttons=get_back_button("cbs_otvars"),
            )
        else:
            await setit(event, var, themssg)
            await conv.send_message(
                tr("s_callbackstuffs_157", p0=name, p1=themssg),
                buttons=get_back_button("cbs_otvars"),
            )


@callback("hhndlr", owner=True)
async def hndlrr(event):
    await event.delete()
    pru = event.sender_id
    var = "HNDLR"
    name = tr("s_callbackstuffs_117")
    async with event.client.conversation(pru) as conv:
        await conv.send_message(
            tr("s_callbackstuffs_130", p0=HNDLR),
        )
        response = conv.wait_event(events.NewMessage(chats=pru))
        response = await response
        themssg = response.message.message
        if themssg == "/cancel":
            await conv.send_message(
                tr("ui_cancelled"),
                buttons=get_back_button("cbs_otvars"),
            )
        elif len(themssg) > 1:
            await conv.send_message(
                tr("s_callbackstuffs_158"),
                buttons=get_back_button("cbs_otvars"),
            )
        elif themssg.startswith(("/", "#", "@")):
            await conv.send_message(
                tr("s_callbackstuffs_166"),
                buttons=get_back_button("cbs_otvars"),
            )
        else:
            await setit(event, var, themssg)
            await conv.send_message(
                tr("s_callbackstuffs_167", p0=name, p1=themssg),
                buttons=get_back_button("cbs_otvars"),
            )


@callback("shndlr", owner=True)
async def hndlrr(event):
    await event.delete()
    pru = event.sender_id
    var = "SUDO_HNDLR"
    name = tr("s_callbackstuffs_118")
    async with event.client.conversation(pru) as conv:
        await conv.send_message(
            tr("s_callbackstuffs_131")
        )

        response = conv.wait_event(events.NewMessage(chats=pru))
        response = await response
        themssg = response.message.message
        if themssg == "/cancel":
            await conv.send_message(
                tr("ui_cancelled"),
                buttons=get_back_button("cbs_otvars"),
            )
        elif len(themssg) > 1:
            await conv.send_message(
                tr("s_callbackstuffs_159"),
                buttons=get_back_button("cbs_otvars"),
            )
        elif themssg.startswith(("/", "#", "@")):
            await conv.send_message(
                tr("s_callbackstuffs_168"),
                buttons=get_back_button("cbs_otvars"),
            )
        else:
            await setit(event, var, themssg)
            await conv.send_message(
                tr("s_callbackstuffs_169", p0=name, p1=themssg),
                buttons=get_back_button("cbs_otvars"),
            )


@callback("taglog", owner=True)
async def tagloggrr(e):
    BUTTON = [
        [Button.inline(tr("s_callbackstuffs_54"), data="abs_settag")],
        [Button.inline(tr("s_callbackstuffs_55"), data="deltag")],
        get_back_button("cbs_otvars"),
    ]
    await e.edit(
        tr("s_callbackstuffs_56"),
        buttons=BUTTON,
    )


@callback("deltag", owner=True)
async def _(e):
    kvdb.del_key("TAG_LOG")
    await e.answer(tr("s_callbackstuffs_57"))


@callback("eaddon", owner=True)
async def pmset(event):
    BT = (
        [Button.inline(tr("s_callbackstuffs_58"), data="edof")]
        if kvdb.get_key("ADDONS")
        else [Button.inline(tr("s_callbackstuffs_59"), data="edon")]
    )

    await event.edit(
        tr("s_callbackstuffs_60"),
        buttons=[
            BT,
            [Button.inline(tr("ui_back"), data="cbs_otvars")],
        ],
    )


@callback("edon", owner=True)
async def eddon(event):
    var = "ADDONS"
    await setit(event, var, "True")
    await event.edit(
        tr("s_callbackstuffs_61"),
        buttons=get_back_button("eaddon"),
    )


@callback("edof", owner=True)
async def eddof(event):
    kvdb.set_key("ADDONS", "False")
    await event.edit(
        tr("s_callbackstuffs_62"),
        buttons=get_back_button("eaddon"),
    )


@callback("sudo", owner=True)
async def pmset(event):
    BT = (
        [Button.inline(tr("s_callbackstuffs_63"), data="ofsudo")]
        if kvdb.get_key("SUDO")
        else [Button.inline(tr("s_callbackstuffs_64"), data="onsudo")]
    )

    await event.edit(
        tr("s_callbackstuffs_65", p0=HNDLR),
        buttons=[
            BT,
            [Button.inline(tr("ui_back"), data="cbs_otvars")],
        ],
    )


@callback("onsudo", owner=True)
async def eddon(event):
    var = "SUDO"
    await setit(event, var, "True")
    await event.edit(
        tr("s_callbackstuffs_66"),
        buttons=get_back_button("sudo"),
    )


@callback("ofsudo", owner=True)
async def eddof(event):
    var = "SUDO"
    await setit(event, var, "False")
    await event.edit(
        tr("s_callbackstuffs_67"),
        buttons=get_back_button("sudo"),
    )


@callback("sfgrp", owner=True)
async def sfgrp(event):
    await event.delete()
    name = tr("s_callbackstuffs_119")
    var = "FBAN_GROUP_ID"
    pru = event.sender_id
    async with asst.conversation(pru) as conv:
        await conv.send_message(
            tr("s_callbackstuffs_132", p0=HNDLR),
        )
        response = conv.wait_event(events.NewMessage(chats=pru))
        response = await response
        themssg = response.message.message
        if themssg == "/cancel":
            return await conv.send_message(
                tr("ui_cancelled"),
                buttons=get_back_button("cbs_sfban"),
            )
        await setit(event, var, themssg)
        await conv.send_message(
            tr("s_callbackstuffs_133", p0=name, p1=themssg),
            buttons=get_back_button("cbs_sfban"),
        )


@callback("alvmed", owner=True)
async def media(event):
    await event.delete()
    pru = event.sender_id
    var = "ALIVE_PIC"
    name = tr("s_callbackstuffs_120")
    async with event.client.conversation(pru) as conv:
        await conv.send_message(
            tr("s_callbackstuffs_134"),
        )
        response = await conv.get_response()
        try:
            themssg = response.message
            if themssg == "/cancel":
                return await conv.send_message(
                    tr("s_callbackstuffs_160"),
                    buttons=get_back_button("cbs_alvcstm"),
                )
        except BaseException as er:
            LOGS.exception(er)
        if (
            not (response.text).startswith("/")
            and response.text != ""
            and (not response.media or isinstance(response.media, MessageMediaWebPage))
        ):
            url = text_to_url(response)
        elif response.sticker:
            url = response.file.id
        else:
            media = await event.client.download_media(response, "alvpc")
            try:
                url = uploader.upload_file(media)
                remove(media)
            except BaseException as er:
                LOGS.exception(er)
                return await conv.send_message(
                    "Terminated.",
                    buttons=get_back_button("cbs_alvcstm"),
                )
        await setit(event, var, url)
        await conv.send_message(
            tr("s_callbackstuffs_135", p0=name),
            buttons=get_back_button("cbs_alvcstm"),
        )


@callback("delmed", owner=True)
async def dell(event):
    try:
        kvdb.del_key("ALIVE_PIC")
        return await event.edit(
            get_string("clst_5"), buttons=get_back_button("cbs_alabs_vcstm")
        )
    except BaseException as er:
        LOGS.exception(er)
        return await event.edit(
            get_string("clst_4"),
            buttons=get_back_button("cbs_alabs_vcstm"),
        )


@callback("inpm_in", owner=True)
async def inl_on(event):
    var = "INLINE_PM"
    await setit(event, var, "True")
    await event.edit(
        tr("s_callbackstuffs_68"),
        buttons=[[Button.inline(tr("ui_back"), data="cbs_pmtype")]],
    )


@callback("inpm_no", owner=True)
async def inl_on(event):
    var = "INLINE_PM"
    await setit(event, var, "False")
    await event.edit(
        tr("s_callbackstuffs_69"),
        buttons=[[Button.inline(tr("ui_back"), data="cbs_pmtype")]],
    )


@callback("pmtxt", owner=True)
async def name(event):
    await event.delete()
    pru = event.sender_id
    var = "PM_TEXT"
    name = tr("s_callbackstuffs_121")
    async with event.client.conversation(pru) as conv:
        await conv.send_message(
            tr("s_callbackstuffs_136"),
        )
        response = conv.wait_event(events.NewMessage(chats=pru))
        response = await response
        themssg = response.message.message
        if themssg == "/cancel":
            return await conv.send_message(
                tr("ui_cancelled"),
                buttons=get_back_button("cbs_pmcstm"),
            )
        if len(themssg) > 4090:
            return await conv.send_message(
                tr("s_callbackstuffs_151"),
                buttons=get_back_button("cbs_pmcstm"),
            )
        await setit(event, var, themssg)
        await conv.send_message(
            tr("s_callbackstuffs_137", p0=name, p1=themssg),
            buttons=get_back_button("cbs_pmcstm"),
        )


@callback("swarn", owner=True)
async def name(event):
    m = range(1, 10)
    tultd = [Button.inline(f"{x}", data=f"wrns_{x}") for x in m]
    lst = list(zip(tultd[::3], tultd[1::3], tultd[2::3]))
    lst.append([Button.inline(tr("ui_back"), data="cbs_pmcstm")])
    await event.edit(
        tr("s_callbackstuffs_70"),
        buttons=lst,
    )


@callback(re.compile(b"wrns_(.*)"), owner=True)
async def set_wrns(event):
    value = int(event.data_match.group(1).decode("UTF-8"))
    if dn := kvdb.set_key("PMWARNS", value):
        await event.edit(
            tr("s_callbackstuffs_71", p0=value, p1=value),
            buttons=get_back_button("cbs_pmcstm"),
        )
    else:
        await event.edit(
            tr("s_callbackstuffs_72", p0=HNDLR),
            buttons=get_back_button("cbs_pmcstm"),
        )


@callback("pmmed", owner=True)
async def media(event):
    await event.delete()
    pru = event.sender_id
    var = "PMPIC"
    name = tr("s_callbackstuffs_122")
    async with event.client.conversation(pru) as conv:
        await conv.send_message(
            tr("s_callbackstuffs_138"),
        )
        response = await conv.get_response()
        try:
            themssg = response.message
            if themssg == "/cancel":
                return await conv.send_message(
                    tr("s_callbackstuffs_161"),
                    buttons=get_back_button("cbs_pmcstm"),
                )
        except BaseException as er:
            LOGS.exception(er)
        media = await event.client.download_media(response, "pmpc")
        if (
            not (response.text).startswith("/")
            and response.text != ""
            and (not response.media or isinstance(response.media, MessageMediaWebPage))
        ):
            url = text_to_url(response)
        elif response.sticker:
            url = response.file.id
        else:
            try:
                url = uploader.upload_file(media)
                remove(media)
            except BaseException as er:
                LOGS.exception(er)
                return await conv.send_message(
                    "Terminated.",
                    buttons=get_back_button("cbs_pmcstm"),
                )
        await setit(event, var, url)
        await conv.send_message(
            tr("s_callbackstuffs_139", p0=name),
            buttons=get_back_button("cbs_pmcstm"),
        )


@callback("delpmmed", owner=True)
async def dell(event):
    try:
        kvdb.del_key("PMPIC")
        return await event.edit(
            get_string("clst_5"), buttons=get_back_button("cbs_pmcstm")
        )
    except BaseException as er:
        LOGS.exception(er)
        return await event.edit(
            get_string("clst_4"),
            buttons=[[Button.inline("« Sᴇᴛᴛɪɴɢs", data="setter")]],
        )


@callback("apon", owner=True)
async def apon(event):
    var = "AUTOAPPROVE"
    await setit(event, var, "True")
    await event.edit(
        tr("s_callbackstuffs_73"),
        buttons=[[Button.inline(tr("ui_back"), data="cbs_apauto")]],
    )


@callback("apof", owner=True)
async def apof(event):
    try:
        kvdb.set_key("AUTOAPPROVE", "False")
        return await event.edit(
            tr("s_callbackstuffs_74"),
            buttons=[[Button.inline(tr("ui_back"), data="cbs_apauto")]],
        )
    except BaseException as er:
        LOGS.exception(er)
        return await event.edit(
            get_string("clst_4"),
            buttons=[[Button.inline("« Sᴇᴛᴛɪɴɢs", data="setter")]],
        )


@callback("pml", owner=True)
async def l_vcs(event):
    BT = (
        [Button.inline(tr("s_callbackstuffs_75"), data="pmlogof")]
        if kvdb.get_key("PMLOG")
        else [Button.inline(tr("s_callbackstuffs_76"), data="pmlog")]
    )

    await event.edit(
        tr("s_callbackstuffs_77"),
        buttons=[
            BT,
            [Button.inline(tr("s_callbackstuffs_78"), "abs_pmlgg")],
            [Button.inline(tr("ui_back"), data="cbs_pmcstm")],
        ],
    )


@callback("pmlog", owner=True)
async def pmlog(event):
    await setit(event, "PMLOG", "True")
    await event.edit(
        tr("s_callbackstuffs_79"),
        buttons=[[Button.inline(tr("ui_back"), data="pml")]],
    )


@callback("pmlogof", owner=True)
async def pmlogof(event):
    try:
        kvdb.del_key("PMLOG")
        return await event.edit(
            tr("s_callbackstuffs_80"),
            buttons=[[Button.inline(tr("ui_back"), data="pml")]],
        )
    except BaseException as er:
        LOGS.exception(er)
        return await event.edit(
            get_string("clst_4"),
            buttons=[[Button.inline("« Sᴇᴛᴛɪɴɢs", data="setter")]],
        )


@callback("pmon", owner=True)
async def pmonn(event):
    var = "PMSETTING"
    await setit(event, var, "True")
    await event.edit(
        tr("s_callbackstuffs_81"),
        buttons=[[Button.inline(tr("ui_back"), data="cbs_ppmset")]],
    )


@callback("pmoff", owner=True)
async def pmofff(event):
    var = "PMSETTING"
    await setit(event, var, "False")
    await event.edit(
        tr("s_callbackstuffs_82"),
        buttons=[[Button.inline(tr("ui_back"), data="cbs_ppmset")]],
    )


@callback("botmew", owner=True)
async def hhh(e):
    async with e.client.conversation(e.chat_id) as conv:
        await conv.send_message(tr("s_callbackstuffs_140"))
        msg = await conv.get_response()
        if not msg.media or msg.text.startswith("/"):
            return await conv.send_message(
                tr("ui_cancelled"), buttons=get_back_button("cbs_chatbot")
            )
        kvdb.set_key("STARTMEDIA", msg.file.id)
        await conv.send_message(tr("ui_done"), buttons=get_back_button("cbs_chatbot"))


@callback("botinfe", owner=True)
async def hhh(e):
    async with e.client.conversation(e.chat_id) as conv:
        await conv.send_message(
            tr("s_callbackstuffs_141")
        )
        msg = await conv.get_response()
        if msg.media or msg.text.startswith("/"):
            return await conv.send_message(
                tr("ui_cancelled"), buttons=get_back_button("cbs_chatbot")
            )
        kvdb.set_key("BOT_INFO_START", msg.text)
        await conv.send_message(tr("ui_done"), buttons=get_back_button("cbs_chatbot"))


@callback("pmfs", owner=True)
async def heheh(event):
    Ll = []
    err = ""
    async with event.client.conversation(event.chat_id) as conv:
        await conv.send_message(
            tr("s_callbackstuffs_142")
        )
        await conv.send_message(
            tr("s_callbackstuffs_143")
        )
        try:
            msg = await conv.get_response()
        except AsyncTimeOut:
            return await conv.send_message(tr("s_callbackstuffs_162"))
        if not msg.text or msg.text.startswith("/"):
            timyork = tr("ui_cancelled")
            if msg.text == "/clear":
                kvdb.del_key("PMBOT_FSUB")
                timyork = tr("s_callbackstuffs_123")
            return await conv.send_message(
                tr("ui_cancelled"), buttons=get_back_button("cbs_chatbot")
            )
        for chat in msg.message.split("\n"):
            if chat.startswith("-") or chat.isdigit():
                chat = int(chat)
            try:
                CHSJSHS = await event.client.get_entity(chat)
                Ll.append(get_peer_id(CHSJSHS))
            except Exception as er:
                err += f"**{chat}** : {er}\n"
        if err:
            return await conv.send_message(err)
        kvdb.set_key("PMBOT_FSUB", str(Ll))
        await conv.send_message(
            tr("s_callbackstuffs_144"), buttons=get_back_button("cbs_chatbot")
        )


@callback("bwel", owner=True)
async def name(event):
    await event.delete()
    pru = event.sender_id
    var = "STARTMSG"
    name = tr("s_callbackstuffs_124")
    async with event.client.conversation(pru) as conv:
        await conv.send_message(
            tr("s_callbackstuffs_145"),
        )
        response = conv.wait_event(events.NewMessage(chats=pru))
        response = await response
        themssg = response.message.message
        if themssg == "/cancel":
            return await conv.send_message(
                tr("ui_cancelled"),
                buttons=get_back_button("cbs_chatbot"),
            )
        await setit(event, var, themssg)
        await conv.send_message(
            tr("s_callbackstuffs_146", p0=name, p1=themssg),
            buttons=get_back_button("cbs_chatbot"),
        )


@callback("onchbot", owner=True)
async def chon(event):
    var = "PMBOT"
    await setit(event, var, "True")
    Loader(path="haikx/services/assistant/pmbot.py", key="PM Bot").load()
    if AST_PLUGINS.get("pmbot"):
        for i, e in AST_PLUGINS["pmbot"]:
            event.client.remove_event_handler(i)
        for i, e in AST_PLUGINS["pmbot"]:
            event.client.add_event_handler(i, events.NewMessage(**e))
    await event.edit(
        tr("s_callbackstuffs_83"),
        buttons=[Button.inline(tr("ui_back"), data="cbs_chatbot")],
    )


@callback("ofchbot", owner=True)
async def chon(event):
    var = "PMBOT"
    await setit(event, var, "False")
    if AST_PLUGINS.get("pmbot"):
        for i, e in AST_PLUGINS["pmbot"]:
            event.client.remove_event_handler(i)
    await event.edit(
        tr("s_callbackstuffs_84"),
        buttons=[Button.inline(tr("ui_back"), data="cbs_chatbot")],
    )


@callback("inli_pic", owner=True)
async def media(event):
    await event.delete()
    pru = event.sender_id
    var = "INLINE_PIC"
    name = tr("s_callbackstuffs_125")
    async with event.client.conversation(pru) as conv:
        await conv.send_message(
            tr("s_callbackstuffs_147"),
        )
        response = await conv.get_response()
        try:
            themssg = response.message
            if themssg == "/cancel":
                return await conv.send_message(
                    tr("s_callbackstuffs_164"),
                    buttons=get_back_button("setter"),
                )
        except BaseException as er:
            LOGS.exception(er)
        media = await event.client.download_media(response, "inlpic")
        if (
            not (response.text).startswith("/")
            and response.text != ""
            and (not response.media or isinstance(response.media, MessageMediaWebPage))
        ):
            url = text_to_url(response)
        else:
            try:
                url = uploader.upload_file(media)
                remove(media)
            except BaseException as er:
                LOGS.exception(er)
                return await conv.send_message(
                    "Terminated.",
                    buttons=get_back_button("setter"),
                )
        await setit(event, var, url)
        await conv.send_message(
            tr("s_callbackstuffs_148", p0=name),
            buttons=get_back_button("setter"),
        )


FD_MEDIA = {}


@callback(re.compile("fd(.*)"), owner=True)
async def fdroid_dler(event):
    uri = event.data_match.group(1).decode("utf-8")
    if FD_MEDIA.get(uri):
        return await event.edit(file=FD_MEDIA[uri])
    await event.answer(tr("s_callbackstuffs_85"), alert=True)
    await event.edit(tr("s_callbackstuffs_86"))
    URL = f"https://f-droid.org/packages/{uri}"
    conte = await async_searcher(URL, re_content=True)
    BSC = bs(conte, "html.parser", from_encoding="utf-8")
    dl_ = BSC.find("p", "package-version-download").find("a")["href"]
    title = BSC.find("h3", "package-name").text.strip()
    thumb = BSC.find("img", "package-icon")["src"]
    if thumb.startswith("/"):
        thumb = f"https://f-droid.org{thumb}"
    thumb, _ = await fast_download(thumb, filename=f"{uri}.png")
    s_time = time.time()
    file, _ = await fast_download(
        dl_,
        filename=f"{title}.apk",
        progress_callback=lambda d, t: asyncio.get_event_loop().create_task(
            progress(
                d,
                t,
                event,
                s_time,
                "Downloading...",
            )
        ),
    )

    time.time()
    n_file = await event.client.fast_uploader(
        file, show_progress=True, event=event, message="Uploading...", to_delete=True
    )
    buttons = Button.switch_inline(tr("s_callbackstuffs_87"), query="fdroid", same_peer=True)
    try:
        msg = await event.edit(
            f"**• [{title}]({URL}) •**", file=n_file, thumb=thumb, buttons=buttons
        )
    except Exception as er:
        LOGS.exception(er)
        try:
            msg = await event.client.edit_message(
                await event.get_input_chat(),
                event.message_id,
                f"**• [{title}]({URL}) •**",
                buttons=buttons,
                thumb=thumb,
                file=n_file,
            )
        except Exception as er:
            os.remove(thumb)
            LOGS.exception(er)
            return await event.edit(tr("s_callbackstuffs_88", p0=er), buttons=buttons)
    if msg and hasattr(msg, "media"):
        FD_MEDIA.update({uri: msg.media})
    os.remove(thumb)
