# weechat_telegram

Minimal Telegram user client for [WeeChat](https://weechat.org/) using
[Telethon](https://docs.telethon.dev/).

![WeeChat Telegram screenshot](weechat_telegram.png)

## Dependencies

- [WeeChat](https://weechat.org/download/) with the Python plugin
- Telethon

On Debian/Ubuntu:

```bash
sudo apt install weechat weechat-python python3-telethon
```

## Install

Get API credentials from [my.telegram.org](https://my.telegram.org/apps),
then clone the script:

```bash
git clone https://github.com/emp1r3/weechat_telegram.git
mkdir -p ~/.local/share/weechat/python
```

For **manual loading**, link it into the Python script directory:

```bash
ln -sfn "$PWD/weechat_telegram/telegram.py" ~/.local/share/weechat/python/telegram.py
```

Then load it in WeeChat with:

```text
/script load telegram.py
```

To **load automatically on WeeChat startup** instead, link it into `autoload`:

```bash
mkdir -p ~/.local/share/weechat/python/autoload
ln -sfn "$PWD/weechat_telegram/telegram.py" ~/.local/share/weechat/python/autoload/telegram.py
```

Use either the manual link or the autoload link. Unload or reload with
`/script unload telegram` and `/script reload telegram`.

## Configure

```text
/set plugins.var.python.telegram.api_id <api-id>
/set plugins.var.python.telegram.api_hash <api-hash>
/set plugins.var.python.telegram.phone +<phone>   # optional
/set plugins.var.python.telegram.media_dir ~/Downloads/telegram   # optional
```

`/tg view` and `/tg get` save attachments to `media_dir`
(default: `~/.local/share/weechat/telegram-media`).

## Login

```text
/tg login +<phone>
/tg code <code>
/tg password <2fa-password>   # only if requested
```

Or set the `phone` option above and use `/tg login` without an argument.

## Usage

```text
/tg list [filter]
/tg open <id|title>
/tg user <@username|+phone|id> [photo|media]
/tg channel|info [@username|invite-link|id]
/tg join <invite-link|@username>
/tg dm <@username|+phone|id> [message]
/tg leave [id|title]
/tg leave_delete [id|title]
/tg reply <message-id> <text>
/tg delete <message-id>
/tg file <local-file>
/tg view <message-id>
/tg status
/tg reconnect
```

Type in a Telegram buffer to send a message. Press Page Up at the top of a
chat or topic buffer to load older messages; the `history` plugin option sets
the page size (default 20). `/tg file` sends images as photos
and all other files as documents. `/tg user <@username|+phone|id>` looks up a
user's profile, all usernames, groups in common, and available location/country
data. Users without a public username can be looked up by phone number or
numeric user id. Add `photo` to download and open the current profile photo, or
`media` to download and open all profile photos (saved under `media_dir`).
Senders without a public username are shown in messages as `Name (id: 123)` so
their numeric id can be copied for `/tg user <id>`.

`/tg channel|info <@username|invite-link|id>` shows channel or group
information including description, usernames, invite links, member count and
flags; without a target it shows info for the current channel/group buffer.
`/tg join <invite-link|@username>` joins a channel or group and refreshes
`/tg list`. `/tg dm <@username|+phone|id>` opens a private chat buffer with a
user (loading recent history); add a message to send it immediately.
`/tg leave [id|title]` leaves the channel/group of the current buffer (or
removes the current DM), or the loaded chat/target given as argument.
`/tg leave_delete [id|title]` also deletes the conversation history of the
channel/group being left.

Forum groups have a parent group buffer plus separate buffers for each topic
below it. The parent buffer is not a message target. Topic ids in `/tg list` and
completion look like `<group-id>/<topic-id>` or `Group / Topic`. Open them with
`/tg open <group-id>/<topic-id>` or `/tg open Group / Topic` or all of them with
`/tg open Group`.

Tab completion is available for `/tg` arguments: chat titles/ids for `open`,
`leave`, `leave_delete` and `list`; message ids in the current chat/topic buffer
for `reply`, `delete`, `view`, `get` and `download`; usernames, phone numbers,
user ids, chat ids and links for `user`, `dm`, `channel`/`info` and `join`; and
local file paths for `file`. Message ids complete with or without the leading
`#`, and usernames with or without the leading `@`.

## Links

- [WeeChat documentation](https://weechat.org/doc/)
- [Telethon documentation](https://docs.telethon.dev/)
- [Telegram API credentials](https://my.telegram.org/apps)
