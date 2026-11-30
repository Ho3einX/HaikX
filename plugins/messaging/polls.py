# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import tr
from haikx.localization import get_help

__doc__ = get_help("polls")
from telethon.tl.types import InputMediaPoll, Poll, PollAnswer, TextWithEntities

from .. import get_string, haikx_cmd


@haikx_cmd(
    pattern="poll( (.*)|$)",
)
async def uri_poll(e):
    if not e.client._bot and e.is_private:
        return await e.eor(tr("s_polls_1"), time=15)
    match = e.pattern_match.group(1).strip()
    if not match:
        return await e.eor(tr("s_polls_2"), time=5)
    if ";" not in match:
        return await e.eor(tr("s_polls_3"), time=5)
    ques = match.split(";")[0]
    option = match.split(";")[1::]
    publ = None
    quizo = None
    karzo = None
    mpp = None
    if "|" in match:
        ptype = match.split(" | ")[1]
        option = match.split("|")[0].split(";")[1::]
        if "_" in ptype:
            karzo = [int(ptype.split("_")[1]) - 1]  # 0-based index into the options
            ptype = ptype.split("_")[0]
        if ptype not in ["public", "quiz", "multiple"]:
            return await e.eor(tr("s_polls_4"), time=5)
        if ptype == "multiple":
            mpp = True
        elif ptype == "public":
            publ = True
        elif ptype == "quiz":
            quizo = True
    if len(option) <= 1:
        return await e.eor(tr("s_polls_5"), time=5)
    m = await e.eor(get_string("com_1"))
    OUT = [PollAnswer(TextWithEntities(option[on], entities=[]), str(on).encode()) for on in range(len(option))]
    await e.respond(
        file=InputMediaPoll(
            Poll(20, TextWithEntities(ques, entities=[]), OUT, hash=0, multiple_choice=mpp, public_voters=publ, quiz=quizo),
            correct_answers=karzo,
        ),
    )
    await m.delete()
