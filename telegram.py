"""Minimal Telegram user client for WeeChat using Telethon.

API credentials are read from WeeChat plugin options, not stored in this file:

    /set plugins.var.python.telegram.api_id 123456
    /set plugins.var.python.telegram.api_hash 0123456789abcdef0123456789abcdef
    /set plugins.var.python.telegram.phone +49123456789      (optional)

Then load/reload the script and log in (phone can also be passed directly):

    /tg login [+49123456789]
    /tg code 12345
    /tg password <2fa-password>      (only if Telegram asks for it)

Everyday use:

    /tg list [filter]
    /tg open <id|title>
    /tg reply <message-id> <text>
    /tg delete <message-id>
    /tg file <local-file>
    /tg view <message-id>
    /tg status
    /tg reconnect

Type in a Telegram buffer to send a message. Each displayed line starts with
the Telegram message id (#123) used by /tg reply, /tg delete and /tg view;
with or without the leading '#'.

`/tg delete` removes the message for everyone (in groups you need permission).

`/tg file` sends a local file (images as photos, other files are sent as documents).
`/tg view` downloads the attachment of message #id to the `media_dir` option
(`plugins.var.python.telegram.media_dir`, default
`~/.local/share/weechat/telegram-media`) and opens it with xdg-open when a
graphical display is available; otherwise it prints the saved path. WeeChat
itself cannot render images inline.

Replies show the original message inline, for example:
`#150 ↳#100 (you: "dinner at 8?") sure`. If the original was deleted or cannot
be fetched, only `↳#100` is shown.

Read receipts: when someone reads your messages, the chat shows
`[read up to #123]`. Incoming messages in the current buffer are marked read
automatically when the buffer is active.

New Telegram chat buffers are inserted after the last Telegram buffer, below
the `telegram` root buffer (like IRC channels below their server buffer).
"""

import asyncio
import os
import queue
import shutil
import subprocess
import threading
import time

import weechat
from telethon import TelegramClient, errors, events
from telethon.tl.types import PeerUser

SCRIPT_NAME = "telegram"
SCRIPT_AUTHOR = "anon"
SCRIPT_VERSION = "0.8"
SCRIPT_LICENSE = "MIT"
SCRIPT_DESC = "Minimal Telegram user client (Telethon)"

DEFAULTS = {
    "api_id": "",
    "api_hash": "",
    "phone": "",
    "session": "~/.local/share/weechat/telegram",
    "media_dir": "~/.local/share/weechat/telegram-media",
    "history": "20",
}

COMMAND_USAGE = (
    "login [phone] | code <code> | password <pw> | list [filter] | "
    "open <id|title> | reply <id> <text> | delete <id> | file <path> | "
    "view <id> | status | reconnect"
)

# Worker -> main thread queue. The Telethon thread must never call weechat.*.
ui_queue = queue.Queue()

# Main-thread state.
chats = {}                 # chat_id -> title, in dialog order
chat_order = []
buffers = {}               # chat_id -> WeeChat buffer pointer
buffer_chats = {}          # WeeChat buffer pointer -> chat_id
history_loaded = set()     # chat ids whose recent history was requested
last_buffer = None
root_buffer = None         # "telegram" root buffer, parent of chat buffers

# Worker-thread state.
client = None
loop = None
worker = None
ready = None
status = "offline"
pending_phone = None
pending_code_hash = None
me_id = None
own_echoes = {}            # (chat_id, message_id) -> time, avoids duplicate echoes
recent_deletes = {}        # (chat_id, message_id) -> time, avoids duplicate notices
message_cache = {}         # chat_id -> {message_id: (out, author, summary) or None}
MESSAGE_CACHE_LIMIT = 500
REPLY_QUOTE_LIMIT = 60


# ---- main-thread helpers ----

def option(name):
    if not weechat.config_is_set_plugin(name):
        weechat.config_set_plugin(name, DEFAULTS[name])
    return weechat.config_get_plugin(name)


