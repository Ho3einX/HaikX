# راهنمای نصب

این راهنما همهٔ راه‌های نصب HaikX رو با جزئیات توضیح می‌ده. خلاصه‌اش توی [README](../README.md#نصب) هست؛ اینجا سراغ جزئیات، داکر، اجرای چند حساب، اجرای دائمی و به‌روزرسانی می‌ریم.

## پیش‌نیازها

| چی | چرا | لازمه؟ |
| --- | --- | --- |
| پایتون ۳.۱۰ یا بالاتر | خود برنامه | بله |
| git | دریافت کد و دستور `.update` | بله |
| ffmpeg | تبدیل صدا و ویدیو، استیکر متحرک، فشرده‌سازی | برای افزونه‌های رسانه‌ای |
| mediainfo | اطلاعات فایل‌های رسانه‌ای (`.mediainfo`) | اختیاری |
| `API_ID` و `API_HASH` | اتصال به تلگرام؛ از [my.telegram.org](https://my.telegram.org) بخش API development tools | بله |

## فایل‌های وابستگی

وابستگی‌ها توی پوشهٔ `requirements` چند بخش شدن تا فقط چیزی رو نصب کنی که لازم داری:

| فایل | شامل |
| --- | --- |
| `requirements/base.txt` | هستهٔ برنامه: Telethon، aiohttp، PyYAML، markdown-it و بقیه. همیشه لازمه. |
| `requirements/database.txt` | درایورهای Redis، MongoDB و PostgreSQL. برای SQLite لازم نیست. |
| `requirements/optional.txt` | بسته‌های افزونه‌های رسانه‌ای و جانبی مثل Pillow، OpenCV و yt-dlp. افزونه‌ای که بسته‌اش نصب نباشه فقط بارگذاری نمی‌شه و بقیه کار می‌کنن. |
| `requirements/development.txt` | pytest و ruff برای توسعه. |

`requirements.txt` در ریشهٔ پروژه فقط به `requirements/base.txt` اشاره می‌کنه.

## لینوکس و مک

```bash
git clone https://github.com/Ho3einX/HaikX.git
cd HaikX
python3 -m venv venv
source venv/bin/activate
bash scripts/install.sh
```

`scripts/install.sh` این کارها رو می‌کنه:

1. بررسی نسخهٔ پایتون و وجود git و ffmpeg.
2. نصب `base.txt`، و تلاش برای نصب `database.txt` و `optional.txt` (اگه یکی‌شون نصب نشد فقط هشدار می‌ده).
3. ساخت `.env` از روی `.env.sample` با دسترسی ۶۰۰، اگه از قبل نباشه.

بعدش `.env` رو باز کن، `API_ID`، `API_HASH` و `SESSION` رو بنویس و اجرا کن:

```bash
python -m haikx
```

نصب گام‌به‌گام با سؤال و جواب (نصب وابستگی‌ها، پر کردن `.env`، ساخت نشست و اجرای برنامه):

```bash
python scripts/local_setup.py
```

## ویندوز

```powershell
git clone https://github.com/Ho3einX/HaikX.git
cd HaikX
py -m venv venv
venv\Scripts\Activate.ps1
python scripts/local_setup.py
```

اگه PowerShell اجازهٔ اجرای `Activate.ps1` رو نداد، یک بار `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` رو بزن. ffmpeg رو از سایت خودش بگیر و پوشهٔ `bin` اون رو به PATH اضافه کن.

## ترموکس

```bash
pkg install python git
git clone https://github.com/Ho3einX/HaikX.git
cd HaikX
python scripts/termux_setup.py
```

اسکریپت بسته‌های git، ffmpeg، mediainfo و libjpeg-turbo رو از `pkg` نصب می‌کنه (با پرسیدن)، وابستگی‌های اصلی رو می‌ریزه و در صورت تمایل چند بستهٔ سبک اختیاری. بعد `.env` رو پر می‌کنه.

محدودیت‌های ترموکس:

- ربات تماس صوتی (VCBOT) و MongoDB در دسترس نیستن.
- اگه `EXCLUDE_OFFICIAL` رو تنظیم نکرده باشی، HaikX روی ترموکس این افزونه‌های سنگین رو بارگذاری نمی‌کنه: autopic، audiotools، compressor، forcesubscribe، gdrive، glitch، nsfwfilter، nightmode، pdftools، profanityfilter، writer و youtube. برای فعال کردن، `EXCLUDE_OFFICIAL` رو با فهرست دلخواهت (حتی خالی با یک فاصله) تنظیم کن یا از `.plugin enable` استفاده کن.

## داکر

```bash
cp .env.sample .env
nano .env
docker compose up -d --build
docker compose logs -f
```

ایمیج بر پایهٔ `python:3.12-slim` ساخته می‌شه، ffmpeg و mediainfo داره و برنامه با کاربر غیر root اجرا می‌شه. پایگاه‌دادهٔ SQLite توی volume به اسم `haikx-data` می‌مونه، پس با ساختن دوبارهٔ کانتینر از دست نمی‌ره.

## ساخت رشتهٔ نشست

```bash
python scripts/session_generator.py
```

نوع نشست رو انتخاب کن (Telethon پیشنهاد می‌شه)، `API_ID` و `API_HASH` رو بده، شماره رو با کد کشور وارد کن و کدی که تلگرام فرستاده رو بنویس. نشست فقط توی Saved Messages همون حساب فرستاده می‌شه و روی دیسک ذخیره نمی‌شه. اون رو توی `SESSION` بذار.

## اجرای دائمی با systemd

برای سرور لینوکسی یه فایل `/etc/systemd/system/haikx.service` بساز (مسیر و کاربر رو با مال خودت عوض کن):

```ini
[Unit]
Description=HaikX
After=network-online.target

[Service]
User=haikx
WorkingDirectory=/home/haikx/HaikX
ExecStart=/home/haikx/HaikX/venv/bin/python -m haikx
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now haikx
journalctl -u haikx -f
```

## چند حساب

`scripts/multi_account.py` برای هر حساب تنظیم‌شده یه پروسهٔ جدا اجرا می‌کنه (حداکثر پنج حساب). حساب اول از `API_ID`، `API_HASH` و `SESSION` استفاده می‌کنه و حساب‌های بعدی از همین نام‌ها با پسوند ۱ تا ۴، مثلا `API_ID1` و `SESSION1`. هر حساب پایگاه‌دادهٔ SQLite جدای خودش رو داره (`haikx-data/haikx-2.sqlite3` و ...) مگر اینکه `SQLITE_PATH1` و مانند آن رو بدی. `REDIS_URI`، `DATABASE_URL`، `MONGO_URI` و `BOT_TOKEN` هم با پسوند خونده می‌شن.

این اسکریپت متغیرها رو از محیط می‌خونه، نه مستقیم از `.env`، پس اول بارگذاری‌شون کن:

```bash
set -a; source .env; set +a
python scripts/multi_account.py
```

اطلاعات ورود فقط از طریق محیط به پروسه‌ها داده می‌شه و توی فهرست پروسه‌ها دیده نمی‌شه.

## به‌روزرسانی

از داخل تلگرام:

```text
.update
```

اگه نسخهٔ تازه‌ای باشه تغییرات رو نشون می‌ده و با دکمه به‌روز می‌کنه. اگه `UPDATE_ON_RESTART` رو با `.setdb UPDATE_ON_RESTART True` روشن کنی، هر بار راه‌اندازی دوباره هم به‌روز می‌شه.

دستی:

```bash
git pull
bash scripts/install.sh
python -m haikx
```

## مهاجرت

- **مهاجرت پایگاه‌داده:** ساختار داده‌ها شماره‌گذاری شده و هر بار اجرا، مهاجرت‌های لازم خودکار و فقط یک بار انجام می‌شن. لازم نیست کاری بکنی.
- **از نسخهٔ اولیه‌ای که HaikX ازش مشتق شده:** نام کلیدهای پایگاه‌داده (`HNDLR`، `SUDOS`، `PMPERMIT` و بقیه) عوض نشده. کافیه همون `.env` قبلی رو بذاری؛ اگه Redis یا MongoDB داشتی همون آدرس رو بده. دستورهای حذف‌شده و تغییرکرده توی [feature-checklist.md](feature-checklist.md) فهرست شدن.
- **عوض کردن نوع پایگاه‌داده:** مثلا از SQLite به PostgreSQL:

  ```bash
  python scripts/db_tool.py backup
  python scripts/db_tool.py copy --to postgres --yes
  ```

  بعد `DATABASE_BACKEND=postgres` رو توی `.env` بذار. `DATABASE_URL` باید از قبل تنظیم شده باشه.
- **افزونه‌های بیرونی قدیمی:** فایل‌هایی که `__plugin__` ندارن به‌عنوان افزونهٔ بیرونی نصب نمی‌شن. یا manifest بهشون اضافه کن ([نمونه‌اش توی README](../README.md#یه-افزونهٔ-واقعی)) یا از مخزن افزونه‌های سازگار با `ADDONS=True` استفاده کن.
