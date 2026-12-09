#!/usr/bin/env python3
import logging
import random
import string
import json
import os
import asyncio
import csv
import io
import html
import shutil
from collections import defaultdict, deque
from datetime import timedelta
from datetime import datetime
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ChatMemberHandler,
    filters,
    ContextTypes
)
from telegram.request import HTTPXRequest

# ================= CONFIG ================= #
TOKEN = os.getenv("BOT_TOKEN", "")
BOT_USERNAME = os.getenv("BOT_USERNAME", "PanduBot")
OWNER_ID = int(os.getenv("OWNER_ID", "0"))

# ================= PREMIUM EMOJIS ================= #
EMOJI_VOTE = "5267095979097610740"
EMOJI_JOIN = "6237668294896131350"
EMOJI_CANCEL = "6240245571626475799"
EMOJI_MAIN_MENU = "6240245571626475799"
EMOJI_BACK = "6217402478825049695"
EMOJI_CREATE = "5208891329626521299"
EMOJI_CONNECT = "5244710862953941180"
EMOJI_MANAGE = "6237621548472081271"
EMOJI_ADD_VOTES = "6240003971126139705"
EMOJI_REMOVE_VOTES = "6240003971126139705"
EMOJI_LEADERBOARD = "6240027791014765668"
EMOJI_END_GIVEAWAY = "6240085923397114865"
EMOJI_ADMIN = "6237595159329113605"
EMOJI_BROADCAST = "6237668294896131350"
EMOJI_STATS = "6239790794719370356"
EMOJI_SETTINGS = "6237621548472081271"
EMOJI_USERS = "6237867138997034625"
EMOJI_BACKUP = "6237900592497302202"
EMOJI_CLEAR = "6240152061598504832"
EMOJI_CHANNEL = "6237510794150419802"
EMOJI_NOTIFICATION = "6240073270423462835"
EMOJI_CONFIRM = "6239815031219820750"
EMOJI_REFRESH = "6240085923397114865"
EMOJI_WELCOME = "6332080283176672910"
EMOJI_FIRE = "6334449730734529256"
EMOJI_ARROW = "6332591195306334733"
EMOJI_CHART = "6332186798365612896"
EMOJI_HEART = "6237558987978447573"
EMOJI_ROCKET = "5188481279963715781"
EMOJI_CROWN = "6332246180583447893"
EMOJI_ERROR = "6334723470475139278"
EMOJI_ENDED = "6237572882197650867"
EMOJI_STAR = "6239815031219820750"
EMOJI_ID = "6237547619200014867"
EMOJI_GIFT = "6239894475229895983"
EMOJI_WINE = "6237510794150419802"
EMOJI_SMILE = "6237867138997034625"
EMOJI_LOVE = "6334437167955188087"
EMOJI_LIGHTNING = "6240073270423462835"
EMOJI_POINTER = "6237732706520668707"
EMOJI_ALERT = "6240152061598504832"
EMOJI_CLOWN = "6237900592497302202"
EMOJI_SEARCH = "6239790794719370356"
EMOJI_SPEAKER = "5217968773071401144"
EMOJI_LINK = "5289511602393984968"
EMOJI_CONFETTI = "6240085923397114865"
EMOJI_LOCATION = "6240101054566897479"
EMOJI_RIGHT = "6240295371772271503"
EMOJI_DIAMOND = "6240003971126139705"
EMOJI_CALENDAR = "6240027791014765668"
EMOJI_WINNER = "6332435498446888848"
EMOJI_MONEY_BAG = "6332246180583447893"
EMOJI_CELEBRATE = "6237621707385871360"
EMOJI_INBOX = "6237973405077871246"
EMOJI_LOCK = "6332490478323243268"
EMOJI_SHIELD = "6237595159329113605"

# ================= COLOR STYLES ================= #
BUTTON_STYLE_PRIMARY = "primary"
BUTTON_STYLE_SUCCESS = "success"
BUTTON_STYLE_DANGER = "danger"

# ================= LOGGING ================= #
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ================= JSON DATABASE ================= #
DATA_FILE = os.getenv("DATA_FILE", "bot_data.json")
SETTINGS = {"welcome_text": "🎉 WELCOME TO PANDU BOT\n\nCreate and manage vote giveaways easily!", "welcome_photo": None, "banner_photo": None, "maintenance": False, "language": "en"}
ADMINS = set()
VOTE_HISTORY = []
SUSPICIOUS = []
PENDING_PHOTO = {}
RECENT_VOTES = defaultdict(deque)

def load_data():
    global giveaways, all_users, channel_history, SETTINGS, ADMINS, VOTE_HISTORY, SUSPICIOUS
    try:
        if os.path.exists(DATA_FILE):
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                giveaways = data.get("giveaways", {})
                for _g in giveaways.values():
                    _g["users"] = {int(k): v for k, v in _g.get("users", {}).items()}
                    _g["vote_counts"] = {int(k): int(v) for k, v in _g.get("vote_counts", {}).items()}
                    _g["voted_users"] = {str(k): [int(x) for x in (v if isinstance(v, list) else list(v))] for k, v in _g.get("voted_users", {}).items()}
                all_users = data.get("all_users", {})
                channel_history = data.get("channel_history", {})
                SETTINGS.update(data.get("settings", {}))
                ADMINS = set(int(x) for x in data.get("admins", []))
                VOTE_HISTORY = data.get("vote_history", [])
                SUSPICIOUS = data.get("suspicious", [])
                logger.info(f"Loaded: {len(giveaways)} giveaways, {len(all_users)} users")
        else:
            giveaways = {}
            all_users = {}
            channel_history = {}
            SETTINGS = {"welcome_text": "🎉 WELCOME TO PANDU BOT\n\nCreate and manage vote giveaways easily!", "welcome_photo": None, "banner_photo": None, "maintenance": False, "language": "en"}
            ADMINS = set()
            VOTE_HISTORY = []
            SUSPICIOUS = []
    except Exception as e:
        logger.error(f"Error loading: {e}")
        giveaways = {}
        all_users = {}
        channel_history = {}

def save_data():
    try:
        data = {
            "giveaways": giveaways,
            "all_users": all_users,
            "channel_history": channel_history,
            "settings": SETTINGS, "admins": sorted(ADMINS),
            "vote_history": VOTE_HISTORY[-10000:], "suspicious": SUSPICIOUS[-5000:],
            "last_saved": datetime.now().isoformat()
        }
        with open(DATA_FILE, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Error saving: {e}")

def save_user(user_id, username, first_name, last_name=None, source=None):
    if str(user_id) not in all_users:
        all_users[str(user_id)] = {
            "user_id": user_id,
            "username": username,
            "first_name": first_name,
            "last_name": last_name,
            "joined_at": datetime.now().isoformat(),
            "last_active": datetime.now().isoformat(),
            "source": source or "unknown",
            "total_votes_given": 0,
            "total_giveaways_joined": 0
        }
        save_data()
    else:
        all_users[str(user_id)]["last_active"] = datetime.now().isoformat()
        if username:
            all_users[str(user_id)]["username"] = username
        save_data()
    return True

def update_user_stats(user_id, action):
    user_id_str = str(user_id)
    if user_id_str in all_users:
        if action == "vote":
            all_users[user_id_str]["total_votes_given"] = all_users[user_id_str].get("total_votes_given", 0) + 1
        elif action == "join":
            all_users[user_id_str]["total_giveaways_joined"] = all_users[user_id_str].get("total_giveaways_joined", 0) + 1
        save_data()

def update_channel_history(channel_identifier, channel_display, channel_id, user_id, user_name, action, giveaway_id=None):
    channel_key = str(channel_identifier)
    
    if channel_key not in channel_history:
        channel_history[channel_key] = {
            "channel_identifier": channel_identifier,
            "channel_display": channel_display,
            "channel_id": channel_id,
            "type": "private" if str(channel_id).startswith('-100') or str(channel_id).startswith('-') else "public",
            "total_giveaways": 0,
            "giveaways": [],
            "created_by": user_id,
            "created_by_name": user_name,
            "first_created": datetime.now().isoformat()
        }
    
    if action == "create":
        channel_history[channel_key]["total_giveaways"] += 1
        channel_history[channel_key]["giveaways"].append({
            "giveaway_id": giveaway_id,
            "created_at": datetime.now().isoformat(),
            "status": "active",
            "participants": 0
        })
        channel_history[channel_key]["last_giveaway"] = datetime.now().isoformat()
    elif action == "end" and giveaway_id:
        for g in channel_history[channel_key]["giveaways"]:
            if g.get("giveaway_id") == giveaway_id:
                g["status"] = "ended"
                g["ended_at"] = datetime.now().isoformat()
                break
    
    save_data()

# ================= INITIALIZE ================= #
giveaways = {}
all_users = {}
user_sessions = {}
admin_sessions = {}
channel_history = {}
vote_messages = {}

load_data()

request = HTTPXRequest(connect_timeout=30, read_timeout=30, write_timeout=30, pool_timeout=30)

def stylize_button_text(value):
    """Use a bold sans-serif Unicode style for Telegram button labels."""
    normal = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789"
    styled = "𝗔𝗕𝗖𝗗𝗘𝗙𝗚𝗛𝗜𝗝𝗞𝗟𝗠𝗡𝗢𝗣𝗤𝗥𝗦𝗧𝗨𝗩𝗪𝗫𝗬𝗭𝗮𝗯𝗰𝗱𝗲𝗳𝗴𝗵𝗶𝗷𝗸𝗹𝗺𝗻𝗼𝗽𝗾𝗿𝘀𝘁𝘂𝘃𝘄𝘅𝘆𝘇𝟬𝟭𝟮𝟯𝟰𝟱𝟲𝟳𝟴𝟵"
    return str(value).translate(str.maketrans(normal, styled))


def vote_deep_link(giveaway_id, user_id):
    username = BOT_USERNAME.lstrip("@")
    return f"https://t.me/{username}?start=vote_{giveaway_id}_{user_id}"


def premium_button(text, callback_data=None, url=None, emoji_id=None, style=None):
    text = stylize_button_text(text)
    if url:
        return InlineKeyboardButton(text=text, url=url, icon_custom_emoji_id=emoji_id, style=style)
    return InlineKeyboardButton(text=text, callback_data=callback_data, icon_custom_emoji_id=emoji_id, style=style)

def is_owner(user_id):
    return user_id == OWNER_ID

def is_admin(user_id):
    return user_id == OWNER_ID or user_id in ADMINS

async def send_notification_to_owner(context, title, message):
    try:
        await context.bot.send_message(
            chat_id=OWNER_ID,
            text=f"<b>{title}</b>\n\n{message}",
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"Failed to send: {e}")

async def update_vote_button_in_channel(context, giveaway_id, user_id, new_votes):
    try:
        giveaway = giveaways.get(giveaway_id)
        if not giveaway:
            return False
        
        message_id = None
        if giveaway_id in vote_messages:
            message_id = vote_messages[giveaway_id].get(user_id) or vote_messages[giveaway_id].get(str(user_id))
        if message_id is None:
            message_id = giveaway.get("vote_message_ids", {}).get(str(user_id))
        if message_id is not None:
            try:
                new_keyboard = [[
                    premium_button(f"Vote - {new_votes}", url=vote_deep_link(giveaway_id, user_id), emoji_id=EMOJI_VOTE, style=BUTTON_STYLE_SUCCESS)
                ]]
                await context.bot.edit_message_reply_markup(
                    chat_id=giveaway['channel_id'],
                    message_id=message_id,
                    reply_markup=InlineKeyboardMarkup(new_keyboard)
                )
                return True
            except Exception as e:
                logger.error(f"Failed to edit: {e}")
                return False
        return False
    except Exception as e:
        logger.error(f"Error updating: {e}")
        return False

# ================= START COMMAND ================= #
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    save_user(user.id, user.username, user.first_name, user.last_name, source="/start")
    
    if context.args and len(context.args) > 0:
        payload = context.args[0]
        if payload.startswith("vote_"):
            parts = payload.split("_")
            if len(parts) == 3 and parts[2].isdigit():
                await show_vote_confirmation(update, context, parts[1], int(parts[2]))
            else:
                await update.message.reply_text("❌ Invalid vote link.")
            return
        await handle_giveaway_link(update, payload)
        return

    keyboard = [
        [premium_button("CONNECT", url=f"https://t.me/{BOT_USERNAME}?startchannel=true&admin=post_messages", emoji_id=EMOJI_CONNECT, style=BUTTON_STYLE_SUCCESS)],
        [premium_button("CREATE", callback_data="create_giveaway", emoji_id=EMOJI_CREATE, style=BUTTON_STYLE_PRIMARY),
         premium_button("MANAGE", callback_data="my_giveaways", emoji_id=EMOJI_MANAGE, style=BUTTON_STYLE_PRIMARY)]
    ]

    welcome_text = (
        f"<b><tg-emoji emoji-id='{EMOJI_WELCOME}'>🙂</tg-emoji> WELCOME TO PANDU BOT</b>\n\n"
        f"<i><tg-emoji emoji-id='{EMOJI_FIRE}'>☄️</tg-emoji> Create Powerful Vote Giveaways</i>\n"
        f"<i><tg-emoji emoji-id='{EMOJI_ARROW}'>🔜</tg-emoji> Real Time Vote System</i>\n"
        f"<i><tg-emoji emoji-id='{EMOJI_CHART}'>📈</tg-emoji> Advanced Management Tools</i>\n"
        f"<i><tg-emoji emoji-id='{EMOJI_HEART}'>❤️‍🔥</tg-emoji> Leaderboard & Analytics</i>\n\n"
        f"<b><tg-emoji emoji-id='{EMOJI_ROCKET}'>🚀</tg-emoji> START CREATING NOW!</b>"
    )

    welcome_text = SETTINGS.get("welcome_text") or welcome_text
    if SETTINGS.get("maintenance") and not is_admin(user.id):
        await update.message.reply_text("🛠 Pandu Bot is temporarily under maintenance. Please try again later.")
        return
    if SETTINGS.get("welcome_photo"):
        await update.message.reply_photo(photo=SETTINGS["welcome_photo"], caption=welcome_text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))
    else:
        await update.message.reply_text(text=welcome_text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))