def notify(text, buffer=""):
    target = buffer or root_buffer or ""
    weechat.prnt(target, "[telegram] %s" % text)


def post(fn, *args):
    ui_queue.put((fn, args))


def schedule(coro):
    if loop is None or worker is None or not worker.is_alive():
        coro.close()
        notify("not connected (use /tg login or /tg reconnect)")
        return
    asyncio.run_coroutine_threadsafe(coro, loop)


def set_status(text):
    global status
    status = text
    if root_buffer:
        weechat.buffer_set(root_buffer, "title", "Telegram: %s" % text)


# ---- worker thread (Telethon/asyncio; never calls weechat.*) ----

def entity_name(entity):
    if entity is None:
        return "?"
    full_name = " ".join(
        part for part in (
            getattr(entity, "first_name", None),
            getattr(entity, "last_name", None),
        ) if part
    )
    return (
        getattr(entity, "title", None)
        or full_name
        or getattr(entity, "username", None)
        or str(getattr(entity, "id", "?"))
    )


def chat_title(chat_id, chat):
    if me_id is not None and chat_id == me_id:
        return "Saved Messages"
    return entity_name(chat) if chat is not None else None


MEDIA_MARKERS = (
    ("photo", "[photo]"),
    ("sticker", "[sticker]"),
    ("video_note", "[video note]"),
    ("voice", "[voice]"),
    ("video", "[video]"),
    ("gif", "[gif]"),
    ("audio", "[audio]"),
    ("geo", "[location]"),
    ("contact", "[contact]"),
    ("poll", "[poll]"),
)


def media_marker(message):
    for attr, marker in MEDIA_MARKERS:
        if getattr(message, attr, None):
            return marker
    if getattr(message, "document", None):
        document_file = getattr(message, "file", None)
        filename = getattr(document_file, "name", None) if document_file else None
        return "[file: %s]" % filename if filename else "[file]"
    return ""


def unix_time(date):
    return int(date.timestamp()) if date else int(time.time())


def remember_own(chat_id, message_id):
    """Return True once per (chat, message) to dedupe local echo and event."""
    key = (chat_id, message_id)
    if key in own_echoes:
        return False
    now = time.time()
    own_echoes[key] = now
    if len(own_echoes) > 256:
        cutoff = now - 120
        for old_key, seen_at in list(own_echoes.items()):
            if seen_at < cutoff:
                own_echoes.pop(old_key, None)
    return True


def claim_delete(chat_id, message_id):
    """Return True once per (chat, message) so delete echoes are not repeated."""
    key = (chat_id, message_id)
    now = time.time()
    seen = recent_deletes.get(key)
    if seen is not None and now - seen < 30:
        return False
    recent_deletes[key] = now
    if len(recent_deletes) > 256:
        cutoff = now - 60
        for old_key, seen_at in list(recent_deletes.items()):
            if seen_at < cutoff:
                recent_deletes.pop(old_key, None)
    return True


def parse_message_id(value):
    value = value.strip()
    if value.startswith("#"):
        value = value[1:]
    return int(value) if value.isdigit() else None


def message_body(message):
    marker = media_marker(message)
    text = (message.message or "").replace("\n", " ⏎ ").strip()
    return ("%s %s" % (marker, text)).strip() if marker else text


def shorten(text, limit=REPLY_QUOTE_LIMIT):
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


async def message_author(message):
    if message.out:
        return None
    try:
        sender = await message.get_sender()
    except Exception:
        sender = None
    return entity_name(sender) if sender is not None else None


def cache_put(chat_id, message_id, entry):
    if chat_id is None or message_id is None:
        return
    cache = message_cache.setdefault(chat_id, {})
    cache[message_id] = entry
    if len(cache) > MESSAGE_CACHE_LIMIT:
        for old_key in list(cache)[: len(cache) - MESSAGE_CACHE_LIMIT]:
            cache.pop(old_key, None)


