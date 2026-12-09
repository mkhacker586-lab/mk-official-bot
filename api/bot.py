import os
import logging
import asyncio
import datetime
import json
import html
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, BotCommand
from telegram.ext import (
    Application,
    ContextTypes,
    ChatJoinRequestHandler,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    filters,
    ConversationHandler,
)

# Logging setup
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# ==========================================
# ⚙ ADMIN & BOT SETTINGS:
# ==========================================
TELEGRAM_BOT_TOKEN = "8744737316:AAF0YPxMENAUF8RY0OwnhDHhoESJ-Aytsc4"
BOT_NAME = "𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓"
BOT_USERNAME = "@MK_TRADER_OFFICIAL_BOT"
LOG_CHANNEL_ID = -1003724080321
VERIFY_CHANNEL_ID = -1003873965542
BROADCAST_CHANNEL_ID = -1004470268041

CHANNEL_LINK = "https://t.me/+FdbFgVgsoT41ZGU8"
QUOTEX_LINK = "https://broker-qx.pro/?lid=2428520"
ADMIN_USERNAME = "https://t.me/MK_TRADER586"
ADMIN_USER_ID = 7588675873

# Upstash Redis Settings (Vercel Environment Variables mein set karein)
UPSTASH_REDIS_REST_URL = os.environ.get("UPSTASH_REDIS_REST_URL", "").rstrip("/")
UPSTASH_REDIS_REST_TOKEN = os.environ.get("UPSTASH_REDIS_REST_TOKEN", "")
# ==========================================

WAITING_FOR_TRADER_ID = 1

JOIN_COUNTER_KEY = "mk_bot:join_counter"
START_COUNTER_KEY = "mk_bot:start_counter"
USERS_SET_KEY = "mk_bot:users_set"

# Fallback /tmp paths (sirf tab use honge agar Upstash env vars set na hon)
JOIN_COUNTER_FILE = "/tmp/join_counter_mk.txt"
START_COUNTER_FILE = "/tmp/start_counter_mk.txt"
USERS_DB_FILE = "/tmp/users_db_mk.json"


def redis_enabled() -> bool:
    return bool(UPSTASH_REDIS_REST_URL and UPSTASH_REDIS_REST_TOKEN)


def redis_cmd(args: list):
    """Execute a command against Upstash Redis REST API."""
    if not redis_enabled():
        return None
    url = UPSTASH_REDIS_REST_URL
    payload = json.dumps(args).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Authorization": f"Bearer {UPSTASH_REDIS_REST_TOKEN}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=8) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if "error" in data and data["error"]:
                print(f"Upstash Redis error: {data['error']}")
                return None
            return data.get("result")
    except Exception as e:
        print(f"Upstash Redis request error: {e}")
        return None


def ce(emoji_id: str, fallback: str) -> str:
    return f'<tg-emoji emoji-id="{emoji_id}">{fallback}</tg-emoji>'


def btn(text: str, style: str = "primary", emoji_id: str = None, url: str = None, callback_data: str = None) -> InlineKeyboardButton:
    kwargs = {"style": style}
    if emoji_id:
        kwargs["icon_custom_emoji_id"] = str(emoji_id)
    if url:
        return InlineKeyboardButton(text, url=url, api_kwargs=kwargs)
    return InlineKeyboardButton(text, callback_data=callback_data, api_kwargs=kwargs)


def get_next_count(key_or_file: str) -> int:
    if redis_enabled():
        redis_key = JOIN_COUNTER_KEY if "join" in key_or_file else START_COUNTER_KEY
        res = redis_cmd(["INCR", redis_key])
        if res is not None:
            return int(res)

    try:
        count = 1
        if os.path.exists(key_or_file):
            with open(key_or_file, "r") as f:
                content = f.read().strip()
                if content.isdigit():
                    count = int(content) + 1
        with open(key_or_file, "w") as f:
            f.write(str(count))
        return count
    except Exception as e:
        print(f"Counter error: {e}")
        return 1


def get_current_count(key_or_file: str) -> int:
    if redis_enabled():
        redis_key = JOIN_COUNTER_KEY if "join" in key_or_file else START_COUNTER_KEY
        res = redis_cmd(["GET", redis_key])
        if res is not None and str(res).isdigit():
            return int(res)

    try:
        if os.path.exists(key_or_file):
            with open(key_or_file, "r") as f:
                content = f.read().strip()
                if content.isdigit():
                    return int(content)
    except Exception as e:
        print(f"Get counter error: {e}")
    return 0


def save_user_id(user_id: int):
    uid = int(user_id)
    if redis_enabled():
        redis_cmd(["SADD", USERS_SET_KEY, str(uid)])

    try:
        users = set()
        if os.path.exists(USERS_DB_FILE):
            with open(USERS_DB_FILE, "r") as f:
                content = f.read().strip()
                if content:
                    users = set(json.loads(content))
        users.add(uid)
        with open(USERS_DB_FILE, "w") as f:
            f.write(json.dumps(list(users)))
    except Exception as e:
        print(f"User save error: {e}")


def get_all_users() -> set:
    users = set()
    if redis_enabled():
        res = redis_cmd(["SMEMBERS", USERS_SET_KEY])
        if isinstance(res, list):
            for item in res:
                try:
                    users.add(int(item))
                except Exception:
                    pass

    try:
        if os.path.exists(USERS_DB_FILE):
            with open(USERS_DB_FILE, "r") as f:
                content = f.read().strip()
                if content:
                    for item in json.loads(content):
                        users.add(int(item))
    except Exception as e:
        print(f"Get all users error: {e}")

    return users


def get_total_users() -> int:
    if redis_enabled():
        res = redis_cmd(["SCARD", USERS_SET_KEY])
        if res is not None:
            return int(res)
    return len(get_all_users())


# ==========================================
# 🌟 DATA LOG FUNCTION
# ==========================================
async def send_data_to_log_channel(update: Update, context: ContextTypes.DEFAULT_TYPE, source_action: str):
    try:
        user = update.effective_user if update.effective_user else getattr(update.chat_join_request, 'from_user', None)
        if not user:
            return

        user_id = user.id
        save_user_id(user_id)

        username = f"@{user.username}" if user.username else "No Username"
        first_name = user.first_name or "Trader"
        last_name = user.last_name or ""
        full_name = f"{first_name} {last_name}".strip()

        channel_name = "N/A"
        if update.chat_join_request:
            channel_name = update.chat_join_request.chat.title or "Unknown Channel"
        elif update.effective_chat and update.effective_chat.type in ['group', 'supergroup', 'channel']:
            channel_name = update.effective_chat.title or "Unknown Channel"

        if "Join Request" in source_action:
            count_val = get_next_count(JOIN_COUNTER_FILE)
            count_label = f'{ce("5231200819986047254", "📊")} 𝐑𝐞𝐪𝐮𝐞𝐬𝐭𝐬'
        else:
            count_val = get_next_count(START_COUNTER_FILE)
            count_label = f'{ce("5231200819986047254", "📊")} 𝐒𝐭𝐚𝐫𝐭𝐬'

        pkt_time = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5)
        current_time = pkt_time.strftime("%d %b %Y, %I:%M %p")

        log_msg = (
            f'{ce("5438496463044752972", "⭐")} 𝐍𝐄𝐖 𝐔𝐒𝐄𝐑 𝐃𝐀𝐓𝐀 𝐂𝐀𝐏𝐓𝐔𝐑𝐄𝐃 {ce("5438496463044752972", "⭐")}\n'
            f'━━━━━━•❅•°•❈•°•❅•━━━━━━\n'
            f'{ce("5424972470023104089", "🔥")} 𝐁𝐨𝐭 𝐍𝐚𝐦𝐞: {html.escape(str(BOT_NAME))}\n'
            f'{ce("5438496463044752972", "⭐")} 𝐁𝐫𝐚𝐧𝐝: 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑\n'
            f'{ce("5224607267797606837", "⚡")} 𝐔𝐬𝐞𝐫 𝐈𝐃: <code>{user_id}</code>\n'
            f'{ce("5443038326535759644", "💬")} 𝐔𝐬𝐞𝐫𝐧𝐚𝐦𝐞: {html.escape(str(username))}\n'
            f'{ce("5422439311196834318", "💡")} 𝐍𝐚𝐦𝐞: {html.escape(str(full_name))}\n'
            f'{ce("5424818078833715060", "📢")} 𝐂𝐡𝐚𝐧𝐧𝐞𝐥: {html.escape(str(channel_name))}\n'
            f'{count_label}: #{count_val}\n'
            f'{ce("5440621591387980068", "⏳")} 𝐓𝐢𝐦𝐞: {current_time}\n'
            f'{ce("5415655814079723871", "🔝")} 𝐒𝐨𝐮𝐫𝐜𝐞: {html.escape(str(source_action))}\n'
            f'━━━━━━•❅•°•❈•°•❅•━━━━━━\n'
            f'{ce("5424972470023104089", "🔥")} 𝐁𝐨𝐭: {html.escape(str(BOT_USERNAME))} {ce("4996980495100150380", "❤️")}'
        )

        try:
            photos = await context.bot.get_user_profile_photos(user_id=user_id, limit=1)
            if photos.total_count > 0:
                file_id = photos.photos[0][-1].file_id
                await context.bot.send_photo(
                    chat_id=LOG_CHANNEL_ID,
                    photo=file_id,
                    caption=log_msg,
                    parse_mode="HTML"
                )
            else:
                await context.bot.send_message(
                    chat_id=LOG_CHANNEL_ID,
                    text=log_msg + f'\n\n<i>({ce("5447644880824181073", "⚠️")} 𝐔𝐒𝐄𝐑 𝐇𝐀𝐒 𝐍𝐎 𝐏𝐑𝐎𝐅𝐈𝐋𝐄 𝐏𝐇𝐎𝐓𝐎 {ce("5260293700088511294", "🚫")})</i>',
                    parse_mode="HTML"
                )
        except Exception as inner_e:
            print(f"Photo sending error: {inner_e}")
            await context.bot.send_message(
                chat_id=LOG_CHANNEL_ID,
                text=log_msg,
                parse_mode="HTML"
            )
    except Exception as e:
        print(f"Log error: {e}")


