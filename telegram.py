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
    /tg user <@username> [photo|media]
    /tg me [photo|media]
    /tg profile [name <first> [last] | username <name|off> | bio <text|off> |
                 photo <path|delete> | birthday <YYYY-MM-DD|off> |
                 channel <@username|id|off>]
    /tg name <first> [last]
    /tg username <name|off>
    /tg bio <text|off>
    /tg photo <path|delete>
    /tg birthday <YYYY-MM-DD|off>
    /tg channel|info [@username|invite-link|id]
    /tg members [@username|invite-link|id]
    /tg description <text|off>
    /tg public <username|off>
    /tg group_photo <path|delete>
    /tg invite [reset|new [title]]
    /tg promote <@username|+phone|id> [rank]
    /tg demote <@username|+phone|id>
    /tg owner <@username|+phone|id> [password]
    /tg group [basic|super|forum|channel] "<title>" [@member...]
    /tg topic create <title>
    /tg topic rename [topic-id] <title>
    /tg topic delete [topic-id|title]
    /tg join <invite-link|@username>
    /tg dm <@username|+phone|id> [message]
    /tg leave [id|title]
    /tg leave_delete [id|title]
    /tg delete_group [id|title]
    /tg delete_mine [id|title]
    /tg delete all
    /tg kick <@username|+phone|id>
    /tg ban <@username|+phone|id> [duration]
    /tg mute <@username|+phone|id> [duration]
    /tg unban <@username|+phone|id>
    /tg unmute <@username|+phone|id>
    /tg search [from <@username|+phone|id|me>] [text]
    /tg date <YYYY-MM-DD|today|yesterday>
    /tg goto <message-id|YYYY-MM-DD|today|yesterday>
    /tg reply <message-id> <text>
    /tg delete <message-id>
    /tg file <local-file>
    /tg view <message-id>
    /tg status
    /tg reconnect

