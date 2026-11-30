# فهرست سازگاری قابلیت‌ها

این فهرست به‌طور خودکار از روی ممیزی نسخهٔ اولیه ساخته می‌شود. برای به‌روزرسانی، دستور زیر را اجرا کنید:

```
python scripts/feature_checklist.py
```

## خلاصه

- حفظ شده: 0
- با نام تازه: 0
- حذف آگاهانه (با دلیل): 4
- پیدا نشده: 430

## پیکربندی‌ها و کلیدهای پایگاه‌داده

همهٔ کلیدهای زیر در نسخهٔ اولیه خوانده یا نوشته می‌شدند و در HaikX با همان نام پشتیبانی می‌شوند، مگر آنکه در بخش تغییرات بالا خلافش آمده باشد.

`ADDONS`, `ADDONS_URL`, `AFK_DB`, `ALIVE_EMOJI`, `ALIVE_PIC`, `ALIVE_TEXT`, `ANTHROPIC_KEY`, `ANTHROPIC_MODEL`, `ANTIFLOOD`, `ASST_CMDS`, `AUTH_TOKEN`, `AUTOAPPROVE`, `AUTOPIC`, `AUTOPOST`, `BLACKLIST_CHATS`, `BLACKLIST_DB`, `BOTCHAT`, `BOTMODE`, `BOT_INFO_START`, `BOT_TOKEN`, `BOT_USERS`, `BROADCAST`, `CARBON_ON_BASH`, `CHATBOT_PERSONAS`, `CHATBOT_PROVIDER`, `CHATBOT_SLEEP`, `CHATBOT_USERS`, `CH_DESTINATION`, `CH_SOURCE`, `CLEANCHAT`, `COMMAND_LOGGER`, `CUSTOM_THUMBNAIL`, `DEEPSEEK_API_KEY`, `DEEP_API`, `DISABLE_AST_PLUGINS`, `DISABLE_PMDEL`, `DUAL_HNDLR`, `DUAL_MODE`, `ECHO`, `EMOJI_IN_HELP`, `EXCLUDE_ADDONS`, `EXCLUDE_OFFICIAL`, `FILE_STORE`, `FILTERS`, `FORCESUB`, `GBAN`, `GDRIVE_AUTH_TOKEN`, `GDRIVE_CLIENT_ID`, `GDRIVE_CLIENT_SECRET`, `GDRIVE_FOLDER_ID`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `GLOBAL_BAN_FEED`, `GMUTE`, `GOODBYE`, `GRAPH_DOMAIN`, `HELP_COLUMNS`, `HELP_ROWS`, `HNDLR`, `INCLUDE_ADDONS`, `INCLUDE_ONLY`, `INIT_DEPLOY`, `INLINE_PIC`, `I_DEV`, `LAST_UPDATE_LOG_SPAM`, `LITE_DEPLOY`, `LOG_CHANNEL`, `LOG_OFF`, `MANAGER`, `MANAGER_LOG`, `MEGA_MAIL`, `MEGA_PASS`, `MNGR_EMOJI`, `MOVE_ARCHIVE`, `MUTE`, `NIGHT_TIME`, `NOTE`, `NSFW`, `OFF_START_LOG`, `ON_MNGR_ADD`, `OPENAI_API_KEY`, `OPENWEATHER_API`, `OQAPI`, `OWNER_ID`, `PLUGIN_CHANNEL`, `PMBOT`, `PMBOT_FSUB`, `PMLOG`, `PMLOGGROUP`, `PMPERMIT`, `PMPIC`, `PMSETTING`, `PMWARNS`, `PM_TEXT`, `PROFANITY`, `RAYSO_ON_BASH`, `REDIS_KEEPALIVE_INTERVAL`, `RMBG_API`, `SETWARN`, `SLEEP_TIME`, `SNIP`, `STARTMEDIA`, `STARTMSG`, `STICKERS`, `SUDO`, `SUDOS`, `SUDO_HNDLR`, `TAG_LOG`, `TAKE_EDITS`, `TGDB_URL`, `THANK_MEMBERS`, `TIMEZONE`, `TWITTER_EMAIL`, `TWITTER_PASSWORD`, `TWITTER_USERNAME`, `UPDATE_ON_RESTART`, `USERNAME_DB`, `USERNAME_LOG`, `USER_MODE`, `VCBOT`, `VC_SESSION`, `VC_SUDOS`, `WARNS`, `WELCOME`, `YT_PASSWORD`, `YT_USERNAME`, `_RESTART`, `_TELEGRAPH_TOKEN`, `artist`, `calc`, `language`

## دستورها