async def cache_message(chat_id, message):
    if chat_id is None or message is None or getattr(message, "id", None) is None:
        return None
    body = message_body(message)
    author = await message_author(message)
    entry = (bool(message.out), author, shorten(body))
    cache_put(chat_id, message.id, entry)
    return entry


def forget_cached(chat_id, message_id):
    cache = message_cache.get(chat_id)
    if cache is not None:
        cache.pop(message_id, None)


def format_reference(reply_id, entry):
    if entry is None:
        return "↳#%s " % reply_id
    out, author, summary = entry
    label = "you" if out else (author or "them")
    if summary:
        return '↳#%s (%s: "%s") ' % (reply_id, label, summary)
    return "↳#%s (%s) " % (reply_id, label)


async def reply_reference(chat_id, reply_id):
    cache = message_cache.get(chat_id) or {}
    if reply_id in cache:
        entry = cache[reply_id]
    else:
        entry = None
        if chat_id is not None:
            try:
                target = await client.get_messages(chat_id, ids=reply_id)
            except Exception:
                target = None
            if isinstance(target, (list, tuple)):
                target = next((item for item in target if item is not None), None)
            if target is not None:
                entry = await cache_message(chat_id, target)
            else:
                cache_put(chat_id, reply_id, None)
    return format_reference(reply_id, entry)


async def format_message(message, chat_id=None, reply_to=None):
    if chat_id is None:
        chat_id = getattr(message, "chat_id", None)
    body = message_body(message)
    if not body:
        return ""

    entry = await cache_message(chat_id, message)
    out, author, _ = entry if entry is not None else (bool(message.out), None, "")
    if out:
        prefix = "me: "
    elif (
        not getattr(message, "post", False)
        and not isinstance(message.peer_id, PeerUser)
        and author
    ):
        prefix = author + ": "
    else:
        prefix = ""

    reply_id = message.reply_to_msg_id or reply_to
    reply = await reply_reference(chat_id, reply_id) if reply_id else ""
    msg_id = "#%d " % message.id if message.id is not None else ""
    return msg_id + reply + prefix + body


def apply_dialogs(items):
    global chats, chat_order
    chats = dict(items)
    chat_order = [chat_id for chat_id, _ in items]


async def load_dialogs():
    items = []
    async for dialog in client.iter_dialogs():
        title = (
            "Saved Messages"
            if dialog.id == me_id
            else (dialog.name or str(dialog.id))
        )
        items.append((dialog.id, title))
    post(apply_dialogs, items)


async def on_logged_in():
    global me_id, pending_phone, pending_code_hash
    me = await client.get_me()
    me_id = me.id
    pending_phone = None
    pending_code_hash = None
    await load_dialogs()
    post(set_status, "connected as %s" % entity_name(me))
    post(notify, "connected as %s" % entity_name(me))


async def wait_connected():
    while ready is None or not ready.is_set():
        await asyncio.sleep(0.05)
    if client is None:
        raise RuntimeError("not connected")
    if not client.is_connected():
        await client.connect()


async def login(phone_number):
    global pending_phone, pending_code_hash
    try:
        await wait_connected()
        if await client.is_user_authorized():
            await on_logged_in()
            return
        sent = await client.send_code_request(phone_number)
        pending_phone = phone_number
        pending_code_hash = sent.phone_code_hash
        post(set_status, "waiting for code (%s)" % phone_number)
        post(notify, "code sent to %s -- use /tg code <code>" % phone_number)
    except errors.FloodWaitError as exc:
        post(notify, "flood wait: retry in %d seconds" % exc.seconds)
    except Exception as exc:
        post(notify, "login failed: %s" % exc)


