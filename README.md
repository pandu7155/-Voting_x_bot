# PANDU BOT - Updated Setup

## What's included
- Existing Pandu Bot commands, giveaway creation, management, admin tools, and giveaway flows retained.
- Channel candidate vote buttons open the bot using a Telegram deep link.
- Voters press **START**, review the candidate, then press **VOTE NOW** in the bot's private chat.
- After an approved vote, the voter sees **VOTED SUCCESSFULLY!** in the private chat.
- Duplicate votes are blocked; the voter sees an **ALREADY VOTED** notice.
- Channel membership is checked before a vote is accepted.
- Rapid voting is held for admin review as before.
- When a member who cast an approved vote leaves a giveaway channel, that member's vote is retracted and the candidate's channel vote button is updated.
- A member-left notice is posted in the giveaway channel, and the candidate is privately notified when Telegram permits it.
- Premium custom emoji IDs are retained, and inline button labels use a bold sans-serif Unicode style. Telegram does not support choosing an arbitrary font family for button labels.
- Vote-message IDs are persisted so vote buttons can still be updated after a bot restart.

## Termux setup
1. Install packages:
   `pkg update -y && pkg upgrade -y && pkg install python nano unzip -y`
2. Put `vote.py`, `requirements.txt`, and your `.env` in one project folder.
3. Create and activate a virtual environment:
   `python -m venv venv && source venv/bin/activate`
4. Install dependencies:
   `pip install --upgrade pip wheel && pip install -r requirements.txt`
5. Set environment variables in `.env`:
   `BOT_TOKEN=YOUR_NEW_BOT_TOKEN`
   `OWNER_ID=YOUR_NUMERIC_TELEGRAM_USER_ID`
   `BOT_USERNAME=YourBotUsername` (without `@` is recommended)
6. Start:
   `set -a; source .env; set +a; python vote.py`

## Required Telegram permissions/settings
- The bot must be an administrator in every giveaway channel, with permission to post messages.
- Telegram channel membership updates (`chat_member`) are requested by polling. The bot must remain an administrator to receive these updates.
- Candidates must press `/start` in the bot's private chat to receive vote-retraction DMs. Telegram blocks bot-initiated private messages until the user starts the bot.

## Important
- Stop the old bot before replacing `vote.py`.
- Back up `bot_data.json` before updating. Existing giveaway data is retained by the updated code.
- The automatic vote retraction applies to approved votes recorded in `voted_users`. Pending suspicious votes are not counted and are not retracted.
- Test with a private test channel and test accounts before using a live giveaway.
- Never share your `.env` file or bot token. If a token was exposed, revoke it through @BotFather and create a new one.
