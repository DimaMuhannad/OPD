#!/usr/bin/env python3
"""
inbox.py — личная переписка преподавателя с ботом: входящие файлы и черновики сообщений.

Преподаватель пересылает боту в личный чат материалы команды; скрипт их скачивает.
Готовый текст для команды скрипт отправляет преподавателю в личный чат с ботом,
а публикует его в группе сам преподаватель, от своего имени.

Обновления читаются БЕЗ offset: Telegram не помечает их прочитанными, они
остаются в очереди бота (не дольше 24 часов) и не пропадают для других запусков.

КОМАНДЫ
    list                          — что пришло боту: время, чат, пересылка, текст, файлы
    fetch <папка> [--after ID]    — скачать документы и фото из личных чатов в папку
                                    (только update_id > ID, если указан); папку
                                    брать вне репозитория — там персональные данные
    send <файл.txt> [--chat ID]   — отправить текст в личный чат; файл делится на
                                    сообщения строками «=== сообщение N ===»;
                                    без --chat — единственный личный чат из очереди

Токен — TG_BOT_TOKEN или TELEGRAM_BOT_TOKEN; в вывод не попадает.
Требуется: pip install requests
"""

import datetime
import os
import re
import sys
from pathlib import Path

import requests

TOKEN = os.environ.get("TG_BOT_TOKEN") or os.environ.get("TELEGRAM_BOT_TOKEN", "")
API = f"https://api.telegram.org/bot{TOKEN}"
FILE_API = f"https://api.telegram.org/file/bot{TOKEN}"
SPLIT_RE = re.compile(r"^=== сообщение \d+ ===\s*$", re.M)
TG_LIMIT = 4096


def _hide(text: str) -> str:
    return text.replace(TOKEN, "***") if TOKEN else text


def call(method: str, **params):
    if not TOKEN:
        sys.exit("Не задан токен бота: TG_BOT_TOKEN или TELEGRAM_BOT_TOKEN.")
    try:
        data = requests.post(f"{API}/{method}", data=params, timeout=60).json()
    except Exception as e:
        sys.exit(f"Сбой запроса {method}: {_hide(str(e))}")
    if not data.get("ok"):
        sys.exit(f"Ошибка Telegram API ({method}): {data}")
    return data["result"]


def updates():
    # без offset — ничего не подтверждаем
    return call("getUpdates", limit=100)


def private_messages(after=None):
    for u in updates():
        m = u.get("message") or {}
        if m.get("chat", {}).get("type") != "private":
            continue
        if after is not None and u["update_id"] <= after:
            continue
        yield u["update_id"], m


def cmd_list():
    res = updates()
    print(f"обновлений в очереди: {len(res)}")
    for u in res:
        m = u.get("message") or u.get("channel_post") or {}
        if not m:
            print(u["update_id"], "служебное:", [k for k in u if k != "update_id"])
            continue
        ts = datetime.datetime.fromtimestamp(m["date"]).strftime("%d.%m %H:%M")
        chat = m.get("chat", {})
        line = f"{u['update_id']}  {ts}  {chat.get('type')} {chat.get('id')}"
        fo = m.get("forward_origin")
        if fo:
            src = fo.get("chat") or fo.get("sender_user") or {}
            line += f"  переслано: {src.get('title') or src.get('first_name') or fo.get('type')}"
        print(line)
        if m.get("text"):
            print("   текст:", m["text"][:200].replace("\n", " "))
        if m.get("document"):
            d = m["document"]
            print(f"   файл: {d.get('file_name')} ({d.get('file_size')} байт)")
        if m.get("photo"):
            print("   фото")


def cmd_fetch(folder: str, after=None):
    out = Path(folder)
    out.mkdir(parents=True, exist_ok=True)
    n = 0
    for uid, m in private_messages(after):
        if m.get("document"):
            fid, name = m["document"]["file_id"], m["document"].get("file_name") or f"{uid}.bin"
        elif m.get("photo"):
            fid, name = m["photo"][-1]["file_id"], f"{uid}.jpg"
        else:
            continue
        path = call("getFile", file_id=fid)["file_path"]
        data = requests.get(f"{FILE_API}/{path}", timeout=120).content
        target = out / name
        if target.exists():
            target = out / f"{uid}_{name}"
        target.write_bytes(data)
        n += 1
        print(f"{uid}  {target.name}  {len(data)} байт")
    print(f"скачано файлов: {n} → {out}")


def cmd_send(file: str, chat=None):
    text = Path(file).read_text(encoding="utf-8")
    parts = [p.strip() for p in SPLIT_RE.split(text) if p.strip()]
    too_long = [i + 1 for i, p in enumerate(parts) if len(p) > TG_LIMIT]
    if too_long:
        sys.exit(f"Сообщения {too_long} длиннее {TG_LIMIT} символов — разделите строкой «=== сообщение N ===».")
    if chat is None:
        chats = {m["chat"]["id"] for _, m in private_messages()}
        if len(chats) != 1:
            sys.exit(f"Личных чатов в очереди: {len(chats)}. Укажите --chat ID.")
        chat = chats.pop()
    for i, p in enumerate(parts, 1):
        r = call("sendMessage", chat_id=chat, text=p, disable_web_page_preview="true")
        print(f"сообщение {i}/{len(parts)}: {len(p)} символов, message_id {r['message_id']}")


def main(argv):
    if not argv:
        sys.exit(__doc__)
    cmd, rest = argv[0], argv[1:]
    opt = lambda name: int(rest[rest.index(name) + 1]) if name in rest else None
    if cmd == "list":
        cmd_list()
    elif cmd == "fetch" and rest:
        cmd_fetch(rest[0], opt("--after"))
    elif cmd == "send" and rest:
        cmd_send(rest[0], opt("--chat"))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
