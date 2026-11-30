"""Says hello, counts how many times it did, and reads its greeting from the plugin config."""

from haikx.commands.decorators import haikx_cmd

__plugin__ = {
    "name": "greeting",
    "version": "1.0.0",
    "category": "messaging",
    "description": "سلام کردن با متن دلخواه و شمردن سلام‌ها",
    "author": "your-name",
    "permissions": [],
    "min_haikx": "3.0.0",
    "config": {
        "text": {"type": "str", "default": "سلام", "description": "متن سلام"},
    },
}

_context = None


def setup(ctx):
    global _context
    _context = ctx
    ctx.logger.info("greeting آماده است.")


def teardown(ctx):
    global _context
    _context = None


@haikx_cmd(pattern="greet( (.*)|$)")
async def greet(event):
    name = (event.pattern_match.group(1) or "").strip() or "دوست من"
    count = (_context.store.get("count") or 0) + 1
    _context.store.set("count", count)
    await event.eor(f"{_context.config('text')} {name}! این سلام شمارهٔ {count} است.")
