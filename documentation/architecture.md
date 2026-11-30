# معماری HaikX

## ساختار پوشه‌ها

```
haikx/
  core/           تنظیمات، ثبت رویداد، نسخه، چرخهٔ راه‌اندازی، استثناها
  account/        کلاینت Telethon و اعتبارسنجی نشست
  commands/       دکوراتورهای دستور برای حساب و ربات دستیار
  engine/         موتور نمایش پیام (Markdown، HTML، موجودیت‌های تلگرام، پیام غنی)
  events/         موتور قواعد خودکار و رویدادها
  extensions/     مدیر افزونه، بارگذار، سازگاری با افزونه‌های قدیمی
  integrations/   Bot API (پیام غنی و ویجت)، هوش مصنوعی، گوگل درایو
  database/       پشتیبان‌های پایگاه‌داده، فضای نام، مهاجرت، پشتیبان‌گیری
  localization/   سامانهٔ ترجمه و فایل‌های زبان
  security/       دسترسی مالک و دستیاران، مجوزها، تأیید عملیات خطرناک
  media/          ابزارهای رسانه
  networking/     انتقال سریع فایل و درخواست‌های HTTP امن
  services/       ربات دستیار و سرویس‌های پس‌زمینه
  utilities/      توابع کمکی مشترک
plugins/<دسته>/   افزونه‌های داخلی، دسته‌بندی‌شده
assets/           فونت‌ها و تصاویر
configuration/    نمونهٔ پیکربندی
scripts/          نصب، ساخت نشست، اجرای چندحسابی، ابزارهای نگه‌داری
tests/            آزمون‌های واحد و یکپارچگی
documentation/    مستندات فارسی
requirements/     وابستگی‌ها به تفکیک کاربرد
main.py           نقطهٔ شروع
```

## اجزای تازهٔ HaikX

این بخش‌ها از ابتدا برای HaikX نوشته شده‌اند و از نسخهٔ اولیه گرفته نشده‌اند:

- `haikx/core/settings.py`، `haikx/core/logging.py`
- `haikx/database/backends.py` (بازنویسی و پشتیبان SQLite)، `migrations.py`، `namespaces.py`، `backup.py`
- `haikx/localization/__init__.py` (بازنویسی)
- `haikx/services/runtime.py`
- `scripts/feature_checklist.py`، `scripts/install.sh`، `scripts/multi_account.py` (بازنویسی)

## اصول طراحی

- وارد کردن بستهٔ `haikx` به‌صورت کتابخانه هیچ اثر جانبی ندارد. اجرای واقعی با `python -m haikx` یا `python main.py` آغاز می‌شود.
- همهٔ تنظیمات از `haikx.core.settings` می‌گذرد و پیش از اتصال اعتبارسنجی می‌شود.
- هیچ مقدار محرمانه‌ای در کد قرار ندارد.
- رشته‌های رابط کاربری از فایل‌های زبان خوانده می‌شوند.