async def submit_code(code):
    try:
        if not pending_phone or not pending_code_hash:
            post(notify, "run /tg login first")
            return
        try:
            await client.sign_in(
                phone=pending_phone,
                code=code,
                phone_code_hash=pending_code_hash,
            )
        except errors.SessionPasswordNeededError:
            post(set_status, "waiting for 2FA password")
            post(notify, "2FA password required -- use /tg password <password>")
            return
        await on_logged_in()
    except errors.PhoneCodeInvalidError:
        post(notify, "invalid code")
    except errors.PhoneCodeExpiredError:
        post(notify, "code expired -- /tg login again")
    except Exception as exc:
        post(notify, "code failed: %s" % exc)


async def submit_password(password):
    try:
        await client.sign_in(password=password)
        await on_logged_in()
    except errors.PasswordHashInvalidError:
        post(notify, "wrong password")
    except Exception as exc:
        post(notify, "password failed: %s" % exc)


async def acknowledge_read(chat_id):
    try:
        await client.send_read_acknowledge(chat_id)
    except Exception:
        pass


async def send_message(chat_id, text, reply_to=None):
    try:
        message = await client.send_message(chat_id, text, reply_to=reply_to)
        if remember_own(chat_id, message.id):
            post(
                show_line,
                chat_id,
                None,
                await format_message(message, chat_id, reply_to),
                int(time.time()),
                "telegram,self_msg,no_highlight",
            )
    except Exception as exc:
        post(notify, "send failed: %s" % exc)


async def send_file(chat_id, path):
    try:
        message = await client.send_file(chat_id, path)
        if remember_own(chat_id, message.id):
            post(
                show_line,
                chat_id,
                None,
                await format_message(message, chat_id),
                int(time.time()),
                "telegram,self_msg,no_highlight",
            )
    except Exception as exc:
        post(notify, "send failed: %s" % exc)


async def delete_message(chat_id, message_id):
    try:
        await client.delete_messages(chat_id, [message_id])
        forget_cached(chat_id, message_id)
        if claim_delete(chat_id, message_id):
            post(
                show_line,
                chat_id,
                None,
                "[deleted] #%d" % message_id,
                int(time.time()),
                "telegram,no_highlight",
            )
    except Exception as exc:
        post(notify, "delete failed: %s" % exc)


async def download_attachment(chat_id, message_id, media_dir, launch):
    try:
        message = await client.get_messages(chat_id, ids=message_id)
        if message is None or not getattr(message, "media", None):
            post(notify, "message #%d has no attachment" % message_id)
            return
        os.makedirs(media_dir, exist_ok=True)
        path = await client.download_media(message, file=media_dir)
        if not path:
            post(notify, "download failed for message #%d" % message_id)
            return
        post(media_ready, os.path.abspath(path), launch)
    except Exception as exc:
        post(notify, "download failed: %s" % exc)


async def load_history(chat_id, limit):
    try:
        messages = [m async for m in client.iter_messages(chat_id, limit=limit)]
        ordered = list(reversed(messages))
        for message in ordered:
            await cache_message(chat_id, message)
        cache = message_cache.get(chat_id) or {}
        missing = sorted({
            message.reply_to_msg_id
            for message in ordered
            if message.reply_to_msg_id and message.reply_to_msg_id not in cache
        })
        if missing:
            try:
                fetched = await client.get_messages(chat_id, ids=missing)
            except Exception:
                fetched = []
            if not isinstance(fetched, (list, tuple)):
                fetched = [fetched] if fetched else []
            for target in fetched:
                if target is not None:
                    await cache_message(chat_id, target)
            cache = message_cache.get(chat_id) or {}
            for message_id in missing:
                if message_id not in cache:
                    cache_put(chat_id, message_id, None)
        lines = []
        for message in ordered:
            line = await format_message(message, chat_id)
            if line:
                lines.append((unix_time(message.date), line))
        post(show_history, chat_id, lines)
    except Exception as exc:
        post(notify, "history failed: %s" % exc)


