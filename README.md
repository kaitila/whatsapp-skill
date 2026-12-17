# WhatsApp skill for Claude

Ask Claude about one of your WhatsApp chats:

> What did Anna and I agree on?
>
> Read the book club chat and send everyone an invite for the date they picked.

Claude reads the latest messages of the chat you name, answers, and saves nothing. It can't send messages.

## Install

You need a Mac with [WhatsApp for Mac](https://www.whatsapp.com/download) and [Claude Code](https://claude.com/claude-code). Paste this into Claude Code:

```
Install the WhatsApp skill from github.com/kaitila/whatsapp-skill and set it up with me.
```

Claude installs it, checks what is missing and walks you through it. Usually that is one switch in System Settings.

<details>
<summary>Or install it yourself</summary>

```sh
claude plugin install whatsapp --marketplace kaitila/whatsapp-skill
```

Start a new Claude Code session (or type `/reload-plugins`) and say "set up WhatsApp".

</details>

## What it can see

- **How it works:** the WhatsApp app keeps your chats in a file on your Mac, and the skill reads that file. It never connects to WhatsApp and isn't a linked device, so there is no extra login and nothing for WhatsApp to ban.
- **What Claude gets:** only the chats you ask about, 30 messages at a time by default. Those messages become part of your conversation with Claude, like anything you paste in.
- **What is saved:** nothing by the skill. Your Claude Code conversation history does contain what was read.
- **What the permission allows:** macOS gives it to the app Claude Code runs in, such as Terminal. Anything else you run from that app can then read your WhatsApp data too. Switch it off in System Settings > Privacy & Security > Files & Folders.
- **Other people:** your chats hold their messages too, so be considerate about what you have Claude read.

## Limits

- Text, captions, links and file names. No images, voice messages or reactions.
- New messages only arrive while WhatsApp is running on the Mac. Closing its window is fine.
- Local sessions only: a cloud session or the Claude phone app can't see your Mac.
- Tested on macOS 27. Older versions ask with a pop-up instead of a switch; the skill covers that, but it hasn't been tried there.
- WhatsApp can change its file in an update. If that breaks reading, the skill says so.

## If something goes wrong

| You see | Do this |
|---|---|
| "Data Access Blocked" notification | Expected the first time. Click **Manage** and turn on WhatsApp for the app Claude Code runs in |
| Your app or WhatsApp isn't in Files & Folders | Ask Claude to run the WhatsApp setup again: it gives you a command that resets the permission |
| "You have not agreed to the Xcode license" | Run `sudo xcodebuild -license` in a terminal |
| The latest messages are missing | Open WhatsApp on the Mac and give it a minute |

Uninstall with `claude plugin uninstall whatsapp@whatsapp-skill`, and switch the permission off.

## For Claude: installing this for someone

1. Run `claude plugin install whatsapp --marketplace kaitila/whatsapp-skill`.
2. Find the folder: `claude plugin list --json` shows `installPath` for `whatsapp@whatsapp-skill`.
3. Read `<installPath>/skills/whatsapp/SKILL.md` and follow "First use", starting with `python3 "<installPath>/skills/whatsapp/whatsapp.py" setup`. No restart is needed for this.
4. When it prints `READY`, tell the user to type `/reload-plugins` so later requests find the skill by themselves.

Don't clone the repo into a project, and don't change privacy settings for the user.

## Changing it

The reader is one file, [`whatsapp.py`](skills/whatsapp/whatsapp.py), and the instructions are [`SKILL.md`](skills/whatsapp/SKILL.md). See [CLAUDE.md](CLAUDE.md) for the rules.
