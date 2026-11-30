# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import get_help

__doc__ = get_help("variables")

from haikx.localization import tr
import os

from .. import eor, get_string, kvdb, haikx_cmd, HNDLR


@haikx_cmd(pattern="get($| (.*))", fullsudo=True)
async def get_var(event):
    try:
        opt = event.text.split(maxsplit=2)[1]
    except IndexError:
        return await event.eor(tr("s_variables_9", p0=HNDLR))
    x = await event.eor(get_string("com_1"))
    if opt != "keys":
        try:
            varname = event.text.split(maxsplit=2)[2]
        except IndexError:
            return await eor(x, tr("s_variables_1"), time=5)
    if opt == "var":
        c = 0
        # try redis
        val = kvdb.get_key(varname)
        if val is not None:
            c += 1
            await x.edit(
                tr("s_variables_2", p0=varname, p1=val)
            )
        # try env vars
        val = os.getenv(varname)
        if val is not None:
            c += 1
            await x.edit(
                tr("s_variables_3", p0=varname, p1=val)
            )

        if c == 0:
            await eor(x, tr("s_variables_1"), time=5)

    elif opt == "type":
        c = 0
        # try redis
        val = kvdb.get_key(varname)
        if val is not None:
            c += 1
            await x.edit(tr("s_variables_4", p0=varname))
        # try env vars
        val = os.getenv(varname)
        if val is not None:
            c += 1
            await x.edit(tr("s_variables_5", p0=varname))

        if c == 0:
            await eor(x, tr("s_variables_1"), time=5)

    elif opt == "db":
        val = kvdb.get(varname)
        if val is not None:
            await x.edit(tr("s_variables_6", p0=varname, p1=val))
        else:
            await eor(x, tr("s_variables_7"), time=5)

    elif opt == "keys":
        keys = sorted(kvdb.keys())
        msg = "".join(
            f"• `{i}`" + "\n"
            for i in keys
            if not i.isdigit()
            and not i.startswith("-")
            and not i.startswith("_")
            and not i.startswith("GBAN_REASON_")
        )

        await x.edit(tr("s_variables_8", p0=msg))