async def handle_message(event, edit=False):
    try:
        message = event.message
        chat_id = event.chat_id
        if message.out and not edit and not remember_own(chat_id, message.id):
            return
        line = await format_message(message, chat_id)
        if not line:
            return
        try:
            chat = await event.get_chat()
        except Exception:
            chat = None
        title = chat_title(chat_id, chat)
        if edit:
            post(
                show_line,
                chat_id,
                title,
                "[edited #%d] %s" % (message.id, line),
                unix_time(message.edit_date),
                "telegram,no_highlight",
            )
        else:
            tags = (
                "telegram,self_msg,no_highlight"
                if message.out
                else "telegram,notify_message"
            )
            post(show_line, chat_id, title, line, unix_time(message.date), tags)
    except Exception as exc:
        kind = "edit" if edit else "event"
        post(notify, "%s error: %s" % (kind, exc))


async def handle_edit(event):
    await handle_message(event, edit=True)


async def handle_read(event):
    try:
        chat_id = event.chat_id
        if chat_id is None or event.max_id is None:
            return
        post(
            show_line,
            chat_id,
            None,
            "[read up to #%d]" % event.max_id,
            int(time.time()),
            "telegram,no_highlight",
        )
    except Exception as exc:
        post(notify, "read receipt error: %s" % exc)


async def handle_delete(event):
    try:
        if event.chat_id is None or not event.deleted_ids:
            return
        ids = [
            message_id
            for message_id in event.deleted_ids
            if claim_delete(event.chat_id, message_id)
        ]
        if not ids:
            return
        for message_id in ids:
            forget_cached(event.chat_id, message_id)
        text = " ".join("#%d" % message_id for message_id in ids)
        post(
            show_line,
            event.chat_id,
            None,
            "[deleted] " + text,
            int(time.time()),
            "telegram,no_highlight",
        )
    except Exception as exc:
        post(notify, "delete error: %s" % exc)


async def connect_client(api_id, api_hash, session):
    global client, ready
    event = ready = asyncio.Event()
    try:
        os.makedirs(os.path.dirname(session) or ".", exist_ok=True)
        client = TelegramClient(
            session,
            api_id,
            api_hash,
            device_model="WeeChat",
            system_version="Linux",
            app_version=SCRIPT_VERSION,
        )
        client.add_event_handler(handle_message, events.NewMessage())
        client.add_event_handler(handle_edit, events.MessageEdited())
        client.add_event_handler(handle_delete, events.MessageDeleted())
        client.add_event_handler(handle_read, events.MessageRead())
        await client.connect()
        try:
            os.chmod(session + ".session", 0o600)
        except OSError:
            pass
        if await client.is_user_authorized():
            await on_logged_in()
        else:
            post(set_status, "not logged in -- use /tg login")
    except Exception as exc:
        post(notify, "connection failed: %s" % exc)
        post(set_status, "error")
    finally:
        event.set()


def run_worker(worker_loop):
    asyncio.set_event_loop(worker_loop)
    try:
        worker_loop.run_forever()
    finally:
        pending = [task for task in asyncio.all_tasks(worker_loop) if not task.done()]
        for task in pending:
            task.cancel()
        if pending:
            worker_loop.run_until_complete(
                asyncio.gather(*pending, return_exceptions=True)
            )
        worker_loop.close()


# ---- main-thread WeeChat interface ----

def ensure_root():
    global root_buffer
    if root_buffer:
        return root_buffer
    root_buffer = weechat.buffer_new("telegram", "input_cb", "", "close_cb", "")
    if not root_buffer:
        return ""
    weechat.buffer_set(root_buffer, "short_name", "telegram")
    weechat.buffer_set(root_buffer, "title", "Telegram")
    weechat.buffer_set(root_buffer, "localvar_set_type", "telegram")
    weechat.prnt(root_buffer, "[telegram] Telegram client -- /help tg for commands")
    return root_buffer


