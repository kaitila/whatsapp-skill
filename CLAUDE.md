# whatsapp-skill

A Claude Code plugin with one skill that reads one WhatsApp chat from the WhatsApp Mac app's local database. The README is for users; `skills/whatsapp/SKILL.md` is what Claude follows.

- **Test:** `python3 tests/test_whatsapp.py`, and again with `/usr/bin/python3` (3.9, what most Macs have). Then `claude plugin validate .`
- **Standard library only.** People install this with nothing else on their Mac.
- **Tests use made-up chats.** Never put real names, numbers or messages in this repo, its issues or commits.
- **Keep it small on purpose:** read-only, one chat per command, nothing saved, no sending, no linked device. Don't add a command that reads several chats at once.
- **Setup messages** come from `stop()` and name one step. Claude passes them on, so write them for the person, not the developer.
- There is no `version` field, so every push to `main` reaches users as an update.

## What we know about the database

- `ChatStorage.sqlite`: `ZWACHATSESSION` (chats), `ZWAMESSAGE` (messages), `ZWAGROUPMEMBER`, `ZWAMEDIAITEM` (captions, file names). Dates are seconds since 2001-01-01 UTC.
- Group senders: look up `ZMEMBERJID` in `ContactsV2.sqlite` (saved name), then in `ZWAPROFILEPUSHNAME` (name they chose). `ZFIRSTNAME` holds encoded junk.
- A photo without a caption has a file hash in `ZTITLE`.

## What we know about macOS permission

- macOS 27 never asks. It refuses, sends a "Data Access Blocked" notification and lists the app under Files & Folders. The service is `SystemPolicyAppDataDetailed`; resetting the older `SystemPolicyAppData` does nothing there.
- The permission belongs to the app responsible for the process (Terminal, even through tmux), which `host_app()` finds.
- To see why access was refused: `/usr/bin/log show --last 5m --info --debug --predicate 'process == "tccd" AND eventMessage CONTAINS "AppData"'`. Use the full path, because zsh has its own `log`.
