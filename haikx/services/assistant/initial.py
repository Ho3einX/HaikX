# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

import re

from haikx.services.assistant import *

STRINGS = {
    1: """🎇 **Thanks for Deploying HaikX Userbot!**

• Here, are the Some Basic stuff from, where you can Know, about its Usage.""",
    2: """🎉** About HaikX**

🧿 HaikX is Pluggable and powerful Telethon Userbot, made in Python from Scratch. It is Aimed to Increase Security along with Addition of Other Useful Features.
""",
    3: """**💡• FAQs •**

-> [Username Tracker](https://github.com/Ho3einX/HaikX/tree/main/documentation)
-> [Keeping Custom Addons Repo](https://github.com/Ho3einX/HaikX/tree/main/documentation)
-> [Disabling Deploy message](https://github.com/Ho3einX/HaikX/tree/main/documentation)
-> [Setting up TimeZone](https://github.com/Ho3einX/HaikX/tree/main/documentation)
-> [About Inline PmPermit](https://github.com/Ho3einX/HaikX/tree/main/documentation)
-> [About Dual Mode](https://github.com/Ho3einX/HaikX/tree/main/documentation)
-> [Custom Thumbnail](https://github.com/Ho3einX/HaikX/tree/main/documentation)
-> [About FullSudo](https://github.com/Ho3einX/HaikX/tree/main/documentation)
-> [Setting Up PmBot](https://github.com/Ho3einX/HaikX/tree/main/documentation)
-> [Also Check](https://github.com/Ho3einX/HaikX/tree/main/documentation)

**• To Know About Updates**""",
    4: f"""• `To Know All Available Commands`

  - `{HNDLR}help`
  - `{HNDLR}cmds`""",
    5: """• **For Any Other Query or Suggestion**
  - Move to **the HaikX issue tracker**.

• Thanks for Reaching till END.""",
}


@callback(re.compile("initft_(\\d+)"))
async def init_depl(e):
    CURRENT = int(e.data_match.group(1))
    if CURRENT == 5:
        return await e.edit(
            STRINGS[5],
            buttons=Button.inline("<< Back", "initbk_4"),
            link_preview=False,
        )

    await e.edit(
        STRINGS[CURRENT],
        buttons=[
            Button.inline("<<", f"initbk_{str(CURRENT - 1)}"),
            Button.inline(">>", f"initft_{str(CURRENT + 1)}"),
        ],
        link_preview=False,
    )


@callback(re.compile("initbk_(\\d+)"))
async def ineiq(e):
    CURRENT = int(e.data_match.group(1))
    if CURRENT == 1:
        return await e.edit(
            STRINGS[1],
            buttons=Button.inline("Start Back >>", "initft_2"),
            link_preview=False,
        )

    await e.edit(
        STRINGS[CURRENT],
        buttons=[
            Button.inline("<<", f"initbk_{str(CURRENT - 1)}"),
            Button.inline(">>", f"initft_{str(CURRENT + 1)}"),
        ],
        link_preview=False,
    )