| فایل | نوع | الگو | وضعیت | توضیح |
|---|---|---|---|---|
| `haikx/services/assistant/callbackstuffs.py` | callback | `re.compile('sndplug_(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `updatenow` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `re.compile('changes(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `re.compile('pasta-(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `re.compile('cbs_(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `re.compile('abs_(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `authorise` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `folderid` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `gdrive` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `dmof` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `dmhn` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `emoj` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `plg` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `hhndlr` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `shndlr` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `taglog` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `deltag` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `eaddon` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `edon` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `edof` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `sudo` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `onsudo` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `ofsudo` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `sfgrp` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `alvmed` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `delmed` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `inpm_in` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `inpm_no` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `pmtxt` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `swarn` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `re.compile(b'wrns_(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `pmmed` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `delpmmed` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `apon` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `apof` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `pml` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `pmlog` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `pmlogof` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `pmon` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `pmoff` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `botmew` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `botinfe` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `pmfs` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `bwel` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `onchbot` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `ofchbot` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `inli_pic` | پیدا نشد |  |
| `haikx/services/assistant/callbackstuffs.py` | callback | `re.compile('fd(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/games.py` | haikx_cmd | `akinator` | پیدا نشد |  |
| `haikx/services/assistant/games.py` | asst_cmd | `akinator` | پیدا نشد |  |
| `haikx/services/assistant/games.py` | callback | `re.compile('aki_(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/games.py` | callback | `re.compile('aka_(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/games.py` | in_pattern | `re.compile('aki_?(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/games.py` | asst_cmd | `startgame` | پیدا نشد |  |
| `haikx/services/assistant/games.py` | callback | `delit` | پیدا نشد |  |
| `haikx/services/assistant/games.py` | callback | `re.compile('ctdown(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/games.py` | callback | `re.compile('trzia(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/games.py` | asst_cmd | `cancel` | پیدا نشد |  |
| `haikx/services/assistant/initial.py` | callback | `re.compile('initft_(\\d+)')` | پیدا نشد |  |
| `haikx/services/assistant/initial.py` | callback | `re.compile('initbk_(\\d+)')` | پیدا نشد |  |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `ofox` | پیدا نشد |  |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `fl2lnk ?(.*)` | پیدا نشد |  |
| `haikx/services/assistant/inlinestuff.py` | callback | `re_compile('fl(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `repo` | پیدا نشد |  |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `go` | پیدا نشد |  |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `mods` | پیدا نشد |  |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `app` | پیدا نشد |  |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `run` | پیدا نشد |  |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `fdroid` | پیدا نشد |  |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `twitter` | پیدا نشد |  |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `saavn` | پیدا نشد |  |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `tl` | پیدا نشد |  |
| `haikx/services/assistant/localization.py` | callback | `lang` | پیدا نشد |  |
| `haikx/services/assistant/localization.py` | callback | `re.compile(b'set_(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/manager/_help.py` | asst_cmd | `help` | پیدا نشد |  |
| `haikx/services/assistant/manager/_help.py` | callback | `mngbtn` | پیدا نشد |  |
| `haikx/services/assistant/manager/_help.py` | callback | `mnghome` | پیدا نشد |  |
| `haikx/services/assistant/manager/_help.py` | callback | `re.compile('hlp_(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/manager/admins.py` | haikx_cmd | `d(kick|ban)` | پیدا نشد |  |
| `haikx/services/assistant/manager/admins.py` | callback | `re.compile('cc_(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/manager/afk.py` | asst_cmd | `afk` | پیدا نشد |  |
| `haikx/services/assistant/manager/misc.py` | asst_cmd | `decide` | پیدا نشد |  |
| `haikx/services/assistant/manager/misc.py` | asst_cmd | `echo( (.*)|$)` | پیدا نشد |  |
| `haikx/services/assistant/manager/misc.py` | asst_cmd | `kickme$` | پیدا نشد |  |
| `haikx/services/assistant/manager/misc.py` | asst_cmd | `joke$` | پیدا نشد |  |
| `haikx/services/assistant/manager/stickermanager.py` | asst_cmd | `kang` | پیدا نشد |  |
| `haikx/services/assistant/manager/stickermanager.py` | asst_cmd | `listpack` | پیدا نشد |  |
| `haikx/services/assistant/pmbot.py` | asst_cmd | `None` | پیدا نشد |  |
| `haikx/services/assistant/pmbot.py` | asst_cmd | `None` | پیدا نشد |  |
| `haikx/services/assistant/pmbot.py` | asst_cmd | `ban` | پیدا نشد |  |
| `haikx/services/assistant/pmbot.py` | asst_cmd | `unban` | پیدا نشد |  |
| `haikx/services/assistant/start.py` | callback | `ownerinfo` | پیدا نشد |  |
| `haikx/services/assistant/start.py` | callback | `closeit` | پیدا نشد |  |
| `haikx/services/assistant/start.py` | asst_cmd | `start( (.*)|$)` | پیدا نشد |  |
| `haikx/services/assistant/start.py` | callback | `itkkstyo` | پیدا نشد |  |
| `haikx/services/assistant/start.py` | callback | `mainmenu` | پیدا نشد |  |
| `haikx/services/assistant/start.py` | callback | `stat` | پیدا نشد |  |
| `haikx/services/assistant/start.py` | callback | `bcast` | پیدا نشد |  |
| `haikx/services/assistant/start.py` | callback | `setter` | پیدا نشد |  |
| `haikx/services/assistant/start.py` | callback | `tz` | پیدا نشد |  |
| `haikx/services/assistant/ytdl.py` | in_pattern | `yt` | پیدا نشد |  |
| `haikx/services/assistant/ytdl.py` | callback | `re.compile('ytdl:(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/ytdl.py` | callback | `re.compile('ytdownload:(.*)')` | پیدا نشد |  |
| `haikx/services/assistant/ytdl.py` | callback | `re.compile('ytdl_back:(.*)')` | پیدا نشد |  |
| `plugins/developer_tools/_help.py` | haikx_cmd | `help( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/_inline.py` | in_pattern | `None` | پیدا نشد |  |
| `plugins/developer_tools/_inline.py` | in_pattern | `ultd` | پیدا نشد |  |
| `plugins/developer_tools/_inline.py` | in_pattern | `pasta` | پیدا نشد |  |
| `plugins/developer_tools/_inline.py` | callback | `ownr` | پیدا نشد |  |
| `plugins/developer_tools/_inline.py` | callback | `re.compile('uh_(.*)')` | پیدا نشد |  |
| `plugins/developer_tools/_inline.py` | callback | `re.compile('uplugin_(.*)')` | پیدا نشد |  |
| `plugins/developer_tools/_inline.py` | callback | `None` | پیدا نشد |  |
| `plugins/developer_tools/_inline.py` | callback | `None` | پیدا نشد |  |
| `plugins/developer_tools/_inline.py` | callback | `None` | پیدا نشد |  |
| `plugins/developer_tools/_inline.py` | callback | `None` | پیدا نشد |  |
| `plugins/developer_tools/_inline.py` | callback | `None` | پیدا نشد |  |
| `plugins/developer_tools/_inline.py` | callback | `None` | پیدا نشد |  |
| `plugins/developer_tools/_inline.py` | in_pattern | `stf(.*)` | پیدا نشد |  |
| `plugins/developer_tools/_about.py` | haikx_cmd | `repo$` | پیدا نشد |  |
| `plugins/developer_tools/_about.py` | haikx_cmd | `haikx$` | پیدا نشد |  |
| `plugins/account/_userlogs.py` | callback | `re.compile('leave_ch_(.*)')` | پیدا نشد |  |
| `plugins/account/_userlogs.py` | callback | `do_nothing` | پیدا نشد |  |
| `plugins/messaging/_wspr.py` | haikx_cmd | `wspr( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/_wspr.py` | in_pattern | `wspr` | پیدا نشد |  |
| `plugins/messaging/_wspr.py` | in_pattern | `msg` | پیدا نشد |  |
| `plugins/messaging/_wspr.py` | callback | `re.compile('dd_(.*)')` | پیدا نشد |  |
| `plugins/messaging/_wspr.py` | callback | `re.compile('del_(.*)')` | پیدا نشد |  |
| `plugins/administration/admintools.py` | haikx_cmd | `promote( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/admintools.py` | haikx_cmd | `demote( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/admintools.py` | haikx_cmd | `ban( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/admintools.py` | haikx_cmd | `unban( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/admintools.py` | haikx_cmd | `kick( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/admintools.py` | haikx_cmd | `tban( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/admintools.py` | haikx_cmd | `pin$` | پیدا نشد |  |
| `plugins/administration/admintools.py` | haikx_cmd | `unpin($| (.*))` | پیدا نشد |  |
| `plugins/administration/admintools.py` | haikx_cmd | `tpin( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/admintools.py` | haikx_cmd | `purge( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/admintools.py` | haikx_cmd | `purgeme( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/admintools.py` | haikx_cmd | `purgeall$` | پیدا نشد |  |
| `plugins/administration/admintools.py` | haikx_cmd | `pinned` | پیدا نشد |  |
| `plugins/administration/admintools.py` | haikx_cmd | `listpinned$` | پیدا نشد |  |
| `plugins/administration/admintools.py` | haikx_cmd | `autodelete( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/admintools.py` | haikx_cmd | `kickall( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/afk.py` | haikx_cmd | `afk( (.*)|$)` | پیدا نشد |  |
| `plugins/artificial_intelligence/aiwrapper.py` | haikx_cmd | `gemini( (.*)|$)` | پیدا نشد |  |
| `plugins/artificial_intelligence/aiwrapper.py` | haikx_cmd | `antr( (.*)|$)` | پیدا نشد |  |
| `plugins/artificial_intelligence/aiwrapper.py` | haikx_cmd | `gpt( (.*)|$)` | پیدا نشد |  |
| `plugins/artificial_intelligence/aiwrapper.py` | haikx_cmd | `deepseek( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/antiflood.py` | callback | `re.compile('anti_(.*)')` | پیدا نشد |  |
| `plugins/administration/antiflood.py` | haikx_cmd | `setflood ?(\d+)` | پیدا نشد |  |
| `plugins/administration/antiflood.py` | haikx_cmd | `remflood$` | پیدا نشد |  |
| `plugins/administration/antiflood.py` | haikx_cmd | `getflood$` | پیدا نشد |  |
| `plugins/messaging/asstcmd.py` | haikx_cmd | `addcmd( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/asstcmd.py` | haikx_cmd | `remcmd( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/asstcmd.py` | haikx_cmd | `listcmd$` | پیدا نشد |  |
| `plugins/multimedia/audiotools.py` | haikx_cmd | `makevoice$` | پیدا نشد |  |
| `plugins/multimedia/audiotools.py` | haikx_cmd | `atrim( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/audiotools.py` | haikx_cmd | `extractaudio$` | پیدا نشد |  |
| `plugins/administration/autoban.py` | haikx_cmd | `autokick (on|off)$` | پیدا نشد |  |
| `plugins/account/autopic.py` | haikx_cmd | `autopic( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/beautify.py` | haikx_cmd | `(rc|c)arbon` | پیدا نشد |  |
| `plugins/multimedia/beautify.py` | haikx_cmd | `ccarbon( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/beautify.py` | haikx_cmd | `rayso` | پیدا نشد |  |
| `plugins/administration/blacklist.py` | haikx_cmd | `blacklist( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/blacklist.py` | haikx_cmd | `remblacklist( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/blacklist.py` | haikx_cmd | `listblacklist$` | پیدا نشد |  |
| `plugins/developer_tools/bot.py` | callback | `alive` | پیدا نشد |  |
| `plugins/developer_tools/bot.py` | haikx_cmd | `alive( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/bot.py` | haikx_cmd | `ping$` | پیدا نشد |  |
| `plugins/developer_tools/bot.py` | haikx_cmd | `cmds$` | پیدا نشد |  |
| `plugins/developer_tools/bot.py` | haikx_cmd | `restart$` | پیدا نشد |  |
| `plugins/developer_tools/bot.py` | haikx_cmd | `shutdown$` | پیدا نشد |  |
| `plugins/developer_tools/bot.py` | haikx_cmd | `logs( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/bot.py` | in_pattern | `alive` | پیدا نشد |  |
| `plugins/developer_tools/bot.py` | haikx_cmd | `update( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/bot.py` | callback | `updtavail` | پیدا نشد |  |
| `plugins/messaging/broadcast.py` | haikx_cmd | `addblacklist( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/broadcast.py` | haikx_cmd | `remblacklist( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/broadcast.py` | haikx_cmd | `listblacklist$` | پیدا نشد |  |
| `plugins/messaging/broadcast.py` | haikx_cmd | `addch( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/broadcast.py` | haikx_cmd | `remch( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/broadcast.py` | haikx_cmd | `listchannels$` | پیدا نشد |  |
| `plugins/messaging/broadcast.py` | haikx_cmd | `forward$` | پیدا نشد |  |
| `plugins/messaging/broadcast.py` | haikx_cmd | `broadcast( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/button.py` | haikx_cmd | `button` | پیدا نشد |  |
| `plugins/developer_tools/calculator.py` | haikx_cmd | `calc` | پیدا نشد |  |
| `plugins/developer_tools/calculator.py` | in_pattern | `calc` | پیدا نشد |  |
| `plugins/developer_tools/calculator.py` | callback | `re.compile('calc(.*)')` | پیدا نشد |  |
| `plugins/developer_tools/calculator.py` | callback | `recalc` | پیدا نشد |  |
| `plugins/messaging/channelhacks.py` | haikx_cmd | `shift (.*)` | پیدا نشد |  |
| `plugins/messaging/channelhacks.py` | haikx_cmd | `asource (.*)` | پیدا نشد |  |
| `plugins/messaging/channelhacks.py` | haikx_cmd | `dsource( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/channelhacks.py` | haikx_cmd | `listsource` | پیدا نشد |  |
| `plugins/messaging/channelhacks.py` | haikx_cmd | `adest (.*)` | پیدا نشد |  |
| `plugins/messaging/channelhacks.py` | haikx_cmd | `ddest( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/channelhacks.py` | haikx_cmd | `listdest` | پیدا نشد |  |
| `plugins/artificial_intelligence/chatbot.py` | haikx_cmd | `repai` | پیدا نشد |  |
| `plugins/artificial_intelligence/chatbot.py` | haikx_cmd | `addai` | پیدا نشد |  |
| `plugins/artificial_intelligence/chatbot.py` | haikx_cmd | `remai` | پیدا نشد |  |
| `plugins/artificial_intelligence/chatbot.py` | haikx_cmd | `listai` | پیدا نشد |  |
| `plugins/administration/chats.py` | haikx_cmd | `delchat` | پیدا نشد |  |
| `plugins/administration/chats.py` | haikx_cmd | `getlink( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/chats.py` | haikx_cmd | `create (b|g|c)(?: |$)(.*)` | پیدا نشد |  |
| `plugins/administration/chats.py` | haikx_cmd | `setgpic( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/chats.py` | haikx_cmd | `delgpic( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/chats.py` | haikx_cmd | `unbanall$` | پیدا نشد |  |
| `plugins/administration/chats.py` | haikx_cmd | `rmusers( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/cleanaction.py` | haikx_cmd | `addclean$` | پیدا نشد |  |
| `plugins/administration/cleanaction.py` | haikx_cmd | `remclean$` | پیدا نشد |  |
| `plugins/administration/cleanaction.py` | haikx_cmd | `listclean$` | پیدا نشد |  |
| `plugins/multimedia/compressor.py` | haikx_cmd | `compress( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/converter.py` | haikx_cmd | `thumbnail$` | پیدا نشد |  |
| `plugins/multimedia/converter.py` | haikx_cmd | `rename( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/converter.py` | haikx_cmd | `convert( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/converter.py` | haikx_cmd | `doc( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/converter.py` | haikx_cmd | `open( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/core.py` | haikx_cmd | `install` | پیدا نشد |  |
| `plugins/developer_tools/core.py` | haikx_cmd | `unload( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/core.py` | haikx_cmd | `uninstall( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/core.py` | haikx_cmd | `load( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/core.py` | haikx_cmd | `getaddons( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/database.py` | haikx_cmd | `setdb( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/database.py` | haikx_cmd | `deldb( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/database.py` | haikx_cmd | `rendb( (.*)|$)` | پیدا نشد |  |
| `None` | haikx_cmd | `delayspam( (.*)|$)` | حذف آگاهانه | ارسال تکراری و زمان‌دار پیام (اسپم) است و با قوانین تلگرام و هدف امنیتی پروژه سازگار نیست. |
| `None` | haikx_cmd | `stopspam$` | حذف آگاهانه | به همراه دستور ارسال تکراری حذف شد. |
| `plugins/developer_tools/devtools.py` | haikx_cmd | `sysinfo$` | پیدا نشد |  |
| `plugins/developer_tools/devtools.py` | haikx_cmd | `bash` | پیدا نشد |  |
| `plugins/developer_tools/devtools.py` | haikx_cmd | `eval` | پیدا نشد |  |
| `plugins/developer_tools/devtools.py` | haikx_cmd | `cpp` | پیدا نشد |  |
| `plugins/multimedia/downloadupload.py` | haikx_cmd | `download( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/downloadupload.py` | haikx_cmd | `dl( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/downloadupload.py` | haikx_cmd | `ul( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/echo.py` | haikx_cmd | `addecho( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/echo.py` | haikx_cmd | `remecho( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/echo.py` | haikx_cmd | `listecho$` | پیدا نشد |  |
| `plugins/messaging/extra.py` | haikx_cmd | `del$` | پیدا نشد |  |
| `plugins/messaging/extra.py` | haikx_cmd | `copy$` | پیدا نشد |  |
| `plugins/messaging/extra.py` | haikx_cmd | `edit` | پیدا نشد |  |
| `plugins/messaging/extra.py` | haikx_cmd | `reply$` | پیدا نشد |  |
| `plugins/messaging/fakeaction.py` | haikx_cmd | `f(typing|audio|contact|document|game|location|sticker|photo|round|video)( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/fileshare.py` | haikx_cmd | `store$` | پیدا نشد |  |
| `plugins/messaging/fileshare.py` | haikx_cmd | `delstored ?(.*)` | پیدا نشد |  |
| `plugins/messaging/fileshare.py` | haikx_cmd | `liststored$` | پیدا نشد |  |
| `plugins/messaging/fileshare.py` | in_pattern | `filestore` | پیدا نشد |  |
| `plugins/messaging/filter.py` | haikx_cmd | `addfilter( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/filter.py` | haikx_cmd | `remfilter( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/filter.py` | haikx_cmd | `listfilter$` | پیدا نشد |  |
| `plugins/multimedia/fontgen.py` | haikx_cmd | `font( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/forcesubscribe.py` | haikx_cmd | `fsub( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/forcesubscribe.py` | haikx_cmd | `remfsub$` | پیدا نشد |  |
| `plugins/administration/forcesubscribe.py` | haikx_cmd | `checkfsub$` | پیدا نشد |  |
| `plugins/administration/forcesubscribe.py` | in_pattern | `fsub( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/forcesubscribe.py` | callback | `re.compile('unm_(.*)')` | پیدا نشد |  |
| `plugins/multimedia/gdrive.py` | haikx_cmd | `gdown( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/gdrive.py` | haikx_cmd | `gdlist$` | پیدا نشد |  |
| `plugins/multimedia/gdrive.py` | haikx_cmd | `gdul( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/gdrive.py` | haikx_cmd | `gdsearch( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/gdrive.py` | haikx_cmd | `gdfolder$` | پیدا نشد |  |
| `plugins/multimedia/giftools.py` | haikx_cmd | `(bw|invert)gif$` | پیدا نشد |  |
| `plugins/multimedia/giftools.py` | haikx_cmd | `rvgif$` | پیدا نشد |  |
| `plugins/multimedia/giftools.py` | haikx_cmd | `gif( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/giftools.py` | haikx_cmd | `vtog$` | پیدا نشد |  |
| `plugins/multimedia/glitch.py` | haikx_cmd | `glitch$` | پیدا نشد |  |
| `plugins/administration/globaltools.py` | haikx_cmd | `gpromote( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/globaltools.py` | haikx_cmd | `gdemote( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/globaltools.py` | haikx_cmd | `ungban( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/globaltools.py` | haikx_cmd | `gban( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/globaltools.py` | haikx_cmd | `g(admin|)cast( (.*)|$)` | حذف آگاهانه | ارسال یک پیام به همهٔ گروه‌ها مصداق ارسال انبوه بدون درخواست است و حساب را در معرض محدودیت قرار می‌دهد. |
| `plugins/administration/globaltools.py` | haikx_cmd | `gucast( (.*)|$)` | حذف آگاهانه | ارسال یک پیام به همهٔ گفتگوهای خصوصی مصداق ارسال انبوه است. |
| `plugins/administration/globaltools.py` | haikx_cmd | `gkick( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/globaltools.py` | haikx_cmd | `gmute( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/globaltools.py` | haikx_cmd | `ungmute( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/globaltools.py` | haikx_cmd | `listgban$` | پیدا نشد |  |
| `plugins/administration/globaltools.py` | haikx_cmd | `gstat( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/globaltools.py` | haikx_cmd | `gblacklist$` | پیدا نشد |  |
| `plugins/administration/globaltools.py` | haikx_cmd | `ungblacklist$` | پیدا نشد |  |
| `plugins/messaging/greetings.py` | haikx_cmd | `setwelcome` | پیدا نشد |  |
| `plugins/messaging/greetings.py` | haikx_cmd | `clearwelcome$` | پیدا نشد |  |
| `plugins/messaging/greetings.py` | haikx_cmd | `getwelcome$` | پیدا نشد |  |
| `plugins/messaging/greetings.py` | haikx_cmd | `setgoodbye` | پیدا نشد |  |
| `plugins/messaging/greetings.py` | haikx_cmd | `cleargoodbye$` | پیدا نشد |  |
| `plugins/messaging/greetings.py` | haikx_cmd | `getgoodbye$` | پیدا نشد |  |
| `plugins/messaging/greetings.py` | haikx_cmd | `thankmembers (on|off)` | پیدا نشد |  |
| `plugins/multimedia/imagetools.py` | haikx_cmd | `color$` | پیدا نشد |  |
| `plugins/multimedia/imagetools.py` | haikx_cmd | `(grey|blur|negative|danger|mirror|quad|sketch|flip|toon)$` | پیدا نشد |  |
| `plugins/multimedia/imagetools.py` | haikx_cmd | `csample (.*)` | پیدا نشد |  |
| `plugins/multimedia/imagetools.py` | haikx_cmd | `blue$` | پیدا نشد |  |
| `plugins/multimedia/imagetools.py` | haikx_cmd | `border( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/imagetools.py` | haikx_cmd | `pixelator( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/locks.py` | haikx_cmd | `(un|)lock( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/logo.py` | haikx_cmd | `logo( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/mediatools.py` | haikx_cmd | `mediainfo( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/mediatools.py` | haikx_cmd | `rotate( (.*)|$)` | پیدا نشد |  |
| `plugins/entertainment/misc.py` | haikx_cmd | `eod$` | پیدا نشد |  |
| `plugins/entertainment/misc.py` | haikx_cmd | `pntrst( (.*)|$)` | پیدا نشد |  |
| `plugins/entertainment/misc.py` | haikx_cmd | `gadget( (.*)|$)` | پیدا نشد |  |
| `plugins/entertainment/misc.py` | haikx_cmd | `randomuser` | پیدا نشد |  |
| `plugins/entertainment/misc.py` | haikx_cmd | `ascii( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/mute.py` | haikx_cmd | `dmute( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/mute.py` | haikx_cmd | `undmute( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/mute.py` | haikx_cmd | `tmute` | پیدا نشد |  |
| `plugins/administration/mute.py` | haikx_cmd | `unmute( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/mute.py` | haikx_cmd | `mute( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/nightmode.py` | haikx_cmd | `nmtime( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/nightmode.py` | haikx_cmd | `addnm( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/nightmode.py` | haikx_cmd | `remnm( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/nightmode.py` | haikx_cmd | `listnm$` | پیدا نشد |  |
| `plugins/messaging/notes.py` | haikx_cmd | `addnote( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/notes.py` | haikx_cmd | `remnote( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/notes.py` | haikx_cmd | `listnote$` | پیدا نشد |  |
| `plugins/administration/nsfwfilter.py` | haikx_cmd | `addnsfw( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/nsfwfilter.py` | haikx_cmd | `remnsfw` | پیدا نشد |  |
| `plugins/messaging/other.py` | haikx_cmd | `(send|dm)( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/other.py` | haikx_cmd | `fwdreply( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/other.py` | haikx_cmd | `(f|)save$` | پیدا نشد |  |
| `plugins/multimedia/pdftools.py` | haikx_cmd | `pdf( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/pdftools.py` | haikx_cmd | `pdtext( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/pdftools.py` | haikx_cmd | `pdscan( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/pdftools.py` | haikx_cmd | `pdsave( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/pdftools.py` | haikx_cmd | `pdsend( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `pmpermit( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `(start|stop|clear)archive$` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `(a|approve)(?: |$)` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `(da|disapprove)(?: |$)` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `block( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `unblock( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `listapproved$` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | callback | `re.compile(b'approve_(.*)')` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | callback | `re.compile(b'disapprove_(.*)')` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | callback | `re.compile(b'block_(.*)')` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | callback | `re.compile(b'unblock_(.*)')` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | callback | `deletedissht` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | in_pattern | `re.compile('ip_(.*)')` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | callback | `re.compile('admin_only(.*)')` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | callback | `re.compile('don_(.*)')` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | callback | `re.compile('pmbk_(.*)')` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `logpm$` | پیدا نشد |  |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `nologpm$` | پیدا نشد |  |
| `plugins/messaging/polls.py` | haikx_cmd | `poll( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/profanityfilter.py` | haikx_cmd | `(add|rem)profanity$` | پیدا نشد |  |
| `plugins/account/profile.py` | haikx_cmd | `setbio( (.*)|$)` | پیدا نشد |  |
| `plugins/account/profile.py` | haikx_cmd | `setname ?((.|//)*)` | پیدا نشد |  |
| `plugins/account/profile.py` | haikx_cmd | `setpic$` | پیدا نشد |  |
| `plugins/account/profile.py` | haikx_cmd | `delpfp( (.*)|$)` | پیدا نشد |  |
| `plugins/account/profile.py` | haikx_cmd | `poto( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/qrcode.py` | haikx_cmd | `qrcode( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/qrcode.py` | haikx_cmd | `addqr( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/qrcode.py` | haikx_cmd | `qrdecode$` | پیدا نشد |  |
| `plugins/multimedia/resize.py` | haikx_cmd | `size$` | پیدا نشد |  |
| `plugins/multimedia/resize.py` | haikx_cmd | `resize( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/schedulemsg.py` | haikx_cmd | `schedule( (.*)|$)` | پیدا نشد |  |
| `plugins/entertainment/search.py` | haikx_cmd | `github (.*)` | پیدا نشد |  |
| `plugins/entertainment/search.py` | haikx_cmd | `google( (.*)|$)` | پیدا نشد |  |
| `plugins/entertainment/search.py` | haikx_cmd | `img( (.*)|$)` | پیدا نشد |  |
| `plugins/entertainment/search.py` | haikx_cmd | `reverse$` | پیدا نشد |  |
| `plugins/entertainment/search.py` | haikx_cmd | `saavn( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/snips.py` | haikx_cmd | `addsnip( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/snips.py` | haikx_cmd | `remsnip( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/snips.py` | haikx_cmd | `listsnip` | پیدا نشد |  |
| `plugins/multimedia/specialtools.py` | haikx_cmd | `getaudio$` | پیدا نشد |  |
| `plugins/multimedia/specialtools.py` | haikx_cmd | `addaudio$` | پیدا نشد |  |
| `plugins/multimedia/specialtools.py` | haikx_cmd | `dob( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/specialtools.py` | haikx_cmd | `sticker( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/specialtools.py` | haikx_cmd | `wall( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/specialtools.py` | haikx_cmd | `q( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/stickertools.py` | haikx_cmd | `packkang` | پیدا نشد |  |
| `plugins/multimedia/stickertools.py` | haikx_cmd | `kang` | پیدا نشد |  |
| `plugins/multimedia/stickertools.py` | haikx_cmd | `round$` | پیدا نشد |  |
| `plugins/multimedia/stickertools.py` | haikx_cmd | `destroy$` | پیدا نشد |  |
| `plugins/multimedia/stickertools.py` | haikx_cmd | `tiny$` | پیدا نشد |  |
| `plugins/account/stories.py` | haikx_cmd | `setstory` | پیدا نشد |  |
| `plugins/account/stories.py` | haikx_cmd | `storydl` | پیدا نشد |  |
| `plugins/administration/sudo.py` | haikx_cmd | `addsudo( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/sudo.py` | haikx_cmd | `delsudo( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/sudo.py` | haikx_cmd | `listsudo$` | پیدا نشد |  |
| `plugins/messaging/tag.py` | haikx_cmd | `tag(on|off|all|bots|rec|admins|owner)( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/tools.py` | haikx_cmd | `tr( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/tools.py` | haikx_cmd | `id( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/tools.py` | haikx_cmd | `bots( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/tools.py` | haikx_cmd | `hl( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/tools.py` | haikx_cmd | `circle$` | پیدا نشد |  |
| `plugins/developer_tools/tools.py` | haikx_cmd | `ls( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/tools.py` | haikx_cmd | `sg(|u)(?:\s|$)([\s\S]*)` | پیدا نشد |  |
| `plugins/developer_tools/tools.py` | haikx_cmd | `webshot( (.*)|$)` | پیدا نشد |  |
| `plugins/entertainment/twitter.py` | haikx_cmd | `tw( (.*)|$)` | پیدا نشد |  |
| `plugins/entertainment/twitter.py` | haikx_cmd | `twdetail( (.*)|$)` | پیدا نشد |  |
| `plugins/entertainment/twitter.py` | haikx_cmd | `twuser( (.*)|$)` | پیدا نشد |  |
| `plugins/entertainment/twitter.py` | haikx_cmd | `twl( (.*)|$)` | پیدا نشد |  |
| `plugins/entertainment/unsplash.py` | haikx_cmd | `unsplash( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/usage.py` | haikx_cmd | `usage` | پیدا نشد |  |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `kickme$` | پیدا نشد |  |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `date$` | پیدا نشد |  |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `listreserved$` | پیدا نشد |  |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `stats$` | پیدا نشد |  |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `paste( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `info( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `invite( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `rmbg($| (.*))` | پیدا نشد |  |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `telegraph( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `json( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `suggest( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `ipinfo( (.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `cpy$` | پیدا نشد |  |
| `plugins/developer_tools/utilities.py` | asst_cmd | `pst$` | پیدا نشد |  |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `pst$` | پیدا نشد |  |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `thumb$` | پیدا نشد |  |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `getmsg( ?(.*)|$)` | پیدا نشد |  |
| `plugins/developer_tools/variables.py` | haikx_cmd | `get($| (.*))` | پیدا نشد |  |
| `plugins/administration/vctools.py` | haikx_cmd | `stopvc$` | پیدا نشد |  |
| `plugins/administration/vctools.py` | haikx_cmd | `vcinvite$` | پیدا نشد |  |
| `plugins/administration/vctools.py` | haikx_cmd | `startvc$` | پیدا نشد |  |
| `plugins/administration/vctools.py` | haikx_cmd | `vctitle(?: |$)(.*)` | پیدا نشد |  |
| `plugins/multimedia/videotools.py` | haikx_cmd | `sample( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/videotools.py` | haikx_cmd | `vshots( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/videotools.py` | haikx_cmd | `vtrim( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/warn.py` | haikx_cmd | `warn( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/warn.py` | haikx_cmd | `resetwarn( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/warn.py` | haikx_cmd | `warns( (.*)|$)` | پیدا نشد |  |
| `plugins/administration/warn.py` | haikx_cmd | `setwarn( (.*)|$)` | پیدا نشد |  |
| `plugins/entertainment/weather.py` | haikx_cmd | `weather ?(.*)` | پیدا نشد |  |
| `plugins/entertainment/weather.py` | haikx_cmd | `air ?(.*)` | پیدا نشد |  |
| `plugins/multimedia/webupload.py` | haikx_cmd | `webupload( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/words.py` | haikx_cmd | `meaning( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/words.py` | haikx_cmd | `(syno|anto)nym` | پیدا نشد |  |
| `plugins/messaging/words.py` | haikx_cmd | `ud (.*)` | پیدا نشد |  |
| `plugins/messaging/writer.py` | haikx_cmd | `gethtml( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/writer.py` | haikx_cmd | `image( (.*)|$)` | پیدا نشد |  |
| `plugins/messaging/writer.py` | haikx_cmd | `write( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/youtube.py` | haikx_cmd | `yt(a|v|sa|sv) ?(.*)` | پیدا نشد |  |
| `plugins/multimedia/ziptools.py` | haikx_cmd | `zip( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/ziptools.py` | haikx_cmd | `unzip( (.*)|$)` | پیدا نشد |  |
| `plugins/multimedia/ziptools.py` | haikx_cmd | `addzip$` | پیدا نشد |  |
| `plugins/multimedia/ziptools.py` | haikx_cmd | `dozip( (.*)|$)` | پیدا نشد |  |
