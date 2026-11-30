# فهرست سازگاری قابلیت‌ها

این فهرست به‌طور خودکار از روی ممیزی نسخهٔ اولیه ساخته می‌شود. برای به‌روزرسانی، دستور زیر را اجرا کنید:

```
python scripts/feature_checklist.py
```

## خلاصه

- حفظ شده: 425
- با نام تازه: 5
- حذف آگاهانه (با دلیل): 4
- پیدا نشده: 0

## تغییرات مستند

- دستورهای برگشت‌ناپذیر delchat، purgeall، delpfp all و deldb -m پیش از اجرا تأیید با --yes می‌خواهند؛ الگوی purgeall برای پذیرفتن این واژه باز شد.
- دستورهای eval، bash و cpp فقط با ALLOW_CODE_EXECUTION=true و فقط از حساب مالک اجرا می‌شوند؛ پیش‌فرض خاموش است.
- دستورهای install، getaddons، load، unload و uninstall حالا از مدیر افزونه می‌گذرند: افزونهٔ بیرونی غیرفعال نصب می‌شود و تا تأیید مجوزهایش اجرا نمی‌شود. نصب اجباری بدون بررسی (install f) و دریافت از نشانی غیر https حذف شد.
- دستورهای فهرست مستثنای انتشار در broadcast به addchblacklist، remchblacklist و listchblacklist تغییر نام دادند، چون remblacklist و listblacklist هم‌نام دستورهای افزونهٔ blacklist بودند و هر دو با هم اجرا می‌شدند.

## پیکربندی‌ها و کلیدهای پایگاه‌داده

همهٔ کلیدهای زیر در نسخهٔ اولیه خوانده یا نوشته می‌شدند و در HaikX با همان نام پشتیبانی می‌شوند، مگر آنکه در بخش تغییرات بالا خلافش آمده باشد.

`ADDONS`, `ADDONS_URL`, `AFK_DB`, `ALIVE_EMOJI`, `ALIVE_PIC`, `ALIVE_TEXT`, `ANTHROPIC_KEY`, `ANTHROPIC_MODEL`, `ANTIFLOOD`, `ASST_CMDS`, `AUTH_TOKEN`, `AUTOAPPROVE`, `AUTOPIC`, `AUTOPOST`, `BLACKLIST_CHATS`, `BLACKLIST_DB`, `BOTCHAT`, `BOTMODE`, `BOT_INFO_START`, `BOT_TOKEN`, `BOT_USERS`, `BROADCAST`, `CARBON_ON_BASH`, `CHATBOT_PERSONAS`, `CHATBOT_PROVIDER`, `CHATBOT_SLEEP`, `CHATBOT_USERS`, `CH_DESTINATION`, `CH_SOURCE`, `CLEANCHAT`, `COMMAND_LOGGER`, `CUSTOM_THUMBNAIL`, `DEEPSEEK_API_KEY`, `DEEP_API`, `DISABLE_AST_PLUGINS`, `DISABLE_PMDEL`, `DUAL_HNDLR`, `DUAL_MODE`, `ECHO`, `EMOJI_IN_HELP`, `EXCLUDE_ADDONS`, `EXCLUDE_OFFICIAL`, `FILE_STORE`, `FILTERS`, `FORCESUB`, `GBAN`, `GDRIVE_AUTH_TOKEN`, `GDRIVE_CLIENT_ID`, `GDRIVE_CLIENT_SECRET`, `GDRIVE_FOLDER_ID`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `GLOBAL_BAN_FEED`, `GMUTE`, `GOODBYE`, `GRAPH_DOMAIN`, `HELP_COLUMNS`, `HELP_ROWS`, `HNDLR`, `INCLUDE_ADDONS`, `INCLUDE_ONLY`, `INIT_DEPLOY`, `INLINE_PIC`, `I_DEV`, `LAST_UPDATE_LOG_SPAM`, `LITE_DEPLOY`, `LOG_CHANNEL`, `LOG_OFF`, `MANAGER`, `MANAGER_LOG`, `MEGA_MAIL`, `MEGA_PASS`, `MNGR_EMOJI`, `MOVE_ARCHIVE`, `MUTE`, `NIGHT_TIME`, `NOTE`, `NSFW`, `OFF_START_LOG`, `ON_MNGR_ADD`, `OPENAI_API_KEY`, `OPENWEATHER_API`, `OQAPI`, `OWNER_ID`, `PLUGIN_CHANNEL`, `PMBOT`, `PMBOT_FSUB`, `PMLOG`, `PMLOGGROUP`, `PMPERMIT`, `PMPIC`, `PMSETTING`, `PMWARNS`, `PM_TEXT`, `PROFANITY`, `RAYSO_ON_BASH`, `REDIS_KEEPALIVE_INTERVAL`, `RMBG_API`, `SETWARN`, `SLEEP_TIME`, `SNIP`, `STARTMEDIA`, `STARTMSG`, `STICKERS`, `SUDO`, `SUDOS`, `SUDO_HNDLR`, `TAG_LOG`, `TAKE_EDITS`, `TGDB_URL`, `THANK_MEMBERS`, `TIMEZONE`, `TWITTER_EMAIL`, `TWITTER_PASSWORD`, `TWITTER_USERNAME`, `UPDATE_ON_RESTART`, `USERNAME_DB`, `USERNAME_LOG`, `USER_MODE`, `VCBOT`, `VC_SESSION`, `VC_SUDOS`, `WARNS`, `WELCOME`, `YT_PASSWORD`, `YT_USERNAME`, `_RESTART`, `_TELEGRAPH_TOKEN`, `artist`, `calc`, `language`

## دستورها

