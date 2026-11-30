# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import tr
import re

from haikx.services.assistant import Button, HaikXConfig, callback, get_back_button, get_languages, get_string, kvdb


@callback("lang", owner=True)
async def setlang(event):
    languages = get_languages()
    tultd = [
        Button.inline(
            f"{languages[ult]['natively']} [{ult.lower()}]",
            data=f"set_{ult}",
        )
        for ult in languages
    ]
    buttons = list(zip(tultd[::2], tultd[1::2]))
    if len(tultd) % 2 == 1:
        buttons.append((tultd[-1],))
    buttons.append([Button.inline(tr("s_localization_1"), data="mainmenu")])
    await event.edit(get_string("ast_4"), buttons=buttons)


@callback(re.compile(b"set_(.*)"), owner=True)
async def settt(event):
    lang = event.data_match.group(1).decode("UTF-8")
    languages = get_languages()
    HaikXConfig.lang = lang
    kvdb.del_key("language") if lang == "en" else kvdb.set_key("language", lang)
    await event.edit(
        tr("s_localization_2", p0=languages[lang]['natively'], p1=lang),
        buttons=get_back_button("lang"),
    )