async def handle_giveaway_link(update: Update, giveaway_id: str):
    if giveaway_id not in giveaways:
        await update.message.reply_text(
            f"<tg-emoji emoji-id='{EMOJI_ERROR}'>❌</tg-emoji> <b>INVALID LINK</b>",
            parse_mode="HTML"
        )
        return

    giveaway = giveaways[giveaway_id]
    user_id = update.effective_user.id
    
    if giveaway.get("ended", False):
        await update.message.reply_text(
            f"<tg-emoji emoji-id='{EMOJI_ENDED}'>❌</tg-emoji> <b>GIVEAWAY ENDED</b>",
            parse_mode="HTML"
        )
        return

    if user_id in giveaway.get("users", {}):
        # Do not send an "Already Joined/Participated" private bot message.
        return

    # Check if user is a member of the channel
    channel_id = giveaway.get('channel_id')
    is_member = False
    
    if channel_id:
        try:
            member = await context.bot.get_chat_member(chat_id=channel_id, user_id=user_id)
            if member.status in ['member', 'administrator', 'creator']:
                is_member = True
        except Exception as e:
            logger.error(f"Error checking membership: {e}")
    
    if is_member:
        # User is a member - show join button
        keyboard = [[
            premium_button("JOIN GIVEAWAY", callback_data=f"join_{giveaway_id}", emoji_id=EMOJI_JOIN, style=BUTTON_STYLE_SUCCESS)
        ]]
        channel_display = giveaway.get("channel_display", giveaway.get("channel", "Channel"))
        
        await update.message.reply_text(
            f"<tg-emoji emoji-id='{EMOJI_GIFT}'>🎁</tg-emoji> <b>EXCLUSIVE GIVEAWAY</b>\n\n"
            f"<tg-emoji emoji-id='{EMOJI_WINE}'>🍷</tg-emoji> <b>Hosted By:</b> {channel_display}\n"
            f"<tg-emoji emoji-id='{EMOJI_SMILE}'>😎</tg-emoji> <b>Participants:</b> {len(giveaway['users'])}\n\n"
            f"<tg-emoji emoji-id='{EMOJI_CONFIRM}'>✅</tg-emoji> <b>You are a member of the channel!</b>",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    else:
        # User is NOT a member - show channel join options
        channel_display = giveaway.get("channel_display", giveaway.get("channel", "Channel"))
        channel_identifier = giveaway.get("channel", "")
        
        # Get channel link
        channel_link = None
        try:
            if channel_identifier.startswith('@'):
                channel_link = f"https://t.me/{channel_identifier[1:]}"
            else:
                # Try to get invite link or use chat link
                chat = await context.bot.get_chat(channel_id)
                if chat.invite_link:
                    channel_link = chat.invite_link
                else:
                    channel_link = f"https://t.me/{BOT_USERNAME}?startchannel=true"
        except:
            channel_link = f"https://t.me/{BOT_USERNAME}?startchannel=true"
        
        keyboard = [
            [premium_button("JOIN CHANNEL", url=channel_link, emoji_id=EMOJI_CHANNEL, style=BUTTON_STYLE_SUCCESS)],
            [premium_button("TRY AGAIN", callback_data=f"retry_join_{giveaway_id}", emoji_id=EMOJI_REFRESH, style=BUTTON_STYLE_PRIMARY)]
        ]
        
        await update.message.reply_text(
            f"<tg-emoji emoji-id='{EMOJI_ALERT}'>⚠️</tg-emoji> <b>CHANNEL MEMBERSHIP REQUIRED</b>\n\n"
            f"<tg-emoji emoji-id='{EMOJI_GIFT}'>🎁</tg-emoji> <b>Giveaway Host:</b> {channel_display}\n\n"
            f"<i>You need to join the channel first to participate in this giveaway!</i>\n\n"
            f"<b>Steps to join:</b>\n"
            f"1️⃣ Click <b>JOIN CHANNEL</b> below\n"
            f"2️⃣ Join the channel\n"
            f"3️⃣ Click <b>TRY AGAIN</b> to verify membership",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

async def retry_join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle retry join callback - checks membership again and opens the join link"""
    query = update.callback_query
    await query.answer()
    
    giveaway_id = query.data.split("_")[2]
    user_id = query.from_user.id
    
    if giveaway_id not in giveaways:
        await query.edit_message_text(
            f"<tg-emoji emoji-id='{EMOJI_ERROR}'>❌</tg-emoji> <b>Giveaway not found!</b>",
            parse_mode="HTML"
        )
        return
    
    giveaway = giveaways[giveaway_id]
    channel_id = giveaway.get('channel_id')
    channel_display = giveaway.get("channel_display", giveaway.get("channel", "Channel"))
    
    # Check membership again
    is_member = False
    if channel_id:
        try:
            member = await context.bot.get_chat_member(chat_id=channel_id, user_id=user_id)
            if member.status in ['member', 'administrator', 'creator']:
                is_member = True
        except Exception as e:
            logger.error(f"Error checking membership on retry: {e}")
    
    if is_member:
        # Now user is a member - show join button
        keyboard = [[
            premium_button("JOIN GIVEAWAY", callback_data=f"join_{giveaway_id}", emoji_id=EMOJI_JOIN, style=BUTTON_STYLE_SUCCESS)
        ]]
        
        await query.edit_message_text(
            f"<tg-emoji emoji-id='{EMOJI_GIFT}'>🎁</tg-emoji> <b>EXCLUSIVE GIVEAWAY</b>\n\n"
            f"<tg-emoji emoji-id='{EMOJI_WINE}'>🍷</tg-emoji> <b>Hosted By:</b> {channel_display}\n"
            f"<tg-emoji emoji-id='{EMOJI_SMILE}'>😎</tg-emoji> <b>Participants:</b> {len(giveaway['users'])}\n\n"
            f"<tg-emoji emoji-id='{EMOJI_CONFIRM}'>✅</tg-emoji> <b>Membership verified! You can now join.</b>",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
    else:
        # Still not a member - show the channel join options again
        channel_identifier = giveaway.get("channel", "")
        channel_link = None
        
        try:
            if channel_identifier.startswith('@'):
                channel_link = f"https://t.me/{channel_identifier[1:]}"
            else:
                chat = await context.bot.get_chat(channel_id)
                if chat.invite_link:
                    channel_link = chat.invite_link
                else:
                    channel_link = f"https://t.me/{BOT_USERNAME}?startchannel=true"
        except:
            channel_link = f"https://t.me/{BOT_USERNAME}?startchannel=true"
        
        keyboard = [
            [premium_button("JOIN CHANNEL", url=channel_link, emoji_id=EMOJI_CHANNEL, style=BUTTON_STYLE_SUCCESS)],
            [premium_button("TRY AGAIN", callback_data=f"retry_join_{giveaway_id}", emoji_id=EMOJI_REFRESH, style=BUTTON_STYLE_PRIMARY)]
        ]
        
        await query.edit_message_text(
            f"<tg-emoji emoji-id='{EMOJI_ALERT}'>⚠️</tg-emoji> <b>STILL NOT A MEMBER</b>\n\n"
            f"<tg-emoji emoji-id='{EMOJI_GIFT}'>🎁</tg-emoji> <b>Giveaway Host:</b> {channel_display}\n\n"
            f"<i>Please join the channel first!</i>\n\n"
            f"<b>Steps to join:</b>\n"
            f"1️⃣ Click <b>JOIN CHANNEL</b> below\n"
            f"2️⃣ Join the channel\n"
            f"3️⃣ Click <b>TRY AGAIN</b> to verify membership",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

# ================= CREATE GIVEAWAY ================= #
async def create_giveaway_flow(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    user_sessions[user_id] = {"step": "waiting_channel"}
    keyboard = [[premium_button("CANCEL", callback_data="cancel_creation", emoji_id=EMOJI_CANCEL, style=BUTTON_STYLE_DANGER)]]
    prompt = (
        f"<b><tg-emoji emoji-id='{EMOJI_LIGHTNING}'>⚡</tg-emoji> CREATE GIVEAWAY</b>\\n\\n"
        f"<i><tg-emoji emoji-id='{EMOJI_POINTER}'>👈</tg-emoji> Send your channel information:</i>\\n\\n"
        f"<b>Public:</b> <code>@username</code>\\n<b>Private:</b> <code>-1001234567890</code>"
    )
    markup = InlineKeyboardMarkup(keyboard)

    # /start may show a photo with a caption. Edit the caption in that case;
    # edit_message_text only works for text messages.
    if query.message and query.message.photo:
        await query.edit_message_caption(
            caption=prompt,
            parse_mode="HTML",
            reply_markup=markup
        )
    else:
        await query.edit_message_text(
            text=prompt,
            parse_mode="HTML",
            reply_markup=markup
        )

async def cancel_creation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    if user_id in user_sessions:
        del user_sessions[user_id]
    
    keyboard = [
        [premium_button("CONNECT", url=f"https://t.me/{BOT_USERNAME}?startchannel=true&admin=post_messages", emoji_id=EMOJI_CONNECT, style=BUTTON_STYLE_SUCCESS)],
        [premium_button("CREATE", callback_data="create_giveaway", emoji_id=EMOJI_CREATE, style=BUTTON_STYLE_PRIMARY),
         premium_button("MANAGE", callback_data="my_giveaways", emoji_id=EMOJI_MANAGE, style=BUTTON_STYLE_PRIMARY)]
    ]
    
    await query.edit_message_text(
        text="✅ <b>Cancelled!</b>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def process_channel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    user_name = update.effective_user.first_name
    
    if user_id not in user_sessions or user_sessions[user_id].get("step") != "waiting_channel":
        return
    
    channel_input = update.message.text.strip()
    loading_msg = await update.message.reply_text(
        f"<tg-emoji emoji-id='{EMOJI_LIGHTNING}'>⚡</tg-emoji> <b>Verifying...</b>",
        parse_mode="HTML"
    )
    
    try:
        if channel_input.startswith('@'):
            chat = await context.bot.get_chat(chat_id=channel_input)
            channel_info = {"identifier": channel_input, "display_name": channel_input, "chat_id": chat.id, "type": "public"}
        else:
            chat = await context.bot.get_chat(chat_id=int(channel_input))
            channel_info = {"identifier": str(channel_input), "display_name": chat.title or f"Channel {channel_input}", "chat_id": chat.id, "type": "private"}
    except Exception as e:
        await loading_msg.delete()
        error = str(e).lower()
        if "bot is not a member" in error or "not enough rights" in error:
            await update.message.reply_text(
                f"🤖 <b>Bot is not admin!</b>\n\nPlease add @{BOT_USERNAME} as an admin in the channel first.",
                parse_mode="HTML"
            )
        else:
            await update.message.reply_text(
                f"<tg-emoji emoji-id='{EMOJI_ERROR}'>❌</tg-emoji> <b>Invalid channel!</b>",
                parse_mode="HTML"
            )
        del user_sessions[user_id]
        return
    
    for gid, gdata in giveaways.items():
        if gdata.get("channel") == channel_info["identifier"] and not gdata.get("ended", False):
            await loading_msg.delete()
            existing_link = f"https://t.me/{BOT_USERNAME}?start={gid}"
            await update.message.reply_text(
                f"<tg-emoji emoji-id='{EMOJI_ALERT}'>🚨</tg-emoji> <b>GIVEAWAY ALREADY ACTIVE!</b>\n\n"
                f"<b>Channel:</b> {channel_info['display_name']}\n\n"
                f"<b>Active Link:</b>\n<code>{existing_link}</code>",
                parse_mode="HTML"
            )
            del user_sessions[user_id]
            return
    
    try:
        test_msg = await context.bot.send_message(chat_id=channel_info["chat_id"], text="✅ Bot connected!")
        await test_msg.delete()
    except:
        await loading_msg.delete()
        await update.message.reply_text(
            f"🤖 <b>Bot is not admin!</b>\n\nPlease add @{BOT_USERNAME} as an admin in the channel first.",
            parse_mode="HTML"
        )
        del user_sessions[user_id]
        return
    
    giveaway_id = ''.join(random.choices(string.ascii_letters + string.digits, k=8))
    link = f"https://t.me/{BOT_USERNAME}?start={giveaway_id}"
    
    giveaways[giveaway_id] = {
        "channel": channel_info["identifier"], "channel_display": channel_info["display_name"],
        "channel_id": channel_info["chat_id"], "users": {}, "vote_counts": {}, "voted_users": {},
        "vote_message_ids": {}, "creator": user_id, "creator_name": user_name, "ended": False, "created_at": datetime.now().isoformat()
    }
    
    update_channel_history(
        channel_identifier=channel_info["identifier"],
        channel_display=channel_info["display_name"],
        channel_id=channel_info["chat_id"],
        user_id=user_id,
        user_name=user_name,
        action="create",
        giveaway_id=giveaway_id
    )
    
    vote_messages[giveaway_id] = {}
    save_data()
    
    if user_id != OWNER_ID:
        await send_notification_to_owner(context, "🔔 NEW GIVEAWAY CREATED!",
            f"👤 {user_name}\n🆔 <code>{user_id}</code>\n📢 {channel_info['display_name']}\n🔗 <code>{link}</code>")
    
    try:
        announcement = await context.bot.send_message(
            chat_id=channel_info["chat_id"],
            text=f"<b><tg-emoji emoji-id='{EMOJI_CONFETTI}'>🎉</tg-emoji> NEW GIVEAWAY STARTED!</b>\n\n"
                 f"<b><tg-emoji emoji-id='{EMOJI_RIGHT}'>➡️</tg-emoji> JOIN HERE:</b>\n{link}",
            parse_mode="HTML",
            disable_web_page_preview=True
        )
        giveaways[giveaway_id]["announcement_message_id"] = announcement.message_id
        save_data()
    except Exception as e:
        logger.error(f"Could not publish giveaway announcement: {e}")
    
    await loading_msg.delete()
    
    success_text = (
        f"<b><tg-emoji emoji-id='{EMOJI_CLOWN}'>✅</tg-emoji> GIVEAWAY CREATED!</b>\n\n"
        f"<b><tg-emoji emoji-id='{EMOJI_SEARCH}'>🔍</tg-emoji> ID:</b> <code>{giveaway_id}</code>\n"
        f"<b><tg-emoji emoji-id='{EMOJI_SPEAKER}'>📢</tg-emoji> Channel:</b> {channel_info['display_name']}\n\n"
        f"<b><tg-emoji emoji-id='{EMOJI_LINK}'>🔗</tg-emoji> LINK:</b>\n<code>{link}</code>"
    )
    
    keyboard = [[
        premium_button("MANAGE", callback_data=f"manage_{giveaway_id}", emoji_id=EMOJI_MANAGE, style=BUTTON_STYLE_PRIMARY),
        premium_button("MAIN MENU", callback_data="main_menu", emoji_id=EMOJI_MAIN_MENU, style=BUTTON_STYLE_PRIMARY)
    ]]
    
    await update.message.reply_text(success_text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))
    del user_sessions[user_id]

# ================= MANAGE ================= #
async def my_giveaways(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    user_id = query.from_user.id
    
    text = f"<b><tg-emoji emoji-id='{EMOJI_CROWN}'>💰</tg-emoji> YOUR GIVEAWAYS</b>\n\n"
    keyboard = []
    found = False
    
    for gid, gdata in giveaways.items():
        if gdata.get("creator") == user_id and not gdata.get("ended", False):
            found = True
            keyboard.append([premium_button(
                text=f"📢 {gdata.get('channel_display', gdata.get('channel'))}",
                callback_data=f"manage_{gid}",
                emoji_id=EMOJI_MANAGE,
                style=BUTTON_STYLE_PRIMARY
            )])
    
    if not found:
        text = f"<tg-emoji emoji-id='{EMOJI_ERROR}'>❌</tg-emoji> <b>No active giveaways!</b>"
        keyboard.append([premium_button("CREATE NEW", callback_data="create_giveaway", emoji_id=EMOJI_CREATE, style=BUTTON_STYLE_PRIMARY)])
    
    keyboard.append([premium_button("MAIN MENU", callback_data="main_menu", emoji_id=EMOJI_MAIN_MENU, style=BUTTON_STYLE_PRIMARY)])
    
    await query.edit_message_text(text=text, parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))

async def manage_giveaway(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    giveaway_id = query.data.split("_")[1]
    if giveaway_id not in giveaways:
        await query.edit_message_text(f"<tg-emoji emoji-id='{EMOJI_ERROR}'>❌</tg-emoji> Not found!", parse_mode="HTML")
        return
    
    giveaway = giveaways[giveaway_id]
    status = "🟢 ACTIVE" if not giveaway.get("ended") else "🔴 ENDED"
    
    keyboard = [
        [
            premium_button("ADD VOTES", callback_data=f"addvotes_{giveaway_id}", emoji_id=EMOJI_ADD_VOTES, style=BUTTON_STYLE_PRIMARY),
            premium_button("REMOVE VOTES", callback_data=f"removevotes_{giveaway_id}", emoji_id=EMOJI_REMOVE_VOTES, style=BUTTON_STYLE_DANGER)
        ],
        [
            premium_button("LEADERBOARD", callback_data=f"leaderboard_{giveaway_id}", emoji_id=EMOJI_LEADERBOARD, style=BUTTON_STYLE_PRIMARY)
        ],
        [
            premium_button("END GIVEAWAY", callback_data=f"endgiveaway_{giveaway_id}", emoji_id=EMOJI_END_GIVEAWAY, style=BUTTON_STYLE_DANGER)
        ],
        [
            premium_button("BACK", callback_data="my_giveaways", emoji_id=EMOJI_BACK, style=BUTTON_STYLE_PRIMARY)
        ]
    ]
    
    await query.edit_message_text(
        text=f"<b><tg-emoji emoji-id='{EMOJI_ARROW}'>➡️</tg-emoji> MANAGEMENT PANEL</b>\n\n"
             f"<b>Status:</b> {status}\n"
             f"<b>Channel:</b> {giveaway.get('channel_display', giveaway.get('channel'))}\n"
             f"<b>Joined:</b> {len(giveaway.get('users', {}))}",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

# ================= VOTE MANAGEMENT ================= #
async def add_votes_flow(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    giveaway_id = query.data.split("_")[1]
    context.user_data["vote_giveaway"] = giveaway_id
    context.user_data["vote_action"] = "add"
    await query.edit_message_text(
        text=f"<b><tg-emoji emoji-id='{EMOJI_DIAMOND}'>💎</tg-emoji> ADD VOTES</b>\n\nSend: <code>USER_ID VOTES</code>\nExample: <code>12345678 10</code>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([[premium_button("BACK", callback_data=f"manage_{giveaway_id}", emoji_id=EMOJI_BACK, style=BUTTON_STYLE_PRIMARY)]])
    )

async def remove_votes_flow(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    giveaway_id = query.data.split("_")[1]
    context.user_data["vote_giveaway"] = giveaway_id
    context.user_data["vote_action"] = "remove"
    await query.edit_message_text(
        text=f"<b><tg-emoji emoji-id='{EMOJI_DIAMOND}'>💎</tg-emoji> REMOVE VOTES</b>\n\nSend: <code>USER_ID VOTES</code>\nExample: <code>12345678 5</code>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([[premium_button("BACK", callback_data=f"manage_{giveaway_id}", emoji_id=EMOJI_BACK, style=BUTTON_STYLE_PRIMARY)]])
    )

async def process_vote_change(update: Update, context: ContextTypes.DEFAULT_TYPE):
    giveaway_id = context.user_data.get("vote_giveaway")
    action = context.user_data.get("vote_action")
    if not giveaway_id or giveaway_id not in giveaways:
        return
    
    try:
        parts = update.message.text.strip().split()
        target_uid = int(parts[0])
        votes = int(parts[1])
    except:
        await update.message.reply_text(f"<tg-emoji emoji-id='{EMOJI_ALERT}'>🚨</tg-emoji> Invalid! Send <code>USER_ID VOTES</code>.", parse_mode="HTML")
        return
    
    giveaway = giveaways[giveaway_id]
    if target_uid not in giveaway['users']:
        await update.message.reply_text(f"<tg-emoji emoji-id='{EMOJI_ERROR}'>❌</tg-emoji> User not found!", parse_mode="HTML")
        return
    
    old_votes = giveaway['vote_counts'].get(target_uid, 0)
    
    if action == "add":
        giveaway['vote_counts'][target_uid] = old_votes + votes
        msg = f"<tg-emoji emoji-id='{EMOJI_DIAMOND}'>💎</tg-emoji> Added +{votes} votes!"
    else:
        giveaway['vote_counts'][target_uid] = max(0, old_votes - votes)
        msg = f"<tg-emoji emoji-id='{EMOJI_DIAMOND}'>💎</tg-emoji> Removed {votes} votes!"
    
    new_votes = giveaway['vote_counts'][target_uid]
    save_data()
    
    await update_vote_button_in_channel(context, giveaway_id, target_uid, new_votes)
    
    await update.message.reply_text(
        f"{msg}\n<b>New Total:</b> {new_votes} votes",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([[premium_button("BACK", callback_data=f"manage_{giveaway_id}", emoji_id=EMOJI_BACK, style=BUTTON_STYLE_PRIMARY)]])
    )
    
    del context.user_data["vote_giveaway"]
    del context.user_data["vote_action"]

async def show_leaderboard(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    giveaway_id = query.data.split("_")[1]
    giveaway = giveaways[giveaway_id]
    
    sorted_users = sorted(giveaway['vote_counts'].items(), key=lambda x: x[1], reverse=True)[:10]
    
    text = f"<b><tg-emoji emoji-id='{EMOJI_CALENDAR}'>🗓</tg-emoji> LEADERBOARD</b>\n\n"
    if not sorted_users:
        text += "<i>No votes yet.</i>"
    else:
        for idx, (uid, votes) in enumerate(sorted_users, 1):
            name = giveaway['users'].get(uid, f"User {uid}")
            text += f"<b>{idx}.</b> {name} - <b>{votes} votes</b>\n"
    
    await query.edit_message_text(
        text=text,
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([[premium_button("BACK", callback_data=f"manage_{giveaway_id}", emoji_id=EMOJI_BACK, style=BUTTON_STYLE_PRIMARY)]])
    )

async def end_giveaway(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    giveaway_id = query.data.split("_")[1]
    await query.edit_message_text(
        text=f"<b><tg-emoji emoji-id='{EMOJI_LOCK}'>⚠️</tg-emoji> End this giveaway?</b>",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([
            [premium_button("CONFIRM", callback_data=f"confirm_end_{giveaway_id}", emoji_id=EMOJI_CONFIRM, style=BUTTON_STYLE_DANGER)],
            [premium_button("CANCEL", callback_data=f"manage_{giveaway_id}", emoji_id=EMOJI_CANCEL, style=BUTTON_STYLE_PRIMARY)]
        ])
    )

async def confirm_end_giveaway(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    giveaway_id = query.data.split("_")[2]
    giveaway = giveaways[giveaway_id]
    
    giveaway["ended"] = True
    
    sorted_users = sorted(giveaway['vote_counts'].items(), key=lambda x: x[1], reverse=True)
    winner_text = "No participants."
    if sorted_users:
        w_uid, w_votes = sorted_users[0]
        winner_text = f"🏆 <b>WINNER:</b> {giveaway['users'][w_uid]} with {w_votes} votes!"
    
    update_channel_history(
        channel_identifier=giveaway.get("channel"),
        channel_display=giveaway.get("channel_display"),
        channel_id=giveaway.get("channel_id"),
        user_id=giveaway.get("creator"),
        user_name=giveaway.get("creator_name", "Unknown"),
        action="end",
        giveaway_id=giveaway_id
    )
    
    save_data()
    
    if giveaway_id in vote_messages:
        del vote_messages[giveaway_id]
    
    try:
        await context.bot.send_message(
            chat_id=giveaway['channel_id'],
            text=f"💰 <b>GIVEAWAY ENDED!</b>\n\n{winner_text}",
            parse_mode="HTML"
        )
    except: pass
    
    await query.edit_message_text(
        text=f"✅ <b>Giveaway ended!</b>\n\n{winner_text}",
        parse_mode="HTML"
    )

# ================= JOIN HANDLER (WITH CHANNEL CHECK) ================= #
async def handle_join(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    giveaway_id = query.data.split("_")[1]
    user = query.from_user
    
    save_user(user.id, user.username, user.first_name, user.last_name, source="join")
    update_user_stats(user.id, "join")
    
    if giveaway_id not in giveaways:
        await query.answer("Giveaway not found!", show_alert=True)
        return

    giveaway = giveaways[giveaway_id]
    
    if giveaway.get("ended"):
        await query.answer("❌ This giveaway has already ended!", show_alert=True)
        return
        
    if user.id in giveaway["users"]:
        # Silently stop duplicate registration; do not send an "Already Joined" alert/DM.
        await query.answer()
        return
    
    # Double-check membership before allowing join
    channel_id = giveaway.get('channel_id')
    is_member = False
    
    if channel_id:
        try:
            member = await context.bot.get_chat_member(chat_id=channel_id, user_id=user.id)
            if member.status in ['member', 'administrator', 'creator']:
                is_member = True
        except Exception as e:
            logger.error(f"Error checking membership: {e}")
    
    if not is_member:
        # User is not a member - redirect to membership flow
        channel_display = giveaway.get("channel_display", giveaway.get("channel", "Channel"))
        channel_identifier = giveaway.get("channel", "")
        
        channel_link = None
        try:
            if channel_identifier.startswith('@'):
                channel_link = f"https://t.me/{channel_identifier[1:]}"
            else:
                chat = await context.bot.get_chat(channel_id)
                if chat.invite_link:
                    channel_link = chat.invite_link
                else:
                    channel_link = f"https://t.me/{BOT_USERNAME}?startchannel=true"
        except:
            channel_link = f"https://t.me/{BOT_USERNAME}?startchannel=true"
        
        keyboard = [
            [premium_button("JOIN CHANNEL", url=channel_link, emoji_id=EMOJI_CHANNEL, style=BUTTON_STYLE_SUCCESS)],
            [premium_button("TRY AGAIN", callback_data=f"retry_join_{giveaway_id}", emoji_id=EMOJI_REFRESH, style=BUTTON_STYLE_PRIMARY)]
        ]
        
        await query.edit_message_text(
            f"<tg-emoji emoji-id='{EMOJI_ALERT}'>⚠️</tg-emoji> <b>CHANNEL MEMBERSHIP REQUIRED</b>\n\n"
            f"<tg-emoji emoji-id='{EMOJI_GIFT}'>🎁</tg-emoji> <b>Giveaway Host:</b> {channel_display}\n\n"
            f"<i>You need to join the channel first to participate!</i>\n\n"
            f"<b>Steps to join:</b>\n"
            f"1️⃣ Click <b>JOIN CHANNEL</b> below\n"
            f"2️⃣ Join the channel\n"
            f"3️⃣ Click <b>TRY AGAIN</b> to verify membership",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        return
        
    # User is a member - proceed with joining
    giveaway["users"][user.id] = user.full_name or user.first_name
    giveaway["vote_counts"][user.id] = 0
    giveaway["voted_users"][str(user.id)] = []
    save_data()
    
    await query.answer("✅ Registration Successful!", show_alert=True)
    
    channel_text = (
        f"<tg-emoji emoji-id='{EMOJI_SMILE}'>😎</tg-emoji> <b>Name:</b> {user.full_name or user.first_name}\n"
        f"<tg-emoji emoji-id='{EMOJI_ID}'>💌</tg-emoji> <b>ID:</b> <code>{user.id}</code>"
    )
    
    vote_keyboard = [[
        premium_button(f"Vote - 0", url=vote_deep_link(giveaway_id, user.id), emoji_id=EMOJI_VOTE, style=BUTTON_STYLE_SUCCESS)
    ]]
    
    try:
        sent_msg = await context.bot.send_message(
            chat_id=giveaway['channel_id'],
            text=channel_text,
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup(vote_keyboard)
        )
        if giveaway_id not in vote_messages:
            vote_messages[giveaway_id] = {}
        vote_messages[giveaway_id][user.id] = sent_msg.message_id
        giveaway.setdefault("vote_message_ids", {})[str(user.id)] = sent_msg.message_id
        save_data()
    except Exception as e:
        logger.error(f"Error: {e}")
    
    await query.edit_message_text(
        text=f"✅ <b>Registration Successful!</b>\n\n"
             f"😎 {user.full_name or user.first_name}\n"
             f"💌 <code>{user.id}</code>\n\n"
             f"📥 Profile shared in channel!",
        parse_mode="HTML"
    )

# ================= PRIVATE VOTE CONFIRMATION FLOW ================= #
async def show_vote_confirmation(update: Update, context: ContextTypes.DEFAULT_TYPE, giveaway_id: str, target_user_id: int):
    """Show a private Vote Now button after the user opens the channel vote link."""
    user = update.effective_user
    giveaway = giveaways.get(giveaway_id)
    if not giveaway:
        await update.message.reply_text("❌ Giveaway not found or expired.")
        return
    if giveaway.get("ended"):
        await update.message.reply_text("❌ This giveaway has already ended.")
        return
    candidate_name = giveaway.get("users", {}).get(target_user_id, giveaway.get("users", {}).get(str(target_user_id)))
    if candidate_name is None:
        await update.message.reply_text("❌ Candidate not found.")
        return

    keyboard = [[premium_button("VOTE NOW", callback_data=f"vote_now_{giveaway_id}_{target_user_id}", emoji_id=EMOJI_VOTE, style=BUTTON_STYLE_SUCCESS)]]
    await update.message.reply_text(
        f"🗳 <b>CONFIRM YOUR VOTE</b>\n\n"
        f"👤 <b>Candidate:</b> {html.escape(str(candidate_name))}\n"
        f"🎁 <b>Giveaway:</b> {html.escape(str(giveaway.get('channel_display', giveaway.get('channel', 'Giveaway'))))}\n\n"
        f"Tap <b>VOTE NOW</b> below to submit your vote.",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def cast_vote(voter, giveaway_id: str, target_user_id: int, context: ContextTypes.DEFAULT_TYPE):
    """Validate and record one vote. Returns (status, current_vote_count)."""
    save_user(voter.id, voter.username, voter.first_name, voter.last_name, source="vote")
    giveaway = giveaways.get(giveaway_id)
    if not giveaway:
        return "not_found", None
    if giveaway.get("ended"):
        return "ended", None
    if str(target_user_id) not in {str(x) for x in giveaway.get("users", {})}:
        return "candidate_missing", None

    try:
        member = await context.bot.get_chat_member(chat_id=giveaway['channel_id'], user_id=voter.id)
        if member.status in ['left', 'kicked']:
            return "not_member", None
    except Exception:
        return "not_member", None

    votes_map = giveaway.setdefault("voted_users", {})
    for voter_list in votes_map.values():
        normalized = [int(x) for x in (voter_list if isinstance(voter_list, list) else list(voter_list))]
        if voter.id in normalized:
            return "already_voted", None

    now = datetime.now()
    recent = RECENT_VOTES[voter.id]
    while recent and (now - recent[0]).total_seconds() > 60:
        recent.popleft()
    recent.append(now)
    vote_record = {"giveaway_id": giveaway_id, "voter_id": voter.id, "candidate_id": target_user_id, "time": now.isoformat(), "status": "approved"}
    if len(recent) > 8:
        vote_record["status"] = "pending"
        SUSPICIOUS.append(vote_record)
        save_data()
        await send_notification_to_owner(context, "Suspicious voting activity", f"Voter <code>{voter.id}</code> flagged for rapid voting. Review with /review.")
        return "pending_review", None

    votes_map.setdefault(str(target_user_id), []).append(voter.id)
    current_votes = giveaway['vote_counts'].get(target_user_id, giveaway['vote_counts'].get(str(target_user_id), 0)) + 1
    giveaway['vote_counts'][target_user_id] = current_votes
    VOTE_HISTORY.append(vote_record)
    update_user_stats(voter.id, "vote")
    save_data()
    await update_vote_button_in_channel(context, giveaway_id, target_user_id, current_votes)
    return "success", current_votes


async def handle_vote_now(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    try:
        _, _, giveaway_id, target_id = query.data.split("_", 3)
        target_user_id = int(target_id)
    except Exception:
        await query.answer("Invalid vote button.", show_alert=True)
        return

    status, _ = await cast_vote(query.from_user, giveaway_id, target_user_id, context)
    messages = {
        "not_found": "Giveaway not found.",
        "ended": "This giveaway has ended.",
        "candidate_missing": "Candidate not found.",
        "not_member": "Please join the giveaway channel first.",
        "already_voted": "⚠️ Already Voted!",
        "pending_review": "Vote held for admin review.",
    }
    if status == "success":
        await query.answer("Vote recorded!")
        try:
            await query.edit_message_text(
                "✅ <b>VOTED SUCCESSFULLY!</b>\n\nYour vote has been recorded. Thank you for participating.",
                parse_mode="HTML"
            )
        except Exception:
            await context.bot.send_message(chat_id=query.from_user.id, text="✅ VOTED SUCCESSFULLY! Your vote has been recorded.")
    else:
        msg = messages.get(status, "Could not record your vote.")
        await query.answer(msg, show_alert=True)
        if status == "already_voted":
            try:
                await query.edit_message_text("⚠️ <b>ALREADY VOTED!</b>\n\nOnly one vote is allowed per giveaway.", parse_mode="HTML")
            except Exception:
                pass
        elif status == "pending_review":
            try:
                await query.edit_message_text("🛡 <b>VOTE SUBMITTED FOR REVIEW</b>\n\nAn admin will review this vote.", parse_mode="HTML")
            except Exception:
                pass


# Backward-compatible handler for any old callback vote buttons still present in Telegram.
async def handle_vote(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    try:
        _, giveaway_id, target_id = query.data.split("_", 2)
        target_user_id = int(target_id)
    except Exception:
        await query.answer("Invalid vote button.", show_alert=True)
        return
    status, _ = await cast_vote(query.from_user, giveaway_id, target_user_id, context)
    if status == "success":
        await query.answer("Vote recorded!")
        try:
            await context.bot.send_message(chat_id=query.from_user.id, text="✅ VOTED SUCCESSFULLY! Your vote has been recorded.")
        except Exception:
            pass
    else:
        labels = {"already_voted": "⚠️ Already Voted!", "not_member": "Please join the channel first.", "ended": "This giveaway has ended.", "not_found": "Giveaway not found.", "candidate_missing": "Candidate not found.", "pending_review": "Vote held for admin review."}
        await query.answer(labels.get(status, "Could not record vote."), show_alert=True)


async def handle_channel_member_update(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Retract a member's approved vote when they leave the giveaway channel."""
    chat_member_update = update.chat_member
    if not chat_member_update:
        return
    old_status = chat_member_update.old_chat_member.status
    new_status = chat_member_update.new_chat_member.status
    member_statuses = {"member", "administrator", "creator", "restricted"}
    left_statuses = {"left", "kicked"}
    if old_status not in member_statuses or new_status not in left_statuses:
        return

    user = chat_member_update.new_chat_member.user
    channel_id = chat_member_update.chat.id
    display_name = user.full_name or user.first_name or str(user.id)

    for giveaway_id, giveaway in giveaways.items():
        if giveaway.get("ended") or giveaway.get("channel_id") != channel_id:
            continue

        voted_map = giveaway.setdefault("voted_users", {})
        removed_candidate = None
        for candidate_key, voter_ids in list(voted_map.items()):
            normalized = [int(x) for x in (voter_ids if isinstance(voter_ids, list) else list(voter_ids))]
            if user.id in normalized:
                normalized.remove(user.id)
                voted_map[candidate_key] = normalized
                removed_candidate = int(candidate_key)
                break

        if removed_candidate is None:
            continue

        old_count = int(giveaway.get("vote_counts", {}).get(removed_candidate,
                       giveaway.get("vote_counts", {}).get(str(removed_candidate), 0)))
        new_count = max(0, old_count - 1)
        giveaway.setdefault("vote_counts", {})[removed_candidate] = new_count
        VOTE_HISTORY.append({
            "giveaway_id": giveaway_id,
            "voter_id": user.id,
            "candidate_id": removed_candidate,
            "time": datetime.now().isoformat(),
            "status": "retracted_member_left",
        })
        save_data()
        await update_vote_button_in_channel(context, giveaway_id, removed_candidate, new_count)

        candidate_name = giveaway.get("users", {}).get(removed_candidate,
                          giveaway.get("users", {}).get(str(removed_candidate), str(removed_candidate)))
        safe_display_name = html.escape(display_name)
        safe_candidate_name = html.escape(str(candidate_name))
        notice = (
            f"❌ <b>MEMBER LEFT CHANNEL</b>\n\n"
            f"👤 <b>Name:</b> {safe_display_name}\n"
            f"🆔 <b>ID:</b> <code>{user.id}</code>\n"
            f"📌 <b>Status:</b> Left Channel\n"
            f"🗳 <b>Vote removed from:</b> {safe_candidate_name}\n"
            f"📉 <b>Votes:</b> {old_count} → {new_count}"
        )

        # Notify the candidate who had received this person's vote.
        # Telegram permits this DM only if the candidate has started the bot.
        candidate_dm = (
            "❌ <b>A vote was removed from your profile</b>\n\n"
            f"🎁 <b>Giveaway:</b> <code>{html.escape(str(giveaway_id))}</code>\n"
            f"👤 <b>Member:</b> {safe_display_name}\n"
            f"🆔 <b>Member ID:</b> <code>{user.id}</code>\n"
            f"📌 <b>Status:</b> Left Channel\n"
            f"📉 <b>Your votes:</b> {old_count} → {new_count}"
        )
        try:
            await context.bot.send_message(
                chat_id=removed_candidate,
                text=candidate_dm,
                parse_mode="HTML",
            )
        except Exception as dm_error:
            logger.info(
                "Could not DM candidate %s about vote retraction (%s). Candidate may need to start the bot.",
                removed_candidate,
                dm_error,
            )

        reply_to = giveaway.get("announcement_message_id")
        try:
            if reply_to:
                await context.bot.send_message(
                    chat_id=channel_id,
                    text=notice,
                    parse_mode="HTML",
                    reply_to_message_id=reply_to,
                    allow_sending_without_reply=True,
                )
            else:
                raise ValueError("No announcement message id; sending a standalone channel notice")
        except Exception as e:
            logger.info("Reply under giveaway post unavailable for %s (%s); sending a normal channel post.", giveaway_id, e)
            try:
                await context.bot.send_message(chat_id=channel_id, text=notice, parse_mode="HTML")
            except Exception as send_error:
                logger.error("Could not post member-left notice for giveaway %s: %s", giveaway_id, send_error)

# ================= ADMIN COMMANDS ================= #
async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/admin - Show all admin commands"""
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("❌ You are not the owner!")
        return
    
    text = """
<b>👑 ADMIN COMMANDS</b>

<code>/admin</code> - Show this help menu
<code>/broadcast &lt;msg&gt;</code> - Send message to all users
<code>/bc &lt;msg&gt;</code> - Send message to all channels
<code>/ball &lt;msg&gt;</code> - Send to all users + all channels
<code>/stats</code> - Bot statistics
<code>/users</code> - Recent users list
<code>/channels</code> - Channel history
<code>/backup</code> - Manual backup
<code>/settings</code> - Bot settings
<code>/testnotify</code> - Test notification
<code>/clear</code> - Delete all data

<code>/g_management &lt;giveaway_id&gt;</code> - Open giveaway management panel
<code>/add_vote &lt;giveaway_id&gt; &lt;user_id&gt; &lt;votes&gt;</code> - Add votes to user
<code>/remove_vote &lt;giveaway_id&gt; &lt;user_id&gt; &lt;votes&gt;</code> - Remove votes from user

<b>📌 Note:</b> Owner can manage any giveaway secretly
"""
    await update.message.reply_text(text, parse_mode="HTML")

async def bc_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/bc {msg} - Send message to all channels where bot has active giveaways"""
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("❌ You are not the owner!")
        return
    
    if not context.args:
        await update.message.reply_text("❌ Usage: /bc <message>")
        return
    
    msg = ' '.join(context.args)
    await update.message.reply_text(f"🚀 <b>Sending to all channels...</b>\n\nMessage: {msg[:100]}...", parse_mode="HTML")
    
    success = 0
    fail = 0
    channels_sent = set()
    
    for gid, gdata in giveaways.items():
        channel_id = gdata.get('channel_id')
        if channel_id and channel_id not in channels_sent and not gdata.get('ended', False):
            channels_sent.add(channel_id)
            try:
                await context.bot.send_message(chat_id=channel_id, text=msg, parse_mode="HTML", disable_web_page_preview=True)
                success += 1
            except Exception as e:
                logger.error(f"Failed to send to channel {channel_id}: {e}")
                fail += 1
            await asyncio.sleep(0.5)
    
    await update.message.reply_text(
        f"<b>✅ BROADCAST TO CHANNELS COMPLETED!</b>\n\n"
        f"<b>✅ Sent:</b> <code>{success}</code>\n"
        f"<b>❌ Failed:</b> <code>{fail}</code>\n"
        f"<b>📊 Total Channels:</b> <code>{len(channels_sent)}</code>",
        parse_mode="HTML"
    )

async def ball_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/ball {msg} - Send message to all users AND all channels"""
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("❌ You are not the owner!")
        return
    
    if not context.args:
        await update.message.reply_text("❌ Usage: /ball <message>")
        return
    
    msg = ' '.join(context.args)
    await update.message.reply_text(f"🚀 <b>Sending to ALL USERS + ALL CHANNELS...</b>\n\nMessage: {msg[:100]}...", parse_mode="HTML")
    
    # Send to all users
    user_success = 0
    user_fail = 0
    for uid in all_users.keys():
        try:
            await context.bot.send_message(chat_id=int(uid), text=msg, parse_mode="HTML", disable_web_page_preview=True)
            user_success += 1
        except:
            user_fail += 1
        await asyncio.sleep(0.05)
    
    # Send to all channels
    channel_success = 0
    channel_fail = 0
    channels_sent = set()
    
    for gid, gdata in giveaways.items():
        channel_id = gdata.get('channel_id')
        if channel_id and channel_id not in channels_sent and not gdata.get('ended', False):
            channels_sent.add(channel_id)
            try:
                await context.bot.send_message(chat_id=channel_id, text=msg, parse_mode="HTML", disable_web_page_preview=True)
                channel_success += 1
            except Exception as e:
                logger.error(f"Failed to send to channel {channel_id}: {e}")
                channel_fail += 1
            await asyncio.sleep(0.5)
    
    await update.message.reply_text(
        f"<b>✅ BALL BROADCAST COMPLETED!</b>\n\n"
        f"<b>📱 USERS:</b>\n"
        f"   ✅ Sent: <code>{user_success}</code>\n"
        f"   ❌ Failed: <code>{user_fail}</code>\n"
        f"   📊 Total: <code>{len(all_users)}</code>\n\n"
        f"<b>📺 CHANNELS:</b>\n"
        f"   ✅ Sent: <code>{channel_success}</code>\n"
        f"   ❌ Failed: <code>{channel_fail}</code>\n"
        f"   📊 Total: <code>{len(channels_sent)}</code>",
        parse_mode="HTML"
    )

async def g_management_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/g_management {giveaway_id} - Open management panel for any giveaway (owner only)"""
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("❌ You are not the owner!")
        return
    
    if not context.args:
        await update.message.reply_text("❌ Usage: /g_management <giveaway_id>")
        return
    
    giveaway_id = context.args[0]
    if giveaway_id not in giveaways:
        await update.message.reply_text(f"❌ Giveaway '{giveaway_id}' not found!")
        return
    
    giveaway = giveaways[giveaway_id]
    status = "🟢 ACTIVE" if not giveaway.get("ended") else "🔴 ENDED"
    
    keyboard = [
        [
            premium_button("ADD VOTES", callback_data=f"addvotes_{giveaway_id}", emoji_id=EMOJI_ADD_VOTES, style=BUTTON_STYLE_PRIMARY),
            premium_button("REMOVE VOTES", callback_data=f"removevotes_{giveaway_id}", emoji_id=EMOJI_REMOVE_VOTES, style=BUTTON_STYLE_DANGER)
        ],
        [
            premium_button("LEADERBOARD", callback_data=f"leaderboard_{giveaway_id}", emoji_id=EMOJI_LEADERBOARD, style=BUTTON_STYLE_PRIMARY)
        ],
        [
            premium_button("END GIVEAWAY", callback_data=f"endgiveaway_{giveaway_id}", emoji_id=EMOJI_END_GIVEAWAY, style=BUTTON_STYLE_DANGER)
        ]
    ]
    
    await update.message.reply_text(
        text=f"<b><tg-emoji emoji-id='{EMOJI_ARROW}'>➡️</tg-emoji> MANAGEMENT PANEL (ADMIN)</b>\n\n"
             f"<b>Giveaway ID:</b> <code>{giveaway_id}</code>\n"
             f"<b>Status:</b> {status}\n"
             f"<b>Channel:</b> {giveaway.get('channel_display', giveaway.get('channel'))}\n"
             f"<b>Creator:</b> {giveaway.get('creator_name', 'Unknown')}\n"
             f"<b>Joined:</b> {len(giveaway.get('users', {}))}\n"
             f"<b>Total Votes:</b> {sum(giveaway.get('vote_counts', {}).values())}",
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def add_vote_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/add_vote {giveaway_id} {user_id} {votes}"""
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("❌ You are not the owner!")
        return
    
    if len(context.args) != 3:
        await update.message.reply_text("❌ Usage: /add_vote <giveaway_id> <user_id> <votes>")
        return
    
    giveaway_id = context.args[0]
    target_uid = int(context.args[1])
    votes = int(context.args[2])
    
    if giveaway_id not in giveaways:
        await update.message.reply_text(f"❌ Giveaway '{giveaway_id}' not found!")
        return
    
    giveaway = giveaways[giveaway_id]
    if target_uid not in giveaway['users']:
        await update.message.reply_text(f"❌ User {target_uid} not found in this giveaway!")
        return
    
    old_votes = giveaway['vote_counts'].get(target_uid, 0)
    giveaway['vote_counts'][target_uid] = old_votes + votes
    new_votes = giveaway['vote_counts'][target_uid]
    save_data()
    
    await update_vote_button_in_channel(context, giveaway_id, target_uid, new_votes)
    
    await update.message.reply_text(
        f"✅ <b>Votes Added!</b>\n\n"
        f"<b>Giveaway:</b> <code>{giveaway_id}</code>\n"
        f"<b>User:</b> <code>{target_uid}</code> ({giveaway['users'][target_uid]})\n"
        f"<b>Added:</b> +{votes} votes\n"
        f"<b>New Total:</b> {new_votes} votes",
        parse_mode="HTML"
    )

async def remove_vote_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """/remove_vote {giveaway_id} {user_id} {votes}"""
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("❌ You are not the owner!")
        return
    
    if len(context.args) != 3:
        await update.message.reply_text("❌ Usage: /remove_vote <giveaway_id> <user_id> <votes>")
        return
    
    giveaway_id = context.args[0]
    target_uid = int(context.args[1])
    votes = int(context.args[2])
    
    if giveaway_id not in giveaways:
        await update.message.reply_text(f"❌ Giveaway '{giveaway_id}' not found!")
        return
    
    giveaway = giveaways[giveaway_id]
    if target_uid not in giveaway['users']:
        await update.message.reply_text(f"❌ User {target_uid} not found in this giveaway!")
        return
    
    old_votes = giveaway['vote_counts'].get(target_uid, 0)
    giveaway['vote_counts'][target_uid] = max(0, old_votes - votes)
    new_votes = giveaway['vote_counts'][target_uid]
    save_data()
    
    await update_vote_button_in_channel(context, giveaway_id, target_uid, new_votes)
    
    await update.message.reply_text(
        f"✅ <b>Votes Removed!</b>\n\n"
        f"<b>Giveaway:</b> <code>{giveaway_id}</code>\n"
        f"<b>User:</b> <code>{target_uid}</code> ({giveaway['users'][target_uid]})\n"
        f"<b>Removed:</b> -{votes} votes\n"
        f"<b>New Total:</b> {new_votes} votes",
        parse_mode="HTML"
    )

async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("❌ You are not the owner!")
        return
    
    if not context.args:
        admin_sessions[OWNER_ID] = {"step": "waiting_broadcast"}
        await update.message.reply_text(
            "<b>📢 BROADCAST SYSTEM</b>\n\n"
            "Send your message below.\n\n"
            "<b>Supported HTML Tags:</b>\n"
            "<code>&lt;b&gt;bold&lt;/b&gt;</code>\n"
            "<code>&lt;i&gt;italic&lt;/i&gt;</code>\n"
            "<code>&lt;u&gt;underline&lt;/u&gt;</code>\n"
            "<code>&lt;s&gt;strikethrough&lt;/s&gt;</code>\n"
            "<code>&lt;a href='URL'&gt;link&lt;/a&gt;</code>\n"
            "<code>&lt;tg-emoji emoji-id='ID'&gt;🎁&lt;/tg-emoji&gt;</code>\n\n"
            f"<b>Total Users:</b> <code>{len(all_users)}</code>\n\n"
            "Send /cancel to abort.",
            parse_mode="HTML"
        )
        return
    
    msg = ' '.join(context.args)
    await update.message.reply_text(f"🚀 <b>Broadcast started!</b>\n\nTotal users: <code>{len(all_users)}</code>\nThis may take some time...", parse_mode="HTML")
    
    success = 0
    fail = 0
    for uid in all_users.keys():
        try:
            await context.bot.send_message(chat_id=int(uid), text=msg, parse_mode="HTML", disable_web_page_preview=True)
            success += 1
        except:
            fail += 1
        await asyncio.sleep(0.05)
    
    await update.message.reply_text(
        f"<b>✅ BROADCAST COMPLETED!</b>\n\n"
        f"<b>✅ Sent:</b> <code>{success}</code>\n"
        f"<b>❌ Failed:</b> <code>{fail}</code>\n"
        f"<b>📊 Total:</b> <code>{len(all_users)}</code>",
        parse_mode="HTML"
    )

async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("❌ You are not the owner!")
        return
    
    active = sum(1 for g in giveaways.values() if not g.get("ended", False))
    participants = sum(len(g.get("users", {})) for g in giveaways.values())
    votes = sum(sum(g.get("vote_counts", {}).values()) for g in giveaways.values())
    
    text = (
        f"<b><tg-emoji emoji-id='{EMOJI_STATS}'>📊</tg-emoji> BOT STATISTICS</b>\n\n"
        f"<b>👥 Users:</b> <code>{len(all_users)}</code>\n"
        f"<b>🎁 Giveaways:</b> <code>{len(giveaways)}</code>\n"
        f"<b>🟢 Active:</b> <code>{active}</code>\n"
        f"<b>📺 Channels:</b> <code>{len(channel_history)}</code>\n"
        f"<b>👤 Participants:</b> <code>{participants}</code>\n"
        f"<b>🗳️ Votes:</b> <code>{votes}</code>"
    )
    await update.message.reply_text(text, parse_mode="HTML")

async def users_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("❌ You are not the owner!")
        return
    
    users_list = list(all_users.values())[-15:]
    users_list.reverse()
    text = f"<b><tg-emoji emoji-id='{EMOJI_USERS}'>👥</tg-emoji> RECENT USERS</b>\n\n"
    for u in users_list:
        text += f"<b>👤 {u.get('first_name', 'Unknown')}</b>\n   🆔 <code>{u.get('user_id')}</code>\n   📝 @{u.get('username', 'no')}\n   📍 {u.get('source', '?')}\n\n"
    text += f"\n<b>Total Users:</b> <code>{len(all_users)}</code>"
    await update.message.reply_text(text, parse_mode="HTML")

async def channels_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("❌ You are not the owner!")
        return
    
    text = f"<b><tg-emoji emoji-id='{EMOJI_CHANNEL}'>📺</tg-emoji> CHANNEL GIVEAWAY HISTORY</b>\n\n"
    
    text += "<b>🟢 ACTIVE GIVEAWAYS</b>\n"
    text += "<code>─────────────────</code>\n"
    active_found = False
    
    for ch_key, ch_data in channel_history.items():
        active_giveaways = [g for g in ch_data.get("giveaways", []) if g.get("status") == "active"]
        if active_giveaways:
            active_found = True
            text += f"\n<b>📢 {ch_data.get('channel_display', 'Unknown')}</b>\n"
            text += f"   🔍 Type: <code>{ch_data.get('type', 'unknown').upper()}</code>\n"
            text += f"   🆔 ID: <code>{ch_data.get('channel_id', 'N/A')}</code>\n"
            text += f"   👤 Owner: {ch_data.get('created_by_name', 'Unknown')}\n"
            for g in active_giveaways:
                text += f"      • ID: <code>{g.get('giveaway_id', 'N/A')}</code>\n"
                text += f"        📅 Created: {g.get('created_at', '')[:10]}\n"
    
    if not active_found:
        text += "<i>No active giveaways</i>\n"
    
    text += "\n<b>🔴 GIVEAWAY HISTORY</b>\n"
    text += "<code>─────────────────</code>\n"
    ended_found = False
    
    for ch_key, ch_data in list(channel_history.items())[-10:]:
        ended_giveaways = [g for g in ch_data.get("giveaways", []) if g.get("status") == "ended"]
        if ended_giveaways:
            ended_found = True
            text += f"\n<b>📢 {ch_data.get('channel_display', 'Unknown')}</b>\n"
            text += f"   🔍 Type: <code>{ch_data.get('type', 'unknown').upper()}</code>\n"
            text += f"   🆔 ID: <code>{ch_data.get('channel_id', 'N/A')}</code>\n"
            text += f"   👤 Owner: {ch_data.get('created_by_name', 'Unknown')}\n"
            text += f"   🎁 Total: <code>{ch_data.get('total_giveaways', 0)}</code> giveaways\n"
    
    if not ended_found:
        text += "<i>No giveaway history yet</i>\n"
    
    await update.message.reply_text(text, parse_mode="HTML")

async def backup_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("❌ You are not the owner!")
        return
    
    save_data()
    await update.message.reply_text(
        f"<b>✅ BACKUP CREATED!</b>\n\n"
        f"<b>💾 File:</b> <code>{DATA_FILE}</code>\n"
        f"<b>👥 Users:</b> <code>{len(all_users)}</code>\n"
        f"<b>🎁 Giveaways:</b> <code>{len(giveaways)}</code>\n"
        f"<b>📺 Channels:</b> <code>{len(channel_history)}</code>\n\n"
        "<i>Data is automatically saved on every change.</i>",
        parse_mode="HTML"
    )

async def settings_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("❌ You are not the owner!")
        return
    
    await update.message.reply_text(
        f"<b><tg-emoji emoji-id='{EMOJI_SETTINGS}'>⚙️</tg-emoji> SETTINGS</b>\n\n"
        f"<b>Bot Username:</b> @{BOT_USERNAME}\n"
        f"<b>Owner ID:</b> <code>{OWNER_ID}</code>\n"
        f"<b>Data File:</b> <code>{DATA_FILE}</code>\n"
        f"<b>Auto Save:</b> ✅ Enabled\n"
        f"<b>User Tracking:</b> ✅ Enabled\n"
        f"<b>Channel History:</b> ✅ Enabled\n"
        f"<b>Auto Vote Update:</b> ✅ Enabled\n\n"
        "<i>Settings are managed via bot configuration.</i>",
        parse_mode="HTML"
    )

async def testnotify_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("❌ You are not the owner!")
        return
    
    await send_notification_to_owner(context, "🔔 TEST NOTIFICATION", "This is a test notification from your bot!\n\nAll systems working fine.")
    await update.message.reply_text("✅ Test notification sent to owner!", parse_mode="HTML")

async def clear_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not is_admin(user_id):
        await update.message.reply_text("❌ You are not the owner!")
        return
    
    keyboard = InlineKeyboardMarkup([[
        InlineKeyboardButton("✅ CONFIRM CLEAR", callback_data="confirm_clear", style=BUTTON_STYLE_DANGER),
        InlineKeyboardButton("❌ CANCEL", callback_data="main_menu", style=BUTTON_STYLE_PRIMARY)
    ]])
    
    await update.message.reply_text(
        f"<b><tg-emoji emoji-id='{EMOJI_ALERT}'>⚠️</tg-emoji> DANGER ZONE</b>\n\n"
        f"Are you sure you want to clear ALL data?\n\n"
        f"This will delete:\n"
        f"• <code>{len(all_users)}</code> users\n"
        f"• <code>{len(giveaways)}</code> giveaways\n"
        f"• <code>{len(channel_history)}</code> channel histories\n\n"
        f"<b>This action cannot be undone!</b>",
        parse_mode="HTML",
        reply_markup=keyboard
    )

async def confirm_clear_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    user_id = query.from_user.id
    if not is_admin(user_id):
        await query.edit_message_text("❌ You are not the owner!", parse_mode="HTML")
        return
    
    global giveaways, all_users, channel_history, SETTINGS, ADMINS, VOTE_HISTORY, SUSPICIOUS, vote_messages
    giveaways = {}
    all_users = {}
    channel_history = {}
    vote_messages = {}
    save_data()
    
    await query.edit_message_text(
        "✅ <b>All data cleared successfully!</b>\n\nBot data has been reset.",
        parse_mode="HTML"
    )

async def process_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != OWNER_ID or admin_sessions.get(OWNER_ID, {}).get("step") != "waiting_broadcast":
        return
    
    if update.message.text == "/cancel":
        del admin_sessions[OWNER_ID]
        await update.message.reply_text("❌ Broadcast cancelled!", parse_mode="HTML")
        return
    
    msg = update.message.text
    await update.message.reply_text(f"🚀 <b>Broadcast started!</b>\n\nTotal users: <code>{len(all_users)}</code>\nThis may take some time...", parse_mode="HTML")
    
    success = 0
    fail = 0
    for uid in all_users.keys():
        try:
            await context.bot.send_message(chat_id=int(uid), text=msg, parse_mode="HTML", disable_web_page_preview=True)
            success += 1
        except:
            fail += 1
        await asyncio.sleep(0.05)
    
    del admin_sessions[OWNER_ID]
    
    await update.message.reply_text(
        f"<b>✅ BROADCAST COMPLETED!</b>\n\n"
        f"<b>✅ Sent:</b> <code>{success}</code>\n"
        f"<b>❌ Failed:</b> <code>{fail}</code>\n"
        f"<b>📊 Total:</b> <code>{len(all_users)}</code>",
        parse_mode="HTML"
    )

# ================= MAIN MENU ================= #
async def main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    keyboard = [
        [premium_button("CONNECT", url=f"https://t.me/{BOT_USERNAME}?startchannel=true&admin=post_messages", emoji_id=EMOJI_CONNECT, style=BUTTON_STYLE_SUCCESS)],
        [premium_button("CREATE", callback_data="create_giveaway", emoji_id=EMOJI_CREATE, style=BUTTON_STYLE_PRIMARY),
         premium_button("MANAGE", callback_data="my_giveaways", emoji_id=EMOJI_MANAGE, style=BUTTON_STYLE_PRIMARY)]
    ]
    
    await query.edit_message_text(text="<b>🌐 MAIN MENU</b>", parse_mode="HTML", reply_markup=InlineKeyboardMarkup(keyboard))

# ================= BUTTON ROUTER ================= #
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    data = query.data
    logger.info(f"Button: {data}")
    
    if data == "confirm_clear":
        await confirm_clear_callback(update, context)
    elif data == "create_giveaway":
        await create_giveaway_flow(update, context)
    elif data == "cancel_creation":
        await cancel_creation(update, context)
    elif data == "my_giveaways":
        await my_giveaways(update, context)
    elif data == "main_menu":
        await main_menu(update, context)
    elif data.startswith("retry_join_"):
        await retry_join(update, context)
    elif data.startswith("manage_"):
        await manage_giveaway(update, context)
    elif data.startswith("addvotes_"):
        await add_votes_flow(update, context)
    elif data.startswith("removevotes_"):
        await remove_votes_flow(update, context)
    elif data.startswith("leaderboard_"):
        await show_leaderboard(update, context)
    elif data.startswith("endgiveaway_"):
        await end_giveaway(update, context)
    elif data.startswith("confirm_end_"):
        await confirm_end_giveaway(update, context)
    elif data.startswith("join_"):
        await handle_join(update, context)
    elif data.startswith("vote_now_"):
        await handle_vote_now(update, context)
    elif data.startswith("vote_"):
        await handle_vote(update, context)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    
    if user_id == OWNER_ID and admin_sessions.get(OWNER_ID, {}).get("step") == "waiting_broadcast":
        await process_broadcast(update, context)
        return
    
    if user_id in user_sessions and user_sessions[user_id].get("step") == "waiting_channel":
        await process_channel(update, context)
        return
    
    if "vote_giveaway" in context.user_data:
        await process_vote_change(update, context)
        return


# ================= PANDU BOT EXTRA FEATURES =================
async def dashboard_command(update, context):
    if not is_admin(update.effective_user.id): return await update.message.reply_text("Not authorized.")
    active = sum(not g.get("ended", False) for g in giveaways.values())
    total_votes = sum(sum(int(v) for v in g.get("vote_counts", {}).values()) for g in giveaways.values())
    await update.message.reply_text(f"📊 PANDU BOT DASHBOARD\nUsers: {len(all_users)}\nGiveaways: {len(giveaways)}\nActive: {active}\nVotes: {total_votes}\nPending reviews: {len(SUSPICIOUS)}\nAdmins: {1+len(ADMINS)}")

async def setwelcome_command(update, context):
    if not is_admin(update.effective_user.id): return await update.message.reply_text("Not authorized.")
    value = update.message.text.partition(" ")[2].strip()
    if not value: return await update.message.reply_text("Usage: /setwelcome Your welcome text")
    SETTINGS["welcome_text"] = value
    save_data(); await update.message.reply_text("✅ Welcome message updated.")

async def setwelcomepic_command(update, context):
    if not is_admin(update.effective_user.id): return await update.message.reply_text("Not authorized.")
    PENDING_PHOTO[update.effective_user.id] = "welcome_photo"
    await update.message.reply_text("Now send the welcome picture as a photo.")

async def setbanner_command(update, context):
    if not is_admin(update.effective_user.id): return await update.message.reply_text("Not authorized.")
    PENDING_PHOTO[update.effective_user.id] = "banner_photo"
    await update.message.reply_text("Now send the giveaway banner as a photo. It will be saved for future banner use.")

async def photo_feature_handler(update, context):
    uid = update.effective_user.id
    key = PENDING_PHOTO.pop(uid, None)
    if not key or not update.message.photo: return
    SETTINGS[key] = update.message.photo[-1].file_id
    save_data(); await update.message.reply_text("✅ Picture saved.")

async def maintenance_command(update, context):
    if not is_admin(update.effective_user.id): return await update.message.reply_text("Not authorized.")
    arg = context.args[0].lower() if context.args else ""
    if arg not in ("on", "off"): return await update.message.reply_text("Usage: /maintenance on|off")
    SETTINGS["maintenance"] = arg == "on"; save_data()
    await update.message.reply_text(f"Maintenance mode: {arg.upper()}")

async def addadmin_command(update, context):
    if update.effective_user.id != OWNER_ID: return await update.message.reply_text("Owner only.")
    if not context.args or not context.args[0].isdigit(): return await update.message.reply_text("Usage: /addadmin USER_ID")
    ADMINS.add(int(context.args[0])); save_data(); await update.message.reply_text("✅ Admin added.")

async def deladmin_command(update, context):
    if update.effective_user.id != OWNER_ID: return await update.message.reply_text("Owner only.")
    if not context.args or not context.args[0].isdigit(): return await update.message.reply_text("Usage: /deladmin USER_ID")
    ADMINS.discard(int(context.args[0])); save_data(); await update.message.reply_text("✅ Admin removed.")

async def review_command(update, context):
    if not is_admin(update.effective_user.id): return await update.message.reply_text("Not authorized.")
    pending = [x for x in SUSPICIOUS if x.get("status") == "pending"]
    if not pending: return await update.message.reply_text("No pending suspicious votes.")
    lines = ["🛡 PENDING VOTE REVIEWS"]
    for i, item in enumerate(pending[-30:], 1): lines.append(f"{i}. Giveaway {item['giveaway_id']} | voter {item['voter_id']} → candidate {item['candidate_id']} | /approvevote {item['voter_id']} {item['giveaway_id']} {item['candidate_id']} or /rejectvote {item['voter_id']} {item['giveaway_id']} {item['candidate_id']}")
    await update.message.reply_text("\n".join(lines))

async def approvevote_command(update, context):
    if not is_admin(update.effective_user.id): return await update.message.reply_text("Not authorized.")
    if len(context.args) != 3: return await update.message.reply_text("Usage: /approvevote VOTER_ID GIVEAWAY_ID CANDIDATE_ID")
    voter, gid, candidate = int(context.args[0]), context.args[1], int(context.args[2])
    item = next((x for x in SUSPICIOUS if x.get("status")=="pending" and x.get("voter_id")==voter and x.get("giveaway_id")==gid and x.get("candidate_id")==candidate), None)
    if not item or gid not in giveaways: return await update.message.reply_text("Pending vote not found.")
    g = giveaways[gid]; vm = g.setdefault("voted_users", {})
    if any(voter in [int(z) for z in (vals if isinstance(vals,list) else list(vals))] for vals in vm.values()):
        item["status"]="rejected_duplicate"; save_data(); return await update.message.reply_text("Already voted elsewhere in this giveaway; rejected.")
    vm.setdefault(str(candidate), []).append(voter); g["vote_counts"][candidate]=g["vote_counts"].get(candidate, g["vote_counts"].get(str(candidate),0))+1
    item["status"]="approved"; VOTE_HISTORY.append(item); save_data()
    await update.message.reply_text("✅ Vote approved and counted.")

async def rejectvote_command(update, context):
    if not is_admin(update.effective_user.id): return await update.message.reply_text("Not authorized.")
    if len(context.args) != 3: return await update.message.reply_text("Usage: /rejectvote VOTER_ID GIVEAWAY_ID CANDIDATE_ID")
    voter, gid, candidate = int(context.args[0]), context.args[1], int(context.args[2])
    item = next((x for x in SUSPICIOUS if x.get("status")=="pending" and x.get("voter_id")==voter and x.get("giveaway_id")==gid and x.get("candidate_id")==candidate), None)
    if not item: return await update.message.reply_text("Pending vote not found.")
    item["status"]="rejected"; save_data(); await update.message.reply_text("Vote rejected.")

async def history_command(update, context):
    if not is_admin(update.effective_user.id): return await update.message.reply_text("Not authorized.")
    rows = VOTE_HISTORY[-30:]
    if not rows: return await update.message.reply_text("No voting history yet.")
    await update.message.reply_text("🧾 RECENT VOTES\n" + "\n".join(f"{x['time']} | {x['giveaway_id']} | {x['voter_id']} → {x['candidate_id']} | {x['status']}" for x in rows))

async def export_command(update, context):
    if not is_admin(update.effective_user.id): return await update.message.reply_text("Not authorized.")
    output = io.StringIO(); writer = csv.writer(output); writer.writerow(["giveaway_id","voter_id","candidate_id","time","status"])
    for x in VOTE_HISTORY: writer.writerow([x.get("giveaway_id"),x.get("voter_id"),x.get("candidate_id"),x.get("time"),x.get("status")])
    data = io.BytesIO(output.getvalue().encode("utf-8")); data.name = "pandu_voting_results.csv"
    await update.message.reply_document(data, caption="Pandu Bot voting results export")

async def language_command(update, context):
    if not context.args or context.args[0].lower() not in ("en", "te", "hi"):
        return await update.message.reply_text("Usage: /language en|te|hi")
    SETTINGS["language"] = context.args[0].lower(); save_data()
    await update.message.reply_text("Language preference saved. (Welcome text remains admin-customizable.)")


def main():
    if not TOKEN or OWNER_ID <= 0:
        raise SystemExit("Set BOT_TOKEN and OWNER_ID in your .env file before starting.")
    app = Application.builder().token(TOKEN).request(request).build()
    
    # User commands
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("dashboard", dashboard_command))
    app.add_handler(CommandHandler("setwelcome", setwelcome_command))
    app.add_handler(CommandHandler("setwelcomepic", setwelcomepic_command))
    app.add_handler(CommandHandler("setbanner", setbanner_command))
    app.add_handler(CommandHandler("maintenance", maintenance_command))
    app.add_handler(CommandHandler("addadmin", addadmin_command))
    app.add_handler(CommandHandler("deladmin", deladmin_command))
    app.add_handler(CommandHandler("review", review_command))
    app.add_handler(CommandHandler("approvevote", approvevote_command))
    app.add_handler(CommandHandler("rejectvote", rejectvote_command))
    app.add_handler(CommandHandler("history", history_command))
    app.add_handler(CommandHandler("export", export_command))
    app.add_handler(CommandHandler("language", language_command))
    
    # Admin commands
    app.add_handler(CommandHandler("admin", admin_command))
    app.add_handler(CommandHandler("broadcast", broadcast_command))
    app.add_handler(CommandHandler("bc", bc_command))
    app.add_handler(CommandHandler("ball", ball_command))
    app.add_handler(CommandHandler("stats", stats_command))
    app.add_handler(CommandHandler("users", users_command))
    app.add_handler(CommandHandler("channels", channels_command))
    app.add_handler(CommandHandler("backup", backup_command))
    app.add_handler(CommandHandler("settings", settings_command))
    app.add_handler(CommandHandler("testnotify", testnotify_command))
    app.add_handler(CommandHandler("clear", clear_command))
    app.add_handler(CommandHandler("g_management", g_management_command))
    app.add_handler(CommandHandler("add_vote", add_vote_command))
    app.add_handler(CommandHandler("remove_vote", remove_vote_command))
    
    # Receive channel membership changes; bot must be an administrator in each giveaway channel.
    app.add_handler(ChatMemberHandler(handle_channel_member_update, ChatMemberHandler.CHAT_MEMBER))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.PHOTO, photo_feature_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    print("=" * 60)
    print("🤖 PANDU BOT IS ACTIVE!")
    print(f"📌 Bot Username: @{BOT_USERNAME}")
    print(f"👑 Owner ID: {OWNER_ID}")
    print(f"💾 Data File: {DATA_FILE}")
    print("=" * 60)
    print("\n✅ ADMIN COMMANDS:")
    print("   /admin - Show all admin commands")
    print("   /broadcast <msg> - Send to all users")
    print("   /bc <msg> - Send to all channels")
    print("   /ball <msg> - Send to all users + all channels")
    print("   /stats - Bot statistics")
    print("   /users - Recent users list")
    print("   /channels - Channel history")
    print("   /backup - Manual backup")
    print("   /settings - Bot settings")
    print("   /testnotify - Test notification")
    print("   /clear - Delete all data")
    print("   /g_management <id> - Open giveaway panel")
    print("   /add_vote <id> <user_id> <votes> - Add votes")
    print("   /remove_vote <id> <user_id> <votes> - Remove votes")
    print("=" * 60)
    print("\n✅ CHANNEL MEMBERSHIP SYSTEM ADDED:")
    print("   • Checks if user is a channel member before joining")
    print("   • Shows JOIN CHANNEL button if not a member")
    print("   • Shows TRY AGAIN button to re-check membership")
    print("=" * 60)
    
    app.run_polling(allowed_updates=["message", "callback_query", "chat_member"])

if __name__ == "__main__":
    main()