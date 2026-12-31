# weechat_telegram

Minimal Telegram user client for [WeeChat](https://weechat.org/) using
[Telethon](https://docs.telethon.dev/).

## Dependencies

- [WeeChat](https://weechat.org/download/) with the Python plugin
- Telethon

On Debian/Ubuntu:

```bash
sudo apt install weechat weechat-python python3-telethon
```

## Install

Get API credentials from [my.telegram.org](https://my.telegram.org/apps),
then clone and link the script for manual loading:

```bash
git clone https://github.com/emp1r3/weechat_telegram.git
mkdir -p ~/.local/share/weechat/python
ln -sfn "$PWD/weechat_telegram/telegram.py" ~/.local/share/weechat/python/telegram.py
```

In WeeChat, load it with:

```text
/script load telegram.py
```

Unload or reload with `/script unload telegram` and `/script reload telegram`.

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
/tg reply <message-id> <text>
/tg delete <message-id>
/tg file <local-file>
/tg view <message-id>
/tg status
/tg reconnect
```

Type in a Telegram buffer to send a message. `/tg file` sends images as photos
and all other files as documents.

## Links

- [WeeChat documentation](https://weechat.org/doc/)
- [Telethon documentation](https://docs.telethon.dev/)
- [Telegram API credentials](https://my.telegram.org/apps)
