# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.

import asyncio
import os
import shutil
import time
from datetime import datetime, timezone as dt_timezone
from random import randint


try:
    from pytz import timezone
except ImportError:
    timezone = None

from telethon.errors import ChannelsTooMuchError, ChatAdminRequiredError, MessageIdInvalidError, MessageNotModifiedError, UserNotParticipantError
from telethon.tl.custom import Button
from telethon.tl.functions.channels import CreateChannelRequest, EditAdminRequest, EditPhotoRequest, InviteToChannelRequest
from telethon.tl.functions.contacts import UnblockRequest
from telethon.tl.types import ChatAdminRights, ChatPhotoEmpty, InputChatUploadedPhoto, InputMessagesFilterDocument
from telethon.utils import get_peer_id
from decouple import config, RepositoryEnv
from haikx import LOGS, HaikXConfig
from haikx.localization import get_string
from haikx.utilities.helper import download_file, inline_mention, updater

db_url = 0
REDIS_KEEPALIVE_KEY = "KEEP_ACTIVE"
REDIS_KEEPALIVE_INTERVAL_SECONDS = 7 * 24 * 60 * 60


async def autoupdate_local_database():
    from haikx import Var, asst, kvdb, user_client

    global db_url
    db_url = (
        kvdb.get_key("TGDB_URL") or Var.TGDB_URL or user_client._cache.get("TGDB_URL")
    )
    if db_url:
        _split = db_url.split("/")
        _channel = _split[-2]
        _id = _split[-1]
        try:
            await asst.edit_message(
                int(_channel) if _channel.isdigit() else _channel,
                message=_id,
                file="database.json",
                text="**Do not delete this file.**",
            )
        except MessageNotModifiedError:
            return
        except MessageIdInvalidError:
            pass
    try:
        LOG_CHANNEL = (
            kvdb.get_key("LOG_CHANNEL")
            or Var.LOG_CHANNEL
            or asst._cache.get("LOG_CHANNEL")
            or "me"
        )
        msg = await asst.send_message(
            LOG_CHANNEL, "**Do not delete this file.**", file="database.json"
        )
        asst._cache["TGDB_URL"] = msg.message_link
        kvdb.set_key("TGDB_URL", msg.message_link)
    except Exception as ex:
        LOGS.error(f"Error on autoupdate_local_database: {ex}")


def update_envs():
    """Update Var. attributes to kvdb"""
    from haikx import kvdb
    _envs = [*list(os.environ)]
    env_file = config._find_file(".")
    if env_file:
        try:
            [_envs.append(_) for _ in list(RepositoryEnv(env_file).data)]
        except Exception:
            pass
    for envs in _envs:
        if (
            envs in ["LOG_CHANNEL", "BOT_TOKEN", "BOTMODE", "DUAL_MODE", "language"]
            or envs in kvdb.keys()
        ):
            if _value := os.environ.get(envs):
                kvdb.set_key(envs, _value)
            else:
                kvdb.set_key(envs, config(envs, default=None))


async def startup_stuff():
    from haikx import kvdb

    for folder in ("assets/auth", "assets/downloads"):
        os.makedirs(folder, exist_ok=True)

    CT = kvdb.get_key("CUSTOM_THUMBNAIL")
    if CT:
        path = "assets/extras/thumbnail.jpg"
        HaikXConfig.thumb = path
        try:
            await download_file(CT, path)
        except Exception as er:
            LOGS.exception(er)
    elif CT is False:
        HaikXConfig.thumb = None
    GT = kvdb.get_key("GDRIVE_AUTH_TOKEN")
    if GT:
        with open("assets/auth/gdrive_creds.json", "w") as t_file:
            t_file.write(GT)

    if kvdb.get_key("AUTH_TOKEN"):
        kvdb.del_key("AUTH_TOKEN")

    MM = kvdb.get_key("MEGA_MAIL")
    MP = kvdb.get_key("MEGA_PASS")
    if MM and MP:
        with open(".megarc", "w") as mega:
            mega.write(f"[Login]\nUsername = {MM}\nPassword = {MP}")

    TZ = kvdb.get_key("TIMEZONE")
    if TZ and timezone:
        try:
            timezone(TZ)
            os.environ["TZ"] = TZ
            time.tzset()
        except AttributeError as er:
            LOGS.debug(er)
        except BaseException:
            LOGS.critical("منطقهٔ زمانی TIMEZONE معتبر نیست. زمان روی UTC تنظیم شد. فهرست مقادیر مجاز در راهنمای پیکربندی آمده است.")
            os.environ["TZ"] = "UTC"
            time.tzset()


