# Pandu Vote Bot — modified

## Added
- Giveaway deep-link handler receives the bot context correctly.
- Creator is shown as `🎁 Giveaway By: ...` in the channel announcement.
- After membership verification, participant is prompted for a 1–64 character display name; that name is published with their vote button.
- Non-member voters receive JOIN CHANNEL and TRY AGAIN; retry re-runs the vote after membership verification.
- `/font normal|bold|italic|script` controls Unicode styling of participant display names.
- `/emoji <emoji/text>` saves a custom prefix setting (custom Telegram premium emoji IDs remain dependent on IDs you own/use).

## Termux
```sh
pkg update -y && pkg upgrade -y
pkg install python nano -y
cd ~/PanduBot
cp vote.py vote.py.bak
cp bot_data.json bot_data.json.bak  # if present
python -m venv venv
source venv/bin/activate
pip install --upgrade pip wheel
pip install -r requirements.txt
```
Create `.env` with `BOT_TOKEN`, `OWNER_ID`, and `BOT_USERNAME`, then:
```sh
set -a; source .env; set +a
python vote.py
```
Keep the bot administrator in giveaway channels with permission to post and check membership. Test in a private test channel first. Do not share `.env` or your bot token.
