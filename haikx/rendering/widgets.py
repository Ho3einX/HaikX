# HaikX, a Telegram userbot. Licensed under AGPL-3.0; see LICENSE and NOTICE.
"""HTML widget templates and the companion bot's widget-query handling.

Widgets are a Bot API 10.4 feature (https://core.telegram.org/bots/widgets).
In production they can only be sent to private chats with the bot, so HaikX
sends them from the companion bot to the owner. Each template is a small,
right-to-left page that keeps its state in ``chat_data`` or ``public_data`` and
asks the bot for changes with ``TelegramWidget.request``. The bot keeps the
authoritative state in the database and checks every request against it.
"""

from __future__ import annotations

import asyncio
import json
import logging
from collections.abc import Callable
from dataclasses import dataclass, field
from html import escape
from typing import Any

from haikx.database.namespaces import NamespacedStore
from haikx.rendering.botapi import BotAPIClient, BotAPIError, dumps, validate_widget_data, validate_widget_html

LOGS = logging.getLogger("haikx.widgets")
STATE_PREFIX = "widgets:"
ANSWER_TIMEOUT = 12

_STYLE = (
    "body{margin:0;padding:var(--tg-text-padding,8px 12px);font:var(--tg-text-font-size,15px)/1.4 system-ui;"
    "color:var(--tg-theme-text-color);direction:rtl;text-align:right}"
    "h3{margin:0 0 6px;font-size:1.05em}p{margin:0;color:var(--tg-theme-hint-color)}"
    ".row{display:flex;gap:6px;margin-top:8px;flex-wrap:wrap}"
    "button{flex:1;min-width:48px}"
    ".bar{height:6px;border-radius:3px;background:var(--tg-theme-button-color);margin-top:2px}"
    ".opt{margin-top:8px}.err{color:var(--tg-theme-destructive-text-color);margin-top:6px;font-size:.9em}"
    ".done{text-decoration:line-through;color:var(--tg-theme-hint-color)}"
)

_RUNTIME = (
    "const W=window.TelegramWidget;"
    "function st(k){try{return JSON.parse(W?W[k]:null)}catch(e){return null}}"
    "function ask(d,f){if(!W)return;W.request(d).then(a=>{let r=null;try{r=JSON.parse(a.result)}catch(e){}f&&f(r)},"
    "e=>{document.getElementById('err').textContent=ERR[e.code]||ERR.FAILED})}"
    "const ERR={NOT_ALLOWED:'این ویجت اینجا نمی‌تواند به ربات درخواست بدهد.',BUSY:'کمی صبر کنید.',"
    "RATE_LIMITED:'خیلی سریع است؛ چند ثانیه بعد دوباره امتحان کنید.',TIMEOUT:'ربات پاسخ نداد.',FAILED:'درخواست انجام نشد.'};"
)