async def keep_redis_alive():
    from haikx import kvdb

    if kvdb.name != "Redis":
        return

    interval = kvdb.get_key("REDIS_KEEPALIVE_INTERVAL")
    try:
        interval = int(interval) if interval else REDIS_KEEPALIVE_INTERVAL_SECONDS
    except (TypeError, ValueError):
        interval = REDIS_KEEPALIVE_INTERVAL_SECONDS
    interval = max(interval, 60)

    while True:
        try:
            now = datetime.now(dt_timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
            kvdb.set_key(REDIS_KEEPALIVE_KEY, f"Updated value at {now}")
            LOGS.debug(
                "Redis keepalive updated key '%s' (next run in %s seconds).",
                REDIS_KEEPALIVE_KEY,
                interval,
            )
        except Exception as exc:
            LOGS.warning("Redis keepalive update failed: %s", exc)
        await asyncio.sleep(interval)


async def autobot():
    from haikx import kvdb, user_client

    if kvdb.get_key("BOT_TOKEN"):
        return
    await user_client.start()
    LOGS.info("در حال ساخت ربات دستیار در BotFather، لطفاً کمی صبر کنید.")
    who = user_client.me
    name = who.first_name + "'s Bot"
    if who.username:
        username = who.username + "_bot"
    else:
        username = "haikx_" + (str(who.id))[5:] + "_bot"
    bf = "@BotFather"
    await user_client(UnblockRequest(bf))
    await user_client.send_message(bf, "/cancel")
    await asyncio.sleep(1)
    await user_client.send_message(bf, "/newbot")
    await asyncio.sleep(1)
    isdone = (await user_client.get_messages(bf, limit=1))[0].text
    if isdone.startswith("That I cannot do.") or "20 bots" in isdone:
        LOGS.critical(
            "ساخت خودکار ربات ممکن نشد. یک ربات در BotFather بسازید، توکن آن را در BOT_TOKEN قرار دهید و دوباره اجرا کنید."
        )
        import sys

        sys.exit(1)
    await user_client.send_message(bf, name)
    await asyncio.sleep(1)
    isdone = (await user_client.get_messages(bf, limit=1))[0].text
    if not isdone.startswith("Good."):
        await user_client.send_message(bf, "My Assistant Bot")
        await asyncio.sleep(1)
        isdone = (await user_client.get_messages(bf, limit=1))[0].text
        if not isdone.startswith("Good."):
            LOGS.critical(
                "ساخت خودکار ربات ممکن نشد. یک ربات در BotFather بسازید، توکن آن را در BOT_TOKEN قرار دهید و دوباره اجرا کنید."
            )
            import sys

            sys.exit(1)
    await user_client.send_message(bf, username)
    await asyncio.sleep(1)
    isdone = (await user_client.get_messages(bf, limit=1))[0].text
    await user_client.send_read_acknowledge("botfather")
    if isdone.startswith("Sorry,"):
        ran = randint(1, 100)
        username = "haikx_" + (str(who.id))[6:] + str(ran) + "_bot"
        await user_client.send_message(bf, username)
        await asyncio.sleep(1)
        isdone = (await user_client.get_messages(bf, limit=1))[0].text
    if isdone.startswith("Done!"):
        token = isdone.split("`")[1]
        kvdb.set_key("BOT_TOKEN", token)
        await enable_inline(user_client, username)
        LOGS.info(
            f"ربات دستیار @{username} ساخته شد."
        )
    else:
        LOGS.info(
            "ساخت ربات ممکن نشد. چند ربات قدیمی را در BotFather حذف کنید یا توکن یک ربات را در BOT_TOKEN قرار دهید."
        )

        import sys

        sys.exit(1)


async def autopilot():
    from haikx import asst, kvdb, user_client

    channel = kvdb.get_key("LOG_CHANNEL")
    new_channel = None
    if channel:
        try:
            chat = await user_client.get_entity(channel)
        except BaseException as err:
            LOGS.exception(err)
            kvdb.del_key("LOG_CHANNEL")
            channel = None
    if not channel:

        async def _save(exc):
            kvdb._cache["LOG_CHANNEL"] = user_client.me.id
            await asst.send_message(
                user_client.me.id, f"ساخت گروه گزارش ممکن نشد: {exc}"
            )

        if user_client._bot:
            msg_ = "برای حالت ربات، مقدار LOG_CHANNEL لازم است."
            LOGS.error(msg_)
            return await _save(msg_)
        LOGS.info("در حال ساخت گروه گزارش ...")
        try:
            r = await user_client(
                CreateChannelRequest(
                    title="گزارش‌های HaikX",
                    about="گروه گزارش‌های HaikX",
                    megagroup=True,
                ),
            )
        except ChannelsTooMuchError as er:
            LOGS.critical(
                "تعداد گروه‌ها و کانال‌های شما به سقف رسیده است. از چند مورد خارج شوید و دوباره اجرا کنید."
            )
            return await _save(str(er))
        except BaseException as er:
            LOGS.exception(er)
            LOGS.info(
                "ساخت گروه گزارش ممکن نشد. یک گروه بسازید و شناسهٔ آن را در LOG_CHANNEL قرار دهید."
            )

            return await _save(str(er))
        new_channel = True
        chat = r.chats[0]
        channel = get_peer_id(chat)
        kvdb.set_key("LOG_CHANNEL", channel)
    assistant = True
    try:
        await user_client.get_permissions(int(channel), asst.me.username)
    except UserNotParticipantError:
        try:
            await user_client(InviteToChannelRequest(int(channel), [asst.me.username]))
        except BaseException as er:
            LOGS.info("افزودن ربات دستیار به گروه گزارش ممکن نشد.")
            LOGS.exception(er)
            assistant = False
    except BaseException as er:
        assistant = False
        LOGS.exception(er)
    if assistant and new_channel:
        try:
            achat = await asst.get_entity(int(channel))
        except BaseException as er:
            achat = None
            LOGS.info("ربات دستیار به گروه گزارش دسترسی ندارد.")
            LOGS.exception(er)
        if achat and not achat.admin_rights:
            rights = ChatAdminRights(
                add_admins=True,
                invite_users=True,
                change_info=True,
                ban_users=True,
                delete_messages=True,
                pin_messages=True,
                anonymous=False,
                manage_call=True,
            )
            try:
                await user_client(
                    EditAdminRequest(
                        int(channel), asst.me.username, rights, "Assistant"
                    )
                )
            except ChatAdminRequiredError:
                LOGS.info(
                    "ربات دستیار به دلیل نداشتن دسترسی مدیر در گروه گزارش ارتقا نیافت."
                )
            except BaseException as er:
                LOGS.info("ارتقای ربات دستیار در گروه گزارش ممکن نشد.")
                LOGS.exception(er)
    if isinstance(chat.photo, ChatPhotoEmpty):
        photo = "assets/extras/haikx.jpg"
        ll = await user_client.upload_file(photo)
        try:
            await user_client(
                EditPhotoRequest(int(channel), InputChatUploadedPhoto(ll))
            )
        except BaseException as er:
            LOGS.exception(er)


# customize assistant


async def customize():
    from haikx import asst, kvdb, user_client

    rem = None
    try:
        chat_id = kvdb.get_key("LOG_CHANNEL")
        if asst.me.photo:
            return
        LOGS.info("در حال تنظیم ظاهر ربات دستیار در BotFather ...")
        UL = f"@{asst.me.username}"
        if not user_client.me.username:
            sir = user_client.me.first_name
        else:
            sir = f"@{user_client.me.username}"
        file = "assets/extras/haikx_assistant.jpg"
        if not os.path.exists(file):
            file, _ = await download_file(file, "profile.jpg")
            rem = True
        msg = await asst.send_message(
            chat_id, "تنظیم خودکار ظاهر ربات دستیار در BotFather آغاز شد."
        )
        await asyncio.sleep(1)
        await user_client.send_message("botfather", "/cancel")
        await asyncio.sleep(1)
        await user_client.send_message("botfather", "/setuserpic")
        await asyncio.sleep(1)
        isdone = (await user_client.get_messages("botfather", limit=1))[0].text
        if isdone.startswith("Invalid bot"):
            LOGS.info("تنظیم ظاهر ربات دستیار ممکن نشد و از آن صرف‌نظر شد.")
            return
        await user_client.send_message("botfather", UL)
        await asyncio.sleep(1)
        await user_client.send_file("botfather", file)
        await asyncio.sleep(2)
        await user_client.send_message("botfather", "/setabouttext")
        await asyncio.sleep(1)
        await user_client.send_message("botfather", UL)
        await asyncio.sleep(1)
        await user_client.send_message(
            "botfather", f"سلام. من ربات دستیار {sir} هستم."
        )
        await asyncio.sleep(2)
        await user_client.send_message("botfather", "/setdescription")
        await asyncio.sleep(1)
        await user_client.send_message("botfather", UL)
        await asyncio.sleep(1)
        await user_client.send_message(
            "botfather",
            f"ربات دستیار HaikX برای {sir}",
        )
        await asyncio.sleep(2)
        await msg.edit("تنظیم خودکار ظاهر ربات دستیار انجام شد.")
        if rem:
            os.remove(file)
        LOGS.info("تنظیم ظاهر ربات دستیار انجام شد.")
    except Exception as e:
        LOGS.exception(e)


async def plug(plugin_channels):
    from haikx import user_client
    from haikx.extensions.legacy_loader import load_addons

    if user_client._bot:
        LOGS.info("کانال افزونه در حالت ربات قابل استفاده نیست.")
        return
    if os.path.exists("addons") and not os.path.exists("addons/.git"):
        shutil.rmtree("addons")
    if not os.path.exists("addons"):
        os.mkdir("addons")
    if not os.path.exists("addons/__init__.py"):
        with open("addons/__init__.py", "w") as f:
            f.write("from plugins import *\n\nbot = user_client")
    LOGS.info("در حال بارگذاری افزونه‌ها از کانال افزونه ...")
    for chat in plugin_channels:
        LOGS.info(f"{'•'*4} {chat}")
        try:
            async for x in user_client.iter_messages(
                chat, search=".py", filter=InputMessagesFilterDocument, wait_time=10
            ):
                plugin = "addons/" + x.file.name.replace("_", "-").replace("|", "-")
                if not os.path.exists(plugin):
                    await asyncio.sleep(0.6)
                    if x.text == "#IGNORE":
                        continue
                    plugin = await x.download_media(plugin)
                    try:
                        load_addons(plugin)
                    except Exception as e:
                        LOGS.info(f"بارگذاری افزونهٔ {plugin} از کانال افزونه ناموفق بود.")
                        LOGS.exception(e)
                        os.remove(plugin)
        except Exception as er:
            LOGS.exception(er)



async def ready():
    from haikx import asst, kvdb, user_client

    chat_id = kvdb.get_key("LOG_CHANNEL")
    spam_sent = None
    if not kvdb.get_key("INIT_DEPLOY"):  # Detailed Message at Initial Deploy
        MSG = get_string("deploy_first")
        PHOTO = "assets/extras/haikx.jpg"
        BTTS = Button.inline(get_string("deploy_start_button"), "initft_2")
        kvdb.set_key("INIT_DEPLOY", "Done")
    else:
        MSG = get_string("deploy_ready").format(inline_mention(user_client.me), asst.me.username)
        BTTS, PHOTO = None, None
        prev_spam = kvdb.get_key("LAST_UPDATE_LOG_SPAM")
        if prev_spam:
            try:
                await user_client.delete_messages(chat_id, int(prev_spam))
            except Exception as E:
                LOGS.info("پاک کردن پیام راه‌اندازی قبلی ممکن نشد: %s", E)
        if await updater():
            BTTS = Button.inline(get_string("deploy_update_button"), "updtavail")

    try:
        spam_sent = await asst.send_message(chat_id, MSG, file=PHOTO, buttons=BTTS)
    except ValueError as e:
        try:
            await (await user_client.send_message(chat_id, str(e))).delete()
            spam_sent = await asst.send_message(chat_id, MSG, file=PHOTO, buttons=BTTS)
        except Exception as g:
            LOGS.info(g)
    except Exception as el:
        LOGS.info(el)
        try:
            spam_sent = await user_client.send_message(chat_id, MSG)
        except Exception as ef:
            LOGS.exception(ef)
    if spam_sent and not spam_sent.media:
        kvdb.set_key("LAST_UPDATE_LOG_SPAM", spam_sent.id)


async def WasItRestart(udb):
    key = udb.get_key("_RESTART")
    if not key:
        return
    from haikx import asst, user_client

    try:
        data = key.split("_")
        who = asst if data[0] == "bot" else user_client
        await who.edit_message(
            int(data[1]), int(data[2]), get_string("restart_done")
        )
    except Exception as er:
        LOGS.exception(er)
    udb.del_key("_RESTART")


def _version_changes(udb):
    for _ in [
        "BOT_USERS",
        "BOT_BLS",
        "VC_SUDOS",
        "SUDOS",
        "CLEANCHAT",
        "LOGUSERS",
        "PLUGIN_CHANNEL",
        "CH_SOURCE",
        "CH_DESTINATION",
        "BROADCAST",
    ]:
        key = udb.get_key(_)
        if key and not isinstance(key, list):
            key_str = str(key)
            new_ = [
                int(z) if z.isdigit() or (z.startswith("-") and z[1:].isdigit()) else z
                for z in key_str.split()
            ]
            udb.set_key(_, new_)


async def enable_inline(user_client, username):
    bf = "BotFather"
    await user_client.send_message(bf, "/setinline")
    await asyncio.sleep(1)
    await user_client.send_message(bf, f"@{username}")
    await asyncio.sleep(1)
    await user_client.send_message(bf, "Search")
    await user_client.send_read_acknowledge(bf)