| فایل | نوع | الگو | وضعیت | توضیح |
|---|---|---|---|---|
| `haikx/services/assistant/callbackstuffs.py` | callback | `re.compile('sndplug_(.*)')` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `updatenow` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `re.compile('changes(.*)')` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `re.compile('pasta-(.*)')` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `re.compile('cbs_(.*)')` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `re.compile('abs_(.*)')` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `authorise` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `folderid` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `gdrive` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `dmof` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `dmhn` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `emoj` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `plg` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `hhndlr` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `shndlr` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `taglog` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `deltag` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `eaddon` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `edon` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `edof` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `sudo` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `onsudo` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `ofsudo` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `sfgrp` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `alvmed` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `delmed` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `inpm_in` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `inpm_no` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `pmtxt` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `swarn` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `re.compile(b'wrns_(.*)')` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `pmmed` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `delpmmed` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `apon` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `apof` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `pml` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `pmlog` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `pmlogof` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `pmon` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `pmoff` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `botmew` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `botinfe` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `pmfs` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `bwel` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `onchbot` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `ofchbot` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `inli_pic` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/callbackstuffs.py` | callback | `re.compile('fd(.*)')` | حفظ شد | haikx/services/assistant/callbackstuffs.py |
| `haikx/services/assistant/games.py` | haikx_cmd | `akinator` | حفظ شد | haikx/services/assistant/games.py |
| `haikx/services/assistant/games.py` | asst_cmd | `akinator` | حفظ شد | haikx/services/assistant/games.py |
| `haikx/services/assistant/games.py` | callback | `re.compile('aki_(.*)')` | حفظ شد | haikx/services/assistant/games.py |
| `haikx/services/assistant/games.py` | callback | `re.compile('aka_(.*)')` | حفظ شد | haikx/services/assistant/games.py |
| `haikx/services/assistant/games.py` | in_pattern | `re.compile('aki_?(.*)')` | حفظ شد | haikx/services/assistant/games.py |
| `haikx/services/assistant/games.py` | asst_cmd | `startgame` | حفظ شد | haikx/services/assistant/games.py |
| `haikx/services/assistant/games.py` | callback | `delit` | حفظ شد | haikx/services/assistant/games.py |
| `haikx/services/assistant/games.py` | callback | `re.compile('ctdown(.*)')` | حفظ شد | haikx/services/assistant/games.py |
| `haikx/services/assistant/games.py` | callback | `re.compile('trzia(.*)')` | حفظ شد | haikx/services/assistant/games.py |
| `haikx/services/assistant/games.py` | asst_cmd | `cancel` | حفظ شد | haikx/services/assistant/games.py |
| `haikx/services/assistant/initial.py` | callback | `re.compile('initft_(\\d+)')` | حفظ شد | haikx/services/assistant/initial.py |
| `haikx/services/assistant/initial.py` | callback | `re.compile('initbk_(\\d+)')` | حفظ شد | haikx/services/assistant/initial.py |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `ofox` | حفظ شد | haikx/services/assistant/inlinestuff.py |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `fl2lnk ?(.*)` | حفظ شد | haikx/services/assistant/inlinestuff.py |
| `haikx/services/assistant/inlinestuff.py` | callback | `re_compile('fl(.*)')` | حفظ شد | haikx/services/assistant/inlinestuff.py |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `repo` | حفظ شد | haikx/services/assistant/inlinestuff.py |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `go` | حفظ شد | haikx/services/assistant/inlinestuff.py |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `mods` | حفظ شد | haikx/services/assistant/inlinestuff.py |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `app` | حفظ شد | haikx/services/assistant/inlinestuff.py |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `run` | حفظ شد | haikx/services/assistant/inlinestuff.py |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `fdroid` | حفظ شد | haikx/services/assistant/inlinestuff.py |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `twitter` | حفظ شد | haikx/services/assistant/inlinestuff.py |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `saavn` | حفظ شد | haikx/services/assistant/inlinestuff.py |
| `haikx/services/assistant/inlinestuff.py` | in_pattern | `tl` | حفظ شد | haikx/services/assistant/inlinestuff.py |
| `haikx/services/assistant/localization.py` | callback | `lang` | حفظ شد | haikx/services/assistant/localization.py |
| `haikx/services/assistant/localization.py` | callback | `re.compile(b'set_(.*)')` | حفظ شد | haikx/services/assistant/localization.py |
| `haikx/services/assistant/manager/_help.py` | asst_cmd | `help` | حفظ شد | haikx/services/assistant/manager/_help.py |
| `haikx/services/assistant/manager/_help.py` | callback | `mngbtn` | حفظ شد | haikx/services/assistant/manager/_help.py |
| `haikx/services/assistant/manager/_help.py` | callback | `mnghome` | حفظ شد | haikx/services/assistant/manager/_help.py |
| `haikx/services/assistant/manager/_help.py` | callback | `re.compile('hlp_(.*)')` | حفظ شد | haikx/services/assistant/manager/_help.py |
| `haikx/services/assistant/manager/admins.py` | haikx_cmd | `d(kick|ban)` | حفظ شد | haikx/services/assistant/manager/admins.py |
| `haikx/services/assistant/manager/admins.py` | callback | `re.compile('cc_(.*)')` | حفظ شد | haikx/services/assistant/manager/admins.py |
| `haikx/services/assistant/manager/afk.py` | asst_cmd | `afk` | حفظ شد | haikx/services/assistant/manager/afk.py |
| `haikx/services/assistant/manager/misc.py` | asst_cmd | `decide` | حفظ شد | haikx/services/assistant/manager/misc.py |
| `haikx/services/assistant/manager/misc.py` | asst_cmd | `echo( (.*)|$)` | حفظ شد | haikx/services/assistant/manager/misc.py |
| `haikx/services/assistant/manager/misc.py` | asst_cmd | `kickme$` | حفظ شد | haikx/services/assistant/manager/misc.py |
| `haikx/services/assistant/manager/misc.py` | asst_cmd | `joke$` | حفظ شد | haikx/services/assistant/manager/misc.py |
| `haikx/services/assistant/manager/stickermanager.py` | asst_cmd | `kang` | حفظ شد | haikx/services/assistant/manager/stickermanager.py |
| `haikx/services/assistant/manager/stickermanager.py` | asst_cmd | `listpack` | حفظ شد | haikx/services/assistant/manager/stickermanager.py |
| `haikx/services/assistant/pmbot.py` | asst_cmd | `None` | حفظ شد | haikx/services/assistant/pmbot.py |
| `haikx/services/assistant/pmbot.py` | asst_cmd | `None` | حفظ شد | haikx/services/assistant/pmbot.py |
| `haikx/services/assistant/pmbot.py` | asst_cmd | `ban` | حفظ شد | haikx/services/assistant/pmbot.py |
| `haikx/services/assistant/pmbot.py` | asst_cmd | `unban` | حفظ شد | haikx/services/assistant/pmbot.py |
| `haikx/services/assistant/start.py` | callback | `ownerinfo` | حفظ شد | haikx/services/assistant/start.py |
| `haikx/services/assistant/start.py` | callback | `closeit` | حفظ شد | haikx/services/assistant/start.py |
| `haikx/services/assistant/start.py` | asst_cmd | `start( (.*)|$)` | حفظ شد | haikx/services/assistant/start.py |
| `haikx/services/assistant/start.py` | callback | `itkkstyo` | حفظ شد | haikx/services/assistant/start.py |
| `haikx/services/assistant/start.py` | callback | `mainmenu` | حفظ شد | haikx/services/assistant/start.py |
| `haikx/services/assistant/start.py` | callback | `stat` | حفظ شد | haikx/services/assistant/start.py |
| `haikx/services/assistant/start.py` | callback | `bcast` | حفظ شد | haikx/services/assistant/start.py |
| `haikx/services/assistant/start.py` | callback | `setter` | حفظ شد | haikx/services/assistant/start.py |
| `haikx/services/assistant/start.py` | callback | `tz` | حفظ شد | haikx/services/assistant/start.py |
| `haikx/services/assistant/ytdl.py` | in_pattern | `yt` | حفظ شد | haikx/services/assistant/ytdl.py |
| `haikx/services/assistant/ytdl.py` | callback | `re.compile('ytdl:(.*)')` | حفظ شد | haikx/services/assistant/ytdl.py |
| `haikx/services/assistant/ytdl.py` | callback | `re.compile('ytdownload:(.*)')` | حفظ شد | haikx/services/assistant/ytdl.py |
| `haikx/services/assistant/ytdl.py` | callback | `re.compile('ytdl_back:(.*)')` | حفظ شد | haikx/services/assistant/ytdl.py |
| `plugins/developer_tools/_help.py` | haikx_cmd | `help( (.*)|$)` | حفظ شد | plugins/developer_tools/_help.py |
| `plugins/developer_tools/_inline.py` | in_pattern | `None` | حفظ شد | plugins/developer_tools/_inline.py |
| `plugins/developer_tools/_inline.py` | in_pattern | `ultd` | حفظ شد | plugins/developer_tools/_inline.py |
| `plugins/developer_tools/_inline.py` | in_pattern | `pasta` | حفظ شد | plugins/developer_tools/_inline.py |
| `plugins/developer_tools/_inline.py` | callback | `ownr` | حفظ شد | plugins/developer_tools/_inline.py |
| `plugins/developer_tools/_inline.py` | callback | `re.compile('uh_(.*)')` | حفظ شد | plugins/developer_tools/_inline.py |
| `plugins/developer_tools/_inline.py` | callback | `re.compile('uplugin_(.*)')` | حفظ شد | plugins/developer_tools/_inline.py |
| `plugins/developer_tools/_inline.py` | callback | `None` | حفظ شد | plugins/developer_tools/_inline.py |
| `plugins/developer_tools/_inline.py` | callback | `None` | حفظ شد | plugins/developer_tools/_inline.py |
| `plugins/developer_tools/_inline.py` | callback | `None` | حفظ شد | plugins/developer_tools/_inline.py |
| `plugins/developer_tools/_inline.py` | callback | `None` | حفظ شد | plugins/developer_tools/_inline.py |
| `plugins/developer_tools/_inline.py` | callback | `None` | حفظ شد | plugins/developer_tools/_inline.py |
| `plugins/developer_tools/_inline.py` | callback | `None` | حفظ شد | plugins/developer_tools/_inline.py |
| `plugins/developer_tools/_inline.py` | in_pattern | `stf(.*)` | حفظ شد | plugins/developer_tools/_inline.py |
| `plugins/developer_tools/_about.py` | haikx_cmd | `repo$` | حفظ شد | plugins/developer_tools/_about.py |
| `plugins/developer_tools/_about.py` | haikx_cmd | `haikx$` | حفظ شد | plugins/developer_tools/_about.py |
| `plugins/account/_userlogs.py` | callback | `re.compile('leave_ch_(.*)')` | حفظ شد | plugins/account/_userlogs.py |
| `plugins/account/_userlogs.py` | callback | `do_nothing` | حفظ شد | plugins/account/_userlogs.py |
| `plugins/messaging/_wspr.py` | haikx_cmd | `wspr( (.*)|$)` | حفظ شد | plugins/messaging/_wspr.py |
| `plugins/messaging/_wspr.py` | in_pattern | `wspr` | حفظ شد | plugins/messaging/_wspr.py |
| `plugins/messaging/_wspr.py` | in_pattern | `msg` | حفظ شد | plugins/messaging/_wspr.py |
| `plugins/messaging/_wspr.py` | callback | `re.compile('dd_(.*)')` | حفظ شد | plugins/messaging/_wspr.py |
| `plugins/messaging/_wspr.py` | callback | `re.compile('del_(.*)')` | حفظ شد | plugins/messaging/_wspr.py |
| `plugins/administration/admintools.py` | haikx_cmd | `promote( (.*)|$)` | حفظ شد | plugins/administration/admintools.py |
| `plugins/administration/admintools.py` | haikx_cmd | `demote( (.*)|$)` | حفظ شد | plugins/administration/admintools.py |
| `plugins/administration/admintools.py` | haikx_cmd | `ban( (.*)|$)` | حفظ شد | plugins/administration/admintools.py |
| `plugins/administration/admintools.py` | haikx_cmd | `unban( (.*)|$)` | حفظ شد | plugins/administration/admintools.py |
| `plugins/administration/admintools.py` | haikx_cmd | `kick( (.*)|$)` | حفظ شد | plugins/administration/admintools.py |
| `plugins/administration/admintools.py` | haikx_cmd | `tban( (.*)|$)` | حفظ شد | plugins/administration/admintools.py |
| `plugins/administration/admintools.py` | haikx_cmd | `pin$` | حفظ شد | plugins/administration/admintools.py |
| `plugins/administration/admintools.py` | haikx_cmd | `unpin($| (.*))` | حفظ شد | plugins/administration/admintools.py |
| `plugins/administration/admintools.py` | haikx_cmd | `tpin( (.*)|$)` | حفظ شد | plugins/administration/admintools.py |
| `plugins/administration/admintools.py` | haikx_cmd | `purge( (.*)|$)` | حفظ شد | plugins/administration/admintools.py |
| `plugins/administration/admintools.py` | haikx_cmd | `purgeme( (.*)|$)` | حفظ شد | plugins/administration/admintools.py |
| `plugins/administration/admintools.py` | haikx_cmd | `purgeall$` | تغییر نام | الگوی تازه: `purgeall( (.*)|$)` |
| `plugins/administration/admintools.py` | haikx_cmd | `pinned` | حفظ شد | plugins/administration/admintools.py |
| `plugins/administration/admintools.py` | haikx_cmd | `listpinned$` | حفظ شد | plugins/administration/admintools.py |
| `plugins/administration/admintools.py` | haikx_cmd | `autodelete( (.*)|$)` | حفظ شد | plugins/administration/admintools.py |
| `plugins/administration/admintools.py` | haikx_cmd | `kickall( (.*)|$)` | حفظ شد | plugins/administration/admintools.py |
| `plugins/messaging/afk.py` | haikx_cmd | `afk( (.*)|$)` | حفظ شد | plugins/messaging/afk.py |
| `plugins/artificial_intelligence/aiwrapper.py` | haikx_cmd | `gemini( (.*)|$)` | حفظ شد | plugins/artificial_intelligence/aiwrapper.py |
| `plugins/artificial_intelligence/aiwrapper.py` | haikx_cmd | `antr( (.*)|$)` | حفظ شد | plugins/artificial_intelligence/aiwrapper.py |
| `plugins/artificial_intelligence/aiwrapper.py` | haikx_cmd | `gpt( (.*)|$)` | حفظ شد | plugins/artificial_intelligence/aiwrapper.py |
| `plugins/artificial_intelligence/aiwrapper.py` | haikx_cmd | `deepseek( (.*)|$)` | حفظ شد | plugins/artificial_intelligence/aiwrapper.py |
| `plugins/administration/antiflood.py` | callback | `re.compile('anti_(.*)')` | حفظ شد | plugins/administration/antiflood.py |
| `plugins/administration/antiflood.py` | haikx_cmd | `setflood ?(\d+)` | حفظ شد | plugins/administration/antiflood.py |
| `plugins/administration/antiflood.py` | haikx_cmd | `remflood$` | حفظ شد | plugins/administration/antiflood.py |
| `plugins/administration/antiflood.py` | haikx_cmd | `getflood$` | حفظ شد | plugins/administration/antiflood.py |
| `plugins/messaging/asstcmd.py` | haikx_cmd | `addcmd( (.*)|$)` | حفظ شد | plugins/messaging/asstcmd.py |
| `plugins/messaging/asstcmd.py` | haikx_cmd | `remcmd( (.*)|$)` | حفظ شد | plugins/messaging/asstcmd.py |
| `plugins/messaging/asstcmd.py` | haikx_cmd | `listcmd$` | حفظ شد | plugins/messaging/asstcmd.py |
| `plugins/multimedia/audiotools.py` | haikx_cmd | `makevoice$` | حفظ شد | plugins/multimedia/audiotools.py |
| `plugins/multimedia/audiotools.py` | haikx_cmd | `atrim( (.*)|$)` | حفظ شد | plugins/multimedia/audiotools.py |
| `plugins/multimedia/audiotools.py` | haikx_cmd | `extractaudio$` | حفظ شد | plugins/multimedia/audiotools.py |
| `plugins/administration/autoban.py` | haikx_cmd | `autokick (on|off)$` | حفظ شد | plugins/administration/autoban.py |
| `plugins/account/autopic.py` | haikx_cmd | `autopic( (.*)|$)` | حفظ شد | plugins/account/autopic.py |
| `plugins/multimedia/beautify.py` | haikx_cmd | `(rc|c)arbon` | حفظ شد | plugins/multimedia/beautify.py |
| `plugins/multimedia/beautify.py` | haikx_cmd | `ccarbon( (.*)|$)` | حفظ شد | plugins/multimedia/beautify.py |
| `plugins/multimedia/beautify.py` | haikx_cmd | `rayso` | حفظ شد | plugins/multimedia/beautify.py |
| `plugins/administration/blacklist.py` | haikx_cmd | `blacklist( (.*)|$)` | حفظ شد | plugins/administration/blacklist.py |
| `plugins/administration/blacklist.py` | haikx_cmd | `remblacklist( (.*)|$)` | حفظ شد | plugins/administration/blacklist.py |
| `plugins/administration/blacklist.py` | haikx_cmd | `listblacklist$` | حفظ شد | plugins/administration/blacklist.py |
| `plugins/developer_tools/bot.py` | callback | `alive` | حفظ شد | plugins/developer_tools/bot.py |
| `plugins/developer_tools/bot.py` | haikx_cmd | `alive( (.*)|$)` | حفظ شد | plugins/developer_tools/bot.py |
| `plugins/developer_tools/bot.py` | haikx_cmd | `ping$` | حفظ شد | plugins/developer_tools/bot.py |
| `plugins/developer_tools/bot.py` | haikx_cmd | `cmds$` | حفظ شد | plugins/developer_tools/bot.py |
| `plugins/developer_tools/bot.py` | haikx_cmd | `restart$` | حفظ شد | plugins/developer_tools/bot.py |
| `plugins/developer_tools/bot.py` | haikx_cmd | `shutdown$` | حفظ شد | plugins/developer_tools/bot.py |
| `plugins/developer_tools/bot.py` | haikx_cmd | `logs( (.*)|$)` | حفظ شد | plugins/developer_tools/bot.py |
| `plugins/developer_tools/bot.py` | in_pattern | `alive` | حفظ شد | plugins/developer_tools/bot.py |
| `plugins/developer_tools/bot.py` | haikx_cmd | `update( (.*)|$)` | حفظ شد | plugins/developer_tools/bot.py |
| `plugins/developer_tools/bot.py` | callback | `updtavail` | حفظ شد | plugins/developer_tools/bot.py |
| `plugins/messaging/broadcast.py` | haikx_cmd | `addblacklist( (.*)|$)` | تغییر نام | الگوی تازه: `addchblacklist( (.*)|$)` |
| `plugins/messaging/broadcast.py` | haikx_cmd | `remblacklist( (.*)|$)` | تغییر نام | الگوی تازه: `remchblacklist( (.*)|$)` |
| `plugins/messaging/broadcast.py` | haikx_cmd | `listblacklist$` | تغییر نام | الگوی تازه: `listchblacklist$` |
| `plugins/messaging/broadcast.py` | haikx_cmd | `addch( (.*)|$)` | حفظ شد | plugins/messaging/broadcast.py |
| `plugins/messaging/broadcast.py` | haikx_cmd | `remch( (.*)|$)` | حفظ شد | plugins/messaging/broadcast.py |
| `plugins/messaging/broadcast.py` | haikx_cmd | `listchannels$` | حفظ شد | plugins/messaging/broadcast.py |
| `plugins/messaging/broadcast.py` | haikx_cmd | `forward$` | حفظ شد | plugins/messaging/broadcast.py |
| `plugins/messaging/broadcast.py` | haikx_cmd | `broadcast( (.*)|$)` | حفظ شد | plugins/messaging/broadcast.py |
| `plugins/messaging/button.py` | haikx_cmd | `button` | حفظ شد | plugins/messaging/button.py |
| `plugins/developer_tools/calculator.py` | haikx_cmd | `calc` | حفظ شد | plugins/developer_tools/calculator.py |
| `plugins/developer_tools/calculator.py` | in_pattern | `calc` | حفظ شد | plugins/developer_tools/calculator.py |
| `plugins/developer_tools/calculator.py` | callback | `re.compile('calc(.*)')` | حفظ شد | plugins/developer_tools/calculator.py |
| `plugins/developer_tools/calculator.py` | callback | `recalc` | حفظ شد | plugins/developer_tools/calculator.py |
| `plugins/messaging/channelhacks.py` | haikx_cmd | `shift (.*)` | حفظ شد | plugins/messaging/channelhacks.py |
| `plugins/messaging/channelhacks.py` | haikx_cmd | `asource (.*)` | حفظ شد | plugins/messaging/channelhacks.py |
| `plugins/messaging/channelhacks.py` | haikx_cmd | `dsource( (.*)|$)` | حفظ شد | plugins/messaging/channelhacks.py |
| `plugins/messaging/channelhacks.py` | haikx_cmd | `listsource` | حفظ شد | plugins/messaging/channelhacks.py |
| `plugins/messaging/channelhacks.py` | haikx_cmd | `adest (.*)` | حفظ شد | plugins/messaging/channelhacks.py |
| `plugins/messaging/channelhacks.py` | haikx_cmd | `ddest( (.*)|$)` | حفظ شد | plugins/messaging/channelhacks.py |
| `plugins/messaging/channelhacks.py` | haikx_cmd | `listdest` | حفظ شد | plugins/messaging/channelhacks.py |
| `plugins/artificial_intelligence/chatbot.py` | haikx_cmd | `repai` | حفظ شد | plugins/artificial_intelligence/chatbot.py |
| `plugins/artificial_intelligence/chatbot.py` | haikx_cmd | `addai` | حفظ شد | plugins/artificial_intelligence/chatbot.py |
| `plugins/artificial_intelligence/chatbot.py` | haikx_cmd | `remai` | حفظ شد | plugins/artificial_intelligence/chatbot.py |
| `plugins/artificial_intelligence/chatbot.py` | haikx_cmd | `listai` | حفظ شد | plugins/artificial_intelligence/chatbot.py |
| `plugins/administration/chats.py` | haikx_cmd | `delchat` | حفظ شد | plugins/administration/chats.py |
| `plugins/administration/chats.py` | haikx_cmd | `getlink( (.*)|$)` | حفظ شد | plugins/administration/chats.py |
| `plugins/administration/chats.py` | haikx_cmd | `create (b|g|c)(?: |$)(.*)` | حفظ شد | plugins/administration/chats.py |
| `plugins/administration/chats.py` | haikx_cmd | `setgpic( (.*)|$)` | حفظ شد | plugins/administration/chats.py |
| `plugins/administration/chats.py` | haikx_cmd | `delgpic( (.*)|$)` | حفظ شد | plugins/administration/chats.py |
| `plugins/administration/chats.py` | haikx_cmd | `unbanall$` | حفظ شد | plugins/administration/chats.py |
| `plugins/administration/chats.py` | haikx_cmd | `rmusers( (.*)|$)` | حفظ شد | plugins/administration/chats.py |
| `plugins/administration/cleanaction.py` | haikx_cmd | `addclean$` | حفظ شد | plugins/administration/cleanaction.py |
| `plugins/administration/cleanaction.py` | haikx_cmd | `remclean$` | حفظ شد | plugins/administration/cleanaction.py |
| `plugins/administration/cleanaction.py` | haikx_cmd | `listclean$` | حفظ شد | plugins/administration/cleanaction.py |
| `plugins/multimedia/compressor.py` | haikx_cmd | `compress( (.*)|$)` | حفظ شد | plugins/multimedia/compressor.py |
| `plugins/multimedia/converter.py` | haikx_cmd | `thumbnail$` | حفظ شد | plugins/multimedia/converter.py |
| `plugins/multimedia/converter.py` | haikx_cmd | `rename( (.*)|$)` | حفظ شد | plugins/multimedia/converter.py |
| `plugins/multimedia/converter.py` | haikx_cmd | `convert( (.*)|$)` | حفظ شد | plugins/multimedia/converter.py |
| `plugins/multimedia/converter.py` | haikx_cmd | `doc( (.*)|$)` | حفظ شد | plugins/multimedia/converter.py |
| `plugins/multimedia/converter.py` | haikx_cmd | `open( (.*)|$)` | حفظ شد | plugins/multimedia/converter.py |
| `plugins/developer_tools/core.py` | haikx_cmd | `install` | تغییر نام | الگوی تازه: `install( (.*)|$)` |
| `plugins/developer_tools/core.py` | haikx_cmd | `unload( (.*)|$)` | حفظ شد | plugins/developer_tools/core.py |
| `plugins/developer_tools/core.py` | haikx_cmd | `uninstall( (.*)|$)` | حفظ شد | plugins/developer_tools/core.py |
| `plugins/developer_tools/core.py` | haikx_cmd | `load( (.*)|$)` | حفظ شد | plugins/developer_tools/core.py |
| `plugins/developer_tools/core.py` | haikx_cmd | `getaddons( (.*)|$)` | حفظ شد | plugins/developer_tools/core.py |
| `plugins/developer_tools/database.py` | haikx_cmd | `setdb( (.*)|$)` | حفظ شد | plugins/developer_tools/database.py |
| `plugins/developer_tools/database.py` | haikx_cmd | `deldb( (.*)|$)` | حفظ شد | plugins/developer_tools/database.py |
| `plugins/developer_tools/database.py` | haikx_cmd | `rendb( (.*)|$)` | حفظ شد | plugins/developer_tools/database.py |
| `None` | haikx_cmd | `delayspam( (.*)|$)` | حذف آگاهانه | ارسال تکراری و زمان‌دار پیام (اسپم) است و با قوانین تلگرام و هدف امنیتی پروژه سازگار نیست. |
| `None` | haikx_cmd | `stopspam$` | حذف آگاهانه | به همراه دستور ارسال تکراری حذف شد. |
| `plugins/developer_tools/devtools.py` | haikx_cmd | `sysinfo$` | حفظ شد | plugins/developer_tools/devtools.py |
| `plugins/developer_tools/devtools.py` | haikx_cmd | `bash` | حفظ شد | plugins/developer_tools/devtools.py |
| `plugins/developer_tools/devtools.py` | haikx_cmd | `eval` | حفظ شد | plugins/developer_tools/devtools.py |
| `plugins/developer_tools/devtools.py` | haikx_cmd | `cpp` | حفظ شد | plugins/developer_tools/devtools.py |
| `plugins/multimedia/downloadupload.py` | haikx_cmd | `download( (.*)|$)` | حفظ شد | plugins/multimedia/downloadupload.py |
| `plugins/multimedia/downloadupload.py` | haikx_cmd | `dl( (.*)|$)` | حفظ شد | plugins/multimedia/downloadupload.py |
| `plugins/multimedia/downloadupload.py` | haikx_cmd | `ul( (.*)|$)` | حفظ شد | plugins/multimedia/downloadupload.py |
| `plugins/messaging/echo.py` | haikx_cmd | `addecho( (.*)|$)` | حفظ شد | plugins/messaging/echo.py |
| `plugins/messaging/echo.py` | haikx_cmd | `remecho( (.*)|$)` | حفظ شد | plugins/messaging/echo.py |
| `plugins/messaging/echo.py` | haikx_cmd | `listecho$` | حفظ شد | plugins/messaging/echo.py |
| `plugins/messaging/extra.py` | haikx_cmd | `del$` | حفظ شد | plugins/messaging/extra.py |
| `plugins/messaging/extra.py` | haikx_cmd | `copy$` | حفظ شد | plugins/messaging/extra.py |
| `plugins/messaging/extra.py` | haikx_cmd | `edit` | حفظ شد | plugins/messaging/extra.py |
| `plugins/messaging/extra.py` | haikx_cmd | `reply$` | حفظ شد | plugins/messaging/extra.py |
| `plugins/messaging/fakeaction.py` | haikx_cmd | `f(typing|audio|contact|document|game|location|sticker|photo|round|video)( (.*)|$)` | حفظ شد | plugins/messaging/fakeaction.py |
| `plugins/messaging/fileshare.py` | haikx_cmd | `store$` | حفظ شد | plugins/messaging/fileshare.py |
| `plugins/messaging/fileshare.py` | haikx_cmd | `delstored ?(.*)` | حفظ شد | plugins/messaging/fileshare.py |
| `plugins/messaging/fileshare.py` | haikx_cmd | `liststored$` | حفظ شد | plugins/messaging/fileshare.py |
| `plugins/messaging/fileshare.py` | in_pattern | `filestore` | حفظ شد | plugins/messaging/fileshare.py |
| `plugins/messaging/filter.py` | haikx_cmd | `addfilter( (.*)|$)` | حفظ شد | plugins/messaging/filter.py |
| `plugins/messaging/filter.py` | haikx_cmd | `remfilter( (.*)|$)` | حفظ شد | plugins/messaging/filter.py |
| `plugins/messaging/filter.py` | haikx_cmd | `listfilter$` | حفظ شد | plugins/messaging/filter.py |
| `plugins/multimedia/fontgen.py` | haikx_cmd | `font( (.*)|$)` | حفظ شد | plugins/multimedia/fontgen.py |
| `plugins/administration/forcesubscribe.py` | haikx_cmd | `fsub( (.*)|$)` | حفظ شد | plugins/administration/forcesubscribe.py |
| `plugins/administration/forcesubscribe.py` | haikx_cmd | `remfsub$` | حفظ شد | plugins/administration/forcesubscribe.py |
| `plugins/administration/forcesubscribe.py` | haikx_cmd | `checkfsub$` | حفظ شد | plugins/administration/forcesubscribe.py |
| `plugins/administration/forcesubscribe.py` | in_pattern | `fsub( (.*)|$)` | حفظ شد | plugins/administration/forcesubscribe.py |
| `plugins/administration/forcesubscribe.py` | callback | `re.compile('unm_(.*)')` | حفظ شد | plugins/administration/forcesubscribe.py |
| `plugins/multimedia/gdrive.py` | haikx_cmd | `gdown( (.*)|$)` | حفظ شد | plugins/multimedia/gdrive.py |
| `plugins/multimedia/gdrive.py` | haikx_cmd | `gdlist$` | حفظ شد | plugins/multimedia/gdrive.py |
| `plugins/multimedia/gdrive.py` | haikx_cmd | `gdul( (.*)|$)` | حفظ شد | plugins/multimedia/gdrive.py |
| `plugins/multimedia/gdrive.py` | haikx_cmd | `gdsearch( (.*)|$)` | حفظ شد | plugins/multimedia/gdrive.py |
| `plugins/multimedia/gdrive.py` | haikx_cmd | `gdfolder$` | حفظ شد | plugins/multimedia/gdrive.py |
| `plugins/multimedia/giftools.py` | haikx_cmd | `(bw|invert)gif$` | حفظ شد | plugins/multimedia/giftools.py |
| `plugins/multimedia/giftools.py` | haikx_cmd | `rvgif$` | حفظ شد | plugins/multimedia/giftools.py |
| `plugins/multimedia/giftools.py` | haikx_cmd | `gif( (.*)|$)` | حفظ شد | plugins/multimedia/giftools.py |
| `plugins/multimedia/giftools.py` | haikx_cmd | `vtog$` | حفظ شد | plugins/multimedia/giftools.py |
| `plugins/multimedia/glitch.py` | haikx_cmd | `glitch$` | حفظ شد | plugins/multimedia/glitch.py |
| `plugins/administration/globaltools.py` | haikx_cmd | `gpromote( (.*)|$)` | حفظ شد | plugins/administration/globaltools.py |
| `plugins/administration/globaltools.py` | haikx_cmd | `gdemote( (.*)|$)` | حفظ شد | plugins/administration/globaltools.py |
| `plugins/administration/globaltools.py` | haikx_cmd | `ungban( (.*)|$)` | حفظ شد | plugins/administration/globaltools.py |
| `plugins/administration/globaltools.py` | haikx_cmd | `gban( (.*)|$)` | حفظ شد | plugins/administration/globaltools.py |
| `plugins/administration/globaltools.py` | haikx_cmd | `g(admin|)cast( (.*)|$)` | حذف آگاهانه | ارسال یک پیام به همهٔ گروه‌ها مصداق ارسال انبوه بدون درخواست است و حساب را در معرض محدودیت قرار می‌دهد. |
| `plugins/administration/globaltools.py` | haikx_cmd | `gucast( (.*)|$)` | حذف آگاهانه | ارسال یک پیام به همهٔ گفتگوهای خصوصی مصداق ارسال انبوه است. |
| `plugins/administration/globaltools.py` | haikx_cmd | `gkick( (.*)|$)` | حفظ شد | plugins/administration/globaltools.py |
| `plugins/administration/globaltools.py` | haikx_cmd | `gmute( (.*)|$)` | حفظ شد | plugins/administration/globaltools.py |
| `plugins/administration/globaltools.py` | haikx_cmd | `ungmute( (.*)|$)` | حفظ شد | plugins/administration/globaltools.py |
| `plugins/administration/globaltools.py` | haikx_cmd | `listgban$` | حفظ شد | plugins/administration/globaltools.py |
| `plugins/administration/globaltools.py` | haikx_cmd | `gstat( (.*)|$)` | حفظ شد | plugins/administration/globaltools.py |
| `plugins/administration/globaltools.py` | haikx_cmd | `gblacklist$` | حفظ شد | plugins/administration/globaltools.py |
| `plugins/administration/globaltools.py` | haikx_cmd | `ungblacklist$` | حفظ شد | plugins/administration/globaltools.py |
| `plugins/messaging/greetings.py` | haikx_cmd | `setwelcome` | حفظ شد | plugins/messaging/greetings.py |
| `plugins/messaging/greetings.py` | haikx_cmd | `clearwelcome$` | حفظ شد | plugins/messaging/greetings.py |
| `plugins/messaging/greetings.py` | haikx_cmd | `getwelcome$` | حفظ شد | plugins/messaging/greetings.py |
| `plugins/messaging/greetings.py` | haikx_cmd | `setgoodbye` | حفظ شد | plugins/messaging/greetings.py |
| `plugins/messaging/greetings.py` | haikx_cmd | `cleargoodbye$` | حفظ شد | plugins/messaging/greetings.py |
| `plugins/messaging/greetings.py` | haikx_cmd | `getgoodbye$` | حفظ شد | plugins/messaging/greetings.py |
| `plugins/messaging/greetings.py` | haikx_cmd | `thankmembers (on|off)` | حفظ شد | plugins/messaging/greetings.py |
| `plugins/multimedia/imagetools.py` | haikx_cmd | `color$` | حفظ شد | plugins/multimedia/imagetools.py |
| `plugins/multimedia/imagetools.py` | haikx_cmd | `(grey|blur|negative|danger|mirror|quad|sketch|flip|toon)$` | حفظ شد | plugins/multimedia/imagetools.py |
| `plugins/multimedia/imagetools.py` | haikx_cmd | `csample (.*)` | حفظ شد | plugins/multimedia/imagetools.py |
| `plugins/multimedia/imagetools.py` | haikx_cmd | `blue$` | حفظ شد | plugins/multimedia/imagetools.py |
| `plugins/multimedia/imagetools.py` | haikx_cmd | `border( (.*)|$)` | حفظ شد | plugins/multimedia/imagetools.py |
| `plugins/multimedia/imagetools.py` | haikx_cmd | `pixelator( (.*)|$)` | حفظ شد | plugins/multimedia/imagetools.py |
| `plugins/administration/locks.py` | haikx_cmd | `(un|)lock( (.*)|$)` | حفظ شد | plugins/administration/locks.py |
| `plugins/multimedia/logo.py` | haikx_cmd | `logo( (.*)|$)` | حفظ شد | plugins/multimedia/logo.py |
| `plugins/multimedia/mediatools.py` | haikx_cmd | `mediainfo( (.*)|$)` | حفظ شد | plugins/multimedia/mediatools.py |
| `plugins/multimedia/mediatools.py` | haikx_cmd | `rotate( (.*)|$)` | حفظ شد | plugins/multimedia/mediatools.py |
| `plugins/entertainment/misc.py` | haikx_cmd | `eod$` | حفظ شد | plugins/entertainment/misc.py |
| `plugins/entertainment/misc.py` | haikx_cmd | `pntrst( (.*)|$)` | حفظ شد | plugins/entertainment/misc.py |
| `plugins/entertainment/misc.py` | haikx_cmd | `gadget( (.*)|$)` | حفظ شد | plugins/entertainment/misc.py |
| `plugins/entertainment/misc.py` | haikx_cmd | `randomuser` | حفظ شد | plugins/entertainment/misc.py |
| `plugins/entertainment/misc.py` | haikx_cmd | `ascii( (.*)|$)` | حفظ شد | plugins/entertainment/misc.py |
| `plugins/administration/mute.py` | haikx_cmd | `dmute( (.*)|$)` | حفظ شد | plugins/administration/mute.py |
| `plugins/administration/mute.py` | haikx_cmd | `undmute( (.*)|$)` | حفظ شد | plugins/administration/mute.py |
| `plugins/administration/mute.py` | haikx_cmd | `tmute` | حفظ شد | plugins/administration/mute.py |
| `plugins/administration/mute.py` | haikx_cmd | `unmute( (.*)|$)` | حفظ شد | plugins/administration/mute.py |
| `plugins/administration/mute.py` | haikx_cmd | `mute( (.*)|$)` | حفظ شد | plugins/administration/mute.py |
| `plugins/administration/nightmode.py` | haikx_cmd | `nmtime( (.*)|$)` | حفظ شد | plugins/administration/nightmode.py |
| `plugins/administration/nightmode.py` | haikx_cmd | `addnm( (.*)|$)` | حفظ شد | plugins/administration/nightmode.py |
| `plugins/administration/nightmode.py` | haikx_cmd | `remnm( (.*)|$)` | حفظ شد | plugins/administration/nightmode.py |
| `plugins/administration/nightmode.py` | haikx_cmd | `listnm$` | حفظ شد | plugins/administration/nightmode.py |
| `plugins/messaging/notes.py` | haikx_cmd | `addnote( (.*)|$)` | حفظ شد | plugins/messaging/notes.py |
| `plugins/messaging/notes.py` | haikx_cmd | `remnote( (.*)|$)` | حفظ شد | plugins/messaging/notes.py |
| `plugins/messaging/notes.py` | haikx_cmd | `listnote$` | حفظ شد | plugins/messaging/notes.py |
| `plugins/administration/nsfwfilter.py` | haikx_cmd | `addnsfw( (.*)|$)` | حفظ شد | plugins/administration/nsfwfilter.py |
| `plugins/administration/nsfwfilter.py` | haikx_cmd | `remnsfw` | حفظ شد | plugins/administration/nsfwfilter.py |
| `plugins/messaging/other.py` | haikx_cmd | `(send|dm)( (.*)|$)` | حفظ شد | plugins/messaging/other.py |
| `plugins/messaging/other.py` | haikx_cmd | `fwdreply( (.*)|$)` | حفظ شد | plugins/messaging/other.py |
| `plugins/messaging/other.py` | haikx_cmd | `(f|)save$` | حفظ شد | plugins/messaging/other.py |
| `plugins/multimedia/pdftools.py` | haikx_cmd | `pdf( (.*)|$)` | حفظ شد | plugins/multimedia/pdftools.py |
| `plugins/multimedia/pdftools.py` | haikx_cmd | `pdtext( (.*)|$)` | حفظ شد | plugins/multimedia/pdftools.py |
| `plugins/multimedia/pdftools.py` | haikx_cmd | `pdscan( (.*)|$)` | حفظ شد | plugins/multimedia/pdftools.py |
| `plugins/multimedia/pdftools.py` | haikx_cmd | `pdsave( (.*)|$)` | حفظ شد | plugins/multimedia/pdftools.py |
| `plugins/multimedia/pdftools.py` | haikx_cmd | `pdsend( (.*)|$)` | حفظ شد | plugins/multimedia/pdftools.py |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `pmpermit( (.*)|$)` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `(start|stop|clear)archive$` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `(a|approve)(?: |$)` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `(da|disapprove)(?: |$)` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `block( (.*)|$)` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `unblock( (.*)|$)` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `listapproved$` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/pmpermit.py` | callback | `re.compile(b'approve_(.*)')` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/pmpermit.py` | callback | `re.compile(b'disapprove_(.*)')` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/pmpermit.py` | callback | `re.compile(b'block_(.*)')` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/pmpermit.py` | callback | `re.compile(b'unblock_(.*)')` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/pmpermit.py` | callback | `deletedissht` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/pmpermit.py` | in_pattern | `re.compile('ip_(.*)')` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/pmpermit.py` | callback | `re.compile('admin_only(.*)')` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/pmpermit.py` | callback | `re.compile('don_(.*)')` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/pmpermit.py` | callback | `re.compile('pmbk_(.*)')` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `logpm$` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/pmpermit.py` | haikx_cmd | `nologpm$` | حفظ شد | plugins/messaging/pmpermit.py |
| `plugins/messaging/polls.py` | haikx_cmd | `poll( (.*)|$)` | حفظ شد | plugins/messaging/polls.py |
| `plugins/administration/profanityfilter.py` | haikx_cmd | `(add|rem)profanity$` | حفظ شد | plugins/administration/profanityfilter.py |
| `plugins/account/profile.py` | haikx_cmd | `setbio( (.*)|$)` | حفظ شد | plugins/account/profile.py |
| `plugins/account/profile.py` | haikx_cmd | `setname ?((.|//)*)` | حفظ شد | plugins/account/profile.py |
| `plugins/account/profile.py` | haikx_cmd | `setpic$` | حفظ شد | plugins/account/profile.py |
| `plugins/account/profile.py` | haikx_cmd | `delpfp( (.*)|$)` | حفظ شد | plugins/account/profile.py |
| `plugins/account/profile.py` | haikx_cmd | `poto( (.*)|$)` | حفظ شد | plugins/account/profile.py |
| `plugins/multimedia/qrcode.py` | haikx_cmd | `qrcode( (.*)|$)` | حفظ شد | plugins/multimedia/qrcode.py |
| `plugins/multimedia/qrcode.py` | haikx_cmd | `addqr( (.*)|$)` | حفظ شد | plugins/multimedia/qrcode.py |
| `plugins/multimedia/qrcode.py` | haikx_cmd | `qrdecode$` | حفظ شد | plugins/multimedia/qrcode.py |
| `plugins/multimedia/resize.py` | haikx_cmd | `size$` | حفظ شد | plugins/multimedia/resize.py |
| `plugins/multimedia/resize.py` | haikx_cmd | `resize( (.*)|$)` | حفظ شد | plugins/multimedia/resize.py |
| `plugins/messaging/schedulemsg.py` | haikx_cmd | `schedule( (.*)|$)` | حفظ شد | plugins/messaging/schedulemsg.py |
| `plugins/entertainment/search.py` | haikx_cmd | `github (.*)` | حفظ شد | plugins/entertainment/search.py |
| `plugins/entertainment/search.py` | haikx_cmd | `google( (.*)|$)` | حفظ شد | plugins/entertainment/search.py |
| `plugins/entertainment/search.py` | haikx_cmd | `img( (.*)|$)` | حفظ شد | plugins/entertainment/search.py |
| `plugins/entertainment/search.py` | haikx_cmd | `reverse$` | حفظ شد | plugins/entertainment/search.py |
| `plugins/entertainment/search.py` | haikx_cmd | `saavn( (.*)|$)` | حفظ شد | plugins/entertainment/search.py |
| `plugins/messaging/snips.py` | haikx_cmd | `addsnip( (.*)|$)` | حفظ شد | plugins/messaging/snips.py |
| `plugins/messaging/snips.py` | haikx_cmd | `remsnip( (.*)|$)` | حفظ شد | plugins/messaging/snips.py |
| `plugins/messaging/snips.py` | haikx_cmd | `listsnip` | حفظ شد | plugins/messaging/snips.py |
| `plugins/multimedia/specialtools.py` | haikx_cmd | `getaudio$` | حفظ شد | plugins/multimedia/specialtools.py |
| `plugins/multimedia/specialtools.py` | haikx_cmd | `addaudio$` | حفظ شد | plugins/multimedia/specialtools.py |
| `plugins/multimedia/specialtools.py` | haikx_cmd | `dob( (.*)|$)` | حفظ شد | plugins/multimedia/specialtools.py |
| `plugins/multimedia/specialtools.py` | haikx_cmd | `sticker( (.*)|$)` | حفظ شد | plugins/multimedia/specialtools.py |
| `plugins/multimedia/specialtools.py` | haikx_cmd | `wall( (.*)|$)` | حفظ شد | plugins/multimedia/specialtools.py |
| `plugins/multimedia/specialtools.py` | haikx_cmd | `q( (.*)|$)` | حفظ شد | plugins/multimedia/specialtools.py |
| `plugins/multimedia/stickertools.py` | haikx_cmd | `packkang` | حفظ شد | plugins/multimedia/stickertools.py |
| `plugins/multimedia/stickertools.py` | haikx_cmd | `kang` | حفظ شد | plugins/multimedia/stickertools.py |
| `plugins/multimedia/stickertools.py` | haikx_cmd | `round$` | حفظ شد | plugins/multimedia/stickertools.py |
| `plugins/multimedia/stickertools.py` | haikx_cmd | `destroy$` | حفظ شد | plugins/multimedia/stickertools.py |
| `plugins/multimedia/stickertools.py` | haikx_cmd | `tiny$` | حفظ شد | plugins/multimedia/stickertools.py |
| `plugins/account/stories.py` | haikx_cmd | `setstory` | حفظ شد | plugins/account/stories.py |
| `plugins/account/stories.py` | haikx_cmd | `storydl` | حفظ شد | plugins/account/stories.py |
| `plugins/administration/sudo.py` | haikx_cmd | `addsudo( (.*)|$)` | حفظ شد | plugins/administration/sudo.py |
| `plugins/administration/sudo.py` | haikx_cmd | `delsudo( (.*)|$)` | حفظ شد | plugins/administration/sudo.py |
| `plugins/administration/sudo.py` | haikx_cmd | `listsudo$` | حفظ شد | plugins/administration/sudo.py |
| `plugins/messaging/tag.py` | haikx_cmd | `tag(on|off|all|bots|rec|admins|owner)( (.*)|$)` | حفظ شد | plugins/messaging/tag.py |
| `plugins/developer_tools/tools.py` | haikx_cmd | `tr( (.*)|$)` | حفظ شد | plugins/developer_tools/tools.py |
| `plugins/developer_tools/tools.py` | haikx_cmd | `id( (.*)|$)` | حفظ شد | plugins/developer_tools/tools.py |
| `plugins/developer_tools/tools.py` | haikx_cmd | `bots( (.*)|$)` | حفظ شد | plugins/developer_tools/tools.py |
| `plugins/developer_tools/tools.py` | haikx_cmd | `hl( (.*)|$)` | حفظ شد | plugins/developer_tools/tools.py |
| `plugins/developer_tools/tools.py` | haikx_cmd | `circle$` | حفظ شد | plugins/developer_tools/tools.py |
| `plugins/developer_tools/tools.py` | haikx_cmd | `ls( (.*)|$)` | حفظ شد | plugins/developer_tools/tools.py |
| `plugins/developer_tools/tools.py` | haikx_cmd | `sg(|u)(?:\s|$)([\s\S]*)` | حفظ شد | plugins/developer_tools/tools.py |
| `plugins/developer_tools/tools.py` | haikx_cmd | `webshot( (.*)|$)` | حفظ شد | plugins/developer_tools/tools.py |
| `plugins/entertainment/twitter.py` | haikx_cmd | `tw( (.*)|$)` | حفظ شد | plugins/entertainment/twitter.py |
| `plugins/entertainment/twitter.py` | haikx_cmd | `twdetail( (.*)|$)` | حفظ شد | plugins/entertainment/twitter.py |
| `plugins/entertainment/twitter.py` | haikx_cmd | `twuser( (.*)|$)` | حفظ شد | plugins/entertainment/twitter.py |
| `plugins/entertainment/twitter.py` | haikx_cmd | `twl( (.*)|$)` | حفظ شد | plugins/entertainment/twitter.py |
| `plugins/entertainment/unsplash.py` | haikx_cmd | `unsplash( (.*)|$)` | حفظ شد | plugins/entertainment/unsplash.py |
| `plugins/developer_tools/usage.py` | haikx_cmd | `usage` | حفظ شد | plugins/developer_tools/usage.py |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `kickme$` | حفظ شد | plugins/developer_tools/utilities.py |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `date$` | حفظ شد | plugins/developer_tools/utilities.py |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `listreserved$` | حفظ شد | plugins/developer_tools/utilities.py |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `stats$` | حفظ شد | plugins/developer_tools/utilities.py |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `paste( (.*)|$)` | حفظ شد | plugins/developer_tools/utilities.py |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `info( (.*)|$)` | حفظ شد | plugins/developer_tools/utilities.py |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `invite( (.*)|$)` | حفظ شد | plugins/developer_tools/utilities.py |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `rmbg($| (.*))` | حفظ شد | plugins/developer_tools/utilities.py |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `telegraph( (.*)|$)` | حفظ شد | plugins/developer_tools/utilities.py |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `json( (.*)|$)` | حفظ شد | plugins/developer_tools/utilities.py |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `suggest( (.*)|$)` | حفظ شد | plugins/developer_tools/utilities.py |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `ipinfo( (.*)|$)` | حفظ شد | plugins/developer_tools/utilities.py |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `cpy$` | حفظ شد | plugins/developer_tools/utilities.py |
| `plugins/developer_tools/utilities.py` | asst_cmd | `pst$` | حفظ شد | plugins/developer_tools/utilities.py |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `pst$` | حفظ شد | plugins/developer_tools/utilities.py |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `thumb$` | حفظ شد | plugins/developer_tools/utilities.py |
| `plugins/developer_tools/utilities.py` | haikx_cmd | `getmsg( ?(.*)|$)` | حفظ شد | plugins/developer_tools/utilities.py |
| `plugins/developer_tools/variables.py` | haikx_cmd | `get($| (.*))` | حفظ شد | plugins/developer_tools/variables.py |
| `plugins/administration/vctools.py` | haikx_cmd | `stopvc$` | حفظ شد | plugins/administration/vctools.py |
| `plugins/administration/vctools.py` | haikx_cmd | `vcinvite$` | حفظ شد | plugins/administration/vctools.py |
| `plugins/administration/vctools.py` | haikx_cmd | `startvc$` | حفظ شد | plugins/administration/vctools.py |
| `plugins/administration/vctools.py` | haikx_cmd | `vctitle(?: |$)(.*)` | حفظ شد | plugins/administration/vctools.py |
| `plugins/multimedia/videotools.py` | haikx_cmd | `sample( (.*)|$)` | حفظ شد | plugins/multimedia/videotools.py |
| `plugins/multimedia/videotools.py` | haikx_cmd | `vshots( (.*)|$)` | حفظ شد | plugins/multimedia/videotools.py |
| `plugins/multimedia/videotools.py` | haikx_cmd | `vtrim( (.*)|$)` | حفظ شد | plugins/multimedia/videotools.py |
| `plugins/administration/warn.py` | haikx_cmd | `warn( (.*)|$)` | حفظ شد | plugins/administration/warn.py |
| `plugins/administration/warn.py` | haikx_cmd | `resetwarn( (.*)|$)` | حفظ شد | plugins/administration/warn.py |
| `plugins/administration/warn.py` | haikx_cmd | `warns( (.*)|$)` | حفظ شد | plugins/administration/warn.py |
| `plugins/administration/warn.py` | haikx_cmd | `setwarn( (.*)|$)` | حفظ شد | plugins/administration/warn.py |
| `plugins/entertainment/weather.py` | haikx_cmd | `weather ?(.*)` | حفظ شد | plugins/entertainment/weather.py |
| `plugins/entertainment/weather.py` | haikx_cmd | `air ?(.*)` | حفظ شد | plugins/entertainment/weather.py |
| `plugins/multimedia/webupload.py` | haikx_cmd | `webupload( (.*)|$)` | حفظ شد | plugins/multimedia/webupload.py |
| `plugins/messaging/words.py` | haikx_cmd | `meaning( (.*)|$)` | حفظ شد | plugins/messaging/words.py |
| `plugins/messaging/words.py` | haikx_cmd | `(syno|anto)nym` | حفظ شد | plugins/messaging/words.py |
| `plugins/messaging/words.py` | haikx_cmd | `ud (.*)` | حفظ شد | plugins/messaging/words.py |
| `plugins/messaging/writer.py` | haikx_cmd | `gethtml( (.*)|$)` | حفظ شد | plugins/messaging/writer.py |
| `plugins/messaging/writer.py` | haikx_cmd | `image( (.*)|$)` | حفظ شد | plugins/messaging/writer.py |
| `plugins/messaging/writer.py` | haikx_cmd | `write( (.*)|$)` | حفظ شد | plugins/messaging/writer.py |
| `plugins/multimedia/youtube.py` | haikx_cmd | `yt(a|v|sa|sv) ?(.*)` | حفظ شد | plugins/multimedia/youtube.py |
| `plugins/multimedia/ziptools.py` | haikx_cmd | `zip( (.*)|$)` | حفظ شد | plugins/multimedia/ziptools.py |
| `plugins/multimedia/ziptools.py` | haikx_cmd | `unzip( (.*)|$)` | حفظ شد | plugins/multimedia/ziptools.py |
| `plugins/multimedia/ziptools.py` | haikx_cmd | `addzip$` | حفظ شد | plugins/multimedia/ziptools.py |
| `plugins/multimedia/ziptools.py` | haikx_cmd | `dozip( (.*)|$)` | حفظ شد | plugins/multimedia/ziptools.py |
