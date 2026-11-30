# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import tr
from .. import get_help

__doc__ = get_help("help_database")


import re

from .. import HNDLR, Redis, eor, get_string, kvdb, haikx_cmd


@haikx_cmd(pattern="setdb( (.*)|$)", fullsudo=True)
async def _(ult):
    match = ult.pattern_match.group(1).strip()
    if not match:
        return await ult.eor(tr("s_database_2"))
    try:
        delim = " " if re.search("[|]", match) is None else " | "
        data = match.split(delim, maxsplit=1)
        if data[0] in ["--extend", "-e"]:
            data = data[1].split(maxsplit=1)
            data[1] = f"{str(kvdb.get_key(data[0]))} {data[1]}"
        kvdb.set_key(data[0], data[1])
        await ult.eor(
            tr("s_database_3", p0=data[0], p1=data[1])
        )

    except BaseException:
        await ult.eor(get_string("com_7"))


@haikx_cmd(pattern="deldb( (.*)|$)", fullsudo=True)
async def _(ult):
    key = ult.pattern_match.group(1).strip()
    if not key:
        return await ult.eor(tr("s_database_4"), time=5)
    from haikx.security.confirm import confirmed_or_warn, split_confirmation

    key, _confirmed = split_confirmation(key)
    if not key:
        return await ult.eor(tr("s_database_4"), time=5)
    _ = key.split(maxsplit=1)
    if _[0] == "-m" and len(_) > 1 and not await confirmed_or_warn(
        ult, tr("sec_what_deldb_many", p0=_[1]), f"{HNDLR}deldb -m {_[1]} --yes"
    ):
        return
    try:
        if _[0] == "-m":
            for key in _[1].split():
                k = kvdb.del_key(key)
            key = _[1]
        else:
            k = kvdb.del_key(key)
        if k == 0:
            return await ult.eor(tr("s_database_5"))
        await ult.eor(tr("s_database_6", p0=key))
    except BaseException:
        await ult.eor(get_string("com_7"))


@haikx_cmd(pattern="rendb( (.*)|$)", fullsudo=True)
async def _(ult):
    match = ult.pattern_match.group(1).strip()
    if not match:
        return await ult.eor(tr("s_database_7"))
    delim = " " if re.search("[|]", match) is None else " | "
    data = match.split(delim)
    if Redis(data[0]):
        try:
            kvdb.rename(data[0], data[1])
            await eor(
                ult,
                tr("s_database_1", p0=data[0], p1=data[1]),
            )

        except BaseException:
            await ult.eor(get_string("com_7"))
    else:
        await ult.eor(tr("s_database_8"))
