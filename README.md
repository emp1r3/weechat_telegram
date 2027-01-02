<p align="center">
  <img src="logo.png" alt="weechat_telegram logo" width="200">
</p>

# weechat_telegram

Official group chat: [https://t.me/weechat_telegram](https://t.me/weechat_telegram)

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
(default: `~/.local/share/weechat/telegram-media`). Existing downloads are
reused on later calls.

## Login

```text
/tg login +<phone>
/tg code <code>
/tg password <2fa-password>   # only if requested
```

Or set the `phone` option above and use `/tg login` without an argument.

## Chats

```text
/tg list [filter]
/tg open <id|title>
```

`/tg list` lists chats and forum topics. Without `[filter]` it shows every
loaded chat; with `[filter]` it shows only chats whose title contains the
filter text or whose id matches it exactly.

`/tg open` opens a chat by its numeric `id` or its `title`. A title can be part
of the chat name (for example `/tg open Alice`); exact matches are preferred.
Forum topics use ids like `<group-id>/<topic-id>`. If several chats match, the
matching ids are shown so you can open the right one.

Press Tab after `/tg list` or `/tg open` to complete chat titles. Type a
numeric id prefix to complete chat ids instead.

## Buflist names

Long chat and topic names can make the WeeChat buflist too wide. Truncate them
in WeeChat with:

```text
/set buflist.format.name "${cutscr:+20,…,${name}}"
```

This limits names to 20 screen columns, including `…` when cut; change `20` to
another width if needed. The full title remains visible in the buffer title bar
and in `/tg list`.

## Usage

```text
/tg list [filter]
/tg open <id|title>
/tg user <@username|+phone|id> [photo|media]
/tg me [photo|media]
/tg profile [name <first> [last] | username <name|off> | bio <text|off> |
            photo <path|delete> | birthday <YYYY-MM-DD|off> |
            channel <@username|id|off>]
/tg name <first-name> [last-name]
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
```

Type in a Telegram buffer to send a message. Press Page Up at the top of a
chat or topic buffer to load older messages; the `history` plugin option sets
the page size (default 20). `/tg file` sends images as photos
and all other files as documents. `/tg user <@username|+phone|id>` looks up a
user's profile, all usernames, groups in common, personal channel (when set),
and available location/country data. Users without a public username can be
looked up by phone number or numeric user id. Add `photo` to download and open
the current profile photo, or `media` to download and open all profile photos
(saved under `media_dir`). Senders without a public username are shown in
messages as `Name (id: 123)` so their numeric id can be copied for
`/tg user <id>`.

`/tg me` shows your own profile (same detailed fields as `/tg user`, including
your usernames, bio, birthday, personal channel and profile photo status).
`/tg me photo` or `/tg me media` downloads your current or all profile photos.

Your profile can be changed from WeeChat with these commands (the shortcuts
are equivalent to `/tg profile ...`):

- `/tg profile name <first-name> [last-name]` changes your display name.
  Quote names containing spaces; omit the last name to keep it, or use `-`
  to clear the last name.
- `/tg profile username <name|off>` changes or removes your username.
- `/tg profile bio <text|off>` changes or clears your bio.
- `/tg profile photo <path|delete>` uploads a new profile photo from a local
  image file or deletes the current one.
- `/tg profile birthday <YYYY-MM-DD|MM-DD|off>` sets or clears your birthday.
- `/tg profile channel <@username|id|off>` sets the broadcast channel shown on
  your Telegram profile, or removes it with `off`. The channel must be a
  broadcast channel you own/administer. `/tg profile` and `/tg user` show the
  linked channel's username/title and id when one is set.
- `/tg profile` without arguments shows your profile, as does `/tg me`.

`/tg channel|info <@username|invite-link|id>` shows channel or group
information including description, usernames, invite links, member count and
flags; without a target it shows info for the current channel/group buffer.
`/tg members [@username|invite-link|id]` lists all members of the current
group/channel (or the given target), with display name, usernames, numeric
id, phone number when visible, and roles/flags such as owner, admin, bot,
verified, deleted and me. Listing members may require admin rights on some
channels.
`/tg description <text|off>` sets or clears the current group/channel
description; `/tg public <username|off>` sets or clears a public username on
the current supergroup or channel, creating or removing its public
`https://t.me/<username>` joining link. Both require admin or owner rights.
Basic groups support descriptions but not public usernames.
`/tg group_photo <path|delete>` uploads or removes the profile photo of the
current group, supergroup, forum or channel. Requires admin/owner rights.
`/tg invite` shows the current invite links. `/tg invite reset` revokes the
primary private invite link and creates a new one (old link stops working);
`/tg invite new [title]` creates an additional private invite link.
`/tg promote <@username|+phone|id> [rank]` grants admin/moderator rights in the
current group/channel (aliases `/tg admin` and `/tg mod`); `[rank]` sets an
optional custom admin title in supergroups/channels. `/tg demote <user>`
removes admin rights. In basic groups only the admin toggle is available.
`/tg owner <user> [password]` transfers ownership of a supergroup or channel;
only the current owner can do this, and 2FA must be enabled on the account
because the owner's 2FA password is required. The password is part of the
command input, so be mindful of WeeChat command history.
`/tg group [basic|super|forum|channel] "<title>" [@member...]` creates a basic
group, supergroup (default), forum supergroup or broadcast channel. Quote
titles containing spaces. Initial members are optional; without them the group
has only you. Members can be `@username`, phone number or user id.
`/tg join <invite-link|@username>` joins a channel or group and
refreshes `/tg list`. `/tg dm <@username|+phone|id>` opens a private chat
buffer with a user (loading recent history); add a message to send it
immediately.
`/tg leave [id|title]` leaves the channel/group of the current buffer (or
removes the current DM), or the loaded chat/target given as argument.
`/tg leave_delete [id|title]` also deletes the conversation history of the
channel/group being left.

Forum groups have a parent group buffer plus separate buffers for each topic
(Telegram's "subchannels") below it. The parent buffer is not a message target.
Topic ids in `/tg list` and completion look like `<group-id>/<topic-id>` or
`Group / Topic`. Open them with `/tg open <group-id>/<topic-id>` or
`/tg open Group / Topic` or all of them with `/tg open Group`. From the forum
parent or any topic buffer, `/tg topic create <title>` creates a topic,
`/tg topic rename [topic-id] <title>` renames one (without an id, the current
topic buffer), and `/tg topic delete [topic-id|title]` deletes one (without an
argument, the current topic). Creating, renaming and deleting topics requires
admin rights in the forum.

Admin commands act on the current group/channel buffer; a forum parent buffer
and each of its topic buffers refer to the same forum group. `/tg kick <user>`
removes a member (works in basic groups too). `/tg ban <user> [duration]` and
`/tg mute <user> [duration]` restrict a member in a supergroup or channel;
durations accept `30s`, `10m`, `2h`, `7d` or plain seconds, and default to
permanent. `/tg unban <user>` and `/tg unmute <user>` clear restrictions.
`/tg delete_group [id|title]` deletes the group/channel for everyone (owner
only); it is different from `/tg leave` and `/tg leave_delete`, which only
remove your own account/history.

`/tg delete_mine [id|title]` deletes all messages you sent in the current or
selected supergroup (including forum groups). Without an argument it acts on
the current buffer; `/tg delete all` is a shortcut for the current buffer.
Deleting your own messages works without admin rights by deleting them in
batches; basic groups are not supported. In a broadcast channel it deletes all
channel posts for everyone (Telegram channels have a single posting identity
and require admin rights).

`/tg search <text>` searches the current chat or forum topic for messages
containing the text; `/tg search from <@username|+phone|id|me> [text]` filters
by sender and can omit the text to list all messages from that user. Results
show timestamps, message ids, senders and snippets; `/tg find` is an alias.
`/tg goto <message-id>` moves the current chat/topic buffer to the page around
that message. `/tg date <YYYY-MM-DD>` (also `/tg goto <date>`, `today` or
`yesterday`) moves the buffer to messages from that local calendar day. Page
Up continues loading older messages from the new position.

Tab completion is available for `/tg` arguments: chat titles for `open`,
`leave`, `leave_delete`, `delete_group`, `delete_mine` and `list` (numeric ids
complete when typed); message ids in the current chat/topic buffer for `reply`,
`delete`, `view`, `get`, `download`, `goto` and `jump`; usernames, phone
numbers, user ids, chat ids and links for `user`, `dm`, `channel`/`info`,
`members`, `join`, `search`/`find` and the admin commands; group types and
member targets for `group`; topic ids/titles for `topic`; profile subcommands
for `profile`, channel targets for `profile channel`, and local file paths for
`profile photo`/`photo`; and local file paths for `file`.
Message ids complete with or without the leading `#`, and usernames with or
without the leading `@`.

In chat and topic buffers, type `@` and press Tab to complete known Telegram
users by username, display name or numeric user id. Users with a username are
sent as `@username` (including when completed by display name or id); users
without a username are sent as a Telegram mention link by id so they are still
tagged.

## Links

- [WeeChat documentation](https://weechat.org/doc/)
- [Telethon documentation](https://docs.telethon.dev/)
- [Telegram API credentials](https://my.telegram.org/apps)

## License

This project is licensed under the GNU General Public License v3.0. See
[LICENSE](LICENSE).

## Credits and disclaimer

- The WeeChat logo is © 2003–2026 Sébastien Helleu (FlashCode), licensed
  under [GPL-3.0-or-later](https://www.gnu.org/licenses/gpl-3.0.html) as
  part of [WeeChat.org](https://github.com/weechat/weechat.org).
  The project logo modifies it by combining it with a Telegram logo.
- Telegram and the Telegram logo are trademarks or registered trademarks
  of Telegram FZ-LLC, used for identification only.
- This project is unofficial and is not affiliated with, sponsored by, or
  endorsed by Telegram or the WeeChat project.
