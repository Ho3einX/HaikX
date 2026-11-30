# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

from haikx.localization import tr
import os
import subprocess
import sys
from shutil import rmtree

from decouple import config
from git import Repo

from haikx import *
from haikx.database.stores.registry import HELP
from haikx.extensions.loader import Loader
from haikx.core.environment import *
from haikx.extensions.legacy_loader import load_addons

ASSISTANT_DIR = "haikx/services/assistant"


def _after_load(loader, module, plugin_name=""):
    if not module or plugin_name.startswith("_"):
        return
    from haikx.localization import get_help

    if doc_ := get_help(plugin_name) or module.__doc__:
        try:
            doc = doc_.format(i=HNDLR)
        except Exception as er:
            loader._logger.exception(er)
            loader._logger.info(tr("s_bootstrap_1", p0=plugin_name, p1=module))
            return
        if loader.key in HELP.keys():
            update_cmd = HELP[loader.key]
            try:
                update_cmd.update({plugin_name: doc})
            except BaseException as er:
                loader._logger.exception(er)
        else:
            try:
                HELP.update({loader.key: {plugin_name: doc}})
            except BaseException as em:
                loader._logger.exception(em)


def _load_official(exclude: list[str], include_only: list[str]) -> None:
    from pathlib import Path

    from haikx.extensions.manager import get_manager

    manager = get_manager()
    results = user_client.run_in_loop(manager.load_all(exclude=exclude, include_only=include_only))
    failed = {name: err for name, err in results.items() if err}
    LOGS.info(tr("s_bootstrap_4", p0=len(results) - len(failed), p1=len(failed)))
    for name, err in failed.items():
        LOGS.warning("%s: %s", name, err)
    loader = Loader(key="Official")
    for record in manager.records.values():
        if record.loaded and record.manifest.builtin:
            _after_load(loader, record.module, plugin_name=Path(record.manifest.path).stem)


def load_other_plugins(addons=None, pmbot=None, manager=None, vcbot=None):
    _exclude = kvdb.get_key("EXCLUDE_OFFICIAL") or config("EXCLUDE_OFFICIAL", None)
    _exclude = _exclude.split() if _exclude else []

    # INCLUDE_ONLY is the short form of a long EXCLUDE_OFFICIAL list; underscore plugins always load.
    _in_only = kvdb.get_key("INCLUDE_ONLY") or config("INCLUDE_ONLY", None)
    _in_only = _in_only.split() if _in_only else []
    _load_official(_exclude, _in_only)

    if not USER_MODE and not kvdb.get_key("DISABLE_AST_PLUGINS"):
        _ast_exc = ["pmbot"]
        if _in_only and "games" not in _in_only:
            _ast_exc.append("games")
        Loader(path=ASSISTANT_DIR, key="Assistant").load(
            log=False, exclude=_ast_exc, after_load=_after_load
        )

    # for addons
    if addons:
        if url := kvdb.get_key("ADDONS_URL"):
            subprocess.run(f"git clone -q {url} addons", shell=True)
        if os.path.exists("addons") and not os.path.exists("addons/.git"):
            rmtree("addons")
        if not os.path.exists("addons"):
            try:
                branch = str(Repo().active_branch)
            except Exception:
                branch = "main"
            subprocess.run(
                f"git clone -q -b {branch} https://github.com/Ho3einX/HaikX addons",
                shell=True,
            )
        else:
            subprocess.run("cd addons && git pull -q && cd ..", shell=True)

        if not os.path.exists("addons"):
            subprocess.run(
                "git clone -q https://github.com/Ho3einX/HaikX addons",
                shell=True,
            )
        if os.path.exists("addons/addons.txt"):
            # generally addons req already there so it won't take much time
            # subprocess.run(
            #        "rm -rf /usr/local/lib/python3.*/site-packages/pip/_vendor/.wh*"
            #    )
            subprocess.run(
                f"{sys.executable} -m pip install --no-cache-dir -q -r ./addons/addons.txt",
                shell=True,
            )

        _exclude = kvdb.get_key("EXCLUDE_ADDONS")
        _exclude = _exclude.split() if _exclude else []
        _in_only = kvdb.get_key("INCLUDE_ADDONS")
        _in_only = _in_only.split() if _in_only else []

        Loader(path="addons", key="Addons").load(
            func=load_addons,
            include=_in_only,
            exclude=_exclude,
            after_load=_after_load,
            load_all=True,
        )

    if not USER_MODE:
        # group manager
        if manager:
            Loader(path=f"{ASSISTANT_DIR}/manager", key="Group Manager").load()

        # chat via assistant
        if pmbot:
            Loader(path=f"{ASSISTANT_DIR}/pmbot.py").load(log=False)

    # vc bot
    if vcbot and (vcClient and not vcClient.me.bot):
        try:
            import pytgcalls  # noqa: F401

            if os.path.exists("vcbot"):
                if os.path.exists("vcbot/.git"):
                    subprocess.run("cd vcbot && git pull", shell=True)
                else:
                    rmtree("vcbot")
            if not os.path.exists("vcbot"):
                subprocess.run(
                    "git clone https://github.com/Ho3einX/HaikX vcbot", shell=True
                )
            try:
                if not os.path.exists("vcbot/downloads"):
                    os.mkdir("vcbot/downloads")
                Loader(path="vcbot", key="VCBot").load(after_load=_after_load)
            except FileNotFoundError as e:
                LOGS.error(tr("s_bootstrap_3", p0=e))
        except ModuleNotFoundError:
            LOGS.error(tr("s_bootstrap_2"))
