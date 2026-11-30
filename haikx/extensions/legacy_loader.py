# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from importlib import util
from sys import modules

# for addons

configPaths = [
    "ub",
    "var",
    "support",
    "userbot",
    "telebot",
    "fridaybot",
    "uniborg.util",
    "telebot.utils",
    "userbot.utils",
    "userbot.events",
    "userbot.config",
    "fridaybot.utils",
    "fridaybot.Config",
    "userbot.uniborgConfig",
]


def load_addons(plugin_name):
    base_name = plugin_name.split("/")[-1].split("\\")[-1].replace(".py", "")
    if base_name.startswith("__"):
        return
    from haikx import utilities as fns

    from haikx import HNDLR, LOGS, asst, kvdb, user_client
    from haikx.extensions import compat_layer as config
    from haikx.commands.assistant import asst_cmd, callback, in_pattern
    from haikx.commands.decorators import haikx_cmd
    from haikx.extensions.compat_layer import Config, admin_cmd, sudo_cmd
    from haikx.utilities.messages import eod, eor
    from haikx.core.config import Var
    from haikx.database.stores.registry import HELP

    name = plugin_name.replace("/", ".").replace("\\", ".").replace(".py", "")
    spec = util.spec_from_file_location(name, plugin_name)
    mod = util.module_from_spec(spec)
    for path in configPaths:
        modules[path] = config
    mod.LOG_CHANNEL = kvdb.get_key("LOG_CHANNEL")
    mod.kvdb = kvdb
    mod.asst = asst
    mod.tgbot = asst
    mod.user_client = user_client
    mod.ub = user_client
    mod.bot = user_client
    mod.udB = kvdb
    mod.borg = user_client
    mod.telebot = user_client
    mod.jarvis = user_client
    mod.friday = user_client
    mod.eod = eod
    mod.edit_delete = eod
    mod.LOGS = LOGS
    mod.in_pattern = in_pattern
    mod.hndlr = HNDLR
    mod.handler = HNDLR
    mod.HNDLR = HNDLR
    mod.CMD_HNDLR = HNDLR
    mod.Config = Config
    mod.Var = Var
    mod.eor = eor
    mod.edit_or_reply = eor
    mod.asst_cmd = asst_cmd
    mod.haikx_cmd = haikx_cmd
    mod.on_cmd = haikx_cmd
    mod.callback = callback
    mod.Redis = kvdb.get_key
    mod.admin_cmd = admin_cmd
    mod.sudo_cmd = sudo_cmd
    mod.HELP = HELP.get("Addons", {})
    mod.CMD_HELP = HELP.get("Addons", {})

    spec.loader.exec_module(mod)
    modules[name] = mod
    doc = modules[name].__doc__.format(i=HNDLR) if modules[name].__doc__ else ""
    if "Addons" in HELP.keys():
        update_cmd = HELP["Addons"]
        try:
            update_cmd.update({base_name: doc})
        except BaseException:
            pass
    else:
        try:
            HELP.update({"Addons": {base_name: doc}})
        except BaseException as em:
            pass