def ensure_buffer(chat_id, title=None):
    buffer = buffers.get(chat_id)
    if buffer:
        if title:
            weechat.buffer_set(buffer, "short_name", title)
            weechat.buffer_set(buffer, "title", "Telegram: %s" % title)
        return buffer
    ensure_root()
    title = title or chats.get(chat_id) or str(chat_id)
    buffer = weechat.buffer_new(
        "telegram.%s" % chat_id, "input_cb", "", "close_cb", ""
    )
    if not buffer:
        return ""
    weechat.buffer_set(buffer, "short_name", title)
    weechat.buffer_set(buffer, "title", "Telegram: %s" % title)
    weechat.buffer_set(buffer, "localvar_set_type", "telegram")
    weechat.buffer_set(buffer, "localvar_set_chat_id", str(chat_id))
    # Place the new chat after the root/last Telegram chat buffer.
    anchors = [root_buffer] + list(buffers.values())
    numbers = [
        weechat.buffer_get_integer(buf, "number") for buf in anchors if buf
    ]
    if numbers:
        weechat.buffer_set(buffer, "number", str(max(numbers) + 1))
    buffers[chat_id] = buffer
    buffer_chats[buffer] = chat_id
    return buffer


def mark_read(chat_id):
    if worker is not None and worker.is_alive():
        schedule(acknowledge_read(chat_id))


def show_line(chat_id, title, line, timestamp, tags):
    buffer = ensure_buffer(chat_id, title)
    if not buffer:
        return
    weechat.prnt_date_tags(buffer, timestamp, tags, line)
    if "notify_message" in tags and buffer == weechat.current_buffer():
        mark_read(chat_id)


