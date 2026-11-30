#!/usr/bin/env bash
# Install or update HaikX dependencies in the current checkout.
set -euo pipefail

PYTHON="${PYTHON:-python3}"
if ! "$PYTHON" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)'; then
    echo "HaikX به پایتون ۳.۱۰ یا بالاتر نیاز دارد." >&2
    exit 1
fi
for tool in git ffmpeg; do
    command -v "$tool" >/dev/null 2>&1 || echo "هشدار: $tool نصب نیست. برخی قابلیت‌های رسانه‌ای کار نخواهند کرد." >&2
done
"$PYTHON" -m pip install -U pip
"$PYTHON" -m pip install -r requirements/base.txt
"$PYTHON" -m pip install -r requirements/database.txt || echo "هشدار: برخی درایورهای پایگاه‌داده نصب نشدند." >&2
"$PYTHON" -m pip install -r requirements/optional.txt || echo "هشدار: برخی وابستگی‌های اختیاری نصب نشدند." >&2
[ -f .env ] || { cp .env.sample .env; chmod 600 .env; echo "فایل .env ساخته شد. مقادیر آن را تکمیل کنید."; }
echo "نصب انجام شد. برای اجرا: $PYTHON -m haikx"
