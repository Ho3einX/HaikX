# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Persian Markdown documentation generated from a plugin's manifest, source and help text."""

from __future__ import annotations

from pathlib import Path

from haikx.extensions.manifest import PERMISSIONS, PluginManifest, collect_commands, command_name, scan_capabilities

CATEGORY_NAMES = {
    "account": "حساب کاربری",
    "administration": "مدیریت گروه",
    "artificial_intelligence": "هوش مصنوعی",
    "developer_tools": "ابزار توسعه‌دهنده",
    "entertainment": "سرگرمی و جستجو",
    "messaging": "پیام‌رسانی",
    "multimedia": "رسانه",
    "automation": "خودکارسازی",
    "other": "سایر",
}
TYPE_NAMES = {"str": "متن", "int": "عدد صحیح", "float": "عدد اعشاری", "bool": "بله/خیر"}


def help_text(manifest: PluginManifest) -> str | None:
    from haikx.localization import get_string

    stem = Path(manifest.path).stem
    for key in (f"help_{stem}", f"help_{manifest.name}"):
        text = get_string(key, _res=False)
        if text:
            return text
    return None


def render(manifest: PluginManifest, handler: str = ".") -> str:
    source = Path(manifest.path).read_text(encoding="utf-8")
    lines = [f"# افزونهٔ {manifest.name}", ""]
    if manifest.description:
        lines += [manifest.description, ""]
    lines += [
        f"- نسخه: {manifest.version}",
        f"- دسته: {CATEGORY_NAMES.get(manifest.category, manifest.category)}",
        f"- نوع: {'داخلی' if manifest.builtin else 'بیرونی'}",
        f"- کمترین نسخهٔ HaikX: {manifest.min_haikx}",
    ]
    if manifest.author:
        lines.append(f"- نویسنده: {manifest.author}")
    commands = collect_commands(source)
    lines += ["", "## دستورها", ""]
    if commands:
        lines += [f"- `{handler}{command_name(p)}` (الگو: `{p}`)" for p in commands]
    else:
        lines.append("این افزونه دستور مستقیمی ندارد و با رویدادها کار می‌کند.")
    text = help_text(manifest)
    if text:
        lines += ["", "## راهنما", "", text.replace("{i}", handler).strip()]
    lines += ["", "## مجوزها", ""]
    if manifest.builtin:
        lines.append("افزونهٔ داخلی است و به همهٔ امکانات دسترسی دارد.")
    else:
        declared = manifest.permissions
        lines += [f"- `{p}`: {PERMISSIONS[p]}" for p in declared] or ["این افزونه مجوز ویژه‌ای نمی‌خواهد."]
        detected = scan_capabilities(source)
        extra = sorted(set(detected) - set(declared))
        if extra:
            lines += ["", "قابلیت‌هایی که در کد دیده شد ولی اعلام نشده (افزونه تا اصلاح بارگذاری نمی‌شود):", ""]
            lines += [f"- `{p}` در خط‌های {', '.join(map(str, detected[p]))}" for p in extra]
    lines += ["", "## وابستگی‌ها", ""]
    if manifest.dependencies or manifest.requires:
        lines += [f"- بستهٔ پایتون: `{d}`" for d in manifest.dependencies]
        lines += [f"- افزونهٔ دیگر: `{r}`" for r in manifest.requires]
    else:
        lines.append("وابستگی ویژه‌ای ندارد.")
    if manifest.config:
        lines += ["", "## تنظیمات", "", "| کلید | نوع | پیش‌فرض | توضیح |", "| --- | --- | --- | --- |"]
        for key, spec in manifest.config.items():
            kind = TYPE_NAMES.get(spec.get("type", "str"), spec.get("type"))
            lines.append(f"| `{key}` | {kind} | `{spec.get('default', '')}` | {spec.get('description', '')} |")
        lines += ["", f"تغییر مقدار: `{handler}plugin config {manifest.name} <کلید> <مقدار>`"]
    return "\n".join(lines).rstrip() + "\n"