def media_ready(path, launch):
    notify("saved %s" % path)
    if not launch:
        return
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        notify("no graphical display -- open the file above manually")
        return
    opener = shutil.which("xdg-open")
    if not opener:
        notify("xdg-open not found -- open the file above manually")
        return
    try:
        subprocess.Popen(
            [opener, path],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except Exception as exc:
        notify("open failed: %s" % exc)


def show_history(chat_id, lines):
    buffer = buffers.get(chat_id)
    if buffer:
        for timestamp, line in lines:
            weechat.prnt_date_tags(
                buffer, timestamp, "telegram,no_highlight,no_log", line
            )


def input_cb(data, buffer, input_data):
    chat_id = buffer_chats.get(buffer)
    text = input_data.strip()
    if chat_id is not None and text:
        schedule(send_message(chat_id, text))
    return weechat.WEECHAT_RC_OK


def close_cb(data, buffer):
    global root_buffer
    if buffer == root_buffer:
        root_buffer = None
        return weechat.WEECHAT_RC_OK
    chat_id = buffer_chats.pop(buffer, None)
    if chat_id is not None:
        buffers.pop(chat_id, None)
        history_loaded.discard(chat_id)
    return weechat.WEECHAT_RC_OK


def timer_cb(data, remaining):
    global last_buffer
    while True:
        try:
            fn, args = ui_queue.get_nowait()
        except queue.Empty:
            break
        try:
            fn(*args)
        except Exception as exc:
            notify("error: %s" % exc)

    current = weechat.current_buffer()
    if current != last_buffer:
        last_buffer = current
        chat_id = buffer_chats.get(current)
        if chat_id is not None:
            mark_read(chat_id)
    return weechat.WEECHAT_RC_OK


def command_list(arg, buffer=""):
    if not chats:
        notify("no chats loaded (logged in? try /tg login)", buffer)
        return
    query = arg.strip().lower()
    count = 0
    for chat_id in chat_order:
        title = chats.get(chat_id, str(chat_id))
        if query and query != str(chat_id) and query not in title.lower():
            continue
        weechat.prnt(buffer, "  %16d  %s" % (chat_id, title))
        count += 1
    if not count:
        notify("no match", buffer)


def command_open(arg, buffer=""):
    query = arg.strip()
    if not query:
        notify("usage: /tg open <id|title>", buffer)
        return
    if not chats:
        notify("no chats loaded (logged in? try /tg login)", buffer)
        return

    if query.lstrip("-").isdigit() and int(query) in chats:
        matches = [int(query)]
    else:
        matches = [
            chat_id
            for chat_id in chat_order
            if query.lower() in chats.get(chat_id, "").lower()
        ]
    if not matches:
        notify("no chat matches %r" % query, buffer)
        return
    if len(matches) > 1:
        notify("ambiguous, use id:", buffer)
        command_list(query, buffer)
        return

    chat_id = matches[0]
    weechat.buffer_set(ensure_buffer(chat_id, chats[chat_id]), "display", "1")
    if chat_id in history_loaded or worker is None or not worker.is_alive():
        return
    history_loaded.add(chat_id)
    try:
        limit = int(option("history") or 0)
    except ValueError:
        limit = 20
    if limit > 0:
        schedule(load_history(chat_id, limit))


def command_reply(arg, buffer):
    chat_id = buffer_chats.get(buffer)
    if chat_id is None:
        notify("not in a telegram buffer", buffer)
        return
    raw_id, _, text = arg.partition(" ")
    message_id = parse_message_id(raw_id)
    if message_id is None or not text.strip():
        notify("usage: /tg reply <message id> <text>", buffer)
        return
    schedule(send_message(chat_id, text.strip(), reply_to=message_id))


def completion_chats_cb(data, completion_item, buffer, completion):
    for chat_id, title in chats.items():
        weechat.completion_list_add(
            completion, title, 0, weechat.WEECHAT_LIST_POS_SORT
        )
        weechat.completion_list_add(
            completion, str(chat_id), 0, weechat.WEECHAT_LIST_POS_SORT
        )
    return weechat.WEECHAT_RC_OK


def command_delete(arg, buffer):
    chat_id = buffer_chats.get(buffer)
    if chat_id is None:
        notify("not in a telegram buffer", buffer)
        return
    message_id = parse_message_id(arg)
    if message_id is None:
        notify("usage: /tg delete <message id>", buffer)
        return
    schedule(delete_message(chat_id, message_id))


def command_file(arg, buffer):
    chat_id = buffer_chats.get(buffer)
    if chat_id is None:
        notify("not in a telegram buffer", buffer)
        return
    if not arg:
        notify("usage: /tg file <local file>", buffer)
        return
    path = os.path.expanduser(arg)
    if not os.path.isfile(path):
        notify("no such file: %s" % path, buffer)
        return
    schedule(send_file(chat_id, path))


def command_view(arg, buffer, launch=True):
    chat_id = buffer_chats.get(buffer)
    if chat_id is None:
        notify("not in a telegram buffer", buffer)
        return
    message_id = parse_message_id(arg)
    if message_id is None:
        notify("usage: /tg view <message id>", buffer)
        return
    media_dir = os.path.expanduser(
        option("media_dir").strip() or DEFAULTS["media_dir"]
    )
    schedule(download_attachment(chat_id, message_id, media_dir, launch))


def command_cb(data, buffer, args):
    parts = args.strip().split(None, 1)
    sub = parts[0].lower() if parts else ""
    arg = parts[1].strip() if len(parts) > 1 else ""

    if sub == "login":
        number = arg or option("phone").strip()
        if not number:
            notify(
                "usage: /tg login +<phone> "
                "(or set plugins.var.python.telegram.phone)",
                buffer,
            )
        elif start_client(buffer):
            schedule(login(number))
    elif sub == "code":
        if arg:
            schedule(submit_code(arg))
        else:
            notify("usage: /tg code <code>", buffer)
    elif sub == "password":
        if arg:
            schedule(submit_password(arg))
        else:
            notify("usage: /tg password <password>", buffer)
    elif sub == "list":
        command_list(arg, buffer)
    elif sub == "open":
        command_open(arg, buffer)
    elif sub == "reply":
        command_reply(arg, buffer)
    elif sub == "delete":
        command_delete(arg, buffer)
    elif sub == "file":
        command_file(arg, buffer)
    elif sub == "view":
        command_view(arg, buffer)
    elif sub in ("get", "download"):
        command_view(arg, buffer, launch=False)
    elif sub == "status":
        notify(status, buffer)
    elif sub == "reconnect":
        stop_client()
        if start_client(buffer):
            notify("connecting...", buffer)
    else:
        notify("commands: " + COMMAND_USAGE, buffer)
    return weechat.WEECHAT_RC_OK


def start_client(buffer=""):
    global worker, loop
    if worker is not None and worker.is_alive():
        return True

    api_id = option("api_id").strip()
    api_hash = option("api_hash").strip()
    if not api_id.isdigit() or not api_hash:
        notify(
            "missing API credentials -- run: "
            "/set plugins.var.python.telegram.api_id <id> and "
            "/set plugins.var.python.telegram.api_hash <hash>",
            buffer,
        )
        return False

    session = os.path.expanduser(option("session").strip() or DEFAULTS["session"])
    loop = asyncio.new_event_loop()
    worker = threading.Thread(
        target=run_worker, args=(loop,), name="telegram", daemon=True
    )
    worker.start()
    asyncio.run_coroutine_threadsafe(
        connect_client(int(api_id), api_hash, session), loop
    )
    return True


def stop_client():
    global worker, loop, client, ready, status
    old_loop, old_worker, old_client = loop, worker, client
    worker = loop = client = ready = None
    status = "offline"

    if old_loop is not None:
        async def shutdown():
            try:
                if old_client is not None:
                    await old_client.disconnect()
            except Exception:
                pass
            finally:
                old_loop.stop()

        try:
            asyncio.run_coroutine_threadsafe(shutdown(), old_loop)
        except Exception:
            pass

    if old_worker is not None and old_worker.is_alive():
        old_worker.join(timeout=3)


def quit_cb(data, signal, signal_data):
    stop_client()
    return weechat.WEECHAT_RC_OK


def shutdown_cb():
    stop_client()
    return weechat.WEECHAT_RC_OK


def init():
    for name in DEFAULTS:
        option(name)
    ensure_root()
    weechat.hook_completion(
        "telegram_chats",
        "Telegram chat titles and ids",
        "completion_chats_cb",
        "",
    )
    weechat.hook_command(
        "tg",
        "Telegram user client (Telethon)",
        COMMAND_USAGE,
        "login: request login code (phone as argument, or plugin option phone)\n"
        "code: submit login code; password: submit 2FA password\n"
        "list: list chats (optional filter); open: open chat buffer (loads history)\n"
        "reply: reply to message #id in current chat buffer\n"
        "delete: delete message #id for everyone (needs permission in groups)\n"
        "file: send local file (images as photos, other files as documents)\n"
        "view: download attachment of message #id and open it; get/download: save only\n"
        "  downloads use plugin option plugins.var.python.telegram.media_dir\n"
        "read receipts: sent messages show [read up to #id] when the other side reads them\n"
        "status: show connection status; reconnect: disconnect and reconnect",
        "login || code || password || list || open %(telegram_chats) || reply || "
        "delete || file || view || get || download || status || reconnect",
        "command_cb",
        "",
    )
    weechat.hook_timer(100, 0, 0, "timer_cb", "")
    weechat.hook_signal("quit", "quit_cb", "")
    if option("api_id").strip() and option("api_hash").strip():
        start_client()


weechat.register(
    SCRIPT_NAME,
    SCRIPT_AUTHOR,
    SCRIPT_VERSION,
    SCRIPT_LICENSE,
    SCRIPT_DESC,
    "shutdown_cb",
    "",
)
init()
