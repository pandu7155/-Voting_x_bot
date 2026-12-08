PANDU BOT - TERMUX SETUP

1) Install Termux packages:
   pkg update -y && pkg upgrade -y
   pkg install python nano unzip -y

2) Create project folder and copy vote.py, requirements.txt, .env.example into it.
   mkdir -p ~/PanduBot
   cd ~/PanduBot

3) Create virtual environment:
   python -m venv venv
   source venv/bin/activate
   pip install --upgrade pip wheel
   pip install -r requirements.txt

4) Create .env:
   cp .env.example .env
   nano .env
   Put your NEW bot token, numeric Telegram owner ID, and bot username.

5) Start bot:
   set -a; source .env; set +a
   python vote.py

6) Stop bot: CTRL+C
   Start again: cd ~/PanduBot && source venv/bin/activate && set -a && source .env && set +a && python vote.py

ADMIN COMMANDS
/start                 Start bot
/admin                 Existing admin help
/dashboard             Dashboard
/setwelcome TEXT       Change welcome message
/setwelcomepic         Then send a photo
/setbanner             Then send a banner photo (saved for future use)
/addadmin USER_ID      Owner only
/deladmin USER_ID      Owner only
/review                View suspicious votes
/approvevote VOTER_ID GIVEAWAY_ID CANDIDATE_ID
/rejectvote VOTER_ID GIVEAWAY_ID CANDIDATE_ID
/history               Recent vote history
/export                Export vote history CSV
/maintenance on|off    Enable/disable maintenance
/language en|te|hi     Save language preference
/backup                Existing backup command

NOTES
- Bot must be admin in the channel with permission to post messages.
- One user can cast only one vote per giveaway, across all candidates.
- Suspicious rapid voting is held for manual review; heuristic flags are not proof of fraud.
- Existing JSON data is kept in bot_data.json. Back it up before replacing old code.
- Banner image is stored, but automatic banner insertion into every giveaway post is not implemented in this compatibility update.
- Language preference is saved; the interface text is not yet fully translated automatically.
- Never upload your real .env file or share your bot token. If a real token was ever shared publicly, revoke it with @BotFather and create a new one.
