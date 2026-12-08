# PANDU BOT - Updated Setup

## What's included
- Existing Pandu Bot commands and giveaway flows retained.
- When a member who cast an approved vote leaves a giveaway channel, that member's vote is retracted from the candidate and the channel vote button is updated.
- A member-left notice with name, Telegram ID, status, candidate, and vote count change is posted in the giveaway channel (replying to the giveaway announcement where Telegram permits; otherwise as a new channel post).
- If a user clicks Vote again after already voting, a short “Already Voted!” callback notice appears on the vote post; no duplicate vote is added and no DM is sent.
- The candidate who loses a vote receives a private DM with the departed member name/ID and the vote count change. The candidate must have started the bot first.
- Successful-vote confirmation DMs, “Already Joined” popups, and “Already Participated” private messages are disabled.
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
   `BOT_USERNAME=YourBotUsername`
6. Start:
   `set -a; source .env; set +a; python vote.py`

## Required Telegram permissions/settings
- The bot must be an administrator in every giveaway channel, with permission to post messages.
- Telegram channel membership updates (`chat_member`) are now requested by polling. The bot must remain an administrator to receive these updates.
- Candidates must press `/start` in the bot's private chat to receive vote-retraction DMs. Telegram blocks bot-initiated private messages until the user starts the bot.
- Existing `bot_data.json` is retained. Stop the old bot before replacing `vote.py`, and back up `bot_data.json` first.

## Important
- The automatic vote retraction applies to approved votes recorded in `voted_users`. Pending suspicious votes are not counted and are not retracted.
- The bot retracts the vote cast by the person who leaves; it does not remove all votes received by a candidate who leaves.
- Test with a private test channel and test accounts before using a live giveaway.
- Never share your `.env` file or bot token. If a token was exposed, revoke it through @BotFather and create a new one.