# ==========================================
# 📌 MAIN MENU BUTTONS
# ==========================================
def main_menu_keyboard():
    keyboard = [
        [
            btn("𝐎𝐓𝐂 𝐋𝐢𝐯𝐞 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "primary", "5231200819986047254", callback_data="otc_live"),
            btn("𝐀𝐧𝐚𝐥𝐲𝐬𝐢𝐬 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "success", "5449683594425410231", callback_data="analysis_signals"),
        ],
        [
            btn("𝐅𝐮𝐭𝐮𝐫𝐞 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "primary", "5415655814079723871", callback_data="future_signals"),
            btn("𝐅𝐮𝐭𝐮𝐫𝐞 𝐋𝐢𝐬𝐭", "primary", "5397782960512444700", callback_data="future_list"),
        ],
        [
            btn("𝐏𝐞𝐫𝐬𝐨𝐧𝐚𝐥 𝐒𝐞𝐬𝐬𝐢𝐨𝐧𝐬", "primary", "5438496463044752972", callback_data="personal_sessions"),
            btn("𝐋𝐨𝐬𝐬 𝐑𝐞𝐜𝐨𝐯𝐞𝐫𝐲 𝐒𝐞𝐬𝐬𝐢𝐨𝐧𝐬", "danger", "5409048419211682843", callback_data="loss_recovery"),
        ],
        [
            btn("𝐇𝐨𝐰 𝐓𝐨 𝐂𝐑𝐄𝐀𝐓𝐄 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", "5206607081334906820", callback_data="how_to_create"),
            btn("𝐕𝐈𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆", "primary", "5424972470023104089", callback_data="vip_joining"),
        ],
        [
            btn("𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐑𝐔𝐋𝐄𝐒", "primary", "5397782960512444700", callback_data="trading_rules"),
            btn("𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏", "success", "5438496463044752972", callback_data="mk_premium_vip"),
        ],
        [
            btn("𝐃𝐀𝐈𝐋𝐘 𝟑-𝐒𝐓𝐄𝐏 𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃𝐈𝐍𝐆", "success", "5224607267797606837", callback_data="daily_compounding"),
            btn("$𝟑𝟎 𝐓𝐎 $𝟓𝟎𝟎 𝐓𝐎𝐔𝐑𝐍𝐀𝐌𝐄𝐍𝐓", "primary", "5449683594425410231", callback_data="tour_challenge"),
        ],
        [
            btn("𝐀𝐂𝐂𝐎𝐔𝐍𝐓 𝐃𝐄𝐋𝐄𝐓𝐈𝐎𝐍", "danger", "5210952531676504517", callback_data="acc_deleting"),
            btn("𝐀𝐂𝐂𝐎𝐔𝐍𝐓 𝐂𝐑𝐄𝐀𝐓𝐈𝐎𝐍", "primary", "5422439311196834318", callback_data="acc_creation_guidance"),
        ],
        [
            btn("𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐄𝐃𝐔𝐂𝐀𝐓𝐈𝐎𝐍", "primary", "5422439311196834318", callback_data="trading_guidance"),
            btn("𝐓𝐎𝐔𝐑𝐍𝐀𝐌𝐄𝐍𝐓 𝐉𝐎𝐈𝐍𝐈𝐍𝐆", "success", "5415655814079723871", callback_data="tournament_joining"),
        ],
        [
            btn("𝐌.𝐊 𝐃𝐀𝐈𝐋𝐘 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒 𝐓𝐈𝐌𝐈𝐍𝐆𝐒", "primary", "5440621591387980068", callback_data="session_timings"),
        ],
        [
            btn("𝐌.𝐊 𝐀𝐈 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐏𝐑𝐎", "success", "5224607267797606837", callback_data="ai_signals_pro"),
        ],
        [
            btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", "5206607081334906820", callback_data="verify_id_start"),
        ],
        [
            btn("𝐉𝐎𝐈𝐍 𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐂𝐇𝐀𝐍𝐍𝐄𝐋", "success", "5424818078833715060", url=CHANNEL_LINK),
        ],
        [
            btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


# ==========================================
# 🎯 JOIN REQUEST PENDING HANDLER
# ==========================================
async def handle_join_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    req = update.chat_join_request
    if not req:
        return

    user = req.from_user
    await send_data_to_log_channel(update, context, "Channel Join Request")

    real_user_name = html.escape(user.first_name if user and user.first_name else "Trader")

    pending_msg = (
        f'{ce("5438496463044752972", "⭐")} 𝐖𝐄𝐋𝐂𝐎𝐌𝐄 𝐓𝐎 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓 {ce("5438496463044752972", "⭐")}\n\n'
        f'{ce("5424972470023104089", "🔥")} 𝐇𝐄𝐋𝐋𝐎, {real_user_name}!\n\n'
        f'{ce("5440621591387980068", "⏳")} 𝐉𝐎𝐈𝐍 𝐑𝐄𝐐𝐔𝐄𝐒𝐓 𝐏𝐄𝐍𝐃𝐈𝐍𝐆 {ce("5440621591387980068", "⏳")}\n\n'
        f'{ce("5253742260054409879", "✉️")} <b>Your join request has been received and is currently pending admin approval. You\'ll get access once your request is accepted.</b> {ce("4996980495100150380", "❤️")}\n\n'
        f'{ce("5397782960512444700", "📌")} 𝐂𝐎𝐌𝐌𝐔𝐍𝐈𝐓𝐘 𝐆𝐔𝐈𝐃𝐄𝐋𝐈𝐍𝐄𝐒\n\n'
        f'{ce("5224607267797606837", "⚡")} 𝐅𝐎𝐋𝐋𝐎𝐖 𝐀𝐋𝐋 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒\n'
        f'{ce("5440621591387980068", "⏳")} <b>Join on time and stay active during scheduled sessions.</b>\n\n'
        f'{ce("5422439311196834318", "💡")} 𝐒𝐄𝐍𝐃 𝐅𝐄𝐄𝐃𝐁𝐀𝐂𝐊\n'
        f'{ce("5206607081334906820", "✅")} <b>Submit your session feedback after every session.</b>\n\n'
        f'{ce("5231200819986047254", "📊")} 𝐒𝐓𝐀𝐘 𝐔𝐏𝐃𝐀𝐓𝐄𝐃\n'
        f'{ce("5424818078833715060", "📢")} <b>Follow official announcements and market updates.</b>\n\n'
        f'{ce("5443038326535759644", "💬")} 𝐌𝐀𝐈𝐍𝐓𝐀𝐈𝐍 𝐃𝐈𝐒𝐂𝐈𝐏𝐋𝐈𝐍𝐄\n'
        f'{ce("5438496463044752972", "⭐")} <b>Respect community rules and follow the instructions.</b>\n\n'
        f'{ce("5447644880824181073", "⚠️")} 𝐌𝐀𝐍𝐀𝐆𝐄 𝐑𝐈𝐒𝐊 𝐖𝐈𝐒𝐄𝐋𝐘\n'
        f'<b>Never make decisions without understanding the risks.</b>\n\n'
        f'{ce("5415655814079723871", "🔝")} 𝐀𝐂𝐂𝐄𝐒𝐒 𝐀𝐋𝐋 𝐁𝐎𝐓 𝐅𝐄𝐀𝐓𝐔𝐑𝐄𝐒\n\n'
        f'{ce("5449683594425410231", "📈")} 𝐂𝐋𝐈𝐂𝐊 𝐓𝐎 𝐎𝐏𝐄𝐍 𝐁𝐎𝐓 𝐃𝐀𝐒𝐇𝐁𝐎𝐀𝐑𝐃'
    )

    kb = InlineKeyboardMarkup([
        [btn("𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", "5438496463044752972", url=QUOTEX_LINK)],
        [
            btn("𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐒𝐄𝐒𝐒𝐈𝐎𝐍", "primary", "5422439311196834318", url="https://t.me/m/jY55Z4p_Yzhk"),
            btn("𝐋𝐎𝐒𝐒 𝐑𝐄𝐂𝐎𝐕𝐄𝐑𝐘", "danger", "5409048419211682843", url="https://t.me/m/i7Y4TWPaMWZk"),
        ],
        [
            btn("𝐕𝐈𝐏 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐀𝐂𝐂𝐄𝐒𝐒", "primary", "5424972470023104089", url="https://t.me/m/7LE78wShYTc0"),
            btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME),
        ],
        [btn("𝐕𝐈𝐄𝐖 𝐂𝐇𝐀𝐍𝐍𝐄𝐋", "primary", "5424818078833715060", url=CHANNEL_LINK)],
        [btn("𝐎𝐏𝐄𝐍 𝐁𝐎𝐓 𝐃𝐀𝐒𝐇𝐁𝐎𝐀𝐑𝐃", "success", "5415655814079723871", callback_data="pending_open_dashboard")],
    ])

    try:
        await context.bot.send_message(
            chat_id=user.id,
            text=pending_msg,
            reply_markup=kb,
            parse_mode="HTML",
            disable_web_page_preview=True
        )
    except Exception as e:
        print(f"Join request message error: {e}")


# Start Command Handler
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    await send_data_to_log_channel(update, context, "Bot /start Command")

    user_name = html.escape(user.first_name if user and user.first_name else "Trader")
    welcome_text = (
        f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
        f'{ce("5422439311196834318", "💡")} 𝐖𝐄𝐋𝐂𝐎𝐌𝐄 𝐁𝐀𝐂𝐊, {user_name.upper()}!\n\n'
        f'{ce("5447410659077661506", "🌐")} 𝐖𝐄𝐋𝐂𝐎𝐌𝐄 𝐓𝐎 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐇𝐔𝐁 {ce("5424972470023104089", "🔥")}\n\n'
        f'{ce("5231200819986047254", "📊")} <b>Access Trading Signals, Market Analysis, Account Guides, VIP Access, and Bot Features — All In One Place.</b>\n\n'
        f'━━━━━━━━━━━━━━━━━━\n\n'
        f'{ce("5271604874419647061", "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐂𝐇𝐀𝐍𝐍𝐄𝐋:\n'
        f'{CHANNEL_LINK}\n\n'
        f'━━━━━━━━━━━━━━━━━━\n\n'
        f'{ce("5224607267797606837", "⚡")} <b>Stay Connected • Stay Informed</b>\n\n'
        f'{ce("5449683594425410231", "📈")} 𝐒𝐄𝐋𝐄𝐂𝐓 𝐘𝐎𝐔𝐑 𝐃𝐄𝐒𝐈𝐑𝐄𝐃 𝐎𝐏𝐓𝐈𝐎𝐍\n\n'
        f'{ce("5447644880824181073", "⚠️")} <b>Trading involves financial risk. Signals are not guaranteed profits.</b>'
    )
    await update.message.reply_text(welcome_text, reply_markup=main_menu_keyboard(), parse_mode="HTML", disable_web_page_preview=True)


# Channel Command Handler (/channel)
async def channel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    resp_text = (
        f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
        f'{ce("5424818078833715060", "📢")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐂𝐇𝐀𝐍𝐍𝐄𝐋\n\n'
        f'{ce("5224607267797606837", "⚡")} <b>Stay Connected • Stay Informed</b>\n\n'
        f'{ce("5424972470023104089", "🔥")} <b>Get the Latest Trading Updates, Market Analysis, Signal Updates, and Official Announcements.</b>\n\n'
        f'{ce("5449683594425410231", "📈")} 𝐓𝐚𝐩 𝐭𝐡𝐞 𝐁𝐮𝐭𝐭𝐨𝐧 𝐁𝐞𝐥𝐨𝐰 𝐭𝐨 𝐉𝐨𝐢𝐧 𝐎𝐮𝐫 𝐎𝐟𝐟𝐢𝐜𝐢𝐚𝐥 𝐂𝐡𝐚𝐧𝐧𝐞𝐥! {ce("5424818078833715060", "📢")}'
    )
    kb = InlineKeyboardMarkup([
        [btn("𝐉𝐎𝐈𝐍 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐂𝐇𝐀𝐍𝐍𝐄𝐋", "success", "5424818078833715060", url=CHANNEL_LINK)],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
    ])
    await update.message.reply_text(resp_text, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)


# Signals Command Handler (/signals)
async def signals_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    resp_text = (
        f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
        f'{ce("5231200819986047254", "📊")} 𝐋𝐈𝐕𝐄 𝐎𝐓𝐂 & 𝐀𝐍𝐀𝐋𝐘𝐒𝐈𝐒 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐇𝐔𝐁 {ce("5231200819986047254", "📊")}\n\n'
        f'{ce("5422439311196834318", "💡")} <b>Access high-accuracy market predictions and professional technical setups:</b>\n\n'
        f'{ce("5224607267797606837", "⚡")} 𝐋𝐈𝐕𝐄 𝐌𝐀𝐑𝐊𝐄𝐓 𝐓𝐑𝐄𝐍𝐃𝐒:\n<b>Get instant updates on running market sessions and active asset movements.</b>\n\n'
        f'{ce("5449683594425410231", "📈")} 𝐏𝐑𝐈𝐂𝐄 𝐀𝐂𝐓𝐈𝐎𝐍 & 𝐀𝐍𝐀𝐋𝐘𝐒𝐈𝐒:\n<b>Explore detailed support/resistance levels and professional chart breakdowns.</b>\n\n'
        f'{ce("5415655814079723871", "🔝")} 𝐒𝐈𝐆𝐍𝐀𝐋 𝐎𝐏𝐓𝐈𝐎𝐍𝐒:\n<b>Choose between OTC live signals, trend analysis, and future predictions.</b>\n\n'
        f'{ce("5449683594425410231", "📈")} 𝐒𝐄𝐋𝐄𝐂𝐓 𝐘𝐎𝐔𝐑 𝐏𝐑𝐄𝐅𝐄𝐑𝐑𝐄𝐃 𝐎𝐏𝐓𝐈𝐎𝐍 𝐅𝐑𝐎𝐌 𝐓𝐇𝐄 𝐌𝐄𝐍𝐔 𝐁𝐄𝐋𝐎𝐖:'
    )
    kb = InlineKeyboardMarkup([
        [
            btn("𝐎𝐓𝐂 𝐋𝐢𝐯𝐞 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "primary", "5231200819986047254", callback_data="otc_live"),
            btn("𝐀𝐧𝐚𝐥𝐲𝐬𝐢𝐬 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "success", "5449683594425410231", callback_data="analysis_signals"),
        ],
        [btn("𝐅𝐮𝐭𝐮𝐫𝐞 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "primary", "5415655814079723871", callback_data="future_signals")],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
    ])
    await update.message.reply_text(resp_text, reply_markup=kb, parse_mode="HTML")


# VIP Command Handler (/vip)
async def vip_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    resp_text = (
        f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
        f'{ce("5424972470023104089", "🔥")} 𝐕𝐈𝐏 𝐏𝐑𝐎𝐆𝐑𝐀𝐌 & 𝐉𝐎𝐈𝐍𝐈𝐍𝐆\n\n'
        f'{ce("5422439311196834318", "💡")} <b>Unlock exclusive advantages and elevate your trading journey with elite membership:</b>\n\n'
        f'{ce("5231200819986047254", "📊")} <b>Explore Market Analysis, Trading Setups, Signal Updates, and VIP Channel Content.</b>\n\n'
        f'{ce("5271604874419647061", "🔗")} 𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓:\n{QUOTEX_LINK} {ce("5447410659077661506", "🌐")}\n\n'
        f'{ce("5449683594425410231", "📈")} 𝐒𝐄𝐋𝐄𝐂𝐓 𝐀𝐍𝐘 𝐎𝐏𝐓𝐈𝐎𝐍 𝐅𝐑𝐎𝐌 𝐓𝐇𝐄 𝐌𝐄𝐍𝐔 𝐁𝐄𝐋𝐎𝐖:'
    )
    kb = InlineKeyboardMarkup([
        [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", "5438496463044752972", url=QUOTEX_LINK)],
        [btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", "5206607081334906820", callback_data="verify_id_start")],
        [btn("𝐕𝐈𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆", "primary", "5424972470023104089", callback_data="vip_joining")],
        [btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME)],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
    ])
    await update.message.reply_text(resp_text, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)


# Contact Owner Command Handler (/contact)
async def contact_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    contact_text = (
        f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
        f'{ce("5443038326535759644", "💬")} 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐌.𝐊 𝐎𝐖𝐍𝐄𝐑 {ce("5443038326535759644", "💬")}\n\n'
        f'{ce("5422439311196834318", "💡")} <b>If you have any questions, need VIP access approval, or want personal guidance, click the button below to contact the owner directly:</b>\n\n'
        f'{ce("5271604874419647061", "🔗")} 𝐃𝐈𝐑𝐄𝐂𝐓 𝐂𝐎𝐍𝐓𝐀𝐂𝐓:\n{ADMIN_USERNAME} {ce("5447410659077661506", "🌐")}\n\n'
        f'{ce("5449683594425410231", "📈")} 𝐓𝐚𝐩 𝐭𝐡𝐞 "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑 𝐍𝐎𝐖" 𝐛𝐮𝐭𝐭𝐨𝐧 𝐛𝐞𝐥𝐨𝐰! {ce("5206607081334906820", "✅")}'
    )
    kb = InlineKeyboardMarkup([
        [btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑 𝐍𝐎𝐖", "danger", "5424972470023104089", url=ADMIN_USERNAME)],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
    ])
    await update.message.reply_text(contact_text, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)


# Admin Stats Command
async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or user.id != ADMIN_USER_ID:
        return

    total_users = get_total_users()
    start_count = get_current_count(START_COUNTER_FILE)
    join_count = get_current_count(JOIN_COUNTER_FILE)
    storage_mode = "Upstash Redis (Permanent)" if redis_enabled() else "Temporary (/tmp)"

    stats_text = (
        f'{ce("5231200819986047254", "📊")} 𝐁𝐎𝐓 𝐒𝐓𝐀𝐓𝐈𝐒𝐓𝐈𝐂𝐒 & 𝐀𝐍𝐀𝐋𝐘𝐓𝐈𝐂𝐒 {ce("5231200819986047254", "📊")}\n\n'
        f'{ce("5438496463044752972", "⭐")} <b>Total Unique Users:</b> <code>{total_users}</code>\n'
        f'{ce("5415655814079723871", "🔝")} <b>Total /start Count:</b> <code>{start_count}</code>\n'
        f'{ce("5424818078833715060", "📢")} <b>Total Join Requests:</b> <code>{join_count}</code>\n'
        f'{ce("5422439311196834318", "💡")} <b>Storage Mode:</b> <b>{html.escape(storage_mode)}</b>\n\n'
        f'{ce("5224607267797606837", "⚡")} <b>Bot Status:</b> <b>Online & Running</b> {ce("5206607081334906820", "✅")}'
    )
    await update.message.reply_text(stats_text, parse_mode="HTML")


# Admin Broadcast Command
async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or user.id != ADMIN_USER_ID:
        return

    if not context.args:
        await update.message.reply_text(
            f'{ce("5447644880824181073", "⚠️")} <b>Please provide a message to broadcast. Example:</b> <code>/broadcast Hello everyone!</code>',
            parse_mode="HTML"
        )
        return

    broadcast_text = html.escape(" ".join(context.args))

    try:
        users = get_all_users()
        success = 0
        failed = 0
        for uid in users:
            try:
                await context.bot.send_message(chat_id=uid, text=broadcast_text, parse_mode="HTML", disable_web_page_preview=True)
                success += 1
                await asyncio.sleep(0.02)
            except Exception:
                failed += 1

        await update.message.reply_text(
            f'{ce("5206607081334906820", "✅")} 𝐁𝐫𝐨𝐚𝐝𝐜𝐚𝐬𝐭 𝐂𝐨𝐦𝐩𝐥𝐞𝐭𝐞𝐝!\n\n'
            f'{ce("5253742260054409879", "✉️")} <b>Success:</b> <code>{success}</code>\n'
            f'{ce("5210952531676504517", "❌")} <b>Failed:</b> <code>{failed}</code>',
            parse_mode="HTML"
        )
    except Exception as e:
        await update.message.reply_text(
            f'{ce("5210952531676504517", "❌")} <b>Broadcast error:</b> <code>{html.escape(str(e))}</code>',
            parse_mode="HTML"
        )


# Automatic Forwarder from Upcoming Postings Channel
async def forward_channel_posts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        message = update.channel_post or update.edited_channel_post
        if message and message.chat.id == BROADCAST_CHANNEL_ID:
            users = get_all_users()
            for uid in users:
                try:
                    await context.bot.copy_message(
                        chat_id=uid,
                        from_chat_id=message.chat.id,
                        message_id=message.message_id
                    )
                    await asyncio.sleep(0.01)
                except Exception as ex:
                    print(f"Forward error to user {uid}: {ex}")
    except Exception as e:
        print(f"Channel forward handler error: {e}")


# Trader ID Verification Flow via Button
async def verify_id_start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    text = (
        f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
        f'{ce("5206607081334906820", "✅")} 𝐕𝐄𝐑𝐈𝐅𝐘 𝐘𝐎𝐔𝐑 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃 {ce("5206607081334906820", "✅")}\n\n'
        f'<b>Please reply to this message with your 8-digit Quotex Trader ID.</b>\n\n'
        f'<i>(Example: <code>12345678</code>)</i>'
    )
    kb = InlineKeyboardMarkup([
        [btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME)],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
    ])
    sent = await context.bot.send_message(chat_id=query.message.chat.id, text=text, reply_markup=kb, parse_mode="HTML")
    context.user_data["verify_prompt_msg_id"] = sent.message_id
    return WAITING_FOR_TRADER_ID


async def receive_trader_id_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    text_input = update.message.text.strip()

    if not text_input.isdigit() or len(text_input) < 5:
        return

    save_user_id(user.id)
    trader_id = html.escape(text_input)

    try:
        await update.message.delete()
    except Exception as e:
        print(f"Delete user message error: {e}")

    prompt_msg_id = context.user_data.get("verify_prompt_msg_id")
    if prompt_msg_id:
        try:
            await context.bot.delete_message(chat_id=user.id, message_id=prompt_msg_id)
        except Exception:
            pass

    try:
        await context.bot.delete_message(chat_id=user.id, message_id=update.message.message_id - 1)
    except Exception:
        pass

    verify_channel_msg = (
        f'{ce("5438496463044752972", "⭐")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓 {ce("5438496463044752972", "⭐")}\n\n'
        f'{ce("5224607267797606837", "⚡")} ✦ 𝐍𝐄𝐖 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃 𝐒𝐔𝐁𝐌𝐈𝐓𝐓𝐄𝐃 ✦ {ce("5224607267797606837", "⚡")}\n\n'
        f'{ce("5422439311196834318", "💡")} <b>Name:</b> {html.escape(str(user.full_name))}\n'
        f'{ce("5443038326535759644", "💬")} <b>Username:</b> @{html.escape(str(user.username if user.username else "No Username"))}\n'
        f'{ce("5231200819986047254", "📊")} <b>User ID:</b> <code>{user.id}</code>\n'
        f'{ce("5409048419211682843", "💵")} <b>Trader ID:</b> <code>{trader_id}</code>\n'
        f'{ce("5440621591387980068", "⏳")} <b>Status:</b> 𝐏𝐄𝐍𝐃𝐈𝐍𝐆 𝐑𝐄𝐕𝐈𝐄𝐖\n\n'
        f'{ce("5449683594425410231", "📈")} <b>Click below to chat with user or open bot:</b>'
    )

    admin_kb = InlineKeyboardMarkup([
        [btn("💬 𝐂𝐇𝐀𝐓 𝐖𝐈𝐓𝐇 𝐔𝐒𝐄𝐑", "primary", "5443038326535759644", url=f"tg://user?id={user.id}")],
        [btn("🤖 𝐎𝐏𝐄𝐍 𝐓𝐇𝐄 𝐁𝐎𝐓", "success", "5424972470023104089", url="https://t.me/MK_TRADER_OFFICIAL_BOT")],
    ])

    try:
        photos = await context.bot.get_user_profile_photos(user_id=user.id, limit=1)
        if photos.total_count > 0:
            file_id = photos.photos[0][-1].file_id
            await context.bot.send_photo(chat_id=VERIFY_CHANNEL_ID, photo=file_id, caption=verify_channel_msg, reply_markup=admin_kb, parse_mode="HTML")
        else:
            await context.bot.send_message(chat_id=VERIFY_CHANNEL_ID, text=verify_channel_msg, reply_markup=admin_kb, parse_mode="HTML")
    except Exception as e:
        print(f"Verify channel send error: {e}")

    user_success_text = (
        f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
        f'{ce("5206607081334906820", "✅")} ✦ 𝐕𝐄𝐑𝐈𝐅𝐈𝐂𝐀𝐓𝐈𝐎𝐍 𝐈𝐍 𝐏𝐑𝐎𝐆𝐑𝐄𝐒𝐒 ✦\n\n'
        f'<b>Your submission has been successfully received!</b>\n\n'
        f'{ce("5424972470023104089", "🔥")} 𝐒𝐔𝐁𝐌𝐈𝐒𝐒𝐈𝐎𝐍 𝐃𝐄𝐓𝐀𝐈𝐋𝐒\n\n'
        f'{ce("5409048419211682843", "💵")} <b>Trader ID:</b> <code>{trader_id}</code>\n'
        f'{ce("5440621591387980068", "⏳")} <b>Review Status:</b> 𝐏𝐄𝐍𝐃𝐈𝐍𝐆\n'
        f'{ce("5206607081334906820", "✅")} <b>Verification:</b> <b>Admin Review</b>\n\n'
        f'{ce("5422439311196834318", "💡")} <b>Your details are now awaiting admin review. You will receive an update once the verification process is complete.</b>\n\n'
        f'{ce("5443038326535759644", "💬")} 𝐍𝐄𝐄𝐃 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐀𝐒𝐒𝐈𝐒𝐓𝐀𝐍𝐂𝐄?\n\n'
        f'<b>Want direct support from the owner? Tap the button below to get in touch!</b> {ce("5438496463044752972", "⭐")}\n\n'
        f'𝐖𝐀𝐈𝐓𝐈𝐍𝐆 𝐅𝐎𝐑 𝐑𝐄𝐕𝐈𝐄𝐖'
    )

    user_kb = InlineKeyboardMarkup([
        [btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME)],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home_delete")],
    ])

    await context.bot.send_message(chat_id=user.id, text=user_success_text, reply_markup=user_kb, parse_mode="HTML")
    return ConversationHandler.END


async def cancel_verification(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    try:
        await query.message.delete()
    except Exception:
        pass
    return ConversationHandler.END


async def global_text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not update.message or not update.message.text:
        return
    if update.effective_user:
        save_user_id(update.effective_user.id)
    text = update.message.text.strip()
    if text.isdigit() and len(text) >= 5:
        await receive_trader_id_handler(update, context)


# ==========================================
# 📄 BUTTON CALLBACK HANDLER
# ==========================================
async def button_callback_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    if query.from_user:
        save_user_id(query.from_user.id)

    chat_id = query.message.chat.id
    message_id = query.message.message_id
    data = query.data

    if data == "pending_open_dashboard":
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=message_id)
        except Exception as e:
            print(f"Delete pending message error: {e}")

        user_name = html.escape(query.from_user.first_name if query.from_user and query.from_user.first_name else "Trader")
        welcome_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5422439311196834318", "💡")} 𝐖𝐄𝐋𝐂𝐎𝐌𝐄 𝐁𝐀𝐂𝐊, {user_name.upper()}!\n\n'
            f'{ce("5447410659077661506", "🌐")} 𝐖𝐄𝐋𝐂𝐎𝐌𝐄 𝐓𝐎 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐇𝐔𝐁 {ce("5424972470023104089", "🔥")}\n\n'
            f'{ce("5231200819986047254", "📊")} <b>Access Trading Signals, Market Analysis, Account Guides, VIP Access, and Bot Features — All In One Place.</b>\n\n'
            f'━━━━━━━━━━━━━━━━━━\n\n'
            f'{ce("5271604874419647061", "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐂𝐇𝐀𝐍𝐍𝐄𝐋:\n'
            f'{CHANNEL_LINK}\n\n'
            f'━━━━━━━━━━━━━━━━━━\n\n'
            f'{ce("5224607267797606837", "⚡")} <b>Stay Connected • Stay Informed</b>\n\n'
            f'{ce("5449683594425410231", "📈")} 𝐒𝐄𝐋𝐄𝐂𝐓 𝐘𝐎𝐔𝐑 𝐃𝐄𝐒𝐈𝐑𝐄𝐃 𝐎𝐏𝐓𝐈𝐎𝐍\n\n'
            f'{ce("5447644880824181073", "⚠️")} <b>Trading involves financial risk. Signals are not guaranteed profits.</b>'
        )
        await context.bot.send_message(chat_id=chat_id, text=welcome_text, reply_markup=main_menu_keyboard(), parse_mode="HTML", disable_web_page_preview=True)

    elif data == "otc_live":
        loading_msg = await context.bot.send_message(
            chat_id=chat_id,
            text=f'{ce("5375338737028841420", "🔄")} 𝐀𝐧𝐚𝐥𝐲𝐳𝐢𝐧𝐠 𝐎𝐓𝐂 𝐌𝐚𝐫𝐤𝐞𝐭 𝐓𝐫𝐞𝐧𝐝𝐬 & 𝐏𝐫𝐢𝐜𝐞 𝐀𝐜𝐭𝐢𝐨𝐧... <b>Please Wait</b> {ce("5440621591387980068", "⏳")}',
            parse_mode="HTML"
        )
        await asyncio.sleep(2)
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=loading_msg.message_id)
        except Exception:
            pass

        resp_text = (
            f'{ce("5438496463044752972", "⭐")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓 {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5231200819986047254", "📊")} 𝐎𝐓𝐂 𝐋𝐈𝐕𝐄 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐄𝐍𝐆𝐈𝐍𝐄 {ce("5231200819986047254", "📊")}\n\n'
            f'{ce("5422439311196834318", "💡")} <b>Welcome to the professional OTC live trading hub. Here you receive high-accuracy real-time signals optimized for current market session.</b>\n\n'
            f'{ce("5438496463044752972", "⭐")} 𝐀𝐬𝐬𝐞𝐭: <b>USD/PHP (OTC)</b>\n'
            f'{ce("5449683594425410231", "📈")} 𝐃𝐢𝐫𝐞𝐜𝐭𝐢𝐨𝐧: <b>CALL (BUY)</b> {ce("5206607081334906820", "✅")}\n'
            f'{ce("5440621591387980068", "⏳")} 𝐄𝐧𝐭𝐫𝐲 𝐓𝐢𝐦𝐞: <b>Next Candle / 1 Minute Expiry</b>\n'
            f'{ce("5447410659077661506", "🌐")} 𝐓𝐢𝐦𝐞𝐳𝐨𝐧𝐞: <b>Pakistan Standard Time (UTC+05:00)</b>\n'
            f'{ce("5447644880824181073", "⚠️")} 𝐑𝐮𝐥𝐞: <b>1 Step MTG Allowed</b>\n\n'
            f'{ce("5424972470023104089", "🔥")} 𝐀𝐧𝐚𝐥𝐲𝐬𝐭: @MK_TRADER586 {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5449683594425410231", "📈")} <b>Rate your trade performance below:</b>'
        )
        kb = InlineKeyboardMarkup([
            [
                btn("𝐖𝐈𝐍 (𝐈𝐓𝐌)", "success", "5206607081334906820", callback_data="signal_win"),
                btn("𝐋𝐎𝐒𝐒 (𝐎𝐓𝐌)", "danger", "5210952531676504517", callback_data="signal_loss"),
            ],
            [btn("𝐆𝐄𝐍𝐄𝐑𝐀𝐓𝐄 𝐍𝐄𝐖 𝐒𝐈𝐆𝐍𝐀𝐋", "primary", "5375338737028841420", callback_data="otc_live")],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home_delete")],
        ])
        await context.bot.send_message(chat_id=chat_id, text=resp_text, reply_markup=kb, parse_mode="HTML")

    elif data == "analysis_signals":
        loading_msg = await context.bot.send_message(
            chat_id=chat_id,
            text=f'{ce("5375338737028841420", "🔄")} 𝐀𝐧𝐚𝐥𝐲𝐳𝐢𝐧𝐠 𝐎𝐓𝐂 𝐌𝐚𝐫𝐤𝐞𝐭 𝐓𝐫𝐞𝐧𝐝𝐬 & 𝐏𝐫𝐢𝐜𝐞 𝐀𝐜𝐭𝐢𝐨𝐧... <b>Please Wait</b> {ce("5440621591387980068", "⏳")}',
            parse_mode="HTML"
        )
        await asyncio.sleep(2)
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=loading_msg.message_id)
        except Exception:
            pass

        resp_text = (
            f'{ce("5438496463044752972", "⭐")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓 {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5449683594425410231", "📈")} 𝐀𝐍𝐀𝐋𝐘𝐒𝐈𝐒 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐇𝐔𝐁 {ce("5449683594425410231", "📈")}\n\n'
            f'{ce("5422439311196834318", "💡")} <b>Detailed technical and price action market analysis signals for digital options trading.</b>\n\n'
            f'{ce("5438496463044752972", "⭐")} 𝐀𝐬𝐬𝐞𝐭: <b>EUR/USD (Live Market)</b>\n'
            f'{ce("5447183459602669338", "📉")} 𝐃𝐢𝐫𝐞𝐜𝐭𝐢𝐨𝐧: <b>PUT (SELL)</b> {ce("5210952531676504517", "❌")}\n'
            f'{ce("5440621591387980068", "⏳")} 𝐄𝐧𝐭𝐫𝐲: <b>Immediate / 1 Minute Expiry</b>\n'
            f'{ce("5447410659077661506", "🌐")} 𝐓𝐢𝐦𝐞𝐳𝐨𝐧𝐞: <b>Pakistan Standard Time (UTC+05:00)</b>\n'
            f'{ce("5422439311196834318", "💡")} 𝐒𝐞𝐭𝐮𝐩 𝐄𝐱𝐩𝐥𝐚𝐧𝐚𝐭𝐢𝐨𝐧: <b>Strong resistance level rejection accompanied by volume exhaustion.</b>\n\n'
            f'{ce("5424972470023104089", "🔥")} 𝐀𝐧𝐚𝐥𝐲𝐬𝐭: @MK_TRADER586 {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5449683594425410231", "📈")} <b>Rate your trade performance below:</b>'
        )
        kb = InlineKeyboardMarkup([
            [
                btn("𝐖𝐈𝐍 (𝐈𝐓𝐌)", "success", "5206607081334906820", callback_data="signal_win"),
                btn("𝐋𝐎𝐒𝐒 (𝐎𝐓𝐌)", "danger", "5210952531676504517", callback_data="signal_loss"),
            ],
            [btn("𝐆𝐄𝐍𝐄𝐑𝐀𝐓𝐄 𝐍𝐄𝐖 𝐒𝐈𝐆𝐍𝐀𝐋", "primary", "5375338737028841420", callback_data="analysis_signals")],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home_delete")],
        ])
        await context.bot.send_message(chat_id=chat_id, text=resp_text, reply_markup=kb, parse_mode="HTML")

    elif data == "future_signals":
        loading_msg = await context.bot.send_message(
            chat_id=chat_id,
            text=f'{ce("5375338737028841420", "🔄")} 𝐀𝐧𝐚𝐥𝐲𝐳𝐢𝐧𝐠 𝐎𝐓𝐂 𝐌𝐚𝐫𝐤𝐞𝐭 𝐓𝐫𝐞𝐧𝐝𝐬 & 𝐏𝐫𝐢𝐜𝐞 𝐀𝐜𝐭𝐢𝐨𝐧... <b>Please Wait</b> {ce("5440621591387980068", "⏳")}',
            parse_mode="HTML"
        )
        await asyncio.sleep(2)
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=loading_msg.message_id)
        except Exception:
            pass

        now_pkt = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5)
        t1 = (now_pkt + datetime.timedelta(minutes=5)).strftime("%I:%M %p")
        t2 = (now_pkt + datetime.timedelta(minutes=15)).strftime("%I:%M %p")
        t3 = (now_pkt + datetime.timedelta(minutes=25)).strftime("%I:%M %p")
        t4 = (now_pkt + datetime.timedelta(minutes=35)).strftime("%I:%M %p")
        t5 = (now_pkt + datetime.timedelta(minutes=45)).strftime("%I:%M %p")
        t6 = (now_pkt + datetime.timedelta(minutes=55)).strftime("%I:%M %p")
        t7 = (now_pkt + datetime.timedelta(minutes=65)).strftime("%I:%M %p")
        t8 = (now_pkt + datetime.timedelta(minutes=75)).strftime("%I:%M %p")

        up_ico = ce("5449683594425410231", "📈")
        dn_ico = ce("5447183459602669338", "📉")
        tm_ico = ce("5440621591387980068", "⏳")
        dm_ico = ce("5438496463044752972", "⭐")

        resp_text = (
            f'{ce("5438496463044752972", "⭐")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓 {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5415655814079723871", "🔝")} 𝟖 𝐅𝐔𝐓𝐔𝐑𝐄 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐒𝐂𝐇𝐄𝐃𝐔𝐋𝐄 {ce("5415655814079723871", "🔝")}\n\n'
            f'{ce("5231200819986047254", "📊")} 𝐃𝐚𝐭𝐞: <b>Today\'s Live Active Session</b>\n'
            f'{ce("5447410659077661506", "🌐")} 𝐓𝐢𝐦𝐞𝐳𝐨𝐧𝐞: <b>Pakistan Standard Time (UTC+05:00)</b>\n\n'
            f'1. {tm_ico} <b>{t1}</b> | {dm_ico} <b>GBP/USD (OTC)</b> | {up_ico} <b>UP (CALL)</b>\n'
            f'2. {tm_ico} <b>{t2}</b> | {dm_ico} <b>EUR/JPY</b> | {dn_ico} <b>DOWN (PUT)</b>\n'
            f'3. {tm_ico} <b>{t3}</b> | {dm_ico} <b>AUD/CAD (OTC)</b> | {up_ico} <b>UP (CALL)</b>\n'
            f'4. {tm_ico} <b>{t4}</b> | {dm_ico} <b>USD/BDT (OTC)</b> | {dn_ico} <b>DOWN (PUT)</b>\n'
            f'5. {tm_ico} <b>{t5}</b> | {dm_ico} <b>EUR/CAD</b> | {up_ico} <b>UP (CALL)</b>\n'
            f'6. {tm_ico} <b>{t6}</b> | {dm_ico} <b>NZD/USD (OTC)</b> | {dn_ico} <b>DOWN (PUT)</b>\n'
            f'7. {tm_ico} <b>{t7}</b> | {dm_ico} <b>EUR/GBP</b> | {up_ico} <b>UP (CALL)</b>\n'
            f'8. {tm_ico} <b>{t8}</b> | {dm_ico} <b>USD/JPY (OTC)</b> | {dn_ico} <b>DOWN (PUT)</b>\n\n'
            f'{ce("5424972470023104089", "🔥")} 𝐀𝐧𝐚𝐥𝐲𝐬𝐭: @MK_TRADER586 {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5447644880824181073", "⚠️")} 𝐍𝐨𝐭𝐞: <b>Follow strict risk management and prepare your entries ahead of time.</b>'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐑𝐄𝐅𝐑𝐄𝐒𝐇 𝐒𝐂𝐇𝐄𝐃𝐔𝐋𝐄", "primary", "5375338737028841420", callback_data="future_signals")],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home_delete")],
        ])
        await context.bot.send_message(chat_id=chat_id, text=resp_text, reply_markup=kb, parse_mode="HTML")

    elif data == "ai_signals_pro":
        resp_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5224607267797606837", "⚡")} 𝐌.𝐊 𝐀𝐈 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐏𝐑𝐎 {ce("5224607267797606837", "⚡")}\n\n'
            f'{ce("5415655814079723871", "🔝")} 𝐄𝐋𝐄𝐕𝐀𝐓𝐄 𝐘𝐎𝐔𝐑 𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐆𝐀𝐌𝐄!\n\n'
            f'{ce("5231200819986047254", "📊")} <b>Explore AI-assisted trading signals and market insights with our premium signals bot, designed for traders who want a smarter trading experience.</b> {ce("5224607267797606837", "⚡")}\n\n'
            f'{ce("5438496463044752972", "⭐")} 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐀𝐂𝐂𝐄𝐒𝐒:\n'
            f'{ce("5409048419211682843", "💵")} 𝐒𝐔𝐁𝐒𝐂𝐑𝐈𝐏𝐓𝐈𝐎𝐍 𝐅𝐄𝐄: <b>$20 ONLY</b>\n\n'
            f'{ce("5397782960512444700", "📌")} 𝐇𝐎𝐖 𝐓𝐎 𝐉𝐎𝐈𝐍:\n'
            f'1. {ce("5409048419211682843", "💵")} <b>Complete your $20 subscription payment.</b>\n'
            f'2. {ce("5253742260054409879", "✉️")} <b>Send your payment receipt to the owner.</b>\n'
            f'3. {ce("5206607081334906820", "✅")} <b>Wait for instant payment verification.</b>\n'
            f'4. {ce("5224607267797606837", "⚡")} <b>Receive full instructions to access the bot!</b>\n\n'
            f'{ce("5438496463044752972", "⭐")} 𝐌.𝐊 𝐀𝐈 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐏𝐑𝐎\n'
            f'{ce("5422439311196834318", "💡")} 𝐒𝐌𝐀𝐑𝐓 𝐈𝐍𝐒𝐈𝐆𝐇𝐓𝐒 • 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐀𝐂𝐂𝐄𝐒𝐒 {ce("5422439311196834318", "💡")}\n\n'
            f'{ce("5443038326535759644", "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏 𝐎𝐑 𝐑𝐄𝐀𝐃𝐘 𝐓𝐎 𝐏𝐀𝐘?\n'
            f'<b>Tap the "𝐏𝐀𝐘𝐌𝐄𝐍𝐓" or "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below!</b> {ce("5206607081334906820", "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏 𝐋𝐈𝐍𝐊", "success", "5438496463044752972", url=QUOTEX_LINK)],
            [
                btn("𝐏𝐀𝐘𝐌𝐄𝐍𝐓", "primary", "5409048419211682843", url=ADMIN_USERNAME),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "future_list":
        resp_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5397782960512444700", "📌")} 𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐈𝐍𝐅𝐎𝐑𝐌𝐀𝐓𝐈𝐎𝐍 & 𝐅𝐔𝐓𝐔𝐑𝐄 𝐋𝐈𝐒𝐓 {ce("5397782960512444700", "📌")}\n\n'
            f'{ce("5422439311196834318", "💡")} <b>Everything you need to master the market — essential insights, asset analysis, and pro guidance all in one place:</b>\n\n'
            f'{ce("5438496463044752972", "⭐")} 𝐀𝐒𝐒𝐄𝐓 𝐃𝐈𝐑𝐄𝐂𝐓𝐎𝐑𝐘:\n<b>Explore major currency pairs, OTC assets, and high-yield market instruments.</b>\n\n'
            f'{ce("5447410659077661506", "🌐")} 𝐌𝐀𝐑𝐊𝐄𝐓 𝐓𝐈𝐌𝐈𝐍𝐆𝐒:\n<b>Optimize your setups across Asian, London, and New York trading sessions.</b>\n\n'
            f'{ce("5449683594425410231", "📈")} 𝐏𝐑𝐈𝐂𝐄 𝐀𝐂𝐓𝐈𝐎𝐍 𝐆𝐔𝐈𝐃𝐄:\n<b>Master key chart patterns, market trends, and high-probability price movements.</b>\n\n'
            f'{ce("5447644880824181073", "⚠️")} 𝐑𝐈𝐒𝐊 𝐀𝐖𝐀𝐑𝐄𝐍𝐄𝐒𝐒:\n<b>Implement strict capital protection rules and disciplined decision-making.</b>\n\n'
            f'{ce("5440621591387980068", "⏳")} 𝐄𝐗𝐏𝐈𝐑𝐘 𝐓𝐈𝐌𝐄 𝐆𝐔𝐈𝐃𝐄:\n<b>Understand 1-minute and 5-minute execution strategies and key differences.</b>\n\n'
            f'{ce("5422439311196834318", "💡")} 𝐏𝐑𝐎 𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐓𝐄𝐑𝐌𝐒:\n<b>Learn essential market vocabulary, technical terms, and core definitions.</b>\n\n'
            f'{ce("5271604874419647061", "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐑𝐄𝐆𝐈𝐒𝐓𝐑𝐀𝐓𝐈𝐎𝐍 𝐋𝐈𝐍𝐊:\n{QUOTEX_LINK} {ce("5447410659077661506", "🌐")}\n\n'
            f'{ce("5443038326535759644", "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏?\n<b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below for direct assistance!</b> {ce("5206607081334906820", "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄", "primary", "5422439311196834318", callback_data="trading_guidance")],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "personal_sessions":
        resp_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5422439311196834318", "💡")} 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒 & 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄 {ce("5422439311196834318", "💡")}\n\n'
            f'{ce("5224607267797606837", "⚡")} <b>Get exclusive one-to-one personal sessions with M.K TRADER and experience direct mentorship, individual attention & personalized market guidance.</b>\n\n'
            f'{ce("5438496463044752972", "⭐")} 𝐎𝐍𝐄-𝐓𝐎-𝐎𝐍𝐄 𝐌𝐄𝐍𝐓𝐎𝐑𝐒𝐇𝐈𝐏\n<b>Enjoy private sessions with direct interaction and personal guidance.</b>\n\n'
            f'{ce("5231200819986047254", "📊")} 𝐈𝐍𝐃𝐈𝐕𝐈𝐃𝐔𝐀𝐋 𝐌𝐀𝐑𝐊𝐄𝐓 𝐀𝐍𝐀𝐋𝐘𝐒𝐈𝐒\n<b>Discuss chart patterns, market movements & trading strategies personally.</b>\n\n'
            f'{ce("5449683594425410231", "📈")} 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋𝐈𝐙𝐄𝐃 𝐒𝐄𝐒𝐒𝐈𝐎𝐍 𝐏𝐋𝐀𝐍\n<b>Sessions arranged according to your availability and learning requirements.</b>\n\n'
            f'{ce("5422439311196834318", "💡")} 𝐃𝐈𝐑𝐄𝐂𝐓 𝐏𝐑𝐎𝐅𝐄𝐒𝐒𝐈𝐎𝐍𝐀𝐋 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄\n<b>Get personal attention on trading psychology, discipline & risk management.</b>\n\n'
            f'{ce("5438496463044752972", "⭐")} 𝐄𝐗𝐂𝐋𝐔𝐒𝐈𝐕𝐄 𝐕𝐈𝐏 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐀𝐂𝐂𝐄𝐒𝐒\n<b>A private learning experience with direct communication and dedicated mentorship.</b>\n\n'
            f'{ce("5424972470023104089", "🔥")} 𝐘𝐎𝐔𝐑 𝐒𝐄𝐒𝐒𝐈𝐎𝐍. 𝐘𝐎𝐔𝐑 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄. 𝐘𝐎𝐔𝐑 𝐋𝐄𝐀𝐑𝐍𝐈𝐍𝐆.\n\n'
            f'{ce("5449683594425410231", "📈")} 𝐂𝐋𝐈𝐂𝐊 𝐁𝐄𝐋𝐎𝐖 𝐓𝐎 𝐔𝐍𝐋𝐎𝐂𝐊 𝐕𝐈𝐏 𝐃𝐄𝐓𝐀𝐈𝐋𝐒 𝐎𝐑 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐅𝐎𝐑 𝐘𝐎𝐔𝐑 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐒𝐄𝐒𝐒𝐈𝐎𝐍:'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", "5438496463044752972", url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", "5206607081334906820", callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME),
            ],
            [btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐅𝐎𝐑 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐒𝐄𝐒𝐒𝐈𝐎𝐍", "primary", "5443038326535759644", url=ADMIN_USERNAME)],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "loss_recovery":
        resp_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5409048419211682843", "💵")} 𝐋𝐎𝐒𝐒 𝐑𝐄𝐂𝐎𝐕𝐄𝐑𝐘 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒 & 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄 {ce("5409048419211682843", "💵")}\n\n'
            f'{ce("5422439311196834318", "💡")} <b>Faced trading losses? Get dedicated one-to-one recovery guidance with M.K TRADER. Review previous trades, understand what went wrong & learn a more disciplined approach before making your next decision.</b>\n\n'
            f'{ce("5447183459602669338", "📉")} 𝐏𝐑𝐄𝐕𝐈𝐎𝐔𝐒 𝐋𝐎𝐒𝐒 𝐀𝐍𝐀𝐋𝐘𝐒𝐈𝐒\n<b>• Detailed review of previous trades and mistakes.</b>\n\n'
            f'{ce("5438496463044752972", "⭐")} 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐑𝐄𝐂𝐎𝐕𝐄𝐑𝐘 𝐏𝐋𝐀𝐍𝐍𝐈𝐍𝐆\n<b>• Individual guidance to review your situation and plan your next steps responsibly.</b>\n\n'
            f'{ce("5422439311196834318", "💡")} 𝐄𝐌𝐎𝐓𝐈𝐎𝐍𝐀𝐋 𝐂𝐎𝐍𝐓𝐑𝐎𝐋 & 𝐃𝐈𝐒𝐂𝐈𝐏𝐋𝐈𝐍𝐄\n<b>• Learn to avoid revenge trading and impulsive decisions.</b>\n\n'
            f'{ce("5447644880824181073", "⚠️")} 𝐑𝐈𝐒𝐊 𝐌𝐀𝐍𝐀𝐆𝐄𝐌𝐄𝐍𝐓\n<b>• Understand risk limits and protect yourself from further unnecessary exposure.</b>\n\n'
            f'{ce("5224607267797606837", "⚡")} 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐕𝐈𝐏 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄\n<b>• Get one-to-one educational support and individual trade reviews.</b>\n\n'
            f'{ce("5438496463044752972", "⭐")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 — 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄\n\n'
            f'{ce("5449683594425410231", "📈")} 𝐂𝐋𝐈𝐂𝐊 𝐁𝐄𝐋𝐎𝐖 𝐓𝐎 𝐄𝐗𝐏𝐋𝐎𝐑𝐄 𝐕𝐈𝐏 𝐑𝐄𝐂𝐎𝐕𝐄𝐑𝐘 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒 𝐎𝐑 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐓𝐇𝐄 𝐎𝐖𝐍𝐄𝐑'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", "5438496463044752972", url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", "5206607081334906820", callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "how_to_create":
        resp_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5224607267797606837", "⚡")} 𝐇𝐎𝐖 𝐓𝐎 𝐂𝐑𝐄𝐀𝐓𝐄 𝐀𝐍𝐃 𝐕𝐄𝐑𝐈𝐅𝐘 𝐘𝐎𝐔𝐑 𝐀𝐂𝐂𝐎𝐔𝐍𝐓 {ce("5224607267797606837", "⚡")}\n\n'
            f'{ce("5422439311196834318", "💡")} <b>Follow these simple steps to activate your VIP access:</b>\n\n'
            f'1. {ce("5206607081334906820", "✅")} 𝐂𝐑𝐄𝐀𝐓𝐄 𝐀𝐂𝐂𝐎𝐔𝐍𝐓: <b>Register your new account using the secure link provided below.</b>\n\n'
            f'2. {ce("5206607081334906820", "✅")} 𝐂𝐎𝐌𝐏𝐋𝐄𝐓𝐄 𝐒𝐄𝐓𝐔𝐏: <b>Finish your profile setup and complete your KYC identity verification.</b>\n\n'
            f'3. {ce("5206607081334906820", "✅")} 𝐂𝐎𝐏𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃: <b>Go to your account dashboard and copy your official 8-digit Trader ID.</b>\n\n'
            f'4. {ce("5206607081334906820", "✅")} 𝐒𝐔𝐁𝐌𝐈𝐓 𝐅𝐎𝐑 𝐕𝐄𝐑𝐈𝐅𝐈𝐂𝐀𝐓𝐈𝐎𝐍: <b>Tap "𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃" below and submit your ID to the bot.</b>\n\n'
            f'5. {ce("5206607081334906820", "✅")} 𝐔𝐍𝐋𝐎𝐂𝐊 𝐕𝐈𝐏 𝐀𝐂𝐂𝐄𝐒𝐒: <b>Once verified by the team, your full VIP membership will be activated automatically!</b>\n\n'
            f'{ce("5271604874419647061", "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐑𝐄𝐆𝐈𝐒𝐓𝐑𝐀𝐓𝐈𝐎𝐍 𝐋𝐈𝐍𝐊:\n{QUOTEX_LINK} {ce("5447410659077661506", "🌐")}\n\n'
            f'{ce("5443038326535759644", "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏? <b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below to message support directly!</b> {ce("5206607081334906820", "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", "5438496463044752972", url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", "5206607081334906820", callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "vip_joining":
        resp_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5424972470023104089", "🔥")} 𝐕𝐈𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆 & 𝐄𝐋𝐈𝐆𝐈𝐁𝐈𝐋𝐈𝐓𝐘 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄 {ce("5424972470023104089", "🔥")}\n\n'
            f'{ce("5422439311196834318", "💡")} <b>Unlock elite financial benefits with M.K VIP Membership:</b>\n\n'
            f'{ce("5224607267797606837", "⚡")} <b>24/7 Private High-Accuracy Signals Feed</b>\n'
            f'{ce("5231200819986047254", "📊")} <b>Automated AI Trading Bot Full Access</b>\n'
            f'{ce("5449683594425410231", "📈")} <b>Exclusive Compound Sessions & Mentorship</b>\n\n'
            f'{ce("5397782960512444700", "📌")} 𝐒𝐓𝐄𝐏-𝐁𝐘-𝐒𝐓𝐄𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆 𝐆𝐔𝐈𝐃𝐄:\n\n'
            f'1. {ce("5206607081334906820", "✅")} 𝐂𝐑𝐄𝐀𝐓𝐄 𝐀𝐂𝐂𝐎𝐔𝐍𝐓: <b>Register your new account using the secure link provided below.</b>\n\n'
            f'2. {ce("5206607081334906820", "✅")} 𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃: <b>Complete profile setup, then tap "𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃" below to submit your 8-digit ID.</b>\n\n'
            f'3. {ce("5206607081334906820", "✅")} 𝐈𝐍𝐒𝐓𝐀𝐍𝐓 𝐀𝐂𝐂𝐄𝐒𝐒: <b>Get instant approval and unlock full VIP trading privileges!</b>\n\n'
            f'{ce("5271604874419647061", "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐑𝐄𝐆𝐈𝐒𝐓𝐑𝐀𝐓𝐈𝐎𝐍 𝐋𝐈𝐍𝐊:\n{QUOTEX_LINK} {ce("5447410659077661506", "🌐")}\n\n'
            f'{ce("5443038326535759644", "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏? <b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below for direct assistance!</b> {ce("5206607081334906820", "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", "5438496463044752972", url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", "5206607081334906820", callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "trading_rules":
        resp_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5397782960512444700", "📌")} 𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐑𝐔𝐋𝐄𝐒 & 𝐏𝐒𝐘𝐂𝐇𝐎𝐋𝐎𝐆𝐘 𝐆𝐔𝐈𝐃𝐄 {ce("5397782960512444700", "📌")}\n\n'
            f'{ce("5422439311196834318", "💡")} <b>Build a professional trading mindset and protect your capital with core discipline:</b>\n\n'
            f'{ce("5422439311196834318", "💡")} 𝐄𝐌𝐎𝐓𝐈𝐎𝐍𝐀𝐋 𝐂𝐎𝐍𝐓𝐑𝐎𝐋: <b>Never trade with revenge mindset after a loss. Stay calm and stick to your strategy.</b>\n\n'
            f'{ce("5447644880824181073", "⚠️")} 𝐓𝐇𝐑𝐄𝐄-𝐋𝐎𝐒𝐒 𝐒𝐓𝐎𝐏 𝐑𝐔𝐋𝐄: <b>If you hit 3 consecutive losses, close your charts immediately and take a break.</b>\n\n'
            f'{ce("5449683594425410231", "📈")} 𝐃𝐀𝐈𝐋𝐘 𝐓𝐀𝐑𝐆𝐄𝐓 𝐃𝐈𝐒𝐂𝐈𝐏𝐋𝐈𝐍𝐄: <b>Set daily profit goals. Once your target is achieved, stop trading and protect your gains.</b>\n\n'
            f'{ce("5231200819986047254", "📊")} 𝐂𝐀𝐏𝐈𝐓𝐀𝐋 𝐏𝐑𝐎𝐓𝐄𝐂𝐓𝐈𝐎𝐍: <b>Never risk more than 2% to 5% of your total account balance on a single trade.</b>\n\n'
            f'{ce("5443038326535759644", "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏? <b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below for direct assistance!</b> {ce("5206607081334906820", "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME),
                btn("𝐕𝐈𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆", "success", "5438496463044752972", callback_data="vip_joining"),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "mk_premium_vip":
        resp_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5424972470023104089", "🔥")} 𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏 𝐌𝐄𝐌𝐁𝐄𝐑𝐒𝐇𝐈𝐏 {ce("5424972470023104089", "🔥")}\n\n'
            f'{ce("5422439311196834318", "💡")} <b>Elevate your trading with exclusive VIP access, high-precision signals, and daily market analysis!</b>\n\n'
            f'{ce("5231200819986047254", "📊")} 𝐕𝐈𝐏 𝐄𝐗𝐂𝐋𝐔𝐒𝐈𝐕𝐄 𝐅𝐄𝐀𝐓𝐔𝐑𝐄𝐒:\n'
            f'{ce("5224607267797606837", "⚡")} <b>Daily 90%+ Accuracy Signal Setups</b>\n'
            f'{ce("5449683594425410231", "📈")} <b>Private Risk & Money Management Plan</b>\n'
            f'{ce("5206607081334906820", "✅")} <b>One-on-One Direct Trading Support</b>\n\n'
            f'{ce("5397782960512444700", "📌")} 𝐒𝐓𝐄𝐏-𝐁𝐘-𝐒𝐓𝐄𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆 𝐆𝐔𝐈𝐃𝐄:\n\n'
            f'1. {ce("5206607081334906820", "✅")} 𝐂𝐑𝐄𝐀𝐓𝐄 𝐀𝐂𝐂𝐎𝐔𝐍𝐓: <b>Register your new account using the secure link provided below.</b>\n\n'
            f'2. {ce("5206607081334906820", "✅")} 𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃: <b>Complete profile setup, then tap "𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃" below to submit your 8-digit ID.</b>\n\n'
            f'3. {ce("5206607081334906820", "✅")} 𝐈𝐍𝐒𝐓𝐀𝐍𝐓 𝐀𝐂𝐂𝐄𝐒𝐒: <b>Get instant approval and unlock full VIP trading privileges!</b>\n\n'
            f'{ce("5271604874419647061", "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐑𝐄𝐆𝐈𝐒𝐓𝐑𝐀𝐓𝐈𝐎𝐍 𝐋𝐈𝐍𝐊:\n{QUOTEX_LINK} {ce("5447410659077661506", "🌐")}\n\n'
            f'{ce("5443038326535759644", "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏? <b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below for direct assistance!</b> {ce("5206607081334906820", "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", "5438496463044752972", url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", "5206607081334906820", callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "daily_compounding":
        resp_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5424818078833715060", "📢")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃𝐈𝐍𝐆 𝐀𝐍𝐍𝐎𝐔𝐍𝐂𝐄𝐌𝐄𝐍𝐓 {ce("5424818078833715060", "📢")}\n\n'
            f'{ce("5224607267797606837", "⚡")} 𝐃𝐀𝐈𝐋𝐘 𝟑-𝐒𝐓𝐄𝐏 𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃𝐈𝐍𝐆 𝐒𝐘𝐒𝐓𝐄𝐌 {ce("5224607267797606837", "⚡")}\n\n'
            f'{ce("5422439311196834318", "💡")} <b>Ready to scale your capital with strict discipline? Join our compounding project today!</b>\n\n'
            f'{ce("5231200819986047254", "📊")} 𝐒𝐘𝐒𝐓𝐄𝐌 𝐑𝐔𝐋𝐄𝐒:\n'
            f'{ce("5210952531676504517", "❌")} <b>No random entries & zero overtrading</b>\n'
            f'{ce("5224607267797606837", "⚡")} <b>Accurate entry selection & risk control</b>\n'
            f'{ce("5449683594425410231", "📈")} <b>Profit lock & capital growth strategy</b>\n'
            f'{ce("5447644880824181073", "⚠️")} <b>Strict discipline & planned execution</b>\n\n'
            f'{ce("5231200819986047254", "📊")} 𝐖𝐇𝐀𝐓 𝐘𝐎𝐔 𝐖𝐈𝐋𝐋 𝐆𝐄𝐓:\n'
            f'{ce("5206607081334906820", "✅")} <b>Daily high-accuracy signal setups</b>\n'
            f'{ce("5206607081334906820", "✅")} <b>Professional risk control protocols</b>\n'
            f'{ce("5206607081334906820", "✅")} <b>Structured step-by-step compounding plan</b>\n\n'
            f'{ce("5438496463044752972", "⭐")} <b>VIP access to private compounding group included</b>\n'
            f'{ce("5224607267797606837", "⚡")} <b>Only serious traders should join this project</b>\n\n'
            f'{ce("5447410659077661506", "🌐")} 𝐇𝐎𝐖 𝐓𝐎 𝐉𝐎𝐈𝐍 𝐓𝐇𝐈𝐒 𝐏𝐑𝐎𝐉𝐄𝐂𝐓:\n\n'
            f'1. {ce("5271604874419647061", "🔗")} 𝐑𝐄𝐆𝐈𝐒𝐓𝐄𝐑 𝐘𝐎𝐔𝐑 𝐀𝐂𝐂𝐎𝐔𝐍𝐓:\n{QUOTEX_LINK} {ce("5447410659077661506", "🌐")}\n\n'
            f'2. {ce("5206607081334906820", "✅")} 𝐃𝐄𝐏𝐎𝐒𝐈𝐓 & 𝐒𝐄𝐍𝐃 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃: <b>Tap the "𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃" button below!</b> {ce("5206607081334906820", "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", "5438496463044752972", url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", "5206607081334906820", callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "tour_challenge":
        resp_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5424818078833715060", "📢")} 𝐈𝐌𝐏𝐎𝐑𝐓𝐀𝐍𝐓 𝐓𝐎𝐔𝐑𝐍𝐀𝐌𝐄𝐍𝐓 𝐀𝐍𝐍𝐎𝐔𝐍𝐂𝐄𝐌𝐄𝐍𝐓 {ce("5424818078833715060", "📢")}\n\n'
            f'{ce("5409048419211682843", "💵")} 𝐒𝐓𝐀𝐑𝐓: $𝟑𝟎  ➔  {ce("5415655814079723871", "🔝")} 𝐓𝐀𝐑𝐆𝐄𝐓: $𝟓𝟎𝟎 𝐈𝐍 (𝟕-𝐃𝐀𝐘 𝐂𝐇𝐀𝐋𝐋𝐄𝐍𝐆𝐄)\n\n'
            f'{ce("5422439311196834318", "💡")} <b>Think you have strong trading skills? Join our exclusive 7-day challenge and grow your capital!</b>\n\n'
            f'{ce("5231200819986047254", "📊")} 𝐓𝐎𝐔𝐑𝐍𝐀𝐌𝐄𝐍𝐓 𝐑𝐔𝐋𝐄𝐒:\n'
            f'{ce("5449683594425410231", "📈")} <b>Starting balance: $30</b>\n'
            f'{ce("5415655814079723871", "🔝")} <b>Target balance: $500</b>\n'
            f'{ce("5440621591387980068", "⏳")} <b>Duration: 7 days</b>\n'
            f'{ce("5206607081334906820", "✅")} <b>Screenshot proof of progress required</b>\n\n'
            f'{ce("5231200819986047254", "📊")} 𝐖𝐇𝐀𝐓 𝐘𝐎𝐔 𝐖𝐈𝐋𝐋 𝐆𝐄𝐓:\n'
            f'{ce("5206607081334906820", "✅")} <b>Exclusive 7-day challenge signals</b>\n'
            f'{ce("5206607081334906820", "✅")} <b>Direct account growth guidance</b>\n'
            f'{ce("5206607081334906820", "✅")} <b>Private community support</b>\n\n'
            f'{ce("5438496463044752972", "⭐")} <b>VIP access to private signals included</b>\n'
            f'{ce("5224607267797606837", "⚡")} <b>Only serious traders should join this challenge</b>\n\n'
            f'{ce("5447410659077661506", "🌐")} 𝐇𝐎𝐖 𝐓𝐎 𝐉𝐎𝐈𝐍 𝐓𝐇𝐈𝐒 𝐓𝐎𝐔𝐑𝐍𝐀𝐌𝐄𝐍𝐓:\n\n'
            f'1. {ce("5271604874419647061", "🔗")} 𝐑𝐄𝐆𝐈𝐒𝐓𝐄𝐑 𝐘𝐎𝐔𝐑 𝐀𝐂𝐂𝐎𝐔𝐍𝐓:\n{QUOTEX_LINK} {ce("5447410659077661506", "🌐")}\n\n'
            f'2. {ce("5206607081334906820", "✅")} 𝐃𝐄𝐏𝐎𝐒𝐈𝐓 $𝟑𝟎 & 𝐒𝐄𝐍𝐃 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃: <b>Tap the "𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃" button below!</b> {ce("5206607081334906820", "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", "5438496463044752972", url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", "5206607081334906820", callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "session_timings":
        tm_ico = ce("5440621591387980068", "⏳")
        resp_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{tm_ico} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐃𝐀𝐈𝐋𝐘 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒 𝐓𝐈𝐌𝐈𝐍𝐆𝐒 {tm_ico}\n\n'
            f'{ce("5422439311196834318", "💡")} <b>Follow our official trading timeline to stay active and join every live setup on time:</b>\n\n'
            f'{ce("5422439311196834318", "💡")} 𝟏𝐒𝐓 — 𝐌𝐎𝐑𝐍𝐈𝐍𝐆 𝐏𝐔𝐁𝐋𝐈𝐂 𝐒𝐄𝐒𝐒𝐈𝐎𝐍\n'
            f'{tm_ico} 𝐓𝐈𝐌𝐄: <b>11:00 AM</b>\n<b>• Live Market Trends & Free Public Signals</b>\n\n'
            f'{ce("5438496463044752972", "⭐")} 𝟐𝐍𝐃 — 𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏 𝐒𝐄𝐒𝐒𝐈𝐎𝐍\n'
            f'{tm_ico} 𝐓𝐈𝐌𝐄: <b>01:00 PM</b>\n<b>• High-Accuracy Signals & Private VIP Guidance</b>\n\n'
            f'{ce("5415655814079723871", "🔝")} 𝟑𝐑𝐃 — 𝟕-𝐃𝐀𝐘 𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐂𝐇𝐀𝐋𝐋𝐄𝐍𝐆𝐄\n'
            f'{ce("5409048419211682843", "💵")} 𝐓𝐀𝐑𝐆𝐄𝐓: $𝟑𝟎 ➔ $𝟓𝟎𝟎\n'
            f'{tm_ico} 𝐓𝐈𝐌𝐄: <b>04:00 PM</b>\n<b>• Step-By-Step Account Growth Challenge Signals</b>\n\n'
            f'{ce("5449683594425410231", "📈")} 𝟒𝐓𝐇 — 𝐃𝐀𝐈𝐋𝐘 𝟑-𝐒𝐓𝐄𝐏 𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃𝐈𝐍𝐆\n'
            f'{tm_ico} 𝐓𝐈𝐌𝐄: <b>07:00 PM</b>\n<b>• Exclusive High-Yield Compounding Session</b>\n\n'
            f'{ce("5224607267797606837", "⚡")} 𝟓𝐓𝐇 — 𝐍𝐈𝐆𝐇𝐓 𝐏𝐔𝐁𝐋𝐈𝐂 𝐒𝐄𝐒𝐒𝐈𝐎𝐍\n'
            f'{tm_ico} 𝐓𝐈𝐌𝐄: <b>09:00 PM</b>\n<b>• Night Market Analysis & Free Signal Updates</b>\n\n'
            f'{ce("5424972470023104089", "🔥")} 𝟔𝐓𝐇 — 𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏 𝐒𝐄𝐒𝐒𝐈𝐎𝐍\n'
            f'{tm_ico} 𝐓𝐈𝐌𝐄: <b>11:00 PM</b>\n<b>• Late Night VIP Signal Blast & Account Support</b>\n\n'
            f'{ce("5424818078833715060", "📢")} 𝐍𝐎𝐓𝐈𝐅𝐈𝐂𝐀𝐓𝐈𝐎𝐍 𝐀𝐋𝐄𝐑𝐓: <b>Turn on channel notifications to receive instant alerts before each session goes live!</b>\n\n'
            f'{ce("5443038326535759644", "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏? <b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below for direct support!</b> {ce("5206607081334906820", "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", "5438496463044752972", url=QUOTEX_LINK)],
            [
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME),
                btn("𝐉𝐎𝐈𝐍 𝐂𝐇𝐀𝐍𝐍𝐄𝐋", "primary", "5424818078833715060", url=CHANNEL_LINK),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "acc_deleting":
        resp_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5210952531676504517", "❌")} 𝐀𝐂𝐂𝐎𝐔𝐍𝐓 𝐃𝐄𝐋𝐄𝐓𝐈𝐎𝐍 & 𝐑𝐄𝐒𝐄𝐓 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄 {ce("5210952531676504517", "❌")}\n\n'
            f'{ce("5422439311196834318", "💡")} <b>Follow these secure steps to close or reset your trading account:</b>\n\n'
            f'1. {ce("5206607081334906820", "✅")} 𝐂𝐋𝐄𝐀𝐑 𝐁𝐀𝐋𝐀𝐍𝐂𝐄: <b>Check your active balance and clear all pending financial transactions.</b>\n\n'
            f'2. {ce("5231200819986047254", "📊")} 𝐑𝐄𝐕𝐈𝐄𝐖 𝐃𝐀𝐓𝐀: <b>Note that closing your account will permanently reset your trading history.</b>\n\n'
            f'3. {ce("5210952531676504517", "❌")} 𝐃𝐄𝐋𝐄𝐓𝐄 𝐀𝐂𝐂𝐎𝐔𝐍𝐓: <b>Go to Profile Settings {ce("5449683594425410231", "📈")} Delete Account, or contact official platform support if unavailable.</b>\n\n'
            f'{ce("5447644880824181073", "⚠️")} 𝐒𝐄𝐂𝐔𝐑𝐈𝐓𝐘 𝐖𝐀𝐑𝐍𝐈𝐍𝐆: <b>Never share your passwords or verification codes with anyone under any circumstances!</b>\n\n'
            f'{ce("5271604874419647061", "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐑𝐄𝐆𝐈𝐒𝐓𝐑𝐀𝐓𝐈𝐎𝐍 𝐋𝐈𝐍𝐊:\n{QUOTEX_LINK} {ce("5447410659077661506", "🌐")}\n\n'
            f'{ce("5443038326535759644", "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏? <b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below for direct assistance!</b> {ce("5206607081334906820", "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", "5438496463044752972", url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", "5206607081334906820", callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME),
            ],
            [btn("𝐇𝐎𝐖 𝐓𝐎 𝐉𝐎𝐈𝐍 𝐕𝐈𝐏", "primary", "5424972470023104089", callback_data="vip_joining")],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "acc_creation_guidance":
        resp_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5422439311196834318", "💡")} 𝐀𝐂𝐂𝐎𝐔𝐍𝐓 𝐂𝐑𝐄𝐀𝐓𝐈𝐎𝐍 𝐖𝐀𝐋𝐊𝐓𝐇𝐑𝐎𝐔𝐆𝐇 {ce("5422439311196834318", "💡")}\n\n'
            f'{ce("5224607267797606837", "⚡")} <b>Follow this detailed guide to ensure seamless identity verification:</b>\n\n'
            f'1. {ce("5206607081334906820", "✅")} 𝐀𝐂𝐂𝐄𝐒𝐒 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐏𝐎𝐑𝐓𝐀𝐋: <b>Open the official registration page using the secure link provided below.</b>\n\n'
            f'2. {ce("5206607081334906820", "✅")} 𝐄𝐍𝐓𝐄𝐑 𝐀𝐂𝐂𝐔𝐑𝐀𝐓𝐄 𝐃𝐄𝐓𝐀𝐈𝐋𝐒: <b>Input your real details matching your legal government ID to prevent verification issues.</b>\n\n'
            f'3. {ce("5206607081334906820", "✅")} 𝐒𝐀𝐕𝐄 𝐘𝐎𝐔𝐑 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃: <b>Complete your profile confirmation and copy your unique 8-digit Trader ID.</b>\n\n'
            f'4. {ce("5206607081334906820", "✅")} 𝐒𝐔𝐁𝐌𝐈𝐓 𝐅𝐎𝐑 𝐕𝐄𝐑𝐈𝐅𝐈𝐂𝐀𝐓𝐈𝐎𝐍: <b>Tap the "𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃" below and send your ID directly into the bot.</b>\n\n'
            f'{ce("5271604874419647061", "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐑𝐄𝐆𝐈𝐒𝐓𝐑𝐀𝐓𝐈𝐎𝐍 𝐋𝐈𝐍𝐊:\n{QUOTEX_LINK} {ce("5447410659077661506", "🌐")}\n\n'
            f'{ce("5443038326535759644", "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏? <b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below for direct assistance!</b> {ce("5206607081334906820", "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", "5438496463044752972", url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", "5206607081334906820", callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "trading_guidance":
        resp_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5422439311196834318", "💡")} 𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐄𝐃𝐔𝐂𝐀𝐓𝐈𝐎𝐍 & 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄 𝐇𝐔𝐁 {ce("5422439311196834318", "💡")}\n\n'
            f'{ce("5224607267797606837", "⚡")} <b>Master the fundamentals of digital trading with professional insights:</b>\n\n'
            f'{ce("5231200819986047254", "📊")} 𝐌𝐀𝐑𝐊𝐄𝐓 𝐀𝐍𝐀𝐋𝐘𝐒𝐈𝐒 & 𝐎𝐓𝐂 𝐒𝐈𝐆𝐍𝐀𝐋𝐒: <b>Master candlestick patterns, market trends, support/resistance, and live OTC setups.</b>\n\n'
            f'{ce("5447644880824181073", "⚠️")} 𝐑𝐈𝐒𝐊 𝐌𝐀𝐍𝐀𝐆𝐄𝐌𝐄𝐍𝐓 & 𝐋𝐎𝐒𝐒 𝐑𝐄𝐂𝐎𝐕𝐄𝐑𝐘: <b>Apply strict capital protection rules, loss recovery strategies, and emotional discipline.</b>\n\n'
            f'{ce("5438496463044752972", "⭐")} 𝐕𝐈𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆 & 𝐄𝐋𝐈𝐓𝐄 𝐀𝐂𝐂𝐄𝐒𝐒: <b>Unlock 24/7 high-accuracy signals, automated AI bot access, and exclusive trading setups.</b>\n\n'
            f'{ce("5422439311196834318", "💡")} 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒 & 𝐌𝐄𝐍𝐓𝐎𝐑𝐒𝐇𝐈𝐏: <b>Get private 1-on-1 guidance, customized session planning, and direct account support.</b>\n\n'
            f'{ce("5206607081334906820", "✅")} 𝐃𝐄𝐌𝐎 𝐏𝐑𝐀𝐂𝐓𝐈𝐂𝐄 & 𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐓𝐑𝐀𝐏𝐒: <b>Refine strategies safely while avoiding revenge trading, greed, and market pitfalls.</b>\n\n'
            f'{ce("5415655814079723871", "🔝")} 𝐅𝐔𝐓𝐔𝐑𝐄 𝐋𝐈𝐒𝐓 & 𝐀𝐃𝐕𝐀𝐍𝐂𝐄𝐃 𝐓𝐎𝐎𝐋𝐒: <b>Explore market session timings, OTC asset directories, and technical expiry strategies.</b>\n\n'
            f'{ce("5449683594425410231", "📈")} 𝐒𝐄𝐋𝐄𝐂𝐓 𝐀𝐍𝐘 𝐎𝐏𝐓𝐈𝐎𝐍 𝐅𝐑𝐎𝐌 𝐓𝐇𝐄 𝐌𝐄𝐍𝐔 𝐁𝐄𝐋𝐎𝐖:'
        )
        kb = InlineKeyboardMarkup([
            [
                btn("𝐕𝐈𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆", "success", "5438496463044752972", callback_data="vip_joining"),
                btn("𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒", "primary", "5422439311196834318", callback_data="personal_sessions"),
            ],
            [
                btn("𝐋𝐎𝐒𝐒 𝐑𝐄𝐂𝐎𝐕𝐄𝐑𝐘", "danger", "5409048419211682843", callback_data="loss_recovery"),
                btn("𝐎𝐓𝐂 𝐒𝐈𝐆𝐍𝐀𝐋𝐒", "primary", "5231200819986047254", callback_data="otc_live"),
            ],
            [
                btn("𝐀𝐍𝐀𝐋𝐘𝐒𝐈𝐒", "success", "5449683594425410231", callback_data="analysis_signals"),
                btn("𝐅𝐔𝐓𝐔𝐑𝐄", "primary", "5415655814079723871", callback_data="future_signals"),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "tournament_joining":
        resp_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5415655814079723871", "🔝")} 𝐓𝐎𝐔𝐑𝐍𝐀𝐌𝐄𝐍𝐓 𝐉𝐎𝐈𝐍𝐈𝐍𝐆 & 𝐏𝐑𝐈𝐙𝐄𝐒 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄 {ce("5415655814079723871", "🔝")}\n\n'
            f'{ce("5422439311196834318", "💡")} <b>Participate in official platform trading tournaments to win massive cash prizes:</b>\n\n'
            f'{ce("5438496463044752972", "⭐")} 𝐄𝐋𝐈𝐆𝐈𝐁𝐈𝐋𝐈𝐓𝐘 & 𝐑𝐄𝐆𝐈𝐒𝐓𝐑𝐀𝐓𝐈𝐎𝐍: <b>Check requirements and register your account via our official broker link.</b>\n\n'
            f'{ce("5231200819986047254", "📊")} 𝐒𝐓𝐑𝐀𝐓𝐄𝐆𝐘 & 𝐀𝐃𝐌𝐈𝐍 𝐒𝐔𝐏𝐏𝐎𝐑𝐓: <b>Get direct guidance, specialized tournament setups, and competition tips.</b>\n\n'
            f'{ce("5409048419211682843", "💵")} 𝐂𝐀𝐒𝐇 𝐏𝐑𝐈𝐙𝐄 𝐏𝐎𝐎𝐋: <b>Compete on leaderboards and secure top positions for exclusive reward distribution.</b>\n\n'
            f'{ce("5271604874419647061", "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐑𝐄𝐆𝐈𝐒𝐓𝐑𝐀𝐓𝐈𝐎𝐍 𝐋𝐈𝐍𝐊:\n{QUOTEX_LINK} {ce("5447410659077661506", "🌐")}\n\n'
            f'{ce("5443038326535759644", "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏? <b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below for direct assistance!</b> {ce("5206607081334906820", "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", "5438496463044752972", url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", "5206607081334906820", callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", "5424972470023104089", url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data in ["signal_win", "signal_loss"]:
        result_title = (
            f'{ce("5206607081334906820", "✅")} 𝐂𝐎𝐍𝐆𝐑𝐀𝐓𝐔𝐋𝐀𝐓𝐈𝐎𝐍𝐒! 𝐏𝐑𝐎𝐅𝐈𝐓 𝐑𝐄𝐂𝐎𝐑𝐃𝐄𝐃 (𝐖𝐈𝐍) {ce("5415655814079723871", "🔝")}'
            if data == "signal_win"
            else f'{ce("5447644880824181073", "⚠️")} 𝐋𝐎𝐒𝐒 𝐑𝐄𝐂𝐎𝐕𝐄𝐑𝐘 𝐍𝐄𝐄𝐃𝐄𝐃 - 𝐑𝐄𝐂𝐎𝐕𝐄𝐑 𝐈𝐍 𝐍𝐄𝐗𝐓 𝐒𝐄𝐒𝐒𝐈𝐎𝐍'
        )
        feedback_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{result_title}\n\n'
            f'{ce("5206607081334906820", "✅")} 𝐅𝐄𝐄𝐃𝐁𝐀𝐂𝐊 𝐑𝐄𝐂𝐄𝐈𝐕𝐄𝐃 𝐒𝐔𝐂𝐂𝐄𝐒𝐒𝐅𝐔𝐋𝐋𝐘!\n'
            f'<b>Thank you for helping us track signal accuracy and improve community performance.</b>'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", "5375338737028841420", callback_data="back_home_delete")],
        ])
        await context.bot.edit_message_text(feedback_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "back_home":
        user_name = html.escape(query.from_user.first_name if query.from_user and query.from_user.first_name else "Trader")
        welcome_text = (
            f'{ce("5438496463044752972", "⭐")} {html.escape(str(BOT_NAME))} {ce("5438496463044752972", "⭐")}\n\n'
            f'{ce("5422439311196834318", "💡")} 𝐖𝐄𝐋𝐂𝐎𝐌𝐄 𝐁𝐀𝐂𝐊, {user_name.upper()}!\n\n'
            f'{ce("5447410659077661506", "🌐")} 𝐖𝐄𝐋𝐂𝐎𝐌𝐄 𝐓𝐎 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐇𝐔𝐁 {ce("5424972470023104089", "🔥")}\n\n'
            f'{ce("5231200819986047254", "📊")} <b>Access Trading Signals, Market Analysis, Account Guides, VIP Access, and Bot Features — All In One Place.</b>\n\n'
            f'━━━━━━━━━━━━━━━━━━\n\n'
            f'{ce("5271604874419647061", "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐂𝐇𝐀𝐍𝐍𝐄𝐋:\n'
            f'{CHANNEL_LINK}\n\n'
            f'━━━━━━━━━━━━━━━━━━\n\n'
            f'{ce("5224607267797606837", "⚡")} <b>Stay Connected • Stay Informed</b>\n\n'
            f'{ce("5449683594425410231", "📈")} 𝐒𝐄𝐋𝐄𝐂𝐓 𝐘𝐎𝐔𝐑 𝐃𝐄𝐒𝐈𝐑𝐄𝐃 𝐎𝐏𝐓𝐈𝐎𝐍\n\n'
            f'{ce("5447644880824181073", "⚠️")} <b>Trading involves financial risk. Signals are not guaranteed profits.</b>'
        )
        await context.bot.edit_message_text(welcome_text, chat_id=chat_id, message_id=message_id, reply_markup=main_menu_keyboard(), parse_mode="HTML", disable_web_page_preview=True)

    elif data == "back_home_delete":
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=message_id)
        except Exception as e:
            print(f"Delete message error: {e}")


# Vercel Serverless Webhook Handler
class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)

        try:
            json_data = json.loads(post_data.decode('utf-8'))

            async def process():
                application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()

                try:
                    await application.bot.set_my_commands([
                        BotCommand("start", "🚀 𝐒𝐓𝐀𝐑𝐓  𝐓𝐇𝐄 𝐁𝐎𝐓 & 𝐎𝐏𝐄𝐍 𝐃𝐀𝐒𝐇𝐁𝐎𝐀𝐑𝐃 🚀"),
                        BotCommand("channel", "📢 𝐉𝐎𝐈𝐍 𝐌.𝐊 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐂𝐇𝐀𝐍𝐍𝐄𝐋"),
                        BotCommand("contact", "💬 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑 👑"),
                        BotCommand("signals", "📊 𝐆𝐄𝐓 𝐋𝐈𝐕𝐄 𝐎𝐓𝐂 𝐒𝐈𝐆𝐍𝐀𝐋𝐒"),
                        BotCommand("vip", "💎 𝐉𝐎𝐈𝐍 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏"),
                    ])
                except Exception as cmd_err:
                    print(f"Set commands error: {cmd_err}")

                conv_handler = ConversationHandler(
                    entry_points=[
                        CallbackQueryHandler(verify_id_start_handler, pattern="^verify_id_start$"),
                        CallbackQueryHandler(button_callback_handler, pattern="^vip_joining$"),
                    ],
                    states={
                        WAITING_FOR_TRADER_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_trader_id_handler)]
                    },
                    fallbacks=[CallbackQueryHandler(cancel_verification, pattern="^back_home$")]
                )
                application.add_handler(conv_handler)

                application.add_handler(ChatJoinRequestHandler(handle_join_request))
                application.add_handler(CommandHandler("start", start_command))
                application.add_handler(CommandHandler("channel", channel_command))
                application.add_handler(CommandHandler("signals", signals_command))
                application.add_handler(CommandHandler("vip", vip_command))
                application.add_handler(CommandHandler("contact", contact_command))
                application.add_handler(CommandHandler("stats", stats_command))
                application.add_handler(CommandHandler("broadcast", broadcast_command))
                application.add_handler(CallbackQueryHandler(button_callback_handler))
                application.add_handler(
                    MessageHandler(
                        filters.UpdateType.CHANNEL_POST | filters.UpdateType.EDITED_CHANNEL_POST,
                        forward_channel_posts
                    )
                )
                application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, global_text_handler))

                async with application:
                    await application.process_update(
                        Update.de_json(json_data, application.bot)
                    )

            asyncio.run(process())

            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'OK')
        except Exception as e:
            print(f"Webhook error: {e}")
            self.send_response(500)
            self.end_headers()

    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(f"{BOT_NAME} Data Log Bot is active on Vercel!".encode('utf-8'))
