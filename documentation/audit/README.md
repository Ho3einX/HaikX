# ممیزی نسخهٔ اولیه

این سند نتیجهٔ بررسی کامل کد پیش از هر تغییر است. داده‌های خام در `inventory.json` قرار دارد و
فهرست سازگاری قابلیت‌ها با `scripts/feature_checklist.py` از روی همین داده ساخته می‌شود.

## آمار کلی

- فایل‌های پایتون بررسی‌شده: 155
- افزونه‌های رسمی: 83 (یک افزونه به دلیل امنیتی کنار گذاشته شد)
- ماژول‌های ربات دستیار: 16
- ثبت‌های دستور و رویداد: 434 (asst_cmd: 17, callback: 100, haikx_cmd: 293, in_pattern: 24)
- گیرنده‌های رویداد مستقیم: 26
- کارهای زمان‌بندی‌شده: 3
- کلیدهای پیکربندی و پایگاه‌داده: 131

## بخش‌های اصلی

- **کلاینت و نشست:** کلاینت Telethon با بارگذاری نشست رشته‌ای، حالت ربات، حالت دوگانه (حساب و ربات)، حالت کاربر،
  حساب جداگانه برای چت صوتی و پشتیبانی از چند حساب با اسکریپت جدا.
- **دستورها:** دکوراتور دستور با پیشوند قابل تنظیم، دسترسی مالک، دستیاران (sudo) و دستیار کامل، محدودیت گروه و مدیر،
  حالت مدیر گروه از طریق ربات دستیار، ثبت دستورها در کانال گزارش، رسیدگی متمرکز به خطاها.
- **ربات دستیار:** منوی راهنمای درون‌خطی، تنظیمات تعاملی با دکمه، پیام شروع، ربات پیام خصوصی، مدیریت گروه،
  بازی‌ها، دانلود از یوتیوب، انتخاب زبان.
- **پایگاه‌داده:** Redis، MongoDB، PostgreSQL (SQL) و پایگاه محلی JSON، به‌همراه کش در حافظه و ۲۰ ماژول ذخیره‌سازی ویژه.
- **کارهای پس‌زمینه:** عکس پروفایل خودکار، حالت شب گروه، به‌روزرسانی خودکار، پشتیبان پایگاه‌داده در تلگرام،
  نگه‌داشتن اتصال Redis.
- **یکپارچه‌سازی‌ها:** گوگل درایو، یوتیوب، توییتر/X، OpenAI، Gemini، Anthropic، DeepSeek، OpenWeather، remove.bg،
  Telegraph، Catbox، Unsplash، GitHub، Heroku.
- **ابزارهای رسانه:** تصویر، ویدیو، صدا، گیف، استیکر، PDF، فشرده‌سازی، کد QR، لوگو، فونت، تبدیل قالب.
- **مدیریت:** ارتقا و عزل، بن و کیک، سکوت، اخطار، ضدفلود، قفل‌ها، فیلتر محتوای نامناسب، اشتراک اجباری،
  بن سراسری، لیست سیاه کلمات.

## موارد ناسازگار یا پرخطر

- **ارسال تکراری پیام** و **ارسال یک پیام به همهٔ گروه‌ها یا همهٔ کاربران** مصداق ارسال انبوه ناخواسته هستند و حذف شدند.
- مقدار پیش‌فرض API_ID و API_HASH در کد قرار داشت. این مقدارها حذف شدند و اکنون باید از متغیرهای محیطی خوانده شوند.
- افزونه‌های جانبی و ربات موسیقی چت صوتی از مخزن‌های جداگانهٔ نسخهٔ اولیه دریافت می‌شدند که به نام بستهٔ قدیمی وابسته‌اند.
  سازوکار بارگذاری حفظ شده اما مخزن پیش‌فرض حذف شده و نشانی مخزن باید در تنظیمات داده شود.
- دستورهای اجرای کد و فرمان سیستمی بدون هشدار جدی در دسترس بودند. در HaikX فقط مالک و پس از فعال‌سازی صریح به آن‌ها دسترسی دارد.

## کلیدهای پیکربندی