Type in a Telegram buffer to send a message. Each displayed line starts with
the Telegram message id (#123) used by /tg reply, /tg delete and /tg view;
with or without the leading '#'.

`/tg group` creates a basic group, supergroup (default), forum supergroup, or
broadcast channel; quote titles containing spaces. Initial members are optional
(@usernames, phone numbers, or ids); without them the group has only you.

Forum "subchannels" are Telegram topics. Use `/tg topic` from a forum parent
or topic buffer to create, rename, or delete topics.

`/tg members` lists all members of the current group/channel (or a target given
by @username, link or id), including display name, usernames, numeric id, phone
number when visible, and role/flags such as owner, admin, bot, verified, deleted.

`/tg description <text|off>` sets or clears the current group/channel
description (requires admin or owner rights). `/tg public <username|off>` sets
or clears a public username for the current supergroup or channel, creating or
removing its public `https://t.me/<username>` joining link (requires admin or
owner rights; basic groups cannot have public usernames).

`/tg group_photo <path|delete>` uploads or removes the profile photo of the
current group/channel (admin/owner rights required). `/tg invite` shows invite
links, `/tg invite reset` revokes the primary private link and creates a new
one, and `/tg invite new [title]` creates an additional private link.

`/tg promote <user> [rank]` makes a member an admin/moderator (aliases `/tg
admin` and `/tg mod`), `/tg demote <user>` removes admin rights, and `/tg owner
<user> [password]` transfers ownership of a supergroup/channel (current owner
only; 2FA must be enabled and its password is required).

Admin commands act on the current group/channel buffer (forum parent and topic
buffers both refer to their forum). `/tg kick` removes a member; `/tg ban` and
`/tg mute` accept an optional duration (`30s`, `10m`, `2h`, `7d`; default
permanent) and only work in supergroups/channels. `/tg unban` and `/tg unmute`
clear restrictions. `/tg delete_group [id|title]` deletes the group/channel
for everyone (owner only), unlike `/tg leave`/`leave_delete` which only affect
your own account/history.

`/tg delete` removes the message for everyone (in groups you need permission).
`/tg delete_mine [id|title]` deletes all messages you sent in the current or
selected supergroup/forum (your own messages do not require admin rights; basic
groups are not supported). In a broadcast channel it deletes all channel posts
for everyone (Telegram channels have a single posting identity and require
admin rights). `/tg delete all` is a shortcut for the current buffer.

`/tg file` sends a local file (images as photos, other files are sent as documents).
`/tg view` downloads the attachment of message #id to the `media_dir` option
(`plugins.var.python.telegram.media_dir`, default
`~/.local/share/weechat/telegram-media`) and opens it with xdg-open when a
graphical display is available; otherwise it prints the saved path. Existing
downloads are reused on later `/tg view` calls. WeeChat itself cannot render
images inline.

Replies show the original message inline, for example:
`#150 ↳#100 (you: "dinner at 8?") sure`. If the original was deleted or cannot
be fetched, only `↳#100` is shown.

`/tg search [text]` searches the current chat/topic for messages containing
text; use `/tg search from <user> [text]` to restrict results to messages sent
by a user (or omit the text to list all messages from that user). `/tg goto
<message-id>` moves the current chat/topic buffer to the page around that
message, while `/tg date <YYYY-MM-DD>` (or `/tg goto <date>`, also `today` and
`yesterday`) moves the buffer to messages from that local calendar day. Page
Up continues loading older messages from the new position.

Read receipts: when someone reads your messages, the chat shows
`[read up to #123]`. Incoming messages in the current buffer are marked read
automatically when the buffer is active.

New Telegram chat buffers are inserted after the last Telegram buffer, below
the `telegram` root buffer (like IRC channels below their server buffer).
Pressing Page Up at the top of a chat or topic buffer loads an older page of
messages (the `history` option sets the page size).
Forum groups show a parent group buffer plus one buffer per topic; `/tg list`
shows ids like `-1001234567890/42` for topics, and topic 1 is General. The
parent forum buffer lists topics but is not a message target.

Tab completion works for `/tg` chat targets, group types, forum topics and
member targets, usernames, phone numbers, user ids, message ids in the current
buffer, and `/tg file` paths.

In chat and topic buffers, type `@` and press Tab to complete known users by
username, display name or numeric user id. Users with a username are tagged as
`@username`; other users are sent as a Telegram mention link by id.
"""

import asyncio
import datetime
import os
import queue
import re
import shlex
import shutil
import subprocess
import threading
import time

import weechat
from telethon import TelegramClient, errors, events, utils
from telethon.tl.functions.channels import (
    CreateChannelRequest,
    CreateForumTopicRequest,
    DeleteChannelRequest,
    DeleteHistoryRequest as DeleteChannelHistoryRequest,
    DeleteTopicHistoryRequest,
    EditAdminRequest,
    EditBannedRequest,
    EditCreatorRequest,
    EditForumTopicRequest,
    EditPhotoRequest,
    GetForumTopicsRequest,
    GetFullChannelRequest,
    InviteToChannelRequest,
    JoinChannelRequest,
    LeaveChannelRequest,
    UpdateUsernameRequest as UpdateChannelUsernameRequest,
)
from telethon.password import compute_check as compute_password_check
from telethon.tl.functions.account import (
    GetPasswordRequest,
    UpdateBirthdayRequest,
    UpdatePersonalChannelRequest,
    UpdateProfileRequest,
    UpdateUsernameRequest,
)
from telethon.tl.functions.contacts import ResolvePhoneRequest
from telethon.tl.functions.messages import (
    CheckChatInviteRequest,
    CreateChatRequest,
    DeleteChatRequest,
    DeleteChatUserRequest,
    DeleteHistoryRequest,
    EditChatAboutRequest,
    EditChatAdminRequest,
    EditChatPhotoRequest,
    ExportChatInviteRequest,
    GetCommonChatsRequest,
    GetFullChatRequest,
    ImportChatInviteRequest,
    SendMessageRequest,
)
from telethon.tl.functions.photos import (
    DeletePhotosRequest as DeleteProfilePhotosRequest,
    UploadProfilePhotoRequest,
)
from telethon.tl.functions.users import GetFullUserRequest
from telethon.tl.types import (
    Birthday,
    Channel,
    ChannelParticipantAdmin,
    ChannelParticipantCreator,
    Chat,
    ChatAdminRights,
    ChatBannedRights,
    ChatParticipantAdmin,
    ChatParticipantCreator,
    InputChannelEmpty,
    InputChatPhotoEmpty,
    InputChatUploadedPhoto,
    InputPhoto,
    InputReplyToMessage,
    InputUserSelf,
    MessageActionTopicCreate,
    MessageActionTopicEdit,
    PeerChannel,
    PeerUser,
    User,
    UserStatusEmpty,
    UserStatusLastMonth,
    UserStatusLastWeek,
    UserStatusOffline,
    UserStatusOnline,
    UserStatusRecently,
    Username,
)

SCRIPT_NAME = "telegram"
SCRIPT_AUTHOR = "anon"
SCRIPT_VERSION = "0.33"
SCRIPT_LICENSE = "GPL3"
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
    "open <id|title> | user <@username|+phone|id> [photo|media] | "
    "me [photo|media] | profile [name <first> [last] | "
    "username <name|off> | bio <text|off> | photo <path|delete> | "
    "birthday <YYYY-MM-DD|off> | channel <@username|id|off>] | "
    "name <first> [last] | username <name|off> | bio <text|off> | "
    "photo <path|delete> | birthday <YYYY-MM-DD|off> | "
    "channel|info [@username|invite-link|id] | "
    "members [@username|invite-link|id] | "
    "description <text|off> | public <username|off> | "
    "group_photo <path|delete> | "
    "invite [reset|new [title]] | "
    "promote <@username|+phone|id> [rank] | "
    "demote <@username|+phone|id> | "
    "owner <@username|+phone|id> [password] | "
    'group [basic|super|forum|channel] "<title>" [@member...] | '
    "topic create <title> | topic rename [id] <title> | "
    "topic delete [id|title] | "
    "join <invite-link|@username> | "
    "dm <@username|+phone|id> [message] | leave [id|title] | "
    "leave_delete [id|title] | delete_group [id|title] | "
    "delete_mine [id|title] | delete all | "
    "search [from <@username|+phone|id|me>] [text] | "
    "date <YYYY-MM-DD|today|yesterday> | "
    "goto <message-id|YYYY-MM-DD|today|yesterday> | "
    "kick|ban|mute|unban|unmute <@username|+phone|id> [duration] | "
    "reply <id> <text> | delete <id> | file <path> | "
    "view <id> | status | reconnect"
)

DURATION_UNITS = {
    "s": 1,
    "m": 60,
    "h": 3600,
    "d": 86400,
    "w": 604800,
}

GROUP_TYPE_ALIASES = {
    "basic": "basic",
    "small": "basic",
    "super": "super",
    "supergroup": "super",
    "megagroup": "super",
    "forum": "forum",
    "channel": "channel",
    "broadcast": "channel",
}
GROUP_TYPE_LABELS = {
    "basic": "group",
    "super": "supergroup",
    "forum": "forum group",
    "channel": "channel",
}
DEFAULT_GROUP_TYPE = "super"

# Worker -> main thread queue. The Telethon thread must never call weechat.*.
ui_queue = queue.Queue()

# Main-thread state.
chats = {}                 # chat/topic key -> title, in dialog order
chat_order = []
buffers = {}               # chat/topic key -> WeeChat buffer pointer
buffer_chats = {}          # WeeChat buffer pointer -> chat/topic key
history_loaded = set()     # chat/topic keys whose recent history was requested
history_loading = set()    # chat/topic keys with a history request in flight
history_oldest = {}        # chat/topic key -> oldest loaded message id
history_exhausted = set()  # chat/topic keys with no older messages left
display_lines = {}         # chat/topic key -> [(timestamp, tags, line)]
pending_scroll = {}        # buffer -> remaining checks after a scroll-up command
pending_top = set()        # buffers to scroll to top after the next redraw
pending_bottom = set()     # buffers to scroll to bottom after the next redraw
redrawing = 0              # >0 while a chat buffer is being re-rendered
forum_chat_ids = set()     # forum group chat ids
main_forum_topics = {}     # forum chat_id -> {topic_id: title}
main_topics_loaded = set() # forum chat ids whose topic list is loaded
completion_usernames = set()  # known usernames for tab completion
completion_phones = set()     # known phone numbers for tab completion
completion_user_ids = set()   # known numeric user ids for tab completion
completion_links = set()      # known invite/public links for tab completion
completion_mentions = {}      # user_id -> (display name, main username)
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
worker_chat_titles = {}    # chat_id -> title
worker_entities = {}       # chat_id -> User/Chat/Channel entity
worker_forum_chats = set()
worker_forum_topics = {}   # forum chat_id -> {topic_id: title}
worker_topics_loaded = set()
worker_topics_loading = set()
own_echoes = {}            # (chat_id, message_id) -> time, avoids duplicate echoes
recent_deletes = {}        # (chat_id, message_id) -> time, avoids duplicate notices
message_cache = {}         # chat_id -> {message_id: (out, author, summary) or None}
user_cache = {}            # user_id -> User entity, learned from messages
user_cache_by_username = {}  # lowercase username -> user_id, learned from messages
completion_reported = set()  # (kind, value) already sent to main thread
reported_mention_users = {}  # user_id -> (name, username) already sent
MESSAGE_CACHE_LIMIT = 500
USER_CACHE_LIMIT = 500
REPLY_QUOTE_LIMIT = 60
SEARCH_RESULT_LIMIT = 50
SEARCH_TOPIC_SCAN_LIMIT = 200


# ---- main-thread helpers ----

def base_chat_id(key):
    return key[0] if isinstance(key, tuple) else key


def topic_id_of(key):
    return key[1] if isinstance(key, tuple) else None


def key_label(key):
    if isinstance(key, tuple):
        return "%s/%s" % key
    return str(key)


def option(name):
    if not weechat.config_is_set_plugin(name):
        weechat.config_set_plugin(name, DEFAULTS[name])
    return weechat.config_get_plugin(name)


def history_limit():
    try:
        return int(option("history") or 0)
    except ValueError:
        return 20


def remember_completion_targets(usernames=(), phones=(), user_ids=(), links=()):
    for name in usernames:
        name = str(name or "").strip()
        if name:
            completion_usernames.add(name)
    for phone in phones:
        phone = str(phone or "").strip()
        if phone:
            completion_phones.add(phone)
    for user_id in user_ids:
        user_id = str(user_id or "").strip()
        if user_id:
            completion_user_ids.add(user_id)
    for link in links:
        link = str(link or "").strip()
        if link:
            completion_links.add(link)


def remember_mention_user(user_id, name, username=""):
    try:
        uid = int(user_id)
    except (TypeError, ValueError):
        return
    if uid <= 0:
        return
    name = str(name or "").strip()
    username = str(username or "").strip()
    completion_mentions[uid] = (name, username)
    completion_user_ids.add(str(uid))
    if username:
        completion_usernames.add(username)


def notify(text, buffer=""):
    target = buffer or root_buffer or ""
    line = "[telegram] %s" % text
    chat_key = buffer_chats.get(target)
    if chat_key is not None:
        display_lines.setdefault(chat_key, []).append((int(time.time()), "", line))
    weechat.prnt(target, line)


def notify_chat(chat_id, text, buffer=""):
    target = buffers.get(chat_id)
    if not target:
        fallback = buffer
        if (
            fallback
            and fallback != root_buffer
            and fallback not in buffer_chats
        ):
            fallback = root_buffer
        target = fallback or root_buffer or ""
    notify(text, target)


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

def entity_username_entries(entity):
    entries = []
    seen = set()
    primary = getattr(entity, "username", None)
    if primary:
        entries.append((primary, None, None))
        seen.add(primary)
    for item in list(getattr(entity, "usernames", None) or ()):
        name = getattr(item, "username", None)
        if not name or name in seen:
            continue
        seen.add(name)
        entries.append(
            (
                name,
                getattr(item, "editable", None),
                getattr(item, "active", None),
            )
        )
    return entries


def entity_username(entity):
    username = getattr(entity, "username", None)
    if username:
        return username
    # Accounts with collectible usernames have username=None and the names
    # in usernames instead; the first active entry is the main one.
    entries = entity_username_entries(entity)
    for name, _editable, active in entries:
        if active is not False:
            return name
    for name, _editable, _active in entries:
        return name
    return None


def entity_name(entity, include_username=False):
    if entity is None:
        return "?"
    full_name = " ".join(
        part for part in (
            getattr(entity, "first_name", None),
            getattr(entity, "last_name", None),
        ) if part
    )
    name = getattr(entity, "title", None) or full_name
    username = entity_username(entity)
    if include_username and username:
        return "%s (@%s)" % (name, username) if name else "@%s" % username
    if include_username and not username:
        entity_id = getattr(entity, "id", None)
        if entity_id is not None:
            return "%s (id: %d)" % (name, entity_id) if name else str(entity_id)
    return name or username or str(getattr(entity, "id", "?"))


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


def local_day_bounds(day):
    start_naive = datetime.datetime.combine(day, datetime.time.min)
    start = start_naive.astimezone()
    end = (start_naive + datetime.timedelta(days=1)).astimezone()
    return start, end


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
    if sender is not None:
        sender_id = getattr(sender, "id", None)
        if sender_id is not None:
            cache_put_user(sender_id, sender)
    return entity_name(sender, include_username=True) if sender is not None else None


def report_completion_values(usernames=(), phones=(), user_ids=(), links=()):
    fresh_usernames = []
    fresh_phones = []
    fresh_ids = []
    fresh_links = []
    for name in usernames:
        name = str(name or "").strip()
        key = ("username", name.lower())
        if name and key not in completion_reported:
            completion_reported.add(key)
            fresh_usernames.append(name)
    for phone in phones:
        phone = str(phone or "").strip()
        if phone and ("phone", phone) not in completion_reported:
            completion_reported.add(("phone", phone))
            fresh_phones.append(phone)
    for user_id in user_ids:
        text = "" if user_id is None else str(user_id).strip()
        if text and ("id", text) not in completion_reported:
            completion_reported.add(("id", text))
            fresh_ids.append(text)
    for link in links:
        link = str(link or "").strip()
        if link and ("link", link) not in completion_reported:
            completion_reported.add(("link", link))
            fresh_links.append(link)
    if fresh_usernames or fresh_phones or fresh_ids or fresh_links:
        post(
            remember_completion_targets,
            fresh_usernames,
            fresh_phones,
            fresh_ids,
            fresh_links,
        )


def report_mention_user(user_id, user):
    if user is None:
        return
    uid = getattr(user, "id", None)
    if uid is None:
        uid = user_id
    try:
        uid = int(uid)
    except (TypeError, ValueError):
        return
    if uid <= 0:
        return
    name = entity_name(user)
    username = entity_username(user) or ""
    signature = (name, username)
    if reported_mention_users.get(uid) == signature:
        return
    reported_mention_users[uid] = signature
    post(remember_mention_user, uid, name, username)


def report_completion_entity(entity, user_id=None):
    if entity is None:
        return
    usernames = [
        name for name, _editable, _active in entity_username_entries(entity)
    ]
    phones = []
    user_ids = []
    links = []
    if isinstance(entity, User):
        phone = getattr(entity, "phone", None)
        if phone:
            phone = str(phone).strip()
            if phone and not phone.startswith("+"):
                phone = "+" + phone
            if phone:
                phones.append(phone)
        uid = getattr(entity, "id", None)
        if uid is None:
            uid = user_id
        if uid is not None:
            user_ids.append(str(uid))
        report_mention_user(uid, entity)
    invite = getattr(entity, "invite_link", None)
    if invite:
        links.append(str(invite))
    report_completion_values(usernames, phones, user_ids, links)


def cache_put_user(user_id, user):
    if user_id is None:
        return
    user_cache[user_id] = user
    # Also index by username(s) so /tg user @name can resolve from cache
    # when get_entity cannot (e.g. user is not a contact).
    for name in entity_username_entries(user):
        user_cache_by_username.setdefault(name[0].lower(), user_id)
    report_completion_entity(user, user_id)
    if len(user_cache) > USER_CACHE_LIMIT:
        for old_key in list(user_cache)[: len(user_cache) - USER_CACHE_LIMIT]:
            user_cache.pop(old_key, None)


def topic_id_for_message(chat_id, message):
    topics = worker_forum_topics.get(chat_id) or {}
    reply = getattr(message, "reply_to", None)
    if reply is not None:
        top_id = getattr(reply, "reply_to_top_id", None)
        if top_id:
            return top_id
        reply_id = getattr(reply, "reply_to_msg_id", None)
        if reply_id is not None:
            if reply_id in topics or getattr(reply, "forum_topic", False):
                return reply_id
            return 1
    reply_id = getattr(message, "reply_to_msg_id", None)
    if reply_id in topics:
        return reply_id
    return 1


def message_reply_id(message, topic_id=None):
    reply = getattr(message, "reply_to", None)
    if reply is not None:
        reply_id = getattr(reply, "reply_to_msg_id", None)
        top_id = getattr(reply, "reply_to_top_id", None)
        if topic_id not in (None, 1) and reply_id == topic_id and top_id in (None, topic_id):
            return None
        if topic_id == 1 and getattr(reply, "forum_topic", False) and reply_id == 1:
            return None
        return reply_id
    reply_id = getattr(message, "reply_to_msg_id", None)
    if topic_id not in (None, 1) and reply_id == topic_id:
        return None
    return reply_id


def conversation_title(chat_id, topic_id=None, chat=None):
    title = worker_chat_titles.get(chat_id)
    if not title:
        title = chat_title(chat_id, chat) or str(chat_id)
    if topic_id is None:
        return title
    topic = (worker_forum_topics.get(chat_id) or {}).get(topic_id)
    if not topic:
        topic = "General" if topic_id == 1 else "Topic %d" % topic_id
    return "%s / %s" % (title, topic)


def handle_topic_action(chat_id, message):
    action = getattr(message, "action", None)
    if isinstance(action, MessageActionTopicCreate):
        topics = dict(worker_forum_topics.get(chat_id) or {})
        topics.setdefault(1, "General")
        topics[message.id] = getattr(action, "title", None) or "Topic %d" % message.id
        worker_forum_topics[chat_id] = topics
        post(apply_forum_topics, chat_id, topics)
        return True
    if isinstance(action, MessageActionTopicEdit):
        title = getattr(action, "title", None)
        if title:
            topics = dict(worker_forum_topics.get(chat_id) or {})
            topics.setdefault(1, "General")
            topic_id = topic_id_for_message(chat_id, message)
            if topic_id == 1 and message.id != 1 and message.id in topics:
                topic_id = message.id
            topics[topic_id] = title
            worker_forum_topics[chat_id] = topics
            post(apply_forum_topics, chat_id, topics)
        return True
    return False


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


def forget_own_cached_messages(chat_id):
    for key, cache in list(message_cache.items()):
        if base_chat_id(key) != chat_id:
            continue
        for message_id, entry in list(cache.items()):
            if entry is not None and entry[0]:
                cache.pop(message_id, None)


def forget_chat_cached_messages(chat_id):
    for key in list(message_cache):
        if base_chat_id(key) == chat_id:
            message_cache.pop(key, None)


def format_reference(reply_id, entry):
    if entry is None:
        return "↳#%s " % reply_id
    out, author, summary = entry
    label = "you" if out else (author or "them")
    if summary:
        return '↳#%s (%s: "%s") ' % (reply_id, label, summary)
    return "↳#%s (%s) " % (reply_id, label)


async def reply_reference(chat_key, reply_id):
    cache = message_cache.get(chat_key) or {}
    if reply_id in cache:
        entry = cache[reply_id]
    else:
        entry = None
        chat_id = base_chat_id(chat_key)
        try:
            target = await client.get_messages(chat_id, ids=reply_id)
        except Exception:
            target = None
        if isinstance(target, (list, tuple)):
            target = next((item for item in target if item is not None), None)
        if target is not None:
            entry = await cache_message(chat_key, target)
        else:
            cache_put(chat_key, reply_id, None)
    return format_reference(reply_id, entry)


async def format_message(message, chat_key=None, reply_to=None):
    if chat_key is None:
        chat_key = getattr(message, "chat_id", None)
    body = message_body(message)
    if not body:
        return ""

    entry = await cache_message(chat_key, message)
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

    reply_id = message_reply_id(message, topic_id_of(chat_key)) or reply_to
    reply = await reply_reference(chat_key, reply_id) if reply_id else ""
    msg_id = "#%d " % message.id if message.id is not None else ""
    return msg_id + reply + prefix + body


def apply_dialogs(items, forum_ids=None):
    global chats, chat_order, forum_chat_ids
    chats = dict(items)
    chat_order = [chat_id for chat_id, _ in items]
    forum_chat_ids = set(forum_ids or ())
    main_forum_topics.clear()
    main_topics_loaded.clear()


def mark_forum(chat_id):
    forum_chat_ids.add(chat_id)


def apply_forum_topics(chat_id, topics):
    group_title = chats.get(chat_id) or str(chat_id)
    ordered = {}
    if 1 in topics:
        ordered[1] = topics[1]
    for topic_id in sorted(tid for tid in topics if tid != 1):
        ordered[topic_id] = topics[topic_id]

    for old_key in [
        key for key in chat_order
        if isinstance(key, tuple) and key[0] == chat_id
    ]:
        chat_order.remove(old_key)
        chats.pop(old_key, None)
    if chat_id in chat_order:
        insert_at = chat_order.index(chat_id) + 1
    else:
        insert_at = len(chat_order)
    for topic_id, topic_title in ordered.items():
        key = (chat_id, topic_id)
        chats[key] = "%s / %s" % (group_title, topic_title)
        chat_order.insert(insert_at, key)
        insert_at += 1
    main_forum_topics[chat_id] = ordered
    main_topics_loaded.add(chat_id)

    for key in list(buffers):
        if (
            isinstance(key, tuple)
            and key[0] == chat_id
            and key[1] not in ordered
        ):
            buffer = buffers.pop(key, None)
            if buffer:
                buffer_chats.pop(buffer, None)
                pending_scroll.pop(buffer, None)
                pending_top.discard(buffer)
                pending_bottom.discard(buffer)
                close = getattr(weechat, "buffer_close", None)
                if close:
                    try:
                        close(buffer)
                    except Exception:
                        pass
            history_loaded.discard(key)
            history_loading.discard(key)
            history_oldest.pop(key, None)
            history_exhausted.discard(key)
            display_lines.pop(key, None)

    for key, buffer in list(buffers.items()):
        if isinstance(key, tuple) and key[0] == chat_id and buffer:
            title = chats.get(key)
            if title:
                weechat.buffer_set(buffer, "short_name", title)
                weechat.buffer_set(buffer, "title", "Telegram: %s" % title)
    parent = buffers.get(chat_id)
    if parent:
        for key in ordered:
            topic_key = (chat_id, key)
            ensure_buffer(topic_key, chats.get(topic_key))
        line = "[telegram] forum topics: " + ", ".join(
            "%s (#%d)" % (title, topic_id)
            for topic_id, title in ordered.items()
        )
        weechat.prnt(parent, line)


async def load_dialogs():
    global worker_chat_titles, worker_entities, worker_forum_chats
    items = []
    forum_ids = []
    entities = {}
    async for dialog in client.iter_dialogs():
        title = (
            "Saved Messages"
            if dialog.id == me_id
            else (dialog.name or str(dialog.id))
        )
        items.append((dialog.id, title))
        entity = getattr(dialog, "entity", None)
        if entity is not None:
            entities[dialog.id] = entity
            report_completion_entity(entity)
        if isinstance(entity, User):
            cache_put_user(entity.id, entity)
        if getattr(entity, "forum", False) or getattr(dialog, "forum", False):
            forum_ids.append(dialog.id)
    worker_chat_titles = dict(items)
    worker_entities = entities
    worker_forum_chats = set(forum_ids)
    worker_forum_topics.clear()
    worker_topics_loaded.clear()
    post(apply_dialogs, items, forum_ids)
    for chat_id in forum_ids:
        ensure_topics_loaded(chat_id)


async def fetch_forum_topics(chat_id):
    topics = {}
    offset_date = 0
    offset_id = 0
    offset_topic = 0
    while True:
        result = await client(GetForumTopicsRequest(
            channel=chat_id,
            offset_date=offset_date,
            offset_id=offset_id,
            offset_topic=offset_topic,
            limit=100,
        ))
        page = list(getattr(result, "topics", None) or [])
        for topic in page:
            topic_id = getattr(topic, "id", None)
            title = getattr(topic, "title", None)
            if topic_id is not None:
                topics[topic_id] = title or (
                    "General" if topic_id == 1 else "Topic %d" % topic_id
                )
        if len(page) < 100:
            break
        last = page[-1]
        next_topic = getattr(last, "id", None)
        if next_topic is None or next_topic == offset_topic:
            break
        offset_topic = next_topic
        offset_id = getattr(last, "top_message", 0) or 0
        offset_date = getattr(last, "date", 0) or 0
    topics.setdefault(1, "General")
    ordered = {}
    if 1 in topics:
        ordered[1] = topics[1]
    for topic_id in sorted(tid for tid in topics if tid != 1):
        ordered[topic_id] = topics[topic_id]
    return ordered


async def load_forum_topics(chat_id):
    if chat_id in worker_topics_loading:
        return
    worker_topics_loading.add(chat_id)
    try:
        topics = await fetch_forum_topics(chat_id)
        worker_forum_topics[chat_id] = topics
        worker_topics_loaded.add(chat_id)
        post(apply_forum_topics, chat_id, topics)
    except Exception as exc:
        post(
            notify,
            "topics failed for %s: %s"
            % (worker_chat_titles.get(chat_id, chat_id), exc),
        )
    finally:
        worker_topics_loading.discard(chat_id)


def ensure_topics_loaded(chat_id):
    if chat_id in worker_topics_loaded or chat_id in worker_topics_loading:
        return
    asyncio.create_task(load_forum_topics(chat_id))


async def on_logged_in():
    global me_id, pending_phone, pending_code_hash
    me = await client.get_me()
    me_id = me.id
    cache_put_user(me.id, me)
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


def message_from_updates(result):
    updates = getattr(result, "updates", None) or []
    for update in reversed(list(updates)):
        message = getattr(update, "message", None)
        if message is not None and getattr(message, "id", None) is not None:
            return message
    return None


async def send_message(chat_key, text, reply_to=None):
    chat_id = base_chat_id(chat_key)
    topic_id = topic_id_of(chat_key)
    try:
        if topic_id not in (None, 1) and reply_to and reply_to != topic_id:
            message_text, entities = text, None
            parse_mode = getattr(client, "parse_mode", None)
            if parse_mode:
                message_text, entities = parse_mode.parse(text)
            request = SendMessageRequest(
                peer=chat_id,
                message=message_text,
                entities=entities,
                reply_to=InputReplyToMessage(
                    reply_to_msg_id=reply_to,
                    top_msg_id=topic_id,
                ),
            )
            message = message_from_updates(await client(request))
        else:
            send_reply = reply_to
            if send_reply is None and topic_id not in (None, 1):
                send_reply = topic_id
            message = await client.send_message(chat_id, text, reply_to=send_reply)
        if message is None:
            return
        if remember_own(chat_id, message.id):
            post(
                show_line,
                chat_key,
                None,
                await format_message(message, chat_key, reply_to),
                int(time.time()),
                "telegram,self_msg,no_highlight",
            )
    except Exception as exc:
        post(notify, "send failed: %s" % exc)


async def send_file(chat_key, path):
    chat_id = base_chat_id(chat_key)
    topic_id = topic_id_of(chat_key)
    try:
        if topic_id not in (None, 1):
            message = await client.send_file(chat_id, path, reply_to=topic_id)
        else:
            message = await client.send_file(chat_id, path)
        if remember_own(chat_id, message.id):
            post(
                show_line,
                chat_key,
                None,
                await format_message(message, chat_key),
                int(time.time()),
                "telegram,self_msg,no_highlight",
            )
    except Exception as exc:
        post(notify, "send failed: %s" % exc)


async def delete_message(chat_key, message_id):
    chat_id = base_chat_id(chat_key)
    try:
        await client.delete_messages(chat_id, [message_id])
        forget_cached(chat_key, message_id)
        if claim_delete(chat_id, message_id):
            post(
                show_line,
                chat_key,
                None,
                "[deleted] #%d" % message_id,
                int(time.time()),
                "telegram,no_highlight",
            )
    except Exception as exc:
        post(notify, "delete failed: %s" % exc)


def cached_attachment(directory):
    try:
        names = sorted(os.listdir(directory))
    except OSError:
        return None
    for name in names:
        if name.startswith("."):
            continue
        path = os.path.join(directory, name)
        if os.path.isfile(path) and os.path.getsize(path) > 0:
            return path
    return None


async def download_attachment(chat_key, message_id, media_dir, launch):
    chat_id = base_chat_id(chat_key)
    try:
        message = await client.get_messages(chat_id, ids=message_id)
        if message is None or not getattr(message, "media", None):
            post(notify, "message #%d has no attachment" % message_id)
            return
        directory = os.path.join(
            media_dir, "chat_%s" % chat_id, "message_%s" % message_id
        )
        os.makedirs(directory, exist_ok=True)
        path = cached_attachment(directory)
        if path is None:
            path = await client.download_media(message, file=directory)
        if not path:
            post(notify, "download failed for message #%d" % message_id)
            return
        post(media_ready, os.path.abspath(path), launch)
    except Exception as exc:
        post(notify, "download failed: %s" % exc)


async def load_history(
    chat_key, limit, before_id=None, older=False, scroll_top=True
):
    chat_id = base_chat_id(chat_key)
    topic_id = topic_id_of(chat_key)
    kwargs = {"reply_to": topic_id} if topic_id is not None else {}
    if before_id is not None:
        kwargs["offset_id"] = before_id
    try:
        messages = [
            m async for m in client.iter_messages(chat_id, limit=limit, **kwargs)
        ]
        raw_count = len(messages)
        if older and before_id is not None:
            messages = [
                m for m in messages
                if getattr(m, "id", None) is None or m.id < before_id
            ]
        ordered = list(reversed(messages))
        for message in ordered:
            await cache_message(chat_key, message)
        cache = message_cache.get(chat_key) or {}
        missing = set()
        for message in ordered:
            reply_id = message_reply_id(message, topic_id)
            if reply_id and reply_id not in cache:
                missing.add(reply_id)
        missing = sorted(missing)
        if missing:
            try:
                fetched = await client.get_messages(chat_id, ids=missing)
            except Exception:
                fetched = []
            if not isinstance(fetched, (list, tuple)):
                fetched = [fetched] if fetched else []
            for target in fetched:
                if target is not None:
                    await cache_message(chat_key, target)
            cache = message_cache.get(chat_key) or {}
            for message_id in missing:
                if message_id not in cache:
                    cache_put(chat_key, message_id, None)
        lines = []
        for message in ordered:
            line = await format_message(message, chat_key)
            if line:
                lines.append((unix_time(message.date), line))
        oldest_id = min(
            (
                message.id for message in messages
                if getattr(message, "id", None) is not None
            ),
            default=None,
        )
        exhausted = raw_count < limit
        post(
            show_history,
            chat_key,
            lines,
            oldest_id,
            exhausted,
            older,
            scroll_top,
        )
    except Exception as exc:
        post(history_failed, chat_key, str(exc))


def message_search_text(message):
    text = getattr(message, "message", None)
    if not text:
        text = getattr(message, "text", None)
    return str(text or "")


async def message_sender_id(message):
    sender_id = getattr(message, "sender_id", None)
    if sender_id is not None:
        return sender_id
    try:
        sender = await message.get_sender()
    except Exception:
        sender = None
    return getattr(sender, "id", None)


async def format_view_lines(chat_key, messages):
    lines = []
    for message in messages:
        line = await format_message(message, chat_key)
        if line:
            lines.append((unix_time(getattr(message, "date", None)), line))
    return lines


async def format_search_lines(chat_key, messages):
    results = []
    for message in messages:
        line = await format_message(message, chat_key)
        if not line:
            continue
        stamp = format_datetime(getattr(message, "date", None))
        results.append(
            (unix_time(getattr(message, "date", None)), "%s %s" % (stamp, line))
        )
    return results


async def search_messages(chat_key, query, from_target, buffer):
    chat_id = base_chat_id(chat_key)
    from_user = None
    if from_target:
        if from_target.strip().lower() == "me":
            try:
                from_user = await client.get_me()
            except Exception as exc:
                post(notify, "user lookup failed: %s" % exc, buffer)
                return
            if from_user is not None:
                report_completion_entity(from_user)
        else:
            from_user = await resolve_user(from_target, buffer)
        if from_user is None:
            return
    from_id = getattr(from_user, "id", None)
    topic_id = topic_id_of(chat_key)
    try:
        if topic_id is not None:
            messages = []
            async for message in client.iter_messages(
                chat_id, limit=SEARCH_TOPIC_SCAN_LIMIT, reply_to=topic_id
            ):
                if query and query.lower() not in message_search_text(
                    message
                ).lower():
                    continue
                if from_id is not None and (
                    await message_sender_id(message)
                ) != from_id:
                    continue
                messages.append(message)
                if len(messages) >= SEARCH_RESULT_LIMIT:
                    break
        else:
            kwargs = {"limit": SEARCH_RESULT_LIMIT}
            if query:
                kwargs["search"] = query
            if from_user is not None:
                kwargs["from_user"] = from_user
            messages = [
                message
                async for message in client.iter_messages(chat_id, **kwargs)
            ]
        results = await format_search_lines(chat_key, messages)
        post(
            show_search_results,
            buffer,
            chat_key,
            query,
            from_target,
            results,
        )
    except Exception as exc:
        post(notify, "search failed: %s" % exc, buffer)


async def load_day(chat_key, day, buffer):
    chat_id = base_chat_id(chat_key)
    topic_id = topic_id_of(chat_key)
    limit = history_limit()
    if limit <= 0:
        limit = 20
    start, end = local_day_bounds(day)
    start_ts = int(start.timestamp())
    end_ts = int(end.timestamp())
    kwargs = {"limit": limit, "offset_date": end}
    if topic_id is not None:
        kwargs["reply_to"] = topic_id
    try:
        messages = [
            message
            async for message in client.iter_messages(chat_id, **kwargs)
        ]
        day_messages = [
            message for message in messages
            if getattr(message, "date", None) is not None
            and start_ts <= unix_time(message.date) < end_ts
        ]
        if not day_messages:
            post(notify, "no messages on %s" % day.isoformat(), buffer)
            return
        ordered = sorted(
            day_messages, key=lambda message: getattr(message, "id", 0) or 0
        )
        lines = await format_view_lines(chat_key, ordered)
        if not lines:
            post(notify, "no messages on %s" % day.isoformat(), buffer)
            return
        oldest_id = min(
            (
                message.id for message in ordered
                if getattr(message, "id", None) is not None
            ),
            default=None,
        )
        count = len(ordered)
        notice = "moved to %s (%d message%s)" % (
            day.isoformat(),
            count,
            "" if count == 1 else "s",
        )
        post(
            replace_history_view,
            chat_key,
            lines,
            oldest_id,
            notice,
            False,
        )
    except Exception as exc:
        post(notify, "date lookup failed: %s" % exc, buffer)


async def load_message_context(chat_key, message_id, buffer):
    chat_id = base_chat_id(chat_key)
    topic_id = topic_id_of(chat_key)
    limit = history_limit()
    if limit <= 0:
        limit = 20
    kwargs = {"limit": limit, "offset_id": message_id + 1}
    if topic_id is not None:
        kwargs["reply_to"] = topic_id
    try:
        messages = [
            message
            async for message in client.iter_messages(chat_id, **kwargs)
        ]
        messages = [
            message for message in messages
            if getattr(message, "id", None) is not None
            and message.id <= message_id
        ]
        if not any(message.id == message_id for message in messages):
            post(notify, "message #%d not found" % message_id, buffer)
            return
        ordered = sorted(messages, key=lambda message: message.id)
        lines = await format_view_lines(chat_key, ordered)
        if not lines:
            post(
                notify,
                "message #%d has no displayable content" % message_id,
                buffer,
            )
            return
        oldest_id = ordered[0].id
        post(
            replace_history_view,
            chat_key,
            lines,
            oldest_id,
            "moved to message #%d" % message_id,
            False,
        )
    except Exception as exc:
        post(notify, "jump failed: %s" % exc, buffer)


async def handle_message(event, edit=False):
    try:
        message = event.message
        chat_id = event.chat_id
        if message.out and not edit and not remember_own(chat_id, message.id):
            return
        try:
            chat = await event.get_chat()
        except Exception:
            chat = None
        if chat is not None:
            worker_entities[chat_id] = chat
            name = chat_title(chat_id, chat)
            if name:
                worker_chat_titles[chat_id] = name
        if chat_id not in worker_forum_chats and getattr(chat, "forum", False):
            worker_forum_chats.add(chat_id)
            post(mark_forum, chat_id)
            ensure_topics_loaded(chat_id)
        is_forum = chat_id in worker_forum_chats
        if is_forum and handle_topic_action(chat_id, message):
            return
        topic_id = topic_id_for_message(chat_id, message) if is_forum else None
        key = (chat_id, topic_id) if is_forum else chat_id
        line = await format_message(message, key)
        if not line:
            return
        title = conversation_title(chat_id, topic_id, chat)
        if edit:
            post(
                show_line,
                key,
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
            post(show_line, key, title, line, unix_time(message.date), tags)
    except Exception as exc:
        kind = "edit" if edit else "event"
        post(notify, "%s error: %s" % (kind, exc))


async def handle_edit(event):
    await handle_message(event, edit=True)


def locate_message_key(chat_id, message_id):
    if chat_id not in worker_forum_chats:
        return chat_id
    topics = worker_forum_topics.get(chat_id) or {}
    if message_id != 1 and message_id in topics:
        return (chat_id, message_id)
    for key, cache in message_cache.items():
        if (
            isinstance(key, tuple)
            and key[0] == chat_id
            and message_id in cache
        ):
            return key
    return chat_id


async def handle_read(event):
    try:
        chat_id = event.chat_id
        if chat_id is None or event.max_id is None:
            return
        key = locate_message_key(chat_id, event.max_id)
        post(
            show_line,
            key,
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
        groups = {}
        for message_id in ids:
            key = locate_message_key(event.chat_id, message_id)
            groups.setdefault(key, []).append(message_id)
            forget_cached(key, message_id)
        for key, message_ids in groups.items():
            text = " ".join("#%d" % message_id for message_id in message_ids)
            post(
                show_line,
                key,
                None,
                "[deleted] " + text,
                int(time.time()),
                "telegram,no_highlight",
            )
    except Exception as exc:
        post(notify, "delete error: %s" % exc)


def format_datetime(value):
    if value is None:
        return "?"
    try:
        return value.astimezone().strftime("%Y-%m-%d %H:%M:%S %Z")
    except Exception:
        return str(value)


def format_user_status(status):
    if isinstance(status, UserStatusOnline):
        return "online"
    if isinstance(status, UserStatusOffline):
        return "last seen " + format_datetime(getattr(status, "was_online", None))
    if isinstance(status, UserStatusRecently):
        return "last seen recently"
    if isinstance(status, UserStatusLastWeek):
        return "last seen within a week"
    if isinstance(status, UserStatusLastMonth):
        return "last seen within a month"
    if status is None or isinstance(status, UserStatusEmpty):
        return "hidden"
    return type(status).__name__


def format_personal_channel(channel, channel_id=None):
    if channel is None:
        if channel_id:
            return "Personal channel id: %s" % channel_id
        return "Personal channel: none"
    title = getattr(channel, "title", None) or entity_name(channel)
    username = entity_username(channel)
    ident = getattr(channel, "id", None)
    if ident is None:
        ident = channel_id
    if username:
        label = "@" + username
        if title and title.lower() != username.lower():
            label += " (%s)" % title
    else:
        label = title or "?"
    if ident is not None:
        label += " [id: %s]" % ident
    return "Personal channel: " + label


def personal_channel_id(full, user=None):
    for source in (full, user):
        if source is None:
            continue
        channel_id = getattr(source, "personal_channel_id", None)
        if channel_id:
            return channel_id
    return None


def format_user_info(
    user,
    full,
    common_chats,
    username=None,
    full_error=None,
    common_error=None,
    heading=None,
    personal_channel=None,
    personal_channel_id=None,
):
    requested = username or entity_username(user)
    if heading:
        lines = [heading]
    elif requested:
        lines = ["User info for %s:" % target_label(requested)]
    else:
        lines = ["User info:"]
    user_id = getattr(user, "id", None)
    lines.append("ID: %s" % (user_id if user_id is not None else "?"))
    lines.append("Name: %s" % entity_name(user))

    entries = entity_username_entries(user)
    lines.append("Number of usernames: %d" % len(entries))
    if entries:
        main_username = entity_username(user)
        labels = []
        for name, editable, active in entries:
            tags = []
            if name == main_username:
                tags.append("main")
            if active is False:
                tags.append("inactive")
            elif active is True:
                tags.append("active")
            if editable is True:
                tags.append("editable")
            elif editable is False:
                tags.append("collectible")
            label = "@" + name
            if tags:
                label += " (" + ", ".join(tags) + ")"
            labels.append(label)
        lines.append("Username list: " + ", ".join(labels))
    else:
        lines.append("Username list: none")

    phone = getattr(user, "phone", None)
    lines.append("Phone: %s" % (phone or "not available"))

    settings = getattr(full, "settings", None) if full is not None else None
    phone_country = getattr(settings, "phone_country", None)
    lines.append("Phone country: %s" % (phone_country or "not available"))
    business = (
        getattr(full, "business_location", None)
        if full is not None
        else None
    )
    location_parts = []
    if business is not None:
        address = getattr(business, "address", None)
        if address:
            location_parts.append(address)
        geo = getattr(business, "geo_point", None)
        if geo is not None:
            lat = getattr(geo, "lat", None)
            long = getattr(geo, "long", None)
            if lat is not None and long is not None:
                coords = "%s, %s" % (lat, long)
                radius = getattr(geo, "accuracy_radius", None)
                if radius:
                    coords += " ±%sm" % radius
                location_parts.append("(%s)" % coords)
    lines.append(
        "Location: " + (" ".join(location_parts) if location_parts else "not available")
    )

    flags = []
    for attr, label in (
        ("contact", "contact"),
        ("mutual_contact", "mutual contact"),
        ("close_friend", "close friend"),
        ("bot", "bot"),
        ("verified", "verified"),
        ("premium", "premium"),
        ("scam", "scam"),
        ("fake", "fake"),
        ("support", "support"),
        ("deleted", "deleted"),
        ("restricted", "restricted"),
        ("bot_business", "business bot"),
        ("stories_hidden", "stories hidden"),
        ("stories_unavailable", "stories unavailable"),
    ):
        if getattr(user, attr, False):
            flags.append(label)
    lines.append("User flags: " + (", ".join(flags) if flags else "none"))

    lines.append("Status: " + format_user_status(getattr(user, "status", None)))
    lang_code = getattr(user, "lang_code", None)
    if lang_code:
        lines.append("Language: %s" % lang_code)
    photo = getattr(user, "photo", None)
    has_photo = bool(photo) and "Empty" not in type(photo).__name__
    lines.append("Profile photo: %s" % ("yes" if has_photo else "no"))
    restrictions = getattr(user, "restriction_reason", None) or []
    if restrictions:
        parts = []
        for reason in restrictions:
            if isinstance(reason, str):
                parts.append(reason)
            else:
                parts.append(
                    getattr(reason, "text", None)
                    or getattr(reason, "reason", None)
                    or type(reason).__name__
                )
        lines.append("Restrictions: " + "; ".join(parts))
    bot_info_version = getattr(user, "bot_info_version", None)
    if bot_info_version:
        lines.append("Bot info version: %s" % bot_info_version)

    common_count = len(common_chats) if common_chats is not None else None
    if full is not None:
        about = getattr(full, "about", None)
        lines.append("Bio: " + (about.replace("\n", " ⏎ ") if about else "none"))
        birthday = getattr(full, "birthday", None)
        if birthday is not None:
            day = getattr(birthday, "day", None)
            month = getattr(birthday, "month", None)
            year = getattr(birthday, "year", None)
            if day and month:
                if year:
                    birthday_text = "%04d-%02d-%02d" % (year, month, day)
                else:
                    birthday_text = "%02d-%02d" % (month, day)
                lines.append("Birthday: " + birthday_text)
        full_flags = []
        for attr, label in (
            ("blocked", "blocked"),
            ("phone_calls_available", "phone calls available"),
            ("phone_calls_private", "phone calls private"),
            ("voice_calls_available", "voice calls available"),
            ("video_calls_available", "video calls available"),
            ("voice_messages_forbidden", "voice messages forbidden"),
            ("translations_disabled", "translations disabled"),
            ("stories_pinned_available", "stories pinned available"),
            ("read_dates_private", "read dates private"),
        ):
            if getattr(full, attr, False):
                full_flags.append(label)
        if full_flags:
            lines.append("Profile flags: " + ", ".join(full_flags))
        full_common = getattr(full, "common_chats_count", None)
        if full_common is not None:
            common_count = full_common
        channel_id = personal_channel_id or getattr(
            full, "personal_channel_id", None
        ) or getattr(user, "personal_channel_id", None)
        lines.append(format_personal_channel(personal_channel, channel_id))
        gifts = getattr(full, "stargifts_count", None)
        if gifts:
            lines.append("Star gifts: %s" % gifts)
        paid = getattr(full, "send_paid_messages_stars", None)
        if paid:
            lines.append("Paid messages: %s stars" % paid)
        bot_info = getattr(full, "bot_info", None)
        if bot_info is not None:
            desc = getattr(bot_info, "description", None)
            if desc:
                lines.append("Bot description: " + desc.replace("\n", " ⏎ "))
            commands = getattr(bot_info, "commands", None) or []
            if commands:
                names = [
                    "/" + (getattr(cmd, "command", None) or "?")
                    for cmd in commands
                ]
                lines.append("Bot commands: " + ", ".join(names))
    else:
        lines.append("Bio: not available")
        if full_error:
            lines.append("Full profile: unavailable (%s)" % full_error)

    if common_count is not None:
        lines.append("Groups in common: %d" % common_count)
    if common_error:
        lines.append("Groups in common list: unavailable (%s)" % common_error)
    elif common_chats:
        lines.append("Groups in common list (%d):" % len(common_chats))
        for chat in common_chats:
            title = getattr(chat, "title", None) or entity_name(chat)
            try:
                cid = utils.get_peer_id(chat)
            except Exception:
                cid = getattr(chat, "id", "?")
            label = "%s (%s)" % (title, cid)
            chat_username = entity_username(chat)
            if chat_username:
                label += " @%s" % chat_username
            lines.append("  - " + label)
    elif common_chats is not None:
        lines.append("Groups in common list: none")
    return lines


def channel_invite_links(channel, full=None, invite_link=None):
    links = []

    def add(value):
        if value is None:
            return
        if isinstance(value, (list, tuple, set)):
            for item in value:
                add(item)
            return
        if isinstance(value, str):
            link = value.strip()
        else:
            link = getattr(value, "link", None)
        if link and link not in links:
            links.append(link)

    add(invite_link)
    if channel is not None:
        for name, _editable, _active in entity_username_entries(channel):
            add("https://t.me/%s" % name)
        add(getattr(channel, "invite_link", None))
    if full is not None:
        add(getattr(full, "exported_invite", None))
        add(getattr(full, "invite_link", None))
        add(getattr(full, "invite_links", None))
    return links


def format_channel_info(
    channel,
    full=None,
    username=None,
    full_error=None,
    invite_link=None,
    preview=None,
):
    source = channel if channel is not None else preview
    if source is None:
        source = full
    requested = username or invite_link
    if requested:
        lines = ["Channel info for %s:" % target_label(requested)]
    else:
        lines = ["Channel info:"]

    channel_id = getattr(source, "id", None)
    if channel_id is None and full is not None:
        channel_id = getattr(full, "id", None)
    lines.append("ID: %s" % (channel_id if channel_id is not None else "?"))
    title = getattr(source, "title", None) or entity_name(source)
    lines.append("Title: %s" % (title or "?"))

    is_chat = isinstance(source, Chat)
    is_broadcast = bool(
        getattr(source, "broadcast", False)
        or (
            preview is not None
            and getattr(preview, "channel", False)
            and not getattr(preview, "megagroup", False)
        )
    )
    is_supergroup = bool(
        getattr(source, "megagroup", False)
        or getattr(source, "forum", False)
        or (preview is not None and getattr(preview, "megagroup", False))
    )
    if is_chat:
        kind = "group"
    elif is_broadcast:
        kind = "channel"
    elif is_supergroup:
        kind = "supergroup"
    else:
        kind = "channel"
    lines.append("Type: %s" % kind)

    entries = entity_username_entries(source)
    lines.append("Number of usernames: %d" % len(entries))
    if entries:
        main_username = entity_username(source)
        labels = []
        for name, editable, active in entries:
            tags = []
            if name == main_username:
                tags.append("main")
            if active is False:
                tags.append("inactive")
            elif active is True:
                tags.append("active")
            if editable is True:
                tags.append("editable")
            elif editable is False:
                tags.append("collectible")
            label = "@" + name
            if tags:
                label += " (" + ", ".join(tags) + ")"
            labels.append(label)
        lines.append("Username list: " + ", ".join(labels))
    else:
        lines.append("Username list: none")

    about = getattr(full, "about", None) if full is not None else None
    if about is None and preview is not None:
        about = getattr(preview, "about", None)
    if full is not None or preview is not None:
        lines.append(
            "Description: "
            + (about.replace("\n", " ⏎ ") if about else "none")
        )
    else:
        lines.append("Description: not available")

    participants = (
        getattr(full, "participants_count", None)
        if full is not None
        else None
    )
    if participants is None and source is not None:
        participants = getattr(source, "participants_count", None)
    if participants is None and preview is not None:
        participants = getattr(preview, "participants_count", None)
    if participants is not None:
        count_label = "Subscribers" if is_broadcast else "Members"
        lines.append("%s: %s" % (count_label, participants))

    if full is not None:
        online = getattr(full, "online_count", None)
        if online is not None:
            lines.append("Online: %s" % online)
        admins = getattr(full, "admins_count", None)
        if admins is not None:
            lines.append("Admins: %s" % admins)

    flags = []
    for attr, label in (
        ("creator", "creator"),
        ("verified", "verified"),
        ("scam", "scam"),
        ("fake", "fake"),
        ("restricted", "restricted"),
        ("signatures", "signatures"),
        ("noforwards", "no forwards"),
        ("forum", "forum"),
        ("gigagroup", "gigagroup"),
        ("join_request", "join request"),
        ("join_to_send", "join to send"),
        ("slowmode_enabled", "slow mode"),
        ("stories_hidden", "stories hidden"),
        ("stories_unavailable", "stories unavailable"),
        ("deactivated", "deactivated"),
        ("has_link", "has link"),
        ("has_geo", "has geo"),
        ("call_active", "call active"),
    ):
        found = bool(
            getattr(source, attr, False)
            or (preview is not None and getattr(preview, attr, False))
        )
        if found:
            flags.append(label)
    if preview is not None:
        if getattr(preview, "public", False):
            flags.append("public")
        if getattr(preview, "request_needed", False):
            flags.append("request needed")
    lines.append("Channel flags: " + (", ".join(flags) if flags else "none"))

    restrictions = getattr(source, "restriction_reason", None) or []
    if restrictions:
        parts = []
        for reason in restrictions:
            if isinstance(reason, str):
                parts.append(reason)
            else:
                parts.append(
                    getattr(reason, "text", None)
                    or getattr(reason, "reason", None)
                    or type(reason).__name__
                )
        lines.append("Restrictions: " + "; ".join(parts))

    if full is not None:
        linked_chat_id = getattr(full, "linked_chat_id", None)
        if linked_chat_id:
            lines.append("Linked chat id: %s" % linked_chat_id)
        slowmode = getattr(full, "slowmode_seconds", None)
        if slowmode:
            lines.append("Slow mode: %s seconds" % slowmode)
        pinned_msg_id = getattr(full, "pinned_msg_id", None)
        if pinned_msg_id:
            lines.append("Pinned message id: %s" % pinned_msg_id)
    if full_error:
        lines.append("Full channel: unavailable (%s)" % full_error)

    links = channel_invite_links(channel, full, invite_link)
    lines.append("Invite links: " + (", ".join(links) if links else "none"))
    return lines


def is_channel_entity(entity):
    if isinstance(entity, (Channel, Chat)):
        return True
    if isinstance(entity, User) or entity is None:
        return False
    return any(
        hasattr(entity, attr)
        for attr in (
            "broadcast",
            "megagroup",
            "forum",
            "usernames",
            "username",
            "participants_count",
        )
    )


async def fetch_common_chats(user):
    chats = []
    seen = set()
    max_id = 0
    while True:
        result = await client(
            GetCommonChatsRequest(user_id=user, max_id=max_id, limit=100)
        )
        page = list(getattr(result, "chats", None) or [])
        added = 0
        for chat in page:
            cid = getattr(chat, "id", None)
            key = cid if cid is not None else id(chat)
            if key in seen:
                continue
            seen.add(key)
            chats.append(chat)
            added += 1
        if len(page) < 100 or not page or not added:
            break
        last_id = getattr(page[-1], "id", None) or 0
        if not last_id or last_id == max_id:
            break
        max_id = last_id
    return chats


def is_phone_target(value):
    value = value.strip()
    if not value.startswith("+"):
        return False
    digits = value[1:].replace(" ", "").replace("-", "")
    return digits.isdigit() and len(digits) >= 5


async def resolve_phone_entity(phone, buffer):
    label = target_label(phone)
    try:
        result = await client(ResolvePhoneRequest(phone=phone))
    except errors.FloodWaitError as exc:
        post(notify, "flood wait: retry in %d seconds" % exc.seconds, buffer)
        return None
    except errors.PhoneNumberInvalidError:
        post(notify, "invalid phone number: %s" % label, buffer)
        return None
    except errors.PhoneNumberUnoccupiedError:
        post(notify, "user not found: %s" % label, buffer)
        return None
    except Exception as exc:
        post(notify, "user lookup failed: %s" % exc, buffer)
        return None
    if isinstance(result, User):
        return result
    users = list(getattr(result, "users", None) or [])
    peer = getattr(result, "peer", None)
    peer_user_id = getattr(peer, "user_id", None)
    if peer_user_id is not None:
        for user in users:
            if getattr(user, "id", None) == peer_user_id:
                return user
    for user in users:
        if isinstance(user, User):
            return user
    if users:
        return users[0]
    chats = list(getattr(result, "chats", None) or [])
    if chats:
        return chats[0]
    post(notify, "user not found: %s" % label, buffer)
    return None


async def resolve_entity(target, buffer, kind="user"):
    label = target_label(target)

    async def cached_or_phone():
        entity = user_from_cache_any(target)
        if entity is not None:
            report_completion_entity(entity)
            return entity, True
        if kind == "user" and is_phone_target(target):
            entity = await resolve_phone_entity(target, buffer)
            report_completion_entity(entity)
            return entity, True
        return None, False

    try:
        entity = await client.get_entity(target)
    except errors.FloodWaitError as exc:
        post(notify, "flood wait: retry in %d seconds" % exc.seconds, buffer)
        return None
    except errors.UsernameNotOccupiedError:
        entity, handled = await cached_or_phone()
        if handled:
            return entity
        post(notify, "%s not found: %s" % (kind, label), buffer)
        return None
    except errors.UsernameInvalidError:
        post(notify, "invalid username: %s" % label, buffer)
        return None
    except errors.PeerIdInvalidError:
        entity, handled = await cached_or_phone()
        if handled:
            return entity
        post(notify, "%s not found: %s" % (kind, label), buffer)
        return None
    except errors.PhoneNumberInvalidError:
        if kind == "user":
            post(notify, "invalid phone number: %s" % label, buffer)
        else:
            post(notify, "%s not found: %s" % (kind, label), buffer)
        return None
    except ValueError:
        entity, handled = await cached_or_phone()
        if handled:
            return entity
        post(notify, "%s not found: %s" % (kind, label), buffer)
        return None
    except Exception as exc:
        entity, handled = await cached_or_phone()
        if handled:
            return entity
        post(notify, "%s lookup failed: %s" % (kind, exc), buffer)
        return None
    report_completion_entity(entity)
    return entity


async def resolve_user(target, buffer):
    entity = await resolve_entity(target, buffer, kind="user")
    if entity is None:
        return None
    if not isinstance(entity, User):
        post(notify, "%s is not a user" % target_label(target), buffer)
        return None
    return entity


def user_from_cache(target):
    """Look up a previously seen sender by numeric id (as string or int)."""
    try:
        uid = int(target)
    except (TypeError, ValueError):
        return None
    return user_cache.get(uid)


def user_from_cache_by_username(target):
    """Look up a previously seen sender by username from cache."""
    username = target.strip().lstrip("@").lower()
    if not username:
        return None
    user_id = user_cache_by_username.get(username)
    if user_id is None:
        return None
    return user_cache.get(user_id)


def user_from_cache_any(target):
    """Look up a previously seen sender by numeric id or username from cache."""
    user = user_from_cache(target)
    if user is not None:
        return user
    return user_from_cache_by_username(target)


async def lookup_user(username, buffer):
    entity = await resolve_entity(username, buffer, kind="user")
    if entity is None:
        return
    if is_channel_entity(entity):
        await show_channel_entity(entity, buffer, username=username)
        return
    if not isinstance(entity, User):
        post(notify, "%s is not a user" % target_label(username), buffer)
        return
    user = entity
    full = None
    full_error = None
    result = None
    try:
        result = await client(GetFullUserRequest(user))
        full = getattr(result, "full_user", result)
    except Exception as exc:
        full_error = str(exc)
    channel, channel_id = await resolve_personal_channel(result, full, user)
    common_chats = None
    common_error = None
    try:
        common_chats = await fetch_common_chats(user)
    except Exception as exc:
        common_error = str(exc)
    post(
        show_user_info,
        buffer,
        format_user_info(
            user,
            full,
            common_chats,
            username=username,
            full_error=full_error,
            common_error=common_error,
            personal_channel=channel,
            personal_channel_id=channel_id,
        ),
    )


async def view_user_media(
    username, media_dir, buffer, all_photos, label=None
):
    user = await resolve_user(username, buffer)
    if user is None:
        return
    try:
        directory = os.path.join(media_dir, "profile_%s" % user.id)
        os.makedirs(directory, exist_ok=True)
        if all_photos:
            photos = client.iter_profile_photos(user)
        else:
            photos = client.iter_profile_photos(user, limit=1)
        paths = []
        async for photo in photos:
            photo_id = getattr(photo, "id", None) or len(paths) + 1
            path = os.path.join(
                directory, "profile_%s_%s.jpg" % (user.id, photo_id)
            )
            downloaded = await client.download_media(photo, file=path)
            if downloaded:
                paths.append(os.path.abspath(downloaded))
        if not paths:
            post(
                notify,
                "no profile photos found for %s"
                % (label or "@%s" % username),
                buffer,
            )
            return
        post(show_user_media, buffer, username, paths, label)
    except Exception as exc:
        post(notify, "profile media download failed: %s" % exc, buffer)


def format_own_profile(
    user,
    full,
    full_error=None,
    personal_channel=None,
    personal_channel_id=None,
):
    return format_user_info(
        user,
        full,
        None,
        heading="My profile:",
        full_error=full_error,
        personal_channel=personal_channel,
        personal_channel_id=personal_channel_id,
    )


def forget_username_cache(user_id):
    if user_id is None:
        return
    for name, uid in list(user_cache_by_username.items()):
        if uid == user_id:
            user_cache_by_username.pop(name, None)


def forget_completion_usernames(names):
    for name in names:
        name = str(name or "").strip()
        if not name:
            continue
        completion_usernames.discard(name)
        completion_reported.discard(("username", name.lower()))


def forget_completion_links(links):
    for link in links:
        link = str(link or "").strip()
        if not link:
            continue
        completion_links.discard(link)
        completion_reported.discard(("link", link))


async def fetch_own_profile():
    me = await client.get_me()
    if me is None:
        raise RuntimeError("not logged in")
    full = None
    full_error = None
    result = None
    try:
        result = await client(GetFullUserRequest(InputUserSelf()))
        full = getattr(result, "full_user", result)
    except errors.FloodWaitError:
        raise
    except Exception as exc:
        full_error = str(exc)
    return me, full, full_error, result


def channel_matches_id(channel, channel_id):
    entity_id = getattr(channel, "id", None)
    if entity_id is None or channel_id is None:
        return False
    if entity_id == channel_id:
        return True
    try:
        if utils.get_peer_id(channel) == channel_id:
            return True
    except Exception:
        pass
    try:
        resolved, _kind = utils.resolve_id(channel_id)
        if resolved == entity_id:
            return True
    except Exception:
        pass
    return False


async def resolve_personal_channel(result, full, user=None):
    channel_id = personal_channel_id(full, user)
    if not channel_id:
        return None, None
    candidates = [
        chat for chat in update_chats_from_result(result)
        if not isinstance(chat, User)
    ]
    if not candidates:
        candidates = [
            entity for entity in list(worker_entities.values())
            if not isinstance(entity, User)
        ]
    for chat in candidates:
        if channel_matches_id(chat, channel_id):
            return chat, channel_id
    targets = [channel_id]
    try:
        raw_id, _kind = utils.resolve_id(channel_id)
        marked = utils.get_peer_id(PeerChannel(raw_id))
        if marked not in targets:
            targets.append(marked)
    except Exception:
        pass
    for target in targets:
        try:
            entity = await client.get_entity(target)
        except Exception:
            continue
        if (
            entity is not None
            and not isinstance(entity, User)
            and channel_matches_id(entity, channel_id)
        ):
            return entity, channel_id
    return None, channel_id


async def publish_own_profile(buffer, action=None):
    try:
        me, full, full_error, result = await fetch_own_profile()
    except errors.FloodWaitError as exc:
        post(notify, "flood wait: retry in %d seconds" % exc.seconds, buffer)
        return
    except Exception as exc:
        prefix = (action + "; ") if action else ""
        post(notify, "%sprofile refresh failed: %s" % (prefix, exc), buffer)
        return
    channel, channel_id = await resolve_personal_channel(result, full, me)
    cache_put_user(getattr(me, "id", None), me)
    if action:
        post(notify, action, buffer)
    post(
        show_user_info,
        buffer,
        format_own_profile(
            me,
            full,
            full_error=full_error,
            personal_channel=channel,
            personal_channel_id=channel_id,
        ),
    )


async def view_own_profile(buffer):
    await publish_own_profile(buffer)


def profile_error_message(action, exc):
    if isinstance(exc, errors.FloodWaitError):
        return "flood wait: retry in %d seconds" % exc.seconds
    if isinstance(exc, errors.BroadcastRequiredError):
        return "personal channel must be a broadcast channel"
    if isinstance(exc, errors.ChatAdminRequiredError):
        return "you must be an owner/admin of the channel"
    if isinstance(exc, (errors.ChannelPrivateError, errors.ChatForbiddenError)):
        return "channel is not accessible"
    if isinstance(exc, errors.UsernameOccupiedError):
        return "username already taken"
    if isinstance(exc, errors.UsernameNotModifiedError):
        return "username unchanged"
    if isinstance(exc, errors.UsernameInvalidError):
        return "invalid username"
    if isinstance(exc, errors.UsernamePurchaseAvailableError):
        return "username is not available"
    if isinstance(exc, errors.FirstNameInvalidError):
        return "invalid first name"
    if isinstance(exc, errors.AboutTooLongError):
        return "bio too long (maximum 70 characters)"
    photo_errors = tuple(
        cls
        for cls in (
            getattr(errors, "PhotoInvalidError", None),
            getattr(errors, "PhotoInvalidDimensionsError", None),
            getattr(errors, "PhotoExtInvalidError", None),
            getattr(errors, "PhotoContentTypeInvalidError", None),
            getattr(errors, "PhotoFileMissingError", None),
            getattr(errors, "PhotoIdInvalidError", None),
        )
        if cls is not None
    )
    if photo_errors and isinstance(exc, photo_errors):
        return "invalid profile photo: %s" % exc
    return "%s failed: %s" % (action, exc)


class _UpdatePersonalChannelEmptyRequest(UpdatePersonalChannelRequest):
    """Remove the personal channel; Telethon cannot resolve InputChannelEmpty."""

    async def resolve(self, client, utils):
        return None


async def update_own_personal_channel(target, buffer):
    channel = None
    if target is not None:
        entity = await resolve_entity(target, buffer, kind="channel")
        if entity is None:
            return
        if isinstance(entity, User):
            post(notify, "%s is not a channel" % target_label(target), buffer)
            return
        if (
            not getattr(entity, "broadcast", False)
            or getattr(entity, "megagroup", False)
        ):
            post(
                notify,
                "not a broadcast channel: %s" % target_label(target),
                buffer,
            )
            return
        channel = entity
    try:
        if channel is None:
            await client(
                _UpdatePersonalChannelEmptyRequest(channel=InputChannelEmpty())
            )
        else:
            await client(UpdatePersonalChannelRequest(channel=channel))
    except Exception as exc:
        post(
            notify,
            profile_error_message("personal channel update", exc),
            buffer,
        )
        return
    if channel is None:
        action = "profile personal channel cleared"
    else:
        username = entity_username(channel)
        label = (
            "@" + username if username else entity_name(channel)
        )
        action = "profile personal channel set to %s" % label
    await publish_own_profile(buffer, action)


async def update_own_name(first_name, last_name, buffer):
    try:
        me, full, _full_error, _result = await fetch_own_profile()
        current_last = getattr(me, "last_name", None) or ""
        value_last = current_last if last_name is None else last_name
        kwargs = {"first_name": first_name, "last_name": value_last}
        if full is not None:
            kwargs["about"] = getattr(full, "about", None) or ""
        await client(UpdateProfileRequest(**kwargs))
    except Exception as exc:
        post(notify, profile_error_message("name update", exc), buffer)
        return
    await publish_own_profile(buffer, "profile name updated")


async def update_own_bio(about, buffer):
    try:
        me, _full, _full_error, _result = await fetch_own_profile()
        await client(
            UpdateProfileRequest(
                first_name=getattr(me, "first_name", None) or "",
                last_name=getattr(me, "last_name", None) or "",
                about=about,
            )
        )
    except Exception as exc:
        post(notify, profile_error_message("bio update", exc), buffer)
        return
    await publish_own_profile(
        buffer,
        "profile bio cleared" if not about else "profile bio updated",
    )


async def update_own_username(username, buffer):
    try:
        me = await client.get_me()
        if me is None:
            raise RuntimeError("not logged in")
        old_names = [
            name for name, _editable, _active in entity_username_entries(me)
        ]
        await client(UpdateUsernameRequest(username=username))
        forget_username_cache(getattr(me, "id", None))
        if old_names:
            post(forget_completion_usernames, old_names)
    except errors.UsernameNotModifiedError:
        post(notify, "username unchanged", buffer)
        return
    except Exception as exc:
        post(notify, profile_error_message("username update", exc), buffer)
        return
    label = "@" + username if username else "none"
    await publish_own_profile(buffer, "profile username set to %s" % label)


async def update_own_birthday(birthday, buffer):
    try:
        await client(UpdateBirthdayRequest(birthday=birthday))
    except Exception as exc:
        post(
            notify,
            profile_error_message("birthday update", exc),
            buffer,
        )
        return
    await publish_own_profile(
        buffer,
        "profile birthday cleared"
        if birthday is None
        else "profile birthday updated",
    )


async def upload_own_photo(path, buffer):
    try:
        uploaded = await client.upload_file(path)
        await client(UploadProfilePhotoRequest(file=uploaded))
    except Exception as exc:
        post(notify, profile_error_message("photo update", exc), buffer)
        return
    await publish_own_profile(buffer, "profile photo updated")


async def delete_own_photo(buffer):
    try:
        _me, full, _full_error, _result = await fetch_own_profile()
        photo = (
            getattr(full, "profile_photo", None)
            if full is not None
            else None
        )
        if photo is None or getattr(photo, "id", None) is None:
            photos = await client.get_profile_photos("me", limit=1)
            photo = photos[0] if photos else None
        photo_id = getattr(photo, "id", None)
        access_hash = getattr(photo, "access_hash", None)
        if photo_id is None or access_hash is None:
            post(notify, "no profile photo set", buffer)
            return
        await client(
            DeleteProfilePhotosRequest(
                id=[
                    InputPhoto(
                        id=photo_id,
                        access_hash=access_hash,
                        file_reference=(
                            getattr(photo, "file_reference", None) or b""
                        ),
                    )
                ]
            )
        )
    except Exception as exc:
        post(notify, profile_error_message("photo delete", exc), buffer)
        return
    await publish_own_profile(buffer, "profile photo deleted")


async def fetch_channel_full(entity):
    try:
        if isinstance(entity, Chat):
            request = GetFullChatRequest(chat_id=entity.id)
        else:
            request = GetFullChannelRequest(channel=entity)
        result = await client(request)
        full = getattr(result, "full_chat", None)
        if full is None:
            full = result
        return full, None
    except errors.FloodWaitError as exc:
        return None, "flood wait: retry in %d seconds" % exc.seconds
    except Exception as exc:
        return None, str(exc)


async def show_channel_entity(entity, buffer, username=None, invite_link=None):
    full, full_error = await fetch_channel_full(entity)
    report_completion_entity(entity)
    report_completion_values(
        links=channel_invite_links(entity, full, invite_link)
    )
    post(
        show_user_info,
        buffer,
        format_channel_info(
            entity,
            full,
            username=username,
            full_error=full_error,
            invite_link=invite_link,
        ),
    )


async def lookup_channel_invite(invite_hash, invite_link, buffer):
    try:
        result = await client(CheckChatInviteRequest(hash=invite_hash))
    except errors.FloodWaitError as exc:
        post(notify, "flood wait: retry in %d seconds" % exc.seconds, buffer)
        return
    except errors.InviteHashExpiredError:
        post(notify, "invite link expired: %s" % invite_link, buffer)
        return
    except (errors.InviteHashInvalidError, errors.InviteHashEmptyError):
        post(notify, "invalid invite link: %s" % invite_link, buffer)
        return
    except Exception as exc:
        try:
            entity = await client.get_entity(invite_link)
        except Exception:
            post(notify, "invite lookup failed: %s" % exc, buffer)
            return
        if isinstance(entity, User):
            post(notify, "%s is not a channel" % target_label(invite_link), buffer)
            return
        await show_channel_entity(
            entity,
            buffer,
            username=invite_link,
            invite_link=invite_link,
        )
        return
    chat = getattr(result, "chat", None)
    if chat is not None:
        if isinstance(chat, User):
            post(notify, "%s is not a channel" % target_label(invite_link), buffer)
            return
        await show_channel_entity(
            chat,
            buffer,
            username=invite_link,
            invite_link=invite_link,
        )
        return
    post(
        show_user_info,
        buffer,
        format_channel_info(
            result,
            None,
            username=invite_link,
            invite_link=invite_link,
            preview=result,
        ),
    )


async def lookup_channel(target, buffer):
    invite_hash, invite_link = parse_invite_link(target)
    if invite_hash:
        await lookup_channel_invite(invite_hash, invite_link, buffer)
        return
    username = normalize_username(target)
    if not username:
        post(notify, "channel not found: %s" % target_label(target), buffer)
        return
    entity = await resolve_entity(username, buffer, kind="channel")
    if entity is None:
        return
    if isinstance(entity, User):
        post(notify, "%s is not a channel" % target_label(username), buffer)
        return
    await show_channel_entity(entity, buffer, username=username)


async def lookup_channel_by_id(chat_id, buffer):
    entity = worker_entities.get(chat_id)
    if entity is None:
        entity = await resolve_entity(str(chat_id), buffer, kind="channel")
        if entity is None:
            return
    if isinstance(entity, User):
        post(notify, "%s is not a channel" % chat_id, buffer)
        return
    await show_channel_entity(entity, buffer)


def chat_title_for(chat_id, entity=None):
    title = worker_chat_titles.get(chat_id)
    if not title and entity is not None:
        title = entity_name(entity)
    return title or str(chat_id)


async def update_channel_description(chat_id, about, buffer):
    entity = await chat_entity_for(chat_id, buffer)
    title = chat_title_for(chat_id, entity)
    if isinstance(entity, User):
        post(notify, "not a group/channel: %s" % title, buffer)
        return
    peer = entity if entity is not None else chat_id
    try:
        await client(EditChatAboutRequest(peer=peer, about=about))
    except errors.ChatAboutNotModifiedError:
        post(notify, "description unchanged in %s" % title, buffer)
        return
    except errors.ChatAdminRequiredError:
        post(
            notify,
            "admin rights required to change description of %s" % title,
            buffer,
        )
        return
    except (errors.ChatAboutTooLongError, errors.AboutTooLongError):
        post(notify, "description is too long", buffer)
        return
    except (errors.ChannelPrivateError, errors.ChatForbiddenError):
        post(notify, "not a member of %s" % title, buffer)
        return
    except Exception as exc:
        report_chat_error(exc, "change description of", title, buffer)
        return
    if about:
        post(notify, "description updated in %s" % title, buffer)
    else:
        post(notify, "description cleared in %s" % title, buffer)


def set_channel_username(entity, username):
    if entity is None:
        return
    try:
        entity.username = username or None
        entity.usernames = (
            [Username(username=username, editable=True, active=True)]
            if username
            else []
        )
    except Exception:
        pass


async def update_channel_public(chat_id, username, buffer):
    entity = await chat_entity_for(chat_id, buffer)
    title = chat_title_for(chat_id, entity)
    if isinstance(entity, User):
        post(notify, "not a group/channel: %s" % title, buffer)
        return
    if not is_channel_chat(entity, chat_id):
        post(
            notify,
            "public links only work in supergroups/channels: %s" % title,
            buffer,
        )
        return
    channel = entity if entity is not None else chat_id
    old_names = [
        name
        for name, _editable, _active in entity_username_entries(entity)
    ] if entity is not None else []
    try:
        await client(
            UpdateChannelUsernameRequest(channel=channel, username=username)
        )
    except errors.UsernameNotModifiedError:
        post(notify, "public link unchanged for %s" % title, buffer)
        return
    except errors.ChatAdminRequiredError:
        post(
            notify,
            "admin rights required to set public link for %s" % title,
            buffer,
        )
        return
    except (errors.ChannelPrivateError, errors.ChatForbiddenError):
        post(notify, "not a member of %s" % title, buffer)
        return
    except (
        errors.UsernameOccupiedError,
        errors.UsernameInvalidError,
        errors.UsernamePurchaseAvailableError,
        errors.FloodWaitError,
    ) as exc:
        post(notify, profile_error_message("public link update", exc), buffer)
        return
    except Exception as exc:
        report_chat_error(exc, "set public link for", title, buffer)
        return
    post(
        forget_completion_usernames,
        old_names,
    )
    post(
        forget_completion_links,
        ["https://t.me/%s" % name for name in old_names],
    )
    set_channel_username(entity, username)
    if username:
        link = "https://t.me/%s" % username
        report_completion_values(usernames=[username], links=[link])
        post(
            notify,
            "public link for %s set to %s" % (title, link),
            buffer,
        )
    else:
        post(notify, "public link cleared for %s" % title, buffer)


def exported_invite_link(result):
    if result is None:
        return None
    link = getattr(result, "link", None)
    if not link:
        invite = getattr(result, "invite", None)
        if invite is not None:
            link = getattr(invite, "link", None)
    link = str(link or "").strip()
    return link or None


async def show_current_invite_links(chat_id, buffer):
    entity = await chat_entity_for(chat_id, buffer)
    title = chat_title_for(chat_id, entity)
    if isinstance(entity, User):
        post(notify, "not a group/channel: %s" % title, buffer)
        return
    if entity is None:
        full, full_error = None, "chat entity unavailable"
    else:
        full, full_error = await fetch_channel_full(entity)
    links = channel_invite_links(entity, full)
    lines = ["Invite links for %s:" % title]
    if links:
        for link in links:
            lines.append("  " + link)
    else:
        lines.append("  none")
    if full_error and not links:
        lines.append("  full channel info unavailable: %s" % full_error)
    post(show_user_info, buffer, lines)


async def export_private_invite(chat_id, reset, invite_title, buffer):
    entity = await chat_entity_for(chat_id, buffer)
    title = chat_title_for(chat_id, entity)
    if isinstance(entity, User):
        post(notify, "not a group/channel: %s" % title, buffer)
        return
    channel = entity if entity is not None else chat_id
    kwargs = {}
    if reset:
        kwargs["legacy_revoke_permanent"] = True
    elif invite_title:
        kwargs["title"] = invite_title
    try:
        result = await client(ExportChatInviteRequest(peer=channel, **kwargs))
    except errors.ChatAdminRequiredError:
        post(
            notify,
            "admin rights required to %s invite link for %s"
            % ("change" if reset else "create", title),
            buffer,
        )
        return
    except (errors.ChannelPrivateError, errors.ChatForbiddenError):
        post(notify, "not a member of %s" % title, buffer)
        return
    except Exception as exc:
        report_chat_error(
            exc,
            "reset invite link for" if reset else "create invite link for",
            title,
            buffer,
        )
        return
    link = exported_invite_link(result)
    if not link:
        post(
            notify,
            "Telegram did not return an invite link for %s" % title,
            buffer,
        )
        return
    report_completion_values(links=[link])
    if reset:
        post(
            notify,
            "new private invite link for %s: %s" % (title, link),
            buffer,
        )
    else:
        post(
            notify,
            "created private invite link for %s: %s" % (title, link),
            buffer,
        )


def moderator_rights(entity):
    broadcast = (
        isinstance(entity, Channel)
        and getattr(entity, "broadcast", False)
        and not getattr(entity, "megagroup", False)
    )
    return ChatAdminRights(
        change_info=True,
        post_messages=True if broadcast else None,
        edit_messages=True if broadcast else None,
        delete_messages=True,
        ban_users=None if broadcast else True,
        invite_users=True,
        pin_messages=True,
        add_admins=False,
        anonymous=False,
        manage_call=True,
        manage_topics=True if getattr(entity, "forum", False) else None,
    )


async def promote_chat_member(chat_id, target, rank, buffer):
    entity = await chat_entity_for(chat_id, buffer)
    title = chat_title_for(chat_id, entity)
    if isinstance(entity, User):
        post(notify, "not a group/channel: %s" % title, buffer)
        return
    channel_chat = is_channel_chat(entity, chat_id)
    if rank and not channel_chat:
        post(
            notify,
            "admin ranks are only supported in supergroups/channels",
            buffer,
        )
        return
    user = await resolve_user(target, buffer)
    if user is None:
        return
    if me_id is not None and getattr(user, "id", None) == me_id:
        post(notify, "cannot promote yourself in %s" % title, buffer)
        return
    label = entity_name(user, include_username=True)
    try:
        if channel_chat:
            channel = entity if entity is not None else chat_id
            await client(
                EditAdminRequest(
                    channel=channel,
                    user_id=user,
                    admin_rights=moderator_rights(entity),
                    rank=rank or "",
                )
            )
        else:
            basic_id = getattr(entity, "id", None)
            if basic_id is None:
                basic_id = abs(chat_id)
            await client(
                EditChatAdminRequest(
                    chat_id=basic_id,
                    user_id=user,
                    is_admin=True,
                )
            )
    except errors.RightsNotModifiedError:
        post(
            notify,
            "admin rights unchanged for %s in %s" % (label, title),
            buffer,
        )
        return
    except errors.ChatAdminRequiredError:
        post(
            notify,
            "admin rights required to promote members in %s" % title,
            buffer,
        )
        return
    except errors.AdminRankInvalidError:
        post(notify, "invalid admin rank: %s" % rank, buffer)
        return
    except Exception as exc:
        report_chat_error(exc, "promote", title, buffer, label)
        return
    suffix = " (rank: %s)" % rank if rank else ""
    post(
        notify,
        "promoted %s to admin in %s%s" % (label, title, suffix),
        buffer,
    )


async def demote_chat_member(chat_id, target, buffer):
    entity = await chat_entity_for(chat_id, buffer)
    title = chat_title_for(chat_id, entity)
    if isinstance(entity, User):
        post(notify, "not a group/channel: %s" % title, buffer)
        return
    user = await resolve_user(target, buffer)
    if user is None:
        return
    if me_id is not None and getattr(user, "id", None) == me_id:
        post(notify, "cannot demote yourself in %s" % title, buffer)
        return
    label = entity_name(user, include_username=True)
    channel_chat = is_channel_chat(entity, chat_id)
    try:
        if channel_chat:
            channel = entity if entity is not None else chat_id
            await client(
                EditAdminRequest(
                    channel=channel,
                    user_id=user,
                    admin_rights=ChatAdminRights(),
                    rank="",
                )
            )
        else:
            basic_id = getattr(entity, "id", None)
            if basic_id is None:
                basic_id = abs(chat_id)
            await client(
                EditChatAdminRequest(
                    chat_id=basic_id,
                    user_id=user,
                    is_admin=False,
                )
            )
    except errors.RightsNotModifiedError:
        post(
            notify,
            "admin rights unchanged for %s in %s" % (label, title),
            buffer,
        )
        return
    except errors.ChatAdminRequiredError:
        post(
            notify,
            "admin rights required to demote members in %s" % title,
            buffer,
        )
        return
    except Exception as exc:
        report_chat_error(exc, "demote", title, buffer, label)
        return
    post(
        notify,
        "demoted %s from admin in %s" % (label, title),
        buffer,
    )


async def transfer_chat_owner(chat_id, target, password, buffer):
    entity = await chat_entity_for(chat_id, buffer)
    title = chat_title_for(chat_id, entity)
    if isinstance(entity, User):
        post(notify, "not a group/channel: %s" % title, buffer)
        return
    if not is_channel_chat(entity, chat_id):
        post(
            notify,
            "ownership transfer only works in supergroups/channels: %s"
            % title,
            buffer,
        )
        return
    user = await resolve_user(target, buffer)
    if user is None:
        return
    if me_id is not None and getattr(user, "id", None) == me_id:
        post(notify, "you already own %s" % title, buffer)
        return
    label = entity_name(user, include_username=True)
    channel = entity if entity is not None else chat_id
    try:
        password_info = await client(GetPasswordRequest())
        if not getattr(password_info, "has_password", False):
            post(
                notify,
                "enable 2FA in Telegram to transfer ownership of %s"
                % title,
                buffer,
            )
            return
        if not password:
            post(
                notify,
                "2FA password required: /tg owner %s <password>" % target,
                buffer,
            )
            return
        password_check = compute_password_check(password_info, password)
        await client(
            EditCreatorRequest(
                channel=channel,
                user_id=user,
                password=password_check,
            )
        )
    except errors.PasswordHashInvalidError:
        post(notify, "wrong 2FA password", buffer)
        return
    except errors.PasswordMissingError:
        post(
            notify,
            "enable 2FA in Telegram to transfer ownership of %s" % title,
            buffer,
        )
        return
    except errors.PasswordTooFreshError:
        post(
            notify,
            "2FA password was changed too recently; try again later",
            buffer,
        )
        return
    except errors.ChatAdminRequiredError:
        post(
            notify,
            "only the current owner can transfer ownership of %s" % title,
            buffer,
        )
        return
    except errors.UserCreatorError:
        post(notify, "%s is already the owner of %s" % (label, title), buffer)
        return
    except Exception as exc:
        report_chat_error(
            exc, "transfer ownership of", title, buffer, label
        )
        return
    post(
        notify,
        "transferred ownership of %s to %s" % (title, label),
        buffer,
    )


async def update_chat_photo(chat_id, path, buffer):
    entity = await chat_entity_for(chat_id, buffer)
    title = chat_title_for(chat_id, entity)
    if isinstance(entity, User):
        post(notify, "not a group/channel: %s" % title, buffer)
        return
    if path is None:
        photo = InputChatPhotoEmpty()
    else:
        try:
            uploaded = await client.upload_file(path)
        except errors.FloodWaitError as exc:
            post(notify, "flood wait: retry in %d seconds" % exc.seconds, buffer)
            return
        except Exception as exc:
            post(notify, "photo upload failed: %s" % exc, buffer)
            return
        photo = InputChatUploadedPhoto(file=uploaded)
    try:
        if is_channel_chat(entity, chat_id):
            channel = entity if entity is not None else chat_id
            await client(EditPhotoRequest(channel=channel, photo=photo))
        else:
            basic_id = getattr(entity, "id", None)
            if basic_id is None:
                basic_id = abs(chat_id)
            await client(
                EditChatPhotoRequest(chat_id=basic_id, photo=photo)
            )
    except errors.ChatAdminRequiredError:
        post(
            notify,
            "admin rights required to change group photo of %s" % title,
            buffer,
        )
        return
    except (errors.ChannelPrivateError, errors.ChatForbiddenError):
        post(notify, "not a member of %s" % title, buffer)
        return
    except errors.FloodWaitError as exc:
        post(notify, "flood wait: retry in %d seconds" % exc.seconds, buffer)
        return
    except Exception as exc:
        photo_errors = tuple(
            cls
            for cls in (
                getattr(errors, "PhotoInvalidError", None),
                getattr(errors, "PhotoInvalidDimensionsError", None),
                getattr(errors, "PhotoExtInvalidError", None),
                getattr(errors, "PhotoContentTypeInvalidError", None),
                getattr(errors, "PhotoFileMissingError", None),
                getattr(errors, "PhotoIdInvalidError", None),
            )
            if cls is not None
        )
        if photo_errors and isinstance(exc, photo_errors):
            post(notify, "invalid group photo: %s" % exc, buffer)
        else:
            report_chat_error(exc, "change group photo of", title, buffer)
        return
    if path is None:
        post(notify, "group photo removed for %s" % title, buffer)
    else:
        post(notify, "group photo updated for %s" % title, buffer)


def update_chats_from_result(result):
    found = []
    seen = set()

    def walk(value, depth=0):
        if value is None or depth > 4:
            return
        marker = id(value)
        if marker in seen:
            return
        seen.add(marker)
        for chat in getattr(value, "chats", None) or ():
            if id(chat) not in seen:
                seen.add(id(chat))
                found.append(chat)
        nested = getattr(value, "updates", None)
        if isinstance(nested, (list, tuple)):
            for item in nested:
                walk(item, depth + 1)
        elif nested is not None:
            walk(nested, depth + 1)
        update = getattr(value, "update", None)
        if update is not None:
            walk(update, depth + 1)

    walk(result)
    return found


def chat_from_updates(result, title=None):
    chats = [
        chat for chat in update_chats_from_result(result)
        if getattr(chat, "title", None)
    ]
    if title:
        for chat in chats:
            if getattr(chat, "title", None) == title:
                return chat
    for chat in chats:
        return chat
    return None


def peer_id_for_chat(chat):
    if chat is None:
        return None
    try:
        return utils.get_peer_id(chat)
    except Exception:
        return getattr(chat, "id", None)


def joined_chat_from_updates(result):
    return chat_from_updates(result)


async def join_invite(invite_hash, invite_link, buffer):
    before_ids = set(worker_chat_titles)
    try:
        result = await client(ImportChatInviteRequest(hash=invite_hash))
    except errors.UserAlreadyParticipantError:
        post(notify, "already joined %s" % invite_link, buffer)
        return
    except errors.InviteRequestSentError:
        post(notify, "join request sent: %s" % invite_link, buffer)
        return
    except errors.InviteHashExpiredError:
        post(notify, "invite link expired: %s" % invite_link, buffer)
        return
    except (errors.InviteHashInvalidError, errors.InviteHashEmptyError):
        post(notify, "invalid invite link: %s" % invite_link, buffer)
        return
    except (errors.ChannelsTooMuchError, errors.UserChannelsTooMuchError):
        post(notify, "too many channels joined", buffer)
        return
    except errors.UserBannedInChannelError:
        post(notify, "cannot join %s: banned" % invite_link, buffer)
        return
    except errors.FloodWaitError as exc:
        post(notify, "flood wait: retry in %d seconds" % exc.seconds, buffer)
        return
    except Exception as exc:
        post(notify, "join failed: %s" % exc, buffer)
        return
    report_completion_values(links=(invite_link,))
    chat = joined_chat_from_updates(result)
    chat_id = getattr(chat, "id", None) if chat is not None else None
    title = entity_name(chat) if chat is not None else None
    try:
        await load_dialogs()
    except Exception as exc:
        post(notify, "chat list refresh failed: %s" % exc, buffer)
    if chat_id is not None and worker_chat_titles.get(chat_id):
        title = worker_chat_titles[chat_id]
    if not title:
        new_ids = [
            cid for cid in worker_chat_titles if cid not in before_ids
        ]
        if len(new_ids) == 1:
            title = worker_chat_titles[new_ids[0]]
    post(notify, "joined %s" % (title or invite_link), buffer)


async def join_channel(target, buffer):
    invite_hash, invite_link = parse_invite_link(target)
    if invite_hash:
        await join_invite(invite_hash, invite_link, buffer)
        return
    username = normalize_username(target)
    if not username:
        post(notify, "channel not found: %s" % target_label(target), buffer)
        return
    entity = await resolve_entity(username, buffer, kind="channel")
    if entity is None:
        return
    if isinstance(entity, User):
        post(notify, "%s is not a channel" % target_label(username), buffer)
        return
    title = entity_name(entity)
    try:
        await client(JoinChannelRequest(channel=entity))
    except errors.UserAlreadyParticipantError:
        post(notify, "already joined %s" % title, buffer)
        return
    except errors.InviteRequestSentError:
        post(notify, "join request sent: %s" % title, buffer)
        return
    except errors.ChannelPrivateError:
        post(
            notify,
            "cannot join private channel: %s" % target_label(username),
            buffer,
        )
        return
    except (errors.ChannelsTooMuchError, errors.UserChannelsTooMuchError):
        post(notify, "too many channels joined", buffer)
        return
    except errors.UserBannedInChannelError:
        post(notify, "cannot join %s: banned" % title, buffer)
        return
    except errors.FloodWaitError as exc:
        post(notify, "flood wait: retry in %d seconds" % exc.seconds, buffer)
        return
    except Exception as exc:
        post(notify, "join failed: %s" % exc, buffer)
        return
    try:
        await load_dialogs()
    except Exception as exc:
        post(notify, "chat list refresh failed: %s" % exc, buffer)
    entity_id = getattr(entity, "id", None)
    if entity_id is not None and worker_chat_titles.get(entity_id):
        title = worker_chat_titles[entity_id]
    post(notify, "joined %s" % title, buffer)


async def open_direct_message(target, message_text, buffer):
    entity = await resolve_entity(target, buffer, kind="user")
    if entity is None:
        return
    if not isinstance(entity, User):
        post(notify, "%s is not a user" % target_label(target), buffer)
        return
    user = entity
    cache_put_user(user.id, user)
    worker_entities[user.id] = user
    title = entity_name(user) or target_label(target)
    worker_chat_titles[user.id] = title
    post(open_dm_buffer, user.id, title, message_text or "")


async def resolve_group_members(targets, buffer):
    users = []
    seen = set()
    for target in targets:
        target = normalize_username(target)
        if not target:
            return None
        user = await resolve_user(target, buffer)
        if user is None:
            return None
        user_id = getattr(user, "id", None)
        if user_id is not None:
            if user_id == me_id or user_id in seen:
                continue
            seen.add(user_id)
        users.append(user)
    return users


async def create_group(kind, title, member_targets, buffer):
    users = await resolve_group_members(member_targets, buffer)
    if users is None:
        post(notify, "group not created: member lookup failed", buffer)
        return
    before_ids = set(worker_chat_titles)
    try:
        if kind == "basic":
            result = await client(CreateChatRequest(users=users, title=title))
        elif kind == "channel":
            result = await client(
                CreateChannelRequest(
                    title=title,
                    about="",
                    broadcast=True,
                )
            )
        elif kind == "forum":
            result = await client(
                CreateChannelRequest(
                    title=title,
                    about="",
                    megagroup=True,
                    forum=True,
                )
            )
        else:
            result = await client(
                CreateChannelRequest(
                    title=title,
                    about="",
                    megagroup=True,
                )
            )
    except errors.FloodWaitError as exc:
        post(notify, "flood wait: retry in %d seconds" % exc.seconds, buffer)
        return
    except (errors.UsersTooFewError, errors.ParticipantsTooFewError):
        post(
            notify,
            "Telegram rejected creating an empty basic group; add a member "
            'or create a supergroup with /tg group "Title"',
            buffer,
        )
        return
    except errors.ChatTitleEmptyError:
        post(notify, "group title cannot be empty", buffer)
        return
    except errors.TitleInvalidError:
        post(notify, "invalid group title", buffer)
        return
    except (errors.ChannelsTooMuchError, errors.UserChannelsTooMuchError):
        post(notify, "too many groups/channels joined", buffer)
        return
    except (errors.MegagroupRequiredError, errors.ChannelForumMissingError):
        post(notify, "forum groups must be supergroups", buffer)
        return
    except Exception as exc:
        post(notify, "group creation failed: %s" % exc, buffer)
        return

    chat = chat_from_updates(result, title)
    chat_id = peer_id_for_chat(chat)
    invite_error = None
    if kind != "basic" and users:
        if chat is None:
            invite_error = "could not find new group to add members"
        else:
            try:
                await client(
                    InviteToChannelRequest(channel=chat, users=users)
                )
            except errors.FloodWaitError as exc:
                invite_error = "flood wait: retry in %d seconds" % exc.seconds
            except Exception as exc:
                invite_error = str(exc)

    try:
        await load_dialogs()
    except Exception as exc:
        post(notify, "chat list refresh failed: %s" % exc, buffer)
    new_ids = [
        cid for cid in worker_chat_titles if cid not in before_ids
    ]
    if chat_id is None or chat_id not in worker_chat_titles:
        matching = [
            cid for cid in new_ids
            if worker_chat_titles.get(cid) == title
        ]
        if len(matching) == 1:
            chat_id = matching[0]
        elif chat_id is None and len(new_ids) == 1:
            chat_id = new_ids[0]
    if chat_id is not None and worker_chat_titles.get(chat_id):
        title = worker_chat_titles[chat_id]
    elif chat is not None:
        title = entity_name(chat) or title
    if kind == "forum" and chat_id is not None:
        if chat_id not in worker_forum_chats:
            worker_forum_chats.add(chat_id)
            worker_forum_topics.pop(chat_id, None)
            worker_topics_loaded.discard(chat_id)
            post(mark_forum, chat_id)
            ensure_topics_loaded(chat_id)
    label = GROUP_TYPE_LABELS.get(kind, "group")
    created = "created %s %s" % (label, title)
    if chat_id is not None:
        created += " (%s)" % chat_id
    post(notify, created, buffer)
    if invite_error:
        post(notify, "adding members failed: %s" % invite_error, buffer)


def is_channel_chat(entity=None, chat_id=None):
    if isinstance(entity, Chat):
        return False
    if isinstance(entity, Channel):
        return True
    if isinstance(entity, User):
        return False
    if entity is not None:
        return bool(
            getattr(entity, "broadcast", False)
            or getattr(entity, "megagroup", False)
            or getattr(entity, "forum", False)
        )
    return isinstance(chat_id, int) and str(chat_id).startswith("-100")


async def chat_entity_for(chat_id, buffer):
    entity = worker_entities.get(chat_id)
    if entity is not None:
        return entity
    getter = getattr(client, "get_entity", None)
    if getter is None:
        return None
    try:
        return await getter(chat_id)
    except errors.FloodWaitError as exc:
        post(notify, "flood wait: retry in %d seconds" % exc.seconds, buffer)
        return None
    except Exception:
        return None


def report_chat_error(exc, action, title, buffer, target=None):
    if isinstance(exc, errors.FloodWaitError):
        message = "flood wait: retry in %d seconds" % exc.seconds
    elif isinstance(exc, errors.ChatAdminRequiredError):
        message = "admin rights required to %s %s" % (action, title)
    elif isinstance(exc, errors.UserAdminInvalidError):
        message = "cannot %s an admin in %s" % (action, title)
    elif isinstance(exc, errors.UserCreatorError):
        message = "cannot %s the owner of %s" % (action, title)
    elif isinstance(exc, errors.UserNotParticipantError):
        message = "%s is not a member of %s" % (
            target or "user", title
        )
    elif isinstance(exc, errors.TopicDeletedError):
        message = "topic no longer exists in %s" % title
    elif isinstance(exc, errors.ChannelForumMissingError):
        message = "not a forum group: %s" % title
    elif isinstance(exc, (errors.TitleInvalidError, errors.ChatTitleEmptyError)):
        message = "invalid title"
    elif isinstance(
        exc,
        (
            errors.ChatIdInvalidError,
            errors.ChannelIdInvalidError,
            errors.ChannelInvalidError,
            errors.PeerIdInvalidError,
        ),
    ):
        message = "chat not found: %s" % title
    elif isinstance(
        exc, (errors.ChannelPrivateError, errors.ChatForbiddenError)
    ):
        message = "not a member of %s" % title
    elif isinstance(exc, errors.RightForbiddenError):
        message = "not allowed to %s in %s" % (action, title)
    elif isinstance(exc, errors.UserIdInvalidError):
        message = "invalid user"
    else:
        message = "%s failed: %s" % (action, exc)
    post(notify, message, buffer)


def created_topic_from_result(result, title):
    def find(value, depth=0):
        if value is None or depth > 4:
            return None
        for update in getattr(value, "updates", None) or ():
            message = getattr(update, "message", None)
            if message is None:
                continue
            action = getattr(message, "action", None)
            if isinstance(action, MessageActionTopicCreate) or (
                getattr(action, "title", None) == title
            ):
                topic_id = getattr(message, "id", None)
                if topic_id is not None:
                    return topic_id
        nested = getattr(value, "update", None)
        if nested is not None:
            return find(nested, depth + 1)
        return None

    return find(result)


def commit_forum_topics(chat_id, topics):
    ordered = {}
    if 1 in topics:
        ordered[1] = topics[1]
    for topic_id in sorted(tid for tid in topics if tid != 1):
        ordered[topic_id] = topics[topic_id]
    worker_forum_topics[chat_id] = ordered
    worker_topics_loaded.add(chat_id)
    post(apply_forum_topics, chat_id, ordered)


async def create_forum_topic(chat_id, title, buffer):
    entity = await chat_entity_for(chat_id, buffer)
    title_text = worker_chat_titles.get(chat_id) or entity_name(entity)
    if isinstance(entity, User):
        post(notify, "not a forum group: %s" % title_text, buffer)
        return
    channel = entity if entity is not None else chat_id
    try:
        result = await client(
            CreateForumTopicRequest(channel=channel, title=title)
        )
    except Exception as exc:
        report_chat_error(exc, "create topic in", title_text, buffer)
        return
    topic_id = created_topic_from_result(result, title)
    topics = dict(worker_forum_topics.get(chat_id) or {1: "General"})
    if topic_id is None:
        try:
            topics = await fetch_forum_topics(chat_id)
        except Exception as exc:
            report_chat_error(exc, "create topic in", title_text, buffer)
            return
        for existing_id, existing_title in topics.items():
            if existing_title == title:
                topic_id = existing_id
                break
    else:
        topics[topic_id] = title
    worker_forum_chats.add(chat_id)
    post(mark_forum, chat_id)
    commit_forum_topics(chat_id, topics)
    suffix = " (#%d)" % topic_id if topic_id is not None else ""
    post(
        notify,
        "created topic %s%s in %s" % (title, suffix, title_text),
        buffer,
    )


async def rename_forum_topic(chat_id, topic_id, title, buffer):
    entity = await chat_entity_for(chat_id, buffer)
    title_text = worker_chat_titles.get(chat_id) or entity_name(entity)
    if isinstance(entity, User):
        post(notify, "not a forum group: %s" % title_text, buffer)
        return
    channel = entity if entity is not None else chat_id
    try:
        await client(
            EditForumTopicRequest(
                channel=channel,
                topic_id=topic_id,
                title=title,
            )
        )
    except Exception as exc:
        report_chat_error(exc, "rename topic in", title_text, buffer)
        return
    topics = dict(worker_forum_topics.get(chat_id) or {})
    topics.setdefault(1, "General")
    topics[topic_id] = title
    commit_forum_topics(chat_id, topics)
    post(
        notify,
        "renamed topic #%d to %s in %s" % (topic_id, title, title_text),
        buffer,
    )


async def delete_forum_topic(chat_id, topic_id, buffer):
    if topic_id == 1:
        post(notify, "cannot delete the General topic", buffer)
        return
    entity = await chat_entity_for(chat_id, buffer)
    title_text = worker_chat_titles.get(chat_id) or entity_name(entity)
    if isinstance(entity, User):
        post(notify, "not a forum group: %s" % title_text, buffer)
        return
    channel = entity if entity is not None else chat_id
    try:
        await client(
            DeleteTopicHistoryRequest(channel=channel, top_msg_id=topic_id)
        )
    except Exception as exc:
        report_chat_error(exc, "delete topic in", title_text, buffer)
        return
    topics = dict(worker_forum_topics.get(chat_id) or {})
    old_title = topics.pop(topic_id, None)
    topics.setdefault(1, "General")
    commit_forum_topics(chat_id, topics)
    post(
        notify_chat,
        chat_id,
        "deleted topic %s (#%d) in %s"
        % (old_title or "Topic", topic_id, title_text),
        buffer,
    )


def restriction_until(seconds):
    if seconds is None:
        return None
    return datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(
        seconds=seconds
    )


def mute_rights(until):
    return ChatBannedRights(
        until_date=until,
        send_messages=True,
        send_media=True,
        send_stickers=True,
        send_gifs=True,
        send_games=True,
        send_inline=True,
        embed_links=True,
        send_polls=True,
    )


def member_roles(user, me_id_value=None):
    participant = getattr(user, "participant", None)
    roles = []
    priority = 3
    role = None
    if isinstance(
        participant, (ChannelParticipantCreator, ChatParticipantCreator)
    ):
        role = "owner"
        priority = 0
    elif isinstance(
        participant, (ChannelParticipantAdmin, ChatParticipantAdmin)
    ):
        role = "admin"
        priority = 1
    if role:
        rank = getattr(participant, "rank", None)
        if rank:
            role = "%s (%s)" % (role, rank)
        roles.append(role)
    if getattr(user, "bot", False):
        roles.append("bot")
        if priority > 2:
            priority = 2
    if getattr(user, "verified", False):
        roles.append("verified")
    if getattr(user, "deleted", False):
        roles.append("deleted")
    if me_id_value is not None and getattr(user, "id", None) == me_id_value:
        roles.append("me")
    if not roles:
        roles.append("member")
    return ", ".join(roles), priority


def member_username_text(user):
    names = []
    for name, _editable, _active in entity_username_entries(user):
        if name and name not in names:
            names.append(name)
    if not names:
        return "-"
    return ", ".join("@" + name for name in names)


def member_phone_text(user):
    phone = getattr(user, "phone", None)
    phone = str(phone or "").strip()
    if not phone:
        return "-"
    if not phone.startswith("+"):
        phone = "+" + phone
    return phone


def format_member_list(title, users, me_id_value=None):
    entries = []
    for user in users:
        role_text, priority = member_roles(user, me_id_value)
        uid = getattr(user, "id", None)
        name = entity_name(user) or "?"
        sort_id = uid if isinstance(uid, int) else 0
        entries.append(
            (
                priority,
                name.casefold(),
                sort_id,
                role_text,
                name,
                member_username_text(user),
                uid,
                member_phone_text(user),
            )
        )
    entries.sort(key=lambda item: item[:3])
    lines = ["Members of %s (%d):" % (title, len(entries))]
    for entry in entries:
        (
            _priority, _name_key, _sort_id, role_text, name,
            usernames, uid, phone,
        ) = entry
        lines.append(
            "  %s: %s | username: %s | id: %s | phone: %s"
            % (
                role_text,
                name,
                usernames,
                uid if uid is not None else "?",
                phone,
            )
        )
    return lines


async def resolve_members_target(target, buffer):
    invite_hash, invite_link = parse_invite_link(target)
    if invite_hash:
        try:
            result = await client(CheckChatInviteRequest(hash=invite_hash))
        except errors.FloodWaitError as exc:
            post(
                notify,
                "flood wait: retry in %d seconds" % exc.seconds,
                buffer,
            )
            return None
        except errors.InviteHashExpiredError:
            post(notify, "invite link expired: %s" % invite_link, buffer)
            return None
        except (errors.InviteHashInvalidError, errors.InviteHashEmptyError):
            post(notify, "invalid invite link: %s" % invite_link, buffer)
            return None
        except Exception as exc:
            post(notify, "member list failed: %s" % exc, buffer)
            return None
        entity = getattr(result, "chat", None)
        if entity is None:
            post(
                notify,
                "join %s before listing members" % invite_link,
                buffer,
            )
        return entity
    username = normalize_username(target)
    if not username:
        post(notify, "channel not found: %s" % target_label(target), buffer)
        return None
    return await resolve_entity(username, buffer, kind="channel")


async def show_member_list(entity, chat_id, buffer):
    title = worker_chat_titles.get(chat_id) or (
        entity_name(entity) if entity is not None else str(chat_id)
    )
    if isinstance(entity, User):
        post(notify, "not a channel/group: %s" % title, buffer)
        return
    channel = entity if entity is not None else chat_id
    try:
        users = [
            user
            async for user in client.iter_participants(channel, aggressive=True)
        ]
    except Exception as exc:
        report_chat_error(exc, "list members of", title, buffer)
        return
    lines = format_member_list(title, users, me_id)
    post(show_user_info, buffer, lines)


async def list_members_current(chat_id, buffer):
    entity = await chat_entity_for(chat_id, buffer)
    await show_member_list(entity, chat_id, buffer)


async def list_members_target(target, buffer):
    entity = await resolve_members_target(target, buffer)
    if entity is None:
        return
    if isinstance(entity, User):
        post(notify, "%s is not a channel" % target_label(target), buffer)
        return
    chat_id = peer_id_for_chat(entity) or getattr(entity, "id", None)
    await show_member_list(entity, chat_id, buffer)


async def admin_action(chat_id, target, action, seconds, buffer):
    entity = await chat_entity_for(chat_id, buffer)
    title = worker_chat_titles.get(chat_id) or entity_name(entity)
    if isinstance(entity, User):
        post(notify, "not a group/channel: %s" % title, buffer)
        return
    user = await resolve_user(target, buffer)
    if user is None:
        return
    if me_id is not None and getattr(user, "id", None) == me_id:
        post(
            notify,
            "cannot %s yourself -- use /tg leave" % action,
            buffer,
        )
        return
    label = entity_name(user, include_username=True)
    channel_chat = is_channel_chat(entity, chat_id)
    channel = entity if entity is not None else chat_id
    if action == "kick":
        try:
            if channel_chat:
                await client(
                    EditBannedRequest(
                        channel=channel,
                        participant=user,
                        banned_rights=ChatBannedRights(
                            until_date=None, view_messages=True
                        ),
                    )
                )
                try:
                    await client(
                        EditBannedRequest(
                            channel=channel,
                            participant=user,
                            banned_rights=ChatBannedRights(until_date=None),
                        )
                    )
                except Exception as exc:
                    post(
                        notify,
                        "kicked %s from %s, but could not clear ban: %s"
                        % (label, title, exc),
                        buffer,
                    )
                    return
            else:
                basic_id = getattr(entity, "id", None)
                if basic_id is None:
                    basic_id = abs(chat_id)
                await client(
                    DeleteChatUserRequest(
                        chat_id=basic_id,
                        user_id=user,
                    )
                )
        except Exception as exc:
            report_chat_error(exc, action, title, buffer, label)
            return
        post(notify, "kicked %s from %s" % (label, title), buffer)
        return

    if action in ("ban", "mute", "unban", "unmute"):
        if not channel_chat:
            post(
                notify,
                "%s only works in supergroups/channels "
                "(basic groups have no restrictions)" % action,
                buffer,
            )
            return
        if action == "ban":
            rights = ChatBannedRights(
                until_date=restriction_until(seconds),
                view_messages=True,
            )
        elif action == "mute":
            rights = mute_rights(restriction_until(seconds))
        else:
            rights = ChatBannedRights(until_date=None)
        try:
            await client(
                EditBannedRequest(
                    channel=channel,
                    participant=user,
                    banned_rights=rights,
                )
            )
        except Exception as exc:
            report_chat_error(exc, action, title, buffer, label)
            return
        if action == "ban":
            message = "banned %s in %s" % (label, title)
            if seconds is not None:
                message += " for " + format_duration(seconds)
            post(notify, message, buffer)
        elif action == "mute":
            message = "muted %s in %s" % (label, title)
            if seconds is not None:
                message += " for " + format_duration(seconds)
            post(notify, message, buffer)
        elif action == "unban":
            post(notify, "unbanned %s in %s" % (label, title), buffer)
        else:
            post(notify, "unmuted %s in %s" % (label, title), buffer)


def forget_worker_chat(ident):
    for key in list(message_cache):
        if base_chat_id(key) == ident:
            message_cache.pop(key, None)
    worker_entities.pop(ident, None)
    worker_chat_titles.pop(ident, None)
    worker_forum_chats.discard(ident)
    worker_forum_topics.pop(ident, None)
    worker_topics_loaded.discard(ident)
    worker_topics_loading.discard(ident)


async def delete_group_entity(entity, chat_id, title, buffer):
    ident = peer_id_for_chat(entity) if entity is not None else chat_id
    if ident is None:
        ident = getattr(entity, "id", None) or chat_id
    if isinstance(entity, User):
        post(notify, "not a group/channel: %s" % title, buffer)
        return
    channel_chat = is_channel_chat(entity, ident)
    if channel_chat:
        channel = entity if entity is not None else ident
        request = DeleteChannelRequest(channel=channel)
        noun = (
            "channel"
            if getattr(entity, "broadcast", False)
            else "group"
        )
    else:
        if isinstance(entity, Chat):
            basic_id = entity.id
        elif isinstance(ident, int) and ident < 0:
            basic_id = abs(ident)
        else:
            post(notify, "not a group/channel: %s" % title, buffer)
            return
        request = DeleteChatRequest(chat_id=basic_id)
        noun = "group"
    try:
        await client(request)
    except errors.UserNotParticipantError:
        post(notify, "not a member of %s" % title, buffer)
        return
    except errors.ChannelPrivateError:
        post(notify, "not a member of %s" % title, buffer)
        return
    except Exception as exc:
        report_chat_error(exc, "delete", title, buffer)
        return

    try:
        await load_dialogs()
    except Exception as exc:
        post(notify, "chat list refresh failed: %s" % exc, buffer)
    forget_worker_chat(ident)
    post(remove_left_chat, ident)
    post(
        notify_chat,
        ident,
        "deleted %s %s" % (noun, title),
        buffer,
    )


async def delete_group_chat(chat_id, title, buffer):
    entity = await chat_entity_for(chat_id, buffer)
    await delete_group_entity(entity, chat_id, title, buffer)


async def delete_group_target(target, title, buffer):
    entity = await resolve_entity(target, buffer, kind="chat")
    if entity is None:
        return
    title = (
        getattr(entity, "title", None)
        or entity_name(entity)
        or title
        or target
    )
    await delete_group_entity(
        entity,
        peer_id_for_chat(entity) or getattr(entity, "id", target),
        title,
        buffer,
    )


async def delete_own_channel_messages(entity, chat_id, title, buffer):
    if entity is None:
        entity = await chat_entity_for(chat_id, buffer)
    ident = peer_id_for_chat(entity) if entity is not None else chat_id
    if ident is None:
        ident = getattr(entity, "id", None) or chat_id
    if isinstance(entity, User):
        post(notify, "not a channel/group: %s" % title, buffer)
        return
    if not is_channel_chat(entity, ident):
        post(
            notify,
            "delete_mine only works in supergroups/channels "
            "(basic groups are not supported): %s" % title,
            buffer,
        )
        return
    channel = entity if entity is not None else ident
    broadcast = (
        isinstance(channel, Channel)
        and getattr(channel, "broadcast", False)
        and not getattr(channel, "megagroup", False)
    )
    if broadcast:
        # Broadcast channel posts are authored by the channel itself, so
        # Telegram has no per-user bulk delete; clearing channel history for
        # everyone is the only available bulk operation.
        try:
            await client(
                DeleteChannelHistoryRequest(
                    channel=channel,
                    max_id=0,
                    for_everyone=True,
                )
            )
        except errors.ChatAdminRequiredError:
            post(
                notify,
                "admin rights required to delete channel posts in %s" % title,
                buffer,
            )
            return
        except errors.ChannelPrivateError:
            post(notify, "not a member of %s" % title, buffer)
            return
        except errors.ChannelTooBigError:
            post(
                notify,
                "channel too large for bulk history deletion: %s" % title,
                buffer,
            )
            return
        except Exception as exc:
            report_chat_error(
                exc, "delete channel posts", title, buffer
            )
            return
        forget_chat_cached_messages(ident)
        post(notify, "deleted all channel posts in %s" % title, buffer)
        return
    try:
        me = await client.get_me()
        message_ids = []
        async for message in client.iter_messages(ident, from_user=me):
            message_id = getattr(message, "id", None)
            if message_id is not None:
                message_ids.append(message_id)
        for start in range(0, len(message_ids), 100):
            await client.delete_messages(
                ident, message_ids[start:start + 100], revoke=True
            )
    except errors.ChatAdminRequiredError:
        post(
            notify,
            "cannot delete your messages in %s: admin rights required" % title,
            buffer,
        )
        return
    except errors.ChannelPrivateError:
        post(notify, "not a member of %s" % title, buffer)
        return
    except errors.MessageDeleteForbiddenError:
        post(
            notify,
            "cannot delete some of your messages in %s" % title,
            buffer,
        )
        return
    except Exception as exc:
        report_chat_error(exc, "delete your messages", title, buffer)
        return
    forget_own_cached_messages(ident)
    post(notify, "deleted all your messages in %s" % title, buffer)


async def delete_mine_chat(chat_id, title, buffer):
    entity = await chat_entity_for(chat_id, buffer)
    await delete_own_channel_messages(entity, chat_id, title, buffer)


async def delete_mine_target(target, title, buffer):
    entity = await resolve_entity(target, buffer, kind="chat")
    if entity is None:
        return
    title = (
        getattr(entity, "title", None)
        or entity_name(entity)
        or title
        or target
    )
    await delete_own_channel_messages(
        entity,
        peer_id_for_chat(entity) or getattr(entity, "id", target),
        title,
        buffer,
    )


async def leave_entity(entity, chat_id, title, buffer, delete_history=False):
    ident = peer_id_for_chat(entity) if entity is not None else chat_id
    if ident is None:
        ident = getattr(entity, "id", None) or chat_id
    if isinstance(entity, Channel) or (
        entity is not None
        and not isinstance(entity, (Chat, User))
        and is_channel_chat(entity, ident)
    ):
        request = LeaveChannelRequest(channel=entity)
        kind = "channel"
    elif isinstance(entity, Chat):
        request = DeleteChatUserRequest(
            chat_id=entity.id,
            user_id=InputUserSelf(),
        )
        kind = "chat"
    elif isinstance(entity, User):
        request = DeleteHistoryRequest(peer=entity, max_id=0, revoke=False)
        kind = "dm"
    elif isinstance(ident, int) and ident > 0:
        request = DeleteHistoryRequest(
            peer=entity if entity is not None else ident,
            max_id=0,
            revoke=False,
        )
        kind = "dm"
    elif str(ident).startswith("-100"):
        request = LeaveChannelRequest(
            channel=entity if entity is not None else ident
        )
        kind = "channel"
    else:
        basic_id = (
            abs(ident)
            if isinstance(ident, int) and ident < 0
            else ident
        )
        request = DeleteChatUserRequest(
            chat_id=basic_id,
            user_id=InputUserSelf(),
        )
        kind = "chat"

    try:
        await client(request)
    except errors.UserNotParticipantError:
        post(notify, "not a member of %s" % title, buffer)
        return
    except errors.ChannelPrivateError:
        post(notify, "already left %s" % title, buffer)
        return
    except errors.FloodWaitError as exc:
        post(notify, "flood wait: retry in %d seconds" % exc.seconds, buffer)
        return
    except (
        errors.ChatIdInvalidError,
        errors.ChannelInvalidError,
        errors.PeerIdInvalidError,
        errors.UsernameNotOccupiedError,
        ValueError,
    ) as exc:
        if kind == "dm":
            post(notify, "DM not found: %s" % title, buffer)
        else:
            post(notify, "chat not found: %s" % title, buffer)
        return
    except Exception as exc:
        post(notify, "leave failed: %s" % exc, buffer)
        return

    history_error = None
    if delete_history and kind in ("channel", "chat"):
        peer = entity if entity is not None else ident
        try:
            if kind == "channel":
                await client(
                    DeleteChannelHistoryRequest(channel=peer, max_id=0)
                )
            else:
                await client(
                    DeleteHistoryRequest(peer=peer, max_id=0, revoke=False)
                )
        except errors.FloodWaitError as exc:
            history_error = "flood wait: retry in %d seconds" % exc.seconds
        except Exception as exc:
            history_error = str(exc)

    try:
        await load_dialogs()
    except Exception as exc:
        post(notify, "chat list refresh failed: %s" % exc, buffer)
    forget_worker_chat(ident)
    post(remove_left_chat, ident)
    if history_error:
        post(
            notify_chat,
            ident,
            "left %s, history delete failed: %s" % (title, history_error),
            buffer,
        )
    else:
        post(notify_chat, ident, "left %s" % title, buffer)


async def leave_chat(chat_id, title, buffer, delete_history=False):
    entity = await chat_entity_for(chat_id, buffer)
    await leave_entity(
        entity, chat_id, title, buffer, delete_history=delete_history
    )


async def leave_target(target, title, buffer, delete_history=False):
    entity = await resolve_entity(target, buffer, kind="chat")
    if entity is None:
        return
    title = (
        getattr(entity, "title", None)
        or entity_name(entity)
        or title
        or target
    )
    await leave_entity(
        entity,
        peer_id_for_chat(entity) or getattr(entity, "id", target),
        title,
        buffer,
        delete_history=delete_history,
    )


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


def ensure_buffer(chat_key, title=None):
    buffer = buffers.get(chat_key)
    if buffer:
        if title:
            weechat.buffer_set(buffer, "short_name", title)
            weechat.buffer_set(buffer, "title", "Telegram: %s" % title)
        return buffer
    if isinstance(chat_key, tuple):
        ensure_buffer(chat_key[0])
    ensure_root()
    title = title or chats.get(chat_key) or key_label(chat_key)
    if isinstance(chat_key, tuple):
        name = "telegram.%s.%s" % chat_key
    else:
        name = "telegram.%s" % chat_key
    buffer = weechat.buffer_new(name, "input_cb", "", "close_cb", "")
    if not buffer:
        return ""
    weechat.buffer_set(buffer, "short_name", title)
    weechat.buffer_set(buffer, "title", "Telegram: %s" % title)
    weechat.buffer_set(buffer, "localvar_set_type", "telegram")
    weechat.buffer_set(buffer, "localvar_set_chat_id", str(base_chat_id(chat_key)))
    if isinstance(chat_key, tuple):
        weechat.buffer_set(buffer, "localvar_set_topic_id", str(chat_key[1]))
    if isinstance(chat_key, tuple) or chat_key not in forum_chat_ids:
        weechat.buffer_set(
            buffer,
            "localvar_set_completion_default_template",
            "%(telegram_mentions)",
        )
    # Place normal chats after all Telegram buffers. Topic buffers stay directly
    # after their forum group buffer, together with the group's other topics.
    anchors = [root_buffer] + list(buffers.values())
    if isinstance(chat_key, tuple):
        anchors = [
            buf for key, buf in buffers.items()
            if buf and (key == chat_key[0] or (
                isinstance(key, tuple) and key[0] == chat_key[0]
            ))
        ]
    numbers = [
        weechat.buffer_get_integer(buf, "number") for buf in anchors if buf
    ]
    if numbers:
        weechat.buffer_set(buffer, "number", str(max(numbers) + 1))
    buffers[chat_key] = buffer
    buffer_chats[buffer] = chat_key
    return buffer


def ensure_topic_buffers(chat_id):
    for topic_id in main_forum_topics.get(chat_id) or {}:
        key = (chat_id, topic_id)
        ensure_buffer(key, chats.get(key))


def remove_left_chat(chat_id):
    keys = set()
    for collection in (
        chats,
        chat_order,
        buffers,
        display_lines,
        history_oldest,
        history_loaded,
        history_loading,
        history_exhausted,
    ):
        for key in list(collection):
            if base_chat_id(key) == chat_id:
                keys.add(key)
    for key in keys:
        chats.pop(key, None)
        if key in chat_order:
            chat_order.remove(key)
        history_loaded.discard(key)
        history_loading.discard(key)
        history_oldest.pop(key, None)
        history_exhausted.discard(key)
        display_lines.pop(key, None)
        buffer = buffers.pop(key, None)
        if buffer:
            buffer_chats.pop(buffer, None)
            pending_scroll.pop(buffer, None)
            pending_top.discard(buffer)
            pending_bottom.discard(buffer)
            close = getattr(weechat, "buffer_close", None)
            if close:
                try:
                    close(buffer)
                except Exception:
                    pass
    forum_chat_ids.discard(chat_id)
    main_forum_topics.pop(chat_id, None)
    main_topics_loaded.discard(chat_id)


def active_chat_key(buffer):
    key = buffer_chats.get(buffer)
    if key is None:
        return None
    if not isinstance(key, tuple) and key in forum_chat_ids:
        return None
    return key


def mark_read(chat_key):
    chat_id = base_chat_id(chat_key)
    if worker is not None and worker.is_alive():
        schedule(acknowledge_read(chat_id))


def show_line(chat_key, title, line, timestamp, tags):
    buffer = ensure_buffer(chat_key, title)
    if not buffer:
        return
    display_lines.setdefault(chat_key, []).append((timestamp, tags, line))
    weechat.prnt_date_tags(buffer, timestamp, tags, line)
    if "notify_message" in tags and buffer == weechat.current_buffer():
        mark_read(chat_key)


def open_media(path, buffer=""):
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        notify("no graphical display -- open the file above manually", buffer)
        return
    opener = shutil.which("xdg-open")
    if not opener:
        notify("xdg-open not found -- open the file above manually", buffer)
        return
    try:
        subprocess.Popen(
            [opener, path],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except Exception as exc:
        notify("open failed: %s" % exc, buffer)


def media_ready(path, launch, buffer=""):
    notify("saved %s" % path, buffer)
    if launch:
        open_media(path, buffer)


def show_user_media(buffer, username, paths, label=None):
    notify(
        "Profile photos for %s: %d"
        % (label or "@%s" % username, len(paths)),
        buffer,
    )
    for path in paths:
        notify("saved %s" % path, buffer)
    open_media(paths[0], buffer)


def redraw_chat(chat_key, scroll_top=True):
    global redrawing
    buffer = buffers.get(chat_key)
    if not buffer:
        return
    redrawing += 1
    try:
        weechat.buffer_clear(buffer)
        for timestamp, tags, line in display_lines.get(chat_key) or []:
            weechat.prnt_date_tags(buffer, timestamp, tags, line)
        if buffer == weechat.current_buffer():
            # WeeChat only recalculates scroll state when the buffer is drawn,
            # so scroll on the next timer tick after a re-render.
            if scroll_top:
                pending_top.add(buffer)
            else:
                pending_bottom.add(buffer)
    finally:
        redrawing -= 1


def show_history(
    chat_key,
    lines,
    oldest_id=None,
    exhausted=True,
    older=False,
    scroll_top=True,
):
    history_loading.discard(chat_key)
    if oldest_id is not None:
        history_oldest[chat_key] = oldest_id
    if exhausted:
        history_exhausted.add(chat_key)
    buffer = buffers.get(chat_key)
    if not buffer:
        return
    entries = [
        (timestamp, "telegram,no_highlight,no_log", line)
        for timestamp, line in lines
    ]
    if older:
        if entries:
            display_lines.setdefault(chat_key, [])[0:0] = entries
            redraw_chat(chat_key, scroll_top=scroll_top)
        return
    for timestamp, tags, line in entries:
        display_lines.setdefault(chat_key, []).append(
            (timestamp, tags, line)
        )
        weechat.prnt_date_tags(buffer, timestamp, tags, line)


def history_failed(chat_key, message):
    history_loading.discard(chat_key)
    notify("history failed: %s" % message)


def replace_history_view(
    chat_key, lines, oldest_id=None, notice="", scroll_top=False
):
    buffer = buffers.get(chat_key)
    if not buffer:
        return
    entries = [
        (timestamp, "telegram,no_highlight,no_log", line)
        for timestamp, line in lines
    ]
    display_lines[chat_key] = entries
    history_loaded.add(chat_key)
    history_loading.discard(chat_key)
    if oldest_id is not None:
        history_oldest[chat_key] = oldest_id
    else:
        history_oldest.pop(chat_key, None)
    history_exhausted.discard(chat_key)
    pending_scroll.pop(buffer, None)
    redraw_chat(chat_key, scroll_top=scroll_top)
    if notice:
        notify(notice, buffer)


def show_search_results(buffer, chat_key, query, from_target, results):
    title = chats.get(chat_key) or key_label(chat_key)
    terms = []
    if query:
        terms.append('"%s"' % query)
    if from_target:
        label = from_target.strip()
        if label.lower() != "me":
            label = target_label(label)
        terms.append("from %s" % label)
    description = (" for " + " ".join(terms)) if terms else ""
    if not results:
        notify("no messages found%s in %s" % (description, title), buffer)
        return
    notify(
        "search results%s in %s (%d, use /tg goto <id>):"
        % (description, title, len(results)),
        buffer,
    )
    for _timestamp, line in results:
        notify(line, buffer)


def show_user_info(buffer, lines):
    for line in lines:
        notify(line, buffer)


def target_label(value):
    """Label for a lookup target; do not prefix '@' to phone numbers or IDs."""
    value = value.strip()
    lowered = value.lower()
    if value.startswith(("+", "-")) or value.isdigit():
        return value
    if lowered.startswith((
        "http://",
        "https://",
        "t.me/",
        "telegram.me/",
        "telegram.dog/",
        "tg://",
    )):
        return value
    return "@%s" % value


def normalize_username(value):
    value = value.strip()
    lowered = value.lower()
    for prefix in (
        "https://t.me/",
        "http://t.me/",
        "https://telegram.me/",
        "http://telegram.me/",
        "https://telegram.dog/",
        "http://telegram.dog/",
        "t.me/",
        "telegram.me/",
        "telegram.dog/",
    ):
        if lowered.startswith(prefix):
            value = value[len(prefix):]
            break
    value = value.split("/", 1)[0].split("?", 1)[0].strip().lstrip("@")
    return value


def parse_invite_link(value):
    """Return (hash, canonical link) for private invite links, else (None, None)."""
    raw = value.strip()
    if not raw:
        return None, None
    lowered = raw.lower()
    invite_hash = None
    if lowered.startswith("tg://join"):
        query = raw.split("?", 1)[1] if "?" in raw else ""
        for part in query.split("&"):
            key, _, val = part.partition("=")
            if key.lower() == "invite":
                invite_hash = val.strip()
                break
    else:
        rest = raw
        for prefix in ("https://", "http://"):
            if rest.lower().startswith(prefix):
                rest = rest[len(prefix):]
                break
        rest_low = rest.lower()
        for host in ("t.me/", "telegram.me/", "telegram.dog/"):
            if rest_low.startswith(host):
                rest = rest[len(host):]
                break
        rest = rest.split("?", 1)[0].split("#", 1)[0].strip()
        if rest.startswith("+"):
            invite_hash = rest[1:].strip("/")
        elif rest.lower().startswith("joinchat/"):
            invite_hash = rest[len("joinchat/"):].strip("/")
        elif raw.startswith("+"):
            invite_hash = raw[1:].strip("/")
        elif lowered.startswith("joinchat/"):
            invite_hash = raw[len("joinchat/"):].strip("/")
    if not invite_hash:
        return None, None
    return invite_hash, "https://t.me/+%s" % invite_hash


def command_user(arg, buffer=""):
    parts = arg.strip().split()
    target = normalize_username(parts[0]) if parts else ""
    mode = parts[1].lower() if len(parts) > 1 else ""
    if not target or mode not in ("", "photo", "media", "photos"):
        notify("usage: /tg user <@username|+phone|id> [photo|media]", buffer)
        return
    if worker is None or not worker.is_alive():
        notify("not connected (use /tg login or /tg reconnect)", buffer)
        return
    if mode:
        media_dir = os.path.expanduser(
            option("media_dir").strip() or DEFAULTS["media_dir"]
        )
        schedule(
            view_user_media(
                target,
                media_dir,
                buffer,
                all_photos=mode in ("media", "photos"),
            )
        )
    else:
        schedule(lookup_user(target, buffer))


def command_channel(arg, buffer=""):
    target = arg.strip()
    if not target:
        chat_key = buffer_chats.get(buffer)
        if chat_key is None:
            notify(
                "usage: /tg channel <@username|invite-link|id>",
                buffer,
            )
            return
        if worker is None or not worker.is_alive():
            notify("not connected (use /tg login or /tg reconnect)", buffer)
            return
        schedule(lookup_channel_by_id(base_chat_id(chat_key), buffer))
        return
    if worker is None or not worker.is_alive():
        notify("not connected (use /tg login or /tg reconnect)", buffer)
        return
    schedule(lookup_channel(target, buffer))


def command_members(arg, buffer=""):
    target = arg.strip()
    if target:
        if not worker_ready(buffer):
            return
        schedule(list_members_target(target, buffer))
        return
    chat_id = buffer_chat_id(buffer)
    if chat_id is None:
        notify("not in a telegram group/channel buffer", buffer)
        return
    if chat_id > 0:
        notify("not in a group/channel buffer", buffer)
        return
    if not worker_ready(buffer):
        return
    schedule(list_members_current(chat_id, buffer))


def group_settings_chat_id(buffer):
    chat_id = buffer_chat_id(buffer)
    if chat_id is None:
        notify("not in a telegram group/channel buffer", buffer)
        return None
    if chat_id > 0:
        notify("not in a group/channel buffer", buffer)
        return None
    if not worker_ready(buffer):
        return None
    return chat_id


def command_description(arg, buffer=""):
    text = arg.strip()
    if not text:
        notify("usage: /tg description <text|off>", buffer)
        return
    chat_id = group_settings_chat_id(buffer)
    if chat_id is None:
        return
    about = "" if text.lower() in PROFILE_CLEAR_VALUES else text
    schedule(update_channel_description(chat_id, about, buffer))


def command_public(arg, buffer=""):
    raw = arg.strip()
    if not raw:
        notify("usage: /tg public <username|off>", buffer)
        return
    chat_id = group_settings_chat_id(buffer)
    if chat_id is None:
        return
    if raw.lower() in PROFILE_CLEAR_VALUES:
        username = ""
    else:
        if len(raw.split()) != 1:
            notify("invalid username: no spaces allowed", buffer)
            return
        username = normalize_username(raw)
        if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,31}", username):
            notify(
                "invalid username: use a letter followed by letters, "
                "digits or underscores (maximum 32 characters)",
                buffer,
            )
            return
    schedule(update_channel_public(chat_id, username, buffer))


def group_token_is_quoted(token):
    return (
        len(token) >= 2
        and token[0] == token[-1]
        and token[0] in ("'", '"')
    )


def unquote_group_token(token):
    if group_token_is_quoted(token):
        try:
            values = shlex.split(token, posix=True)
            if len(values) == 1:
                return values[0]
        except ValueError:
            pass
        return token[1:-1]
    return token


def group_member_token(token):
    value = unquote_group_token(token).strip()
    return (
        value.startswith(("@", "+"))
        or value.lstrip("-+").isdigit()
    )


def parse_group_args(arg):
    try:
        parts = shlex.split(arg, posix=False)
    except ValueError:
        return None
    if not parts:
        return None
    kind = DEFAULT_GROUP_TYPE
    first = unquote_group_token(parts[0]).strip()
    if not group_token_is_quoted(parts[0]):
        alias = GROUP_TYPE_ALIASES.get(first.lower())
        if alias:
            kind = alias
            parts = parts[1:]
    if not parts:
        return None
    if group_token_is_quoted(parts[0]):
        title_parts = [parts[0]]
        member_parts = parts[1:]
    else:
        split_at = None
        for index in range(1, len(parts)):
            if group_member_token(parts[index]):
                split_at = index
                break
        if split_at is None:
            title_parts = parts
            member_parts = []
        else:
            title_parts = parts[:split_at]
            member_parts = parts[split_at:]
    title = " ".join(
        unquote_group_token(part).strip()
        for part in title_parts
    ).strip()
    if not title:
        return None
    members = [
        unquote_group_token(part).strip()
        for part in member_parts
    ]
    if any(not member for member in members):
        return None
    return kind, title, members


PROFILE_CLEAR_VALUES = ("off", "none", "clear", "remove", "delete", "-")
PROFILE_USAGE = (
    "usage: /tg profile [name <first> [last] | username <name|off> | "
    "bio <text|off> | photo <path|delete> | birthday <YYYY-MM-DD|off> | "
    "channel <@username|id|off>]"
)


def worker_ready(buffer):
    if worker is None or not worker.is_alive():
        notify("not connected (use /tg login or /tg reconnect)", buffer)
        return False
    return True


def parse_profile_name(arg):
    try:
        parts = shlex.split(arg, posix=False)
    except ValueError:
        return None
    parts = [unquote_group_token(part).strip() for part in parts]
    if not parts:
        return None
    first = parts[0]
    if not first or first in ("-",):
        return None
    if len(parts) == 1:
        return first, None
    last = " ".join(parts[1:]).strip()
    if last == "-":
        last = ""
    return first, last


def parse_birthday_arg(value):
    raw = value.strip()
    if raw.lower() in PROFILE_CLEAR_VALUES:
        return True, None
    match = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", raw)
    if match:
        year, month, day = (int(part) for part in match.groups())
        try:
            datetime.date(year, month, day)
        except ValueError:
            return False, None
        return True, Birthday(day=day, month=month, year=year)
    match = re.fullmatch(r"(\d{2})-(\d{2})", raw)
    if match:
        month, day = (int(part) for part in match.groups())
        try:
            datetime.date(2000, month, day)
        except ValueError:
            return False, None
        return True, Birthday(day=day, month=month)
    return False, None


def command_me(arg, buffer=""):
    mode = arg.strip().lower()
    if not mode:
        command_profile("", buffer)
        return
    if mode not in ("photo", "media", "photos"):
        notify("usage: /tg me [photo|media]", buffer)
        return
    if not worker_ready(buffer):
        return
    media_dir = os.path.expanduser(
        option("media_dir").strip() or DEFAULTS["media_dir"]
    )
    schedule(
        view_user_media(
            "me",
            media_dir,
            buffer,
            all_photos=mode in ("media", "photos"),
            label="your profile",
        )
    )


def command_profile(arg, buffer=""):
    raw = arg.strip()
    parts = raw.split(None, 1)
    sub = parts[0].lower() if parts else ""
    rest = parts[1].strip() if len(parts) > 1 else ""
    if not sub or sub in ("show", "view"):
        if rest:
            notify(PROFILE_USAGE, buffer)
            return
        if not worker_ready(buffer):
            return
        schedule(view_own_profile(buffer))
        return
    if sub in ("name", "nick", "nickname"):
        parsed = parse_profile_name(rest)
        if parsed is None:
            notify(
                "usage: /tg name <first-name> [last-name] "
                "(use - to clear the last name)",
                buffer,
            )
            return
        first_name, last_name = parsed
        if len(first_name) > 64 or (
            last_name is not None and len(last_name) > 64
        ):
            notify(
                "name is too long (maximum 64 characters per part)",
                buffer,
            )
            return
        if not worker_ready(buffer):
            return
        schedule(update_own_name(first_name, last_name, buffer))
        return
    if sub == "username":
        if not rest:
            notify("usage: /tg username <name|off>", buffer)
            return
        if rest.lower() in PROFILE_CLEAR_VALUES:
            username = ""
        else:
            if len(rest.split()) != 1:
                notify("invalid username: no spaces allowed", buffer)
                return
            username = normalize_username(rest)
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]{0,31}", username):
                notify(
                    "invalid username: use a letter followed by letters, "
                    "digits or underscores (maximum 32 characters)",
                    buffer,
                )
                return
        if not worker_ready(buffer):
            return
        schedule(update_own_username(username, buffer))
        return
    if sub in ("bio", "about"):
        if not rest:
            notify("usage: /tg bio <text|off>", buffer)
            return
        about = "" if rest.lower() in PROFILE_CLEAR_VALUES else rest
        if len(about) > 70:
            notify("bio is too long (maximum 70 characters)", buffer)
            return
        if not worker_ready(buffer):
            return
        schedule(update_own_bio(about, buffer))
        return
    if sub in ("photo", "picture", "avatar"):
        if not rest:
            notify("usage: /tg photo <path|delete>", buffer)
            return
        if rest.lower() in PROFILE_CLEAR_VALUES:
            if not worker_ready(buffer):
                return
            schedule(delete_own_photo(buffer))
            return
        path = (
            unquote_group_token(rest)
            if group_token_is_quoted(rest)
            else rest
        )
        path = os.path.abspath(os.path.expanduser(path))
        if not os.path.isfile(path):
            notify("file not found: %s" % path, buffer)
            return
        if not worker_ready(buffer):
            return
        schedule(upload_own_photo(path, buffer))
        return
    if sub in ("birthday", "birthdate"):
        if not rest:
            notify("usage: /tg birthday <YYYY-MM-DD|MM-DD|off>", buffer)
            return
        ok, birthday = parse_birthday_arg(rest)
        if not ok:
            notify(
                "invalid birthday: use YYYY-MM-DD, MM-DD or off",
                buffer,
            )
            return
        if not worker_ready(buffer):
            return
        schedule(update_own_birthday(birthday, buffer))
        return
    if sub in ("channel", "personal_channel"):
        if not rest:
            notify("usage: /tg profile channel <@username|id|off>", buffer)
            return
        if rest.lower() in PROFILE_CLEAR_VALUES:
            if not worker_ready(buffer):
                return
            schedule(update_own_personal_channel(None, buffer))
            return
        if len(rest.split()) != 1:
            notify("invalid channel: no spaces allowed", buffer)
            return
        invite_hash, _invite_link = parse_invite_link(rest)
        if invite_hash:
            notify(
                "personal channel must be a public broadcast channel "
                "(use @username or id, not an invite link)",
                buffer,
            )
            return
        target = normalize_username(rest)
        if not target:
            notify("usage: /tg profile channel <@username|id|off>", buffer)
            return
        if not worker_ready(buffer):
            return
        schedule(update_own_personal_channel(target, buffer))
        return
    notify(PROFILE_USAGE, buffer)


def command_group(arg, buffer=""):
    parsed = parse_group_args(arg)
    if parsed is None:
        notify(
            'usage: /tg group [basic|super|forum|channel] '
            '"<title>" [@member...]',
            buffer,
        )
        return
    if worker is None or not worker.is_alive():
        notify("not connected (use /tg login or /tg reconnect)", buffer)
        return
    kind, title, members = parsed
    schedule(create_group(kind, title, members, buffer))


def parse_duration(value):
    raw = value.strip().lower()
    if not raw:
        return None
    if raw.isdigit():
        seconds = int(raw)
    else:
        match = re.fullmatch(r"(\d+)([smhdw])", raw)
        if not match:
            return None
        seconds = int(match.group(1)) * DURATION_UNITS[match.group(2)]
    return seconds if seconds > 0 else None


def format_duration(seconds):
    for unit, label in (
        (604800, "w"),
        (86400, "d"),
        (3600, "h"),
        (60, "m"),
        (1, "s"),
    ):
        if seconds % unit == 0:
            return "%d%s" % (seconds // unit, label)
    return "%ds" % seconds


def buffer_chat_id(buffer):
    key = buffer_chats.get(buffer)
    if key is None:
        return None
    return base_chat_id(key)


def match_topic_ids(chat_id, query):
    raw = query.strip()
    if raw.startswith("#"):
        raw = raw[1:]
    if raw.isdigit():
        return [int(raw)]
    lowered = query.strip().lower()
    topics = main_forum_topics.get(chat_id) or {}
    exact = [
        topic_id for topic_id, title in topics.items()
        if title.lower() == lowered
    ]
    if exact:
        return sorted(exact)
    return sorted(
        topic_id for topic_id, title in topics.items()
        if lowered in title.lower()
    )


def topic_usage(buffer):
    notify(
        "usage: /tg topic create <title> | "
        "rename [topic-id] <title> | delete [topic-id|title]",
        buffer,
    )


def command_topic(arg, buffer=""):
    chat_id = buffer_chat_id(buffer)
    if chat_id is None:
        notify("not in a telegram buffer", buffer)
        return
    if chat_id not in forum_chat_ids:
        notify("current buffer is not a forum group", buffer)
        return
    parts = arg.strip().split(None, 1)
    action = parts[0].lower() if parts else ""
    rest = parts[1].strip() if len(parts) > 1 else ""
    if action not in ("create", "rename", "delete"):
        topic_usage(buffer)
        return
    key = buffer_chats.get(buffer)
    current_topic = key[1] if isinstance(key, tuple) else None
    if action == "create":
        if not rest:
            topic_usage(buffer)
            return
        if worker is None or not worker.is_alive():
            notify("not connected (use /tg login or /tg reconnect)", buffer)
            return
        schedule(create_forum_topic(chat_id, rest, buffer))
        return
    if action == "rename":
        if not rest:
            topic_usage(buffer)
            return
        match = re.match(r"^#?(\d+)\s+(.+)$", rest)
        if match:
            topic_id = int(match.group(1))
            title = match.group(2).strip()
        elif current_topic is not None:
            topic_id = current_topic
            title = rest.strip()
        else:
            notify(
                "usage: /tg topic rename <topic-id> <title> "
                "(or run in a topic buffer)",
                buffer,
            )
            return
        if not title:
            topic_usage(buffer)
            return
        if worker is None or not worker.is_alive():
            notify("not connected (use /tg login or /tg reconnect)", buffer)
            return
        schedule(rename_forum_topic(chat_id, topic_id, title, buffer))
        return
    if rest:
        matches = match_topic_ids(chat_id, rest)
        if not matches:
            notify("no topic matches %r" % rest, buffer)
            return
        if len(matches) > 1:
            notify("ambiguous, use id:", buffer)
            topics = main_forum_topics.get(chat_id) or {}
            for topic_id in matches:
                weechat.prnt(
                    buffer,
                    "  #%d  %s" % (topic_id, topics.get(topic_id, "")),
                )
            return
        topic_id = matches[0]
    else:
        if current_topic is None:
            notify("usage: /tg topic delete <topic-id|title>", buffer)
            return
        topic_id = current_topic
    if topic_id == 1:
        notify("cannot delete the General topic", buffer)
        return
    if worker is None or not worker.is_alive():
        notify("not connected (use /tg login or /tg reconnect)", buffer)
        return
    schedule(delete_forum_topic(chat_id, topic_id, buffer))


ADMIN_USAGE = {
    "kick": "/tg kick <@username|+phone|id>",
    "ban": "/tg ban <@username|+phone|id> [duration]",
    "mute": "/tg mute <@username|+phone|id> [duration]",
    "unban": "/tg unban <@username|+phone|id>",
    "unmute": "/tg unmute <@username|+phone|id>",
}


def command_admin(action, arg, buffer=""):
    chat_id = buffer_chat_id(buffer)
    if chat_id is None:
        notify("not in a telegram group/channel buffer", buffer)
        return
    if chat_id > 0:
        notify("not in a group/channel buffer", buffer)
        return
    parts = arg.split()
    if not parts:
        notify("usage: " + ADMIN_USAGE[action], buffer)
        return
    target = normalize_username(parts[0])
    if not target:
        notify("usage: " + ADMIN_USAGE[action], buffer)
        return
    seconds = None
    if action in ("ban", "mute"):
        if len(parts) > 2:
            notify("usage: " + ADMIN_USAGE[action], buffer)
            return
        if len(parts) == 2:
            seconds = parse_duration(parts[1])
            if seconds is None:
                notify(
                    "invalid duration: %s (use e.g. 30s, 10m, 2h, 7d)"
                    % parts[1],
                    buffer,
                )
                return
    elif len(parts) > 1:
        notify("usage: " + ADMIN_USAGE[action], buffer)
        return
    if worker is None or not worker.is_alive():
        notify("not connected (use /tg login or /tg reconnect)", buffer)
        return
    schedule(admin_action(chat_id, target, action, seconds, buffer))


def command_invite(arg, buffer=""):
    raw = arg.strip()
    parts = raw.split(None, 1)
    action = parts[0].lower() if parts else "show"
    rest = parts[1].strip() if len(parts) > 1 else ""
    usage = "usage: /tg invite [reset|new [title]]"
    if action in ("", "show", "list"):
        if rest:
            notify(usage, buffer)
            return
        mode = "show"
    elif action == "reset":
        if rest:
            notify(usage, buffer)
            return
        mode = "reset"
    elif action == "new":
        mode = "new"
    else:
        notify(usage, buffer)
        return
    chat_id = group_settings_chat_id(buffer)
    if chat_id is None:
        return
    if mode == "show":
        schedule(show_current_invite_links(chat_id, buffer))
    elif mode == "reset":
        schedule(export_private_invite(chat_id, True, "", buffer))
    else:
        schedule(export_private_invite(chat_id, False, rest, buffer))


def command_promote(arg, buffer="", action="promote"):
    chat_id = group_settings_chat_id(buffer)
    if chat_id is None:
        return
    usage = "usage: /tg %s <@username|+phone|id>" % action
    if action == "promote":
        usage += " [rank]"
    parts = arg.strip().split(None, 1)
    if not parts:
        notify(usage, buffer)
        return
    target = normalize_username(parts[0])
    if not target:
        notify(usage, buffer)
        return
    rank = parts[1].strip() if len(parts) > 1 else ""
    if rank and len(rank) > 16:
        notify("rank is too long (maximum 16 characters)", buffer)
        return
    schedule(promote_chat_member(chat_id, target, rank, buffer))


def command_demote(arg, buffer=""):
    chat_id = group_settings_chat_id(buffer)
    if chat_id is None:
        return
    parts = arg.strip().split()
    if len(parts) != 1:
        notify("usage: /tg demote <@username|+phone|id>", buffer)
        return
    target = normalize_username(parts[0])
    if not target:
        notify("usage: /tg demote <@username|+phone|id>", buffer)
        return
    schedule(demote_chat_member(chat_id, target, buffer))


def command_owner(arg, buffer=""):
    chat_id = group_settings_chat_id(buffer)
    if chat_id is None:
        return
    parts = arg.strip().split(None, 1)
    if not parts:
        notify(
            "usage: /tg owner <@username|+phone|id> [password]",
            buffer,
        )
        return
    target = normalize_username(parts[0])
    if not target:
        notify(
            "usage: /tg owner <@username|+phone|id> [password]",
            buffer,
        )
        return
    password = parts[1] if len(parts) > 1 else ""
    schedule(transfer_chat_owner(chat_id, target, password, buffer))


def command_group_photo(arg, buffer=""):
    raw = arg.strip()
    if not raw:
        notify("usage: /tg group_photo <path|delete>", buffer)
        return
    chat_id = group_settings_chat_id(buffer)
    if chat_id is None:
        return
    if raw.lower() in PROFILE_CLEAR_VALUES:
        schedule(update_chat_photo(chat_id, None, buffer))
        return
    path = (
        unquote_group_token(raw)
        if group_token_is_quoted(raw)
        else raw
    )
    path = os.path.abspath(os.path.expanduser(path))
    if not os.path.isfile(path):
        notify("file not found: %s" % path, buffer)
        return
    schedule(update_chat_photo(chat_id, path, buffer))


def command_delete_group(arg, buffer=""):
    query = arg.strip()
    if not query:
        key = buffer_chats.get(buffer)
        if key is None:
            notify("not in a telegram buffer", buffer)
            return
        chat_id = base_chat_id(key)
        if chat_id > 0:
            notify("not in a group/channel buffer", buffer)
            return
        title = chats.get(chat_id) or chats.get(key) or str(chat_id)
        if worker is None or not worker.is_alive():
            notify("not connected (use /tg login or /tg reconnect)", buffer)
            return
        schedule(delete_group_chat(chat_id, title, buffer))
        return
    if chats:
        matches = match_chats(query)
        base_ids = []
        for key in matches:
            base_id = base_chat_id(key)
            if base_id not in base_ids:
                base_ids.append(base_id)
        if len(base_ids) > 1:
            notify("ambiguous, use id:", buffer)
            command_list(query, buffer)
            return
        if base_ids:
            chat_id = base_ids[0]
            title = (
                chats.get(chat_id)
                or chats.get(matches[0])
                or str(chat_id)
            )
            if chat_id > 0:
                notify("not a group/channel: %s" % title, buffer)
                return
            if worker is None or not worker.is_alive():
                notify(
                    "not connected (use /tg login or /tg reconnect)",
                    buffer,
                )
                return
            schedule(delete_group_chat(chat_id, title, buffer))
            return
    if worker is None or not worker.is_alive():
        notify("not connected (use /tg login or /tg reconnect)", buffer)
        return
    target = normalize_username(query)
    if not target:
        notify("usage: /tg delete_group [id|title]", buffer)
        return
    schedule(delete_group_target(target, query, buffer))


def command_delete_mine(arg, buffer=""):
    query = arg.strip()
    if not query:
        key = buffer_chats.get(buffer)
        if key is None:
            notify("not in a telegram buffer", buffer)
            return
        chat_id = base_chat_id(key)
        if chat_id > 0:
            notify("not in a channel/group buffer", buffer)
            return
        title = chats.get(chat_id) or chats.get(key) or str(chat_id)
        if worker is None or not worker.is_alive():
            notify("not connected (use /tg login or /tg reconnect)", buffer)
            return
        schedule(delete_mine_chat(chat_id, title, buffer))
        return
    if chats:
        matches = match_chats(query)
        base_ids = []
        for key in matches:
            base_id = base_chat_id(key)
            if base_id not in base_ids:
                base_ids.append(base_id)
        if len(base_ids) > 1:
            notify("ambiguous, use id:", buffer)
            command_list(query, buffer)
            return
        if base_ids:
            chat_id = base_ids[0]
            title = (
                chats.get(chat_id)
                or chats.get(matches[0])
                or str(chat_id)
            )
            if chat_id > 0:
                notify("not a channel/group: %s" % title, buffer)
                return
            if worker is None or not worker.is_alive():
                notify(
                    "not connected (use /tg login or /tg reconnect)",
                    buffer,
                )
                return
            schedule(delete_mine_chat(chat_id, title, buffer))
            return
    if worker is None or not worker.is_alive():
        notify("not connected (use /tg login or /tg reconnect)", buffer)
        return
    target = normalize_username(query)
    if not target:
        notify("usage: /tg delete_mine [id|title]", buffer)
        return
    schedule(delete_mine_target(target, query, buffer))


def command_join(arg, buffer=""):
    target = arg.strip()
    if not target:
        notify("usage: /tg join <invite-link|@username>", buffer)
        return
    if worker is None or not worker.is_alive():
        notify("not connected (use /tg login or /tg reconnect)", buffer)
        return
    schedule(join_channel(target, buffer))


def open_dm_buffer(user_id, title, message_text=""):
    title = title or str(user_id)
    if user_id not in chats:
        chats[user_id] = title
        chat_order.append(user_id)
    elif not chats.get(user_id):
        chats[user_id] = title
    buffer = ensure_buffer(user_id, chats.get(user_id) or title)
    if buffer:
        weechat.buffer_set(buffer, "display", "1")
    request_history(user_id)
    if message_text and worker is not None and worker.is_alive():
        schedule(send_message(user_id, prepare_message_text(message_text)))


def command_dm(arg, buffer=""):
    parts = arg.strip().split(None, 1)
    if not parts:
        notify(
            "usage: /tg dm <@username|+phone|id> [message]",
            buffer,
        )
        return
    target = normalize_username(parts[0])
    message_text = parts[1].strip() if len(parts) > 1 else ""
    if not target:
        notify(
            "usage: /tg dm <@username|+phone|id> [message]",
            buffer,
        )
        return
    if worker is None or not worker.is_alive():
        notify("not connected (use /tg login or /tg reconnect)", buffer)
        return
    schedule(open_direct_message(target, message_text, buffer))


def command_leave(arg, buffer="", delete_history=False):
    command_name = "leave_delete" if delete_history else "leave"
    query = arg.strip()
    if not query:
        chat_key = buffer_chats.get(buffer)
        if chat_key is None:
            notify("not in a telegram buffer", buffer)
            return
        chat_id = base_chat_id(chat_key)
        title = chats.get(chat_id) or chats.get(chat_key) or str(chat_id)
        if worker is None or not worker.is_alive():
            notify("not connected (use /tg login or /tg reconnect)", buffer)
            return
        schedule(
            leave_chat(chat_id, title, buffer, delete_history=delete_history)
        )
        return

    if chats:
        matches = match_chats(query)
        base_ids = []
        for key in matches:
            base_id = base_chat_id(key)
            if base_id not in base_ids:
                base_ids.append(base_id)
        if len(base_ids) > 1:
            notify("ambiguous, use id:", buffer)
            command_list(query, buffer)
            return
        if base_ids:
            chat_id = base_ids[0]
            title = (
                chats.get(chat_id)
                or chats.get(matches[0])
                or str(chat_id)
            )
            if worker is None or not worker.is_alive():
                notify("not connected (use /tg login or /tg reconnect)", buffer)
                return
            schedule(
                leave_chat(
                    chat_id, title, buffer, delete_history=delete_history
                )
            )
            return

    if worker is None or not worker.is_alive():
        notify("not connected (use /tg login or /tg reconnect)", buffer)
        return
    target = normalize_username(query)
    if not target:
        notify("usage: /tg %s [id|title]" % command_name, buffer)
        return
    schedule(
        leave_target(target, query, buffer, delete_history=delete_history)
    )


def input_cb(data, buffer, input_data):
    chat_key = active_chat_key(buffer)
    text = input_data.strip()
    if chat_key is not None and text:
        schedule(send_message(chat_key, prepare_message_text(text)))
    return weechat.WEECHAT_RC_OK


def close_cb(data, buffer):
    global root_buffer
    if buffer == root_buffer:
        root_buffer = None
        return weechat.WEECHAT_RC_OK
    pending_scroll.pop(buffer, None)
    pending_top.discard(buffer)
    pending_bottom.discard(buffer)
    chat_key = buffer_chats.pop(buffer, None)
    if chat_key is not None:
        buffers.pop(chat_key, None)
        history_loaded.discard(chat_key)
        history_loading.discard(chat_key)
        history_oldest.pop(chat_key, None)
        history_exhausted.discard(chat_key)
        display_lines.pop(chat_key, None)
    return weechat.WEECHAT_RC_OK


def line_message_id(line):
    if not line:
        return None
    match = re.match(r"^\[edited #(\d+)\]", line)
    if match:
        return int(match.group(1))
    match = re.match(r"^#(\d+)\b", line)
    if match:
        return int(match.group(1))
    return None


def oldest_displayed_message_id(chat_key):
    ids = []
    for _timestamp, _tags, line in display_lines.get(chat_key) or []:
        message_id = line_message_id(line)
        if message_id is not None:
            ids.append(message_id)
    return min(ids) if ids else None


def schedule_history(chat_key, before_id=None, older=False, scroll_top=True):
    history_loaded.add(chat_key)
    limit = history_limit()
    if limit <= 0:
        return
    history_loading.add(chat_key)
    schedule(
        load_history(
            chat_key,
            limit,
            before_id=before_id,
            older=older,
            scroll_top=scroll_top,
        )
    )


def request_history(chat_key, scroll_top=False):
    if chat_key in history_loaded:
        return
    if worker is None or not worker.is_alive():
        return
    oldest_id = oldest_displayed_message_id(chat_key)
    if oldest_id is not None:
        schedule_history(
            chat_key,
            before_id=oldest_id,
            older=True,
            scroll_top=scroll_top,
        )
    else:
        schedule_history(chat_key)


def request_older(chat_key):
    if worker is None or not worker.is_alive():
        return
    if chat_key in history_loading or chat_key in history_exhausted:
        return
    if chat_key not in history_loaded:
        oldest_id = oldest_displayed_message_id(chat_key)
        if oldest_id is not None:
            schedule_history(
                chat_key,
                before_id=oldest_id,
                older=True,
                scroll_top=True,
            )
        else:
            request_history(chat_key)
        return
    oldest_id = history_oldest.get(chat_key)
    if oldest_id is None:
        return
    schedule_history(
        chat_key,
        before_id=oldest_id,
        older=True,
        scroll_top=True,
    )


def scroll_is_up(command):
    parts = command.strip().split()
    if len(parts) < 2 or parts[0] != "/window":
        return False
    if parts[1] in ("page_up", "scroll_up", "scroll_top"):
        return True
    if parts[1] != "scroll":
        return False
    rest = parts[2:]
    if len(rest) >= 2 and rest[0] == "-window":
        rest = rest[2:]
    return bool(rest) and rest[0].startswith("-")


def scroll_command_cb(data, buffer, command):
    if redrawing:
        return weechat.WEECHAT_RC_OK
    if not scroll_is_up(command):
        pending_scroll.pop(buffer, None)
        return weechat.WEECHAT_RC_OK
    chat_key = active_chat_key(buffer)
    if chat_key is not None:
        pending_scroll[buffer] = 5
    return weechat.WEECHAT_RC_OK


def scroll_down_command_cb(data, buffer, command):
    if not redrawing:
        pending_scroll.pop(buffer, None)
    return weechat.WEECHAT_RC_OK


def apply_pending_top():
    global redrawing
    for pending, command_name in (
        (pending_top, "/window scroll_top"),
        (pending_bottom, "/window scroll_bottom"),
    ):
        for buffer in list(pending):
            pending.discard(buffer)
            chat_key = active_chat_key(buffer)
            if chat_key is None:
                continue
            window = weechat.window_search_with_buffer(buffer)
            if not window:
                continue
            redrawing += 1
            try:
                number = weechat.window_get_integer(window, "number")
                command = command_name
                if number:
                    command += " -window %d" % number
                weechat.command(buffer, command)
            finally:
                redrawing -= 1


def timer_cb(data, remaining):
    global last_buffer
    # Deferred scrolls from the previous tick: the buffer has now been drawn
    # once since it was re-rendered, so scroll_top takes effect.
    apply_pending_top()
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
        chat_key = active_chat_key(current)
        if chat_key is not None:
            if isinstance(chat_key, tuple):
                request_history(chat_key)
            mark_read(chat_key)

    for buffer, checks in list(pending_scroll.items()):
        pending_scroll.pop(buffer, None)
        if redrawing or buffer in pending_top or buffer in pending_bottom:
            continue
        chat_key = active_chat_key(buffer)
        if chat_key is None:
            continue
        window = weechat.window_search_with_buffer(buffer)
        if not window:
            continue
        if weechat.window_get_integer(window, "first_line_displayed"):
            request_older(chat_key)
        elif checks > 1:
            pending_scroll[buffer] = checks - 1
    return weechat.WEECHAT_RC_OK


def command_list(arg, buffer=""):
    if not chats:
        notify("no chats loaded (logged in? try /tg login)", buffer)
        return
    query = arg.strip().lower()
    count = 0
    for key in chat_order:
        title = chats.get(key, key_label(key))
        display_id = key_label(key)
        if query and query != display_id.lower() and query not in title.lower():
            continue
        if isinstance(key, tuple):
            topic = (main_forum_topics.get(key[0]) or {}).get(key[1], title)
            weechat.prnt(buffer, "  %16s    %s" % (display_id, topic))
        else:
            weechat.prnt(buffer, "  %16d  %s" % (key, title))
        count += 1
    if not count:
        notify("no match", buffer)


def match_chats(query):
    query = query.strip()
    lowered = query.lower()
    for key in chat_order:
        if key_label(key).lower() == lowered:
            return [key]
    exact = [
        key for key in chat_order
        if chats.get(key, "").lower() == lowered
    ]
    if exact:
        return exact
    return [
        key for key in chat_order
        if lowered in chats.get(key, "").lower()
    ]


def command_open(arg, buffer=""):
    query = arg.strip()
    if not query:
        notify("usage: /tg open <id|title>", buffer)
        return
    if not chats:
        notify("no chats loaded (logged in? try /tg login)", buffer)
        return

    matches = match_chats(query)
    if not matches:
        notify("no chat matches %r" % query, buffer)
        return
    if len(matches) > 1:
        notify("ambiguous, use id:", buffer)
        command_list(query, buffer)
        return

    chat_key = matches[0]
    base_id = base_chat_id(chat_key)
    is_forum_parent = (
        not isinstance(chat_key, tuple) and chat_key in forum_chat_ids
    )
    if isinstance(chat_key, tuple):
        ensure_buffer(base_id, chats.get(base_id))
        ensure_topic_buffers(base_id)
    weechat.buffer_set(
        ensure_buffer(chat_key, chats.get(chat_key)), "display", "1"
    )
    if is_forum_parent:
        ensure_topic_buffers(chat_key)
        if worker is not None and worker.is_alive() and (
            chat_key not in main_topics_loaded
        ):
            schedule(load_forum_topics(chat_key))
        return
    if (
        isinstance(chat_key, tuple)
        and worker is not None
        and worker.is_alive()
        and base_id not in main_topics_loaded
    ):
        schedule(load_forum_topics(base_id))
    request_history(chat_key)


def parse_search_args(arg):
    raw = arg.strip()
    if not raw:
        return None
    parts = raw.split(None, 1)
    keyword = parts[0].lower()
    if keyword in ("from", "by", "user"):
        rest = parts[1].strip() if len(parts) > 1 else ""
        if not rest:
            return None
        target_parts = rest.split(None, 1)
        target = target_parts[0].strip()
        query = target_parts[1].strip() if len(target_parts) > 1 else ""
        if not target:
            return None
        return query, target
    return raw, ""


def parse_day_arg(value):
    raw = value.strip().lower()
    if not raw:
        return None
    today = datetime.date.today()
    if raw == "today":
        return today
    if raw == "yesterday":
        return today - datetime.timedelta(days=1)
    match = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", raw)
    if not match:
        return None
    year, month, day = (int(part) for part in match.groups())
    try:
        return datetime.date(year, month, day)
    except ValueError:
        return None


def command_search(arg, buffer=""):
    chat_key = active_chat_key(buffer)
    if chat_key is None:
        notify("not in a telegram buffer", buffer)
        return
    parsed = parse_search_args(arg)
    if parsed is None or (not parsed[0] and not parsed[1]):
        notify(
            "usage: /tg search [from <@username|+phone|id|me>] [text]",
            buffer,
        )
        return
    if not worker_ready(buffer):
        return
    query, from_target = parsed
    schedule(search_messages(chat_key, query, from_target, buffer))


def command_date(arg, buffer=""):
    chat_key = active_chat_key(buffer)
    if chat_key is None:
        notify("not in a telegram buffer", buffer)
        return
    day = parse_day_arg(arg)
    if day is None:
        notify("usage: /tg date <YYYY-MM-DD|today|yesterday>", buffer)
        return
    if not worker_ready(buffer):
        return
    schedule(load_day(chat_key, day, buffer))


def command_jump(arg, buffer=""):
    chat_key = active_chat_key(buffer)
    if chat_key is None:
        notify("not in a telegram buffer", buffer)
        return
    raw = arg.strip()
    message_id = parse_message_id(raw)
    day = parse_day_arg(raw) if message_id is None else None
    if message_id is None and day is None:
        notify(
            "usage: /tg goto <message-id|YYYY-MM-DD|today|yesterday>",
            buffer,
        )
        return
    if not worker_ready(buffer):
        return
    if message_id is not None:
        schedule(load_message_context(chat_key, message_id, buffer))
    else:
        schedule(load_day(chat_key, day, buffer))


def command_reply(arg, buffer):
    chat_key = active_chat_key(buffer)
    if chat_key is None:
        notify("not in a telegram buffer", buffer)
        return
    raw_id, _, text = arg.partition(" ")
    message_id = parse_message_id(raw_id)
    if message_id is None or not text.strip():
        notify("usage: /tg reply <message id> <text>", buffer)
        return
    schedule(
        send_message(
            chat_key, prepare_message_text(text.strip()), reply_to=message_id
        )
    )


def completion_chats_cb(data, completion_item, buffer, completion):
    get_string = getattr(weechat, "completion_get_string", None)
    base_word = ""
    if get_string is not None:
        base_word = get_string(completion, "base_word") or ""
    if base_word and (base_word.startswith("-") or base_word.isdigit()):
        seen_ids = set()
        for chat_key in chats:
            label = key_label(chat_key)
            if label in seen_ids:
                continue
            seen_ids.add(label)
            completion_add(completion, label)
        return weechat.WEECHAT_RC_OK
    seen_titles = set()
    for title in chats.values():
        title = str(title or "").strip()
        if not title or title in seen_titles:
            continue
        seen_titles.add(title)
        completion_add(completion, title)
    return weechat.WEECHAT_RC_OK


def completion_add(completion, word):
    word = str(word or "").strip()
    if word:
        weechat.completion_list_add(
            completion, word, 0, weechat.WEECHAT_LIST_POS_SORT
        )


def mention_replacement(user_id, name="", username=""):
    username = str(username or "").strip().lstrip("@")
    if username:
        return "@" + username
    label = str(name or user_id).strip()
    label = label.replace("\n", " ").replace("[", "(").replace("]", ")")
    if not label:
        label = str(user_id)
    if not label.startswith("@"):
        label = "@" + label
    return "[%s](tg://user?id=%d)" % (label, user_id)


def prepare_message_text(text):
    """Replace completed @display/@id aliases with Telegram mentions."""
    if not text or "@" not in text:
        return text
    aliases = {}
    known_usernames = {
        str(name).strip().lstrip("@")
        for name in completion_usernames
        if str(name).strip().lstrip("@")
    }
    for _uid, (_name, username) in completion_mentions.items():
        username = str(username or "").strip().lstrip("@")
        if username:
            known_usernames.add(username)
    for value in completion_user_ids:
        try:
            uid = int(value)
        except (TypeError, ValueError):
            continue
        if uid <= 0:
            continue
        name, username = completion_mentions.get(uid, ("", ""))
        aliases.setdefault(
            str(uid), mention_replacement(uid, name, username)
        )
    for uid, (name, username) in completion_mentions.items():
        try:
            uid = int(uid)
        except (TypeError, ValueError):
            continue
        if uid <= 0:
            continue
        replacement = mention_replacement(uid, name, username)
        aliases.setdefault(str(uid), replacement)
        display = str(name or "").strip()
        if not display or display == str(uid):
            continue
        if display in known_usernames:
            continue
        aliases.setdefault(display, replacement)
    if not aliases:
        return text
    keys = sorted(aliases, key=len, reverse=True)
    pattern = re.compile(
        r"(?<![\w@])@("
        + "|".join(re.escape(key) for key in keys)
        + r")(?!\w)"
    )
    return pattern.sub(lambda match: aliases[match.group(1)], text)


def completion_mentions_cb(data, completion_item, buffer, completion):
    if active_chat_key(buffer) is None:
        return weechat.WEECHAT_RC_OK
    get_string = getattr(weechat, "completion_get_string", None)
    if get_string is not None:
        base_word = get_string(completion, "base_word") or ""
        if not base_word.startswith("@"):
            return weechat.WEECHAT_RC_OK
    seen = set()

    def add_mention(word):
        word = str(word or "").strip()
        if not word or word in seen:
            return
        seen.add(word)
        completion_add(completion, word)

    for name in sorted(completion_usernames):
        add_mention("@" + str(name))
    for value in sorted(completion_user_ids):
        try:
            uid = int(value)
        except (TypeError, ValueError):
            continue
        if uid > 0:
            add_mention("@%d" % uid)
    for uid, (name, username) in sorted(completion_mentions.items()):
        username = str(username or "").strip().lstrip("@")
        if username:
            add_mention("@" + username)
        display = str(name or "").strip()
        if display:
            add_mention("@" + display)
        add_mention("@%d" % int(uid))
    return weechat.WEECHAT_RC_OK


def completion_chat_ids():
    ids = set()
    for key in list(chats) + list(chat_order):
        ids.add(base_chat_id(key))
    return ids


def completion_add_ids(completion, values):
    numbers = set()
    for value in values:
        try:
            number = int(value)
        except (TypeError, ValueError):
            continue
        numbers.add(number)
    for number in sorted(numbers):
        completion_add(completion, number)


def completion_add_usernames(completion):
    for name in sorted(completion_usernames):
        completion_add(completion, name)
        completion_add(completion, "@" + name)


def completion_add_links(completion):
    for link in sorted(completion_links):
        completion_add(completion, link)


def completion_messages_cb(data, completion_item, buffer, completion):
    chat_key = active_chat_key(buffer)
    if chat_key is None:
        return weechat.WEECHAT_RC_OK
    seen = set()
    for entry in display_lines.get(chat_key) or []:
        line = entry[2] if len(entry) > 2 else ""
        for match in re.finditer(r"#(\d+)\b", line):
            message_id = int(match.group(1))
            if message_id in seen:
                continue
            seen.add(message_id)
            completion_add(completion, message_id)
            completion_add(completion, "#%d" % message_id)
    return weechat.WEECHAT_RC_OK


def completion_user_targets_cb(data, completion_item, buffer, completion):
    completion_add_usernames(completion)
    for phone in sorted(completion_phones):
        completion_add(completion, phone)
    ids = completion_chat_ids()
    ids.update(completion_user_ids)
    completion_add_ids(completion, ids)
    return weechat.WEECHAT_RC_OK


def completion_channel_targets_cb(data, completion_item, buffer, completion):
    completion_add_usernames(completion)
    completion_add_links(completion)
    completion_add_ids(completion, completion_chat_ids())
    return weechat.WEECHAT_RC_OK


def completion_join_targets_cb(data, completion_item, buffer, completion):
    completion_add_usernames(completion)
    completion_add_links(completion)
    return weechat.WEECHAT_RC_OK


def completion_dm_targets_cb(data, completion_item, buffer, completion):
    completion_add_usernames(completion)
    for phone in sorted(completion_phones):
        completion_add(completion, phone)
    ids = set(completion_user_ids)
    ids.update(
        chat_id for chat_id in completion_chat_ids() if chat_id > 0
    )
    completion_add_ids(completion, ids)
    return weechat.WEECHAT_RC_OK


def completion_group_title_cb(data, completion_item, buffer, completion):
    return weechat.WEECHAT_RC_OK


def completion_topics_cb(data, completion_item, buffer, completion):
    chat_id = buffer_chat_id(buffer)
    if chat_id is None:
        return weechat.WEECHAT_RC_OK
    for topic_id, title in (
        main_forum_topics.get(chat_id) or {}
    ).items():
        completion_add(completion, topic_id)
        completion_add(completion, "#%d" % topic_id)
        completion_add(completion, title)
    return weechat.WEECHAT_RC_OK


def command_delete(arg, buffer):
    chat_key = active_chat_key(buffer)
    if chat_key is None:
        notify("not in a telegram buffer", buffer)
        return
    message_id = parse_message_id(arg)
    if message_id is None:
        notify("usage: /tg delete <message id>", buffer)
        return
    schedule(delete_message(chat_key, message_id))


def command_file(arg, buffer):
    chat_key = active_chat_key(buffer)
    if chat_key is None:
        notify("not in a telegram buffer", buffer)
        return
    if not arg:
        notify("usage: /tg file <local file>", buffer)
        return
    path = os.path.expanduser(arg)
    if not os.path.isfile(path):
        notify("no such file: %s" % path, buffer)
        return
    schedule(send_file(chat_key, path))


def command_view(arg, buffer, launch=True):
    chat_key = active_chat_key(buffer)
    if chat_key is None:
        notify("not in a telegram buffer", buffer)
        return
    message_id = parse_message_id(arg)
    if message_id is None:
        notify("usage: /tg view <message id>", buffer)
        return
    media_dir = os.path.expanduser(
        option("media_dir").strip() or DEFAULTS["media_dir"]
    )
    schedule(download_attachment(chat_key, message_id, media_dir, launch))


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
    elif sub == "user":
        command_user(arg, buffer)
    elif sub in ("channel", "info"):
        command_channel(arg, buffer)
    elif sub == "members":
        command_members(arg, buffer)
    elif sub in ("description", "desc"):
        command_description(arg, buffer)
    elif sub in ("public", "public_link"):
        command_public(arg, buffer)
    elif sub == "me":
        command_me(arg, buffer)
    elif sub == "profile":
        command_profile(arg, buffer)
    elif sub in ("name", "username", "bio", "photo", "birthday"):
        command_profile((sub + (" " + arg if arg else "")).strip(), buffer)
    elif sub == "group":
        command_group(arg, buffer)
    elif sub == "topic":
        command_topic(arg, buffer)
    elif sub == "join":
        command_join(arg, buffer)
    elif sub == "dm":
        command_dm(arg, buffer)
    elif sub == "leave":
        command_leave(arg, buffer)
    elif sub == "leave_delete":
        command_leave(arg, buffer, delete_history=True)
    elif sub in ("delete_group", "group_delete"):
        command_delete_group(arg, buffer)
    elif sub == "delete_mine":
        command_delete_mine(arg, buffer)
    elif sub in ("kick", "ban", "mute", "unban", "unmute"):
        command_admin(sub, arg, buffer)
    elif sub in ("promote", "admin", "mod"):
        command_promote(arg, buffer)
    elif sub == "demote":
        command_demote(arg, buffer)
    elif sub in ("owner", "transfer_owner"):
        command_owner(arg, buffer)
    elif sub == "invite":
        command_invite(arg, buffer)
    elif sub in ("group_photo", "groupphoto", "chat_photo"):
        command_group_photo(arg, buffer)
    elif sub in ("search", "find"):
        command_search(arg, buffer)
    elif sub == "date":
        command_date(arg, buffer)
    elif sub in ("goto", "jump"):
        command_jump(arg, buffer)
    elif sub == "reply":
        command_reply(arg, buffer)
    elif sub == "delete":
        if arg.strip().lower() == "all":
            command_delete_mine("", buffer)
        else:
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
        "Telegram chat titles (ids when typing a number)",
        "completion_chats_cb",
        "",
    )
    for name, description, callback in (
        (
            "telegram_messages",
            "Telegram message ids in current buffer",
            "completion_messages_cb",
        ),
        (
            "telegram_user_targets",
            "Telegram usernames, phones and user ids",
            "completion_user_targets_cb",
        ),
        (
            "telegram_channel_targets",
            "Telegram channel usernames, links and ids",
            "completion_channel_targets_cb",
        ),
        (
            "telegram_join_targets",
            "Telegram invite links and usernames",
            "completion_join_targets_cb",
        ),
        (
            "telegram_dm_targets",
            "Telegram usernames, phones and user ids",
            "completion_dm_targets_cb",
        ),
        (
            "telegram_group_title",
            "Telegram group title (no completion)",
            "completion_group_title_cb",
        ),
        (
            "telegram_topics",
            "Telegram topics in current forum",
            "completion_topics_cb",
        ),
        (
            "telegram_mentions",
            "Telegram users to mention in current chat",
            "completion_mentions_cb",
        ),
    ):
        weechat.hook_completion(name, description, callback, "")
    weechat.hook_command(
        "tg",
        "Telegram user client (Telethon)",
        COMMAND_USAGE,
        "login: request login code (phone as argument, or plugin option phone)\n"
        "code: submit login code; password: submit 2FA password\n"
        "list: list chats (optional filter); open: open chat buffer (loads history)\n"
        "user: look up a user by @username, phone number or user id\n"
        "  (usernames, bio, common groups, flags, location/country)\n"
        "  add photo to open the current profile photo, or media for all profile photos\n"
        "me: show your own profile; add photo or media to download your profile photos\n"
        "profile: view or change your profile: name <first> [last] (use - to clear\n"
        "  last name), username <name|off>, bio <text|off>, photo <path|delete>,\n"
        "  birthday <YYYY-MM-DD|off>, channel <@username|id|off> (personal channel\n"
        "  shown on your profile); shortcuts: name, username, bio, photo, birthday\n"
        "channel: show channel/group info (description, invite links, members, flags)\n"
        "  by @username, public link, private invite link, or chat id\n"
        "  without argument, show info for the current channel/group buffer\n"
        "members: list all members of current group/channel or target\n"
        "  shows name, usernames, id, phone, and role/flags (owner/admin/bot/etc)\n"
        "  usage: /tg members [@username|invite-link|id]\n"
        "description: set or clear current group/channel description\n"
        "  requires admin or owner rights; usage: /tg description <text|off>\n"
        "public: set or clear public username/link for current supergroup/channel\n"
        "  requires admin or owner rights; usage: /tg public <username|off>\n"
        "group_photo: upload or remove current group/channel profile photo\n"
        "  usage: /tg group_photo <path|delete>; requires admin/owner rights\n"
        "invite: show invite links, replace primary private link, or add a link\n"
        "  usage: /tg invite [reset|new [title]]\n"
        "promote: make a member admin/moderator in current group/channel\n"
        "  aliases: admin, mod; usage: /tg promote <user> [rank]\n"
        "demote: remove admin rights from a member; usage: /tg demote <user>\n"
        "owner: transfer supergroup/channel ownership to a member (owner only)\n"
        "  2FA must be enabled; usage: /tg owner <user> <password>\n"
        "group: create group/channel: basic, super (default), forum, channel\n"
        "  quote titles with spaces; members are optional (@username/phone/id)\n"
        "  usage: /tg group [basic|super|forum|channel] \"<title>\" [@member...]\n"
        "topic: manage topics in a forum group\n"
        "  create <title>; rename [topic-id] <new title>; delete [topic-id|title]\n"
        "  rename without id renames the current topic buffer; delete defaults to it\n"
        "join: join a channel/group by private invite link or @username\n"
        "dm: open a private chat by @username, phone number or user id\n"
        "  optional text sends a message after opening\n"
        "leave: leave channel/group or remove DM (current buffer or id/title)\n"
        "leave_delete: leave and delete conversation history (current or id/title)\n"
        "delete_group: delete group/channel for everyone (owner only; id/title)\n"
        "delete_mine: delete all messages you sent in a supergroup/forum\n"
        "  optional id/title, or no arg for current buffer; /tg delete all is a\n"
        "  shortcut for current buffer; works without admin rights; in a broadcast\n"
        "  channel deletes all channel posts (admin required); basic groups are\n"
        "  not supported\n"
        "kick: remove a member from current group/channel\n"
        "ban: ban a member; mute: restrict sending; optional duration (30s/10m/2h/7d)\n"
        "  default is permanent; unban/unmute clear restrictions\n"
        "  admin commands act on current group/channel/forum buffer\n"
        "search: search messages in current chat/topic by text\n"
        "  usage: /tg search [from <@username|+phone|id|me>] [text]\n"
        "  omit text to list all messages from a user; find is an alias\n"
        "date: move current chat/topic buffer to messages on a local day\n"
        "  usage: /tg date <YYYY-MM-DD|today|yesterday>\n"
        "goto: move current buffer to a message or day (aliases: jump)\n"
        "  usage: /tg goto <message-id|YYYY-MM-DD|today|yesterday>\n"
        "  Page Up continues loading older messages from the new position\n"
        "reply: reply to message #id in current chat buffer\n"
        "delete: delete message #id for everyone (needs permission in groups)\n"
        "file: send local file (images as photos, other files as documents)\n"
        "view: download attachment of message #id and open it; get/download: save only\n"
        "  downloads use plugin option plugins.var.python.telegram.media_dir\n"
        "  previously downloaded attachments are reused\n"
        "read receipts: sent messages show [read up to #id] when the other side reads them\n"
        "history: Page Up at the top of a chat/topic buffer loads older messages\n"
        "status: show connection status; reconnect: disconnect and reconnect",
        "login || code || password || list %(telegram_chats) || "
        "open %(telegram_chats) || "
        "user %(telegram_user_targets) photo|media || "
        "me photo|media || "
        "profile photo %(filename) || "
        "profile channel %(telegram_channel_targets) || "
        "profile name|username|bio|birthday|photo|channel %- || "
        "name %- || username %- || bio %- || "
        "photo %(filename) || birthday %- || "
        "channel %(telegram_channel_targets) || "
        "info %(telegram_channel_targets) || "
        "members %(telegram_channel_targets) || "
        "description %- || desc %- || public %- || public_link %- || "
        "group_photo delete || group_photo %(filename) || "
        "invite reset || invite new %- || "
        "promote %(telegram_user_targets) %- || "
        "admin %(telegram_user_targets) %- || "
        "mod %(telegram_user_targets) %- || "
        "demote %(telegram_user_targets) || "
        "owner %(telegram_user_targets) %- || "
        "transfer_owner %(telegram_user_targets) %- || "
        "group basic|super|forum|channel %(telegram_group_title) "
        "%(telegram_user_targets)|%* || "
        "topic create|rename|delete %(telegram_topics) %- || "
        "join %(telegram_join_targets) || "
        "dm %(telegram_dm_targets) %- || "
        "leave %(telegram_chats) || leave_delete %(telegram_chats) || "
        "delete_group %(telegram_chats) || "
        "delete_mine %(telegram_chats) || "
        "delete all || "
        "kick %(telegram_user_targets) || "
        "ban %(telegram_user_targets) %- || "
        "mute %(telegram_user_targets) %- || "
        "unban %(telegram_user_targets) || "
        "unmute %(telegram_user_targets) || "
        "search from %(telegram_user_targets) %- || search %- || "
        "find from %(telegram_user_targets) %- || find %- || "
        "date %- || goto %(telegram_messages) || "
        "goto %- || jump %(telegram_messages) || jump %- || "
        "reply %(telegram_messages) %- || delete %(telegram_messages) %- || "
        "file %(filename) %- || view %(telegram_messages) %- || "
        "get %(telegram_messages) %- || download %(telegram_messages) %- || "
        "status || reconnect",
        "command_cb",
        "",
    )
    for pattern in (
        "/window page_up*",
        "/window scroll_up*",
        "/window scroll_top*",
        "/window scroll *",
    ):
        weechat.hook_command_run(pattern, "scroll_command_cb", "")
    for pattern in (
        "/window page_down*",
        "/window scroll_down*",
        "/window scroll_bottom*",
    ):
        weechat.hook_command_run(pattern, "scroll_down_command_cb", "")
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
