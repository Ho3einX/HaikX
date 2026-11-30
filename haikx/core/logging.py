# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""Structured logging setup: human-readable text or one JSON object per line."""

from __future__ import annotations

import json
import logging
import re
from collections import deque
from datetime import datetime, timezone
from typing import Any

_SECRET_PATTERNS = (
    re.compile(r"\b\d{5,}:[A-Za-z0-9_-]{30,}\b"),
    re.compile(r"\b1[A-Za-z0-9_-]{300,}={0,2}"),
    re.compile(r"(?i)(api[_-]?hash|password|token|secret|session)(\s*[=:]\s*)\S+"),
)
TEXT_FORMAT = "%(asctime)s | %(name)s [%(levelname)s] : %(message)s"


def redact(text: str) -> str:
    """Mask bot tokens, session strings and key=value secrets before they reach a log."""
    text = _SECRET_PATTERNS[0].sub("<bot-token>", text)
    text = _SECRET_PATTERNS[1].sub("<session>", text)
    return _SECRET_PATTERNS[2].sub(lambda m: m.group(1) + m.group(2) + "***", text)


class RedactingFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = redact(record.msg)
        if record.args:
            record.args = tuple(redact(a) if isinstance(a, str) else a for a in (record.args if isinstance(record.args, tuple) else (record.args,)))
        return True


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "time": datetime.fromtimestamp(record.created, timezone.utc).isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }
        for key in ("plugin", "command", "chat_id", "duration_ms"):
            if hasattr(record, key):
                payload[key] = getattr(record, key)
        if record.exc_info:
            payload["exception"] = self.formatException(record.exc_info)
        return json.dumps(payload, ensure_ascii=False)


class MemoryHandler(logging.Handler):
    """Keeps the most recent records so diagnostics commands can show them without reading files."""

    def __init__(self, capacity: int = 500) -> None:
        super().__init__()
        self.records: deque[logging.LogRecord] = deque(maxlen=capacity)

    def emit(self, record: logging.LogRecord) -> None:
        self.records.append(record)

    def tail(self, count: int = 20, min_level: int = logging.WARNING) -> list[str]:
        out = [f"{r.levelname} {r.name}: {r.getMessage()}" for r in self.records if r.levelno >= min_level]
        return out[-count:]


MEMORY = MemoryHandler()


def configure_logging(log_file: str | None, fmt: str = "text", level: str = "INFO") -> None:
    handlers: list[logging.Handler] = [logging.StreamHandler(), MEMORY]
    if log_file:
        handlers.append(logging.FileHandler(log_file, encoding="utf-8"))
    formatter: logging.Formatter = JsonFormatter() if fmt == "json" else logging.Formatter(TEXT_FORMAT, "%Y-%m-%d %H:%M:%S")
    redactor = RedactingFilter()
    root = logging.getLogger()
    for handler in list(root.handlers):
        root.removeHandler(handler)
    for handler in handlers:
        handler.setFormatter(formatter)
        handler.addFilter(redactor)
        root.addHandler(handler)
    root.setLevel(getattr(logging, level, logging.INFO))
    logging.getLogger("Telethon").setLevel(logging.INFO)


def set_level(level: str) -> None:
    logging.getLogger().setLevel(getattr(logging, level.upper()))