`ADDONS`, `ADDONS_URL`, `AFK_DB`, `ALIVE_EMOJI`, `ALIVE_PIC`, `ALIVE_TEXT`, `ANTHROPIC_KEY`, `ANTHROPIC_MODEL`, `ANTIFLOOD`, `ASST_CMDS`, `AUTH_TOKEN`, `AUTOAPPROVE`, `AUTOPIC`, `AUTOPOST`, `BLACKLIST_CHATS`, `BLACKLIST_DB`, `BOTCHAT`, `BOTMODE`, `BOT_INFO_START`, `BOT_TOKEN`, `BOT_USERS`, `BROADCAST`, `CARBON_ON_BASH`, `CHATBOT_PERSONAS`, `CHATBOT_PROVIDER`, `CHATBOT_SLEEP`, `CHATBOT_USERS`, `CH_DESTINATION`, `CH_SOURCE`, `CLEANCHAT`, `COMMAND_LOGGER`, `CUSTOM_THUMBNAIL`, `DEEPSEEK_API_KEY`, `DEEP_API`, `DISABLE_AST_PLUGINS`, `DISABLE_PMDEL`, `DUAL_HNDLR`, `DUAL_MODE`, `ECHO`, `EMOJI_IN_HELP`, `EXCLUDE_ADDONS`, `EXCLUDE_OFFICIAL`, `FILE_STORE`, `FILTERS`, `FORCESUB`, `GBAN`, `GDRIVE_AUTH_TOKEN`, `GDRIVE_CLIENT_ID`, `GDRIVE_CLIENT_SECRET`, `GDRIVE_FOLDER_ID`, `GEMINI_API_KEY`, `GEMINI_MODEL`, `GLOBAL_BAN_FEED`, `GMUTE`, `GOODBYE`, `GRAPH_DOMAIN`, `HELP_COLUMNS`, `HELP_ROWS`, `HNDLR`, `INCLUDE_ADDONS`, `INCLUDE_ONLY`, `INIT_DEPLOY`, `INLINE_PIC`, `I_DEV`, `LAST_UPDATE_LOG_SPAM`, `LITE_DEPLOY`, `LOG_CHANNEL`, `LOG_OFF`, `MANAGER`, `MANAGER_LOG`, `MEGA_MAIL`, `MEGA_PASS`, `MNGR_EMOJI`, `MOVE_ARCHIVE`, `MUTE`, `NIGHT_TIME`, `NOTE`, `NSFW`, `OFF_START_LOG`, `ON_MNGR_ADD`, `OPENAI_API_KEY`, `OPENWEATHER_API`, `OQAPI`, `OWNER_ID`, `PLUGIN_CHANNEL`, `PMBOT`, `PMBOT_FSUB`, `PMLOG`, `PMLOGGROUP`, `PMPERMIT`, `PMPIC`, `PMSETTING`, `PMWARNS`, `PM_TEXT`, `PROFANITY`, `RAYSO_ON_BASH`, `REDIS_KEEPALIVE_INTERVAL`, `RMBG_API`, `SETWARN`, `SLEEP_TIME`, `SNIP`, `STARTMEDIA`, `STARTMSG`, `STICKERS`, `SUDO`, `SUDOS`, `SUDO_HNDLR`, `TAG_LOG`, `TAKE_EDITS`, `TGDB_URL`, `THANK_MEMBERS`, `TIMEZONE`, `TWITTER_EMAIL`, `TWITTER_PASSWORD`, `TWITTER_USERNAME`, `UPDATE_ON_RESTART`, `USERNAME_DB`, `USERNAME_LOG`, `USER_MODE`, `VCBOT`, `VC_SESSION`, `VC_SUDOS`, `WARNS`, `WELCOME`, `YT_PASSWORD`, `YT_USERNAME`, `_RESTART`, `_TELEGRAPH_TOKEN`, `artist`, `calc`, `language`

## کارهای زمان‌بندی‌شده

- `schedule.add_job(autopic_func, 'interval', seconds=sleep)`
- `sch.add_job(close_grp, trigger='cron', hour=h1, minute=m1)`
- `sch.add_job(open_grp, trigger='cron', hour=h2, minute=m2)`