def _json_for_script(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def _page(body: str, script: str = "") -> str:
    js = f"<script>{_RUNTIME}{script}</script>" if script else ""
    html = f"<style>{_STYLE}</style>{body}<div id=err class=err></div>{js}"
    validate_widget_html(html)
    return html


@dataclass
class WidgetSpec:
    template: str
    html: str
    chat_data: str | None = None
    public_data: str | None = None
    allow_queries: bool = False
    is_shared: bool = False
    height: int | None = None
    meta: dict[str, Any] = field(default_factory=dict)


def card(title: str, body: str) -> WidgetSpec:
    html = _page(f"<h3>{escape(title)}</h3><p>{escape(body)}</p>")
    return WidgetSpec("card", html)


def counter(title: str, start: int = 0) -> WidgetSpec:
    script = (
        "function draw(){const s=st('chatData')||{n:0};document.getElementById('n').textContent=s.n.toLocaleString('fa-IR')}"
        "for(const b of document.querySelectorAll('button'))b.onclick=()=>ask(b.dataset.a,r=>{if(r)document.getElementById('n')"
        ".textContent=r.n.toLocaleString('fa-IR')});"
        "W&&W.onEvent('chatDataChanged',draw);draw();"
    )
    body = (
        f"<h3>{escape(title)}</h3><div id=n style='font-size:2em;text-align:center'></div>"
        "<div class=row><button data-a=inc>افزودن</button><button data-a=dec>کاستن</button>"
        "<button data-a=reset>صفر</button></div>"
    )
    return WidgetSpec("counter", _page(body, script), chat_data=dumps({"n": start}), allow_queries=True, meta={"title": title})


def poll(question: str, options: list[str], shared: bool = True) -> WidgetSpec:
    if not 2 <= len(options) <= 10:
        raise ValueError("نظرسنجی باید ۲ تا ۱۰ گزینه داشته باشد.")
    script = (
        f"const O={_json_for_script(options)};"
        "function draw(p){const s=p||st('publicData')||{c:O.map(()=>0)};const t=s.c.reduce((a,b)=>a+b,0)||1;"
        "O.forEach((_,i)=>{document.getElementById('c'+i).textContent=s.c[i].toLocaleString('fa-IR');"
        "document.getElementById('b'+i).style.width=(100*s.c[i]/t)+'%'})}"
        "O.forEach((_,i)=>document.getElementById('o'+i).onclick=()=>ask('vote:'+i,r=>r&&draw(r)));"
        "if(W){W.watchPublicData();W.onEvent('publicDataChanged',()=>draw())}draw();"
    )
    rows = "".join(
        f"<div class=opt><button id=o{i}>{escape(o)}</button> <span id=c{i}></span><div id=b{i} class=bar></div></div>"
        for i, o in enumerate(options)
    )
    spec = WidgetSpec("poll", _page(f"<h3>{escape(question)}</h3>{rows}", script),
                      public_data=dumps({"c": [0] * len(options)}), allow_queries=True, is_shared=shared,
                      meta={"question": question, "options": options})
    validate_widget_data("public_data", spec.public_data)
    return spec


def checklist(title: str, items: list[str]) -> WidgetSpec:
    if not 1 <= len(items) <= 20:
        raise ValueError("فهرست باید ۱ تا ۲۰ مورد داشته باشد.")
    script = (
        f"const I={_json_for_script(items)};"
        "function draw(p){const s=p||st('chatData')||{d:I.map(()=>0)};I.forEach((_,i)=>{const e=document.getElementById('i'+i);"
        "e.className=s.d[i]?'done':'';e.firstChild.textContent=s.d[i]?'[x] ':'[ ] '})}"
        "I.forEach((_,i)=>document.getElementById('i'+i).onclick=()=>ask('t:'+i,r=>r&&draw(r)));"
        "W&&W.onEvent('chatDataChanged',()=>draw());draw();"
    )
    rows = "".join(f"<div id=i{i} class=opt><span></span>{escape(t)}</div>" for i, t in enumerate(items))
    return WidgetSpec("checklist", _page(f"<h3>{escape(title)}</h3>{rows}", script),
                      chat_data=dumps({"d": [0] * len(items)}), allow_queries=True, meta={"title": title, "items": items})


TEMPLATES: dict[str, Callable[..., WidgetSpec]] = {"card": card, "counter": counter, "poll": poll, "checklist": checklist}


class WidgetStateStore:
    """Authoritative widget state, keyed by message (``m<chat>_<msg>``) or shared widget id (``s<id>``)."""

    def __init__(self, db: Any) -> None:
        self.store = NamespacedStore(db, STATE_PREFIX)

    @staticmethod
    def key_for_message(chat_id: int, message_id: int) -> str:
        return f"m{chat_id}_{message_id}"

    @staticmethod
    def key_for_shared(widget_id: str) -> str:
        return f"s{widget_id}"

    def get(self, key: str) -> dict[str, Any] | None:
        value = self.store.get(key)
        return dict(value) if isinstance(value, dict) else None

    def set(self, key: str, value: dict[str, Any]) -> None:
        self.store.set(key, value)

    def remember(self, spec: WidgetSpec, message: dict[str, Any]) -> str:
        """Record a sent widget from the Bot API ``Message`` result and return its state key."""
        widget = message.get("widget") or {}
        if spec.is_shared and widget.get("id"):
            key = self.key_for_shared(widget["id"])
        else:
            key = self.key_for_message(message["chat"]["id"], message["message_id"])
        self.set(key, {
            "template": spec.template,
            "meta": spec.meta,
            "chat_data": json.loads(spec.chat_data) if spec.chat_data else None,
            "public_data": json.loads(spec.public_data) if spec.public_data else None,
            "voters": {},
            "chat_id": message["chat"]["id"],
            "message_id": message["message_id"],
            "widget_id": widget.get("id"),
        })
        return key


@dataclass
class QueryResult:
    answer: dict[str, Any] | None = None
    chat_data: dict[str, Any] | None = None
    public_data: dict[str, Any] | None = None


Handler = Callable[[dict[str, Any], dict[str, Any]], QueryResult]


def _handle_counter(state: dict[str, Any], query: dict[str, Any]) -> QueryResult:
    data = dict(state.get("chat_data") or {"n": 0})
    action = query["data"]
    if action == "inc":
        data["n"] += 1
    elif action == "dec":
        data["n"] -= 1
    elif action == "reset":
        data["n"] = 0
    else:
        return QueryResult(answer={"error": "درخواست ناشناخته"})
    return QueryResult(answer=data, chat_data=data)


def _handle_poll(state: dict[str, Any], query: dict[str, Any]) -> QueryResult:
    action = query["data"]
    options = state["meta"]["options"]
    if not action.startswith("vote:") or not action[5:].isdigit() or int(action[5:]) >= len(options):
        return QueryResult(answer={"error": "گزینهٔ نامعتبر"})
    choice = int(action[5:])
    counts = list((state.get("public_data") or {}).get("c") or [0] * len(options))
    voters = state.setdefault("voters", {})
    user = str(query["from"]["id"])
    previous = voters.get(user)
    if previous == choice:
        return QueryResult(answer={"c": counts, "v": choice})
    if previous is not None:
        counts[previous] = max(0, counts[previous] - 1)
    counts[choice] += 1
    voters[user] = choice
    public = {"c": counts}
    return QueryResult(answer={"c": counts, "v": choice}, public_data=public)


def _handle_checklist(state: dict[str, Any], query: dict[str, Any]) -> QueryResult:
    action = query["data"]
    data = dict(state.get("chat_data") or {})
    done = list(data.get("d") or [])
    if not action.startswith("t:") or not action[2:].isdigit() or int(action[2:]) >= len(done):
        return QueryResult(answer={"error": "مورد نامعتبر"})
    index = int(action[2:])
    done[index] = 0 if done[index] else 1
    data["d"] = done
    return QueryResult(answer=data, chat_data=data)


class WidgetQueryRouter:
    """Answers ``widget_query`` and ``shared_widget_query`` updates and applies state changes."""

    def __init__(self, client: BotAPIClient, store: WidgetStateStore, owner_only: set[int] | None = None) -> None:
        self.client = client
        self.store = store
        self.owner_only = owner_only
        self.handlers: dict[str, Handler] = {"counter": _handle_counter, "poll": _handle_poll, "checklist": _handle_checklist}
        self.processed = 0

    def register(self, template: str, handler: Handler) -> None:
        self.handlers[template] = handler

    def _state_key(self, query: dict[str, Any]) -> str | None:
        if query.get("widget_id"):
            return self.store.key_for_shared(query["widget_id"])
        if query.get("chat") and query.get("message_id"):
            return self.store.key_for_message(query["chat"]["id"], query["message_id"])
        return None

    async def process_update(self, update: dict[str, Any]) -> bool:
        query = update.get("widget_query") or update.get("shared_widget_query")
        if not query:
            return False
        try:
            await asyncio.wait_for(self._process(query), timeout=ANSWER_TIMEOUT)
        except asyncio.TimeoutError:
            LOGS.warning("پاسخ به درخواست ویجت %s دیر شد.", query.get("id"))
        self.processed += 1
        return True

    async def _process(self, query: dict[str, Any]) -> None:
        key = self._state_key(query)
        state = self.store.get(key) if key else None
        data = query.get("data") or ""
        if state is None:
            await self._answer(query, {"error": "این ویجت دیگر شناخته نمی‌شود."})
            return
        handler = self.handlers.get(state["template"])
        if handler is None or not 1 <= len(data.encode("utf-8")) <= 64:
            await self._answer(query, {"error": "درخواست نامعتبر"})
            return
        if self.owner_only and query["from"]["id"] not in self.owner_only and state["template"] != "poll":
            await self._answer(query, {"error": "فقط صاحب ویجت می‌تواند آن را تغییر دهد."})
            return
        try:
            result = handler(state, query)
        except Exception as exc:
            LOGS.exception("خطا در پردازش درخواست ویجت: %s", exc)
            await self._answer(query, {"error": "خطای داخلی"})
            return
        await self._answer(query, result.answer)
        if result.chat_data is None and result.public_data is None:
            return
        if result.chat_data is not None:
            state["chat_data"] = result.chat_data
        if result.public_data is not None:
            state["public_data"] = result.public_data
        self.store.set(key, state)
        await self._push(state, result)

    async def _answer(self, query: dict[str, Any], payload: dict[str, Any] | None) -> None:
        try:
            await self.client.answer_widget_query(query["id"], dumps(payload) if payload is not None else None)
        except BotAPIError as exc:
            LOGS.warning("پاسخ به درخواست ویجت ناموفق بود: %s", exc)

    async def _push(self, state: dict[str, Any], result: QueryResult) -> None:
        try:
            if result.public_data is not None and state.get("widget_id"):
                await self.client.edit_shared_widget_data(state["widget_id"], dumps(result.public_data))
                if result.chat_data is not None:
                    await self.client.edit_message_widget_data(state["chat_id"], state["message_id"], chat_data=dumps(result.chat_data))
            else:
                await self.client.edit_message_widget_data(
                    state["chat_id"], state["message_id"],
                    public_data=dumps(result.public_data) if result.public_data is not None else None,
                    chat_data=dumps(result.chat_data) if result.chat_data is not None else None,
                )
        except BotAPIError as exc:
            LOGS.warning("به‌روزرسانی وضعیت ویجت ناموفق بود: %s", exc)


class WidgetService:
    """Long-polls the companion bot for widget queries. Runs as a supervised background service."""

    ALLOWED_UPDATES = ["widget_query", "shared_widget_query"]

    def __init__(self, router: WidgetQueryRouter, poll_timeout: int = 30) -> None:
        self.router = router
        self.poll_timeout = poll_timeout
        self.offset: int | None = None

    async def poll_once(self) -> int:
        updates = await self.router.client.get_updates(self.offset, self.poll_timeout, self.ALLOWED_UPDATES)
        for update in updates or []:
            self.offset = update["update_id"] + 1
            await self.router.process_update(update)
        return len(updates or [])

    async def run(self) -> None:
        while True:
            await self.poll_once()


async def send_template(client: BotAPIClient, store: WidgetStateStore, chat_id: int, spec: WidgetSpec,
                        caption: str | None = None) -> dict[str, Any]:
    message = await client.send_widget(
        chat_id, spec.html, height=spec.height, public_data=spec.public_data, chat_data=spec.chat_data,
        caption=caption, allow_queries=spec.allow_queries, is_shared=spec.is_shared,
    )
    if spec.allow_queries:
        store.remember(spec, message)
    return message

