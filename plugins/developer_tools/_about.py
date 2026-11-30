# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from telethon.errors import BotMethodInvalidError, ChatSendInlineForbiddenError, ChatSendMediaForbiddenError

from .. import LOG_CHANNEL, LOGS, Button, asst, eor, get_string, haikx_cmd

REPOMSG = """
• **HAIKX USERBOT** •\n
• Repo - [Click Here](https://github.com/Ho3einX/HaikX)
• Addons - [Click Here](https://github.com/Ho3einX/HaikX)
• Support - the HaikX issue tracker
"""

RP_BUTTONS = [
    [
        Button.url(get_string("bot_3"), "https://github.com/Ho3einX/HaikX"),
        Button.url("Addons", "https://github.com/Ho3einX/HaikX"),
    ],
    [Button.url("Support Group", "https://github.com/Ho3einX/HaikX/issues")],
]

ULTSTRING = """🎇 **Thanks for Deploying HaikX Userbot!**

• Here, are the Some Basic stuff from, where you can Know, about its Usage."""


@haikx_cmd(
    pattern="repo$",
    manager=True,
)
async def repify(e):
    try:
        q = await e.client.inline_query(asst.me.username, "")
        await q[0].click(e.chat_id)
        return await e.delete()
    except (
        ChatSendInlineForbiddenError,
        ChatSendMediaForbiddenError,
        BotMethodInvalidError,
    ):
        pass
    except Exception as er:
        LOGS.info(f"Error while repo command : {str(er)}")
    await e.eor(REPOMSG)


@haikx_cmd(pattern="haikx$")
async def about_haikx(rs):
    button = Button.inline("Start >>", "initft_2")
    msg = await asst.send_message(
        LOG_CHANNEL,
        ULTSTRING,
        file="https://graph.org/file/54a917cc9dbb94733ea5f.jpg",
        buttons=button,
    )
    if not (rs.chat_id == LOG_CHANNEL and rs.client._bot):
        await eor(rs, f"**[Click Here]({msg.message_link})**")
