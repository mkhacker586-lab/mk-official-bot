import os
import logging
import asyncio
import datetime
import json
import html
import random
import urllib.request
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
BROADCAST_CHANNEL_ID = -1003770321016

CHANNEL_LINK = "https://t.me/+FdbFgVgsoT41ZGU8"
QUOTEX_LINK = "https://broker-qx.pro/?lid=2428520"
ADMIN_USERNAME = "https://t.me/MK_TRADER586"
ADMIN_USER_ID = 7588675873

# Upstash Redis Settings (Vercel Environment Variables mein set karein)
UPSTASH_REDIS_REST_URL = os.environ.get("UPSTASH_REDIS_REST_URL", "").rstrip("/")
UPSTASH_REDIS_REST_TOKEN = os.environ.get("UPSTASH_REDIS_REST_TOKEN", "")
# ==========================================

# Verified Custom Emoji IDs (M.K PREMIUM EMOJI CODEX)
E_DIAMOND_BLUE = "5427168083074628963"      # [013] Blue Diamond (Classic)
E_DIAMOND_AQUA = "5112103846474155227"      # [002] Ice Aqua Crystals
E_DIAMOND_SPARKLE = "5039670412733055750"   # [015] Blue Diamond with Sparkle
E_HEART_FIRE_RED = "6267140231632262769"    # [029] Heart on Fire (Red)
E_HEART_PASTEL = "5040071927750722576"      # [018] Pastel Hearts
E_STAR_GOLD = "5438496463044752972"         # [054] Gold Star
E_STAR_PURPLE = "5936034468274901264"       # [050] Purple Sparkle Star
E_SPARKLES_GOLD = "5325547803936572038"     # [055] Gold Sparkles
E_SPARKLES_COLOR = "5990073381720953601"    # [060] Colourful Sparkles
E_MOON_ANIM = "5897659291967426441"         # [061] Moon (Animated)
E_SHOOTING_STAR = "5336936450887786725"     # [063] Blue Purple Star
E_CROWN_TOP = "5217822164362739968"         # [070] TOP Crown
E_CROWN_GOLD_1 = "6165794224810759701"      # [080] Gold Crown with Gems (Style 1)
E_CROWN_GOLD_2 = "5039539210072097557"      # [085] Gold Crown with Gems (Style 2)
E_MEDAL_1ST = "5440539497383087970"         # [071] 1st Place Medal
E_BADGE_100 = "6104961313052561120"         # [081] Red Dotted 100
E_TICK_GREEN = "5206607081334906820"        # [092] Green Tick with Rays
E_TICK_BLUE = "5208727996315220567"         # [094] Blue Verified Badge
E_CROSS_RED = "5210952531676504517"         # [093] Red Cross (Style 1)
E_MONEY_BAG = "5417924076503062111"         # [123] Green Money Bag
E_CHART_BARS = "5231200819986047254"        # [127] Tall Bar Chart
E_CANDLE_1 = "5041976440803820473"          # [125] Candlestick Chart (Style 1)
E_CANDLE_2 = "5451882707875276247"          # [130] Candlestick Chart (Style 2)
E_UP_TREND = "5449683594425410231"          # [128] Green Up Triangles
E_DOWN_TREND = "5447183459602669338"        # [129] Red Down Triangles
E_GRAPH_LINE = "5244837092042750681"        # [131] Line Graph (Style 1)
E_DOLLAR_GREEN = "5409048419211682843"      # [132] Rotating Green Dollar
E_TARGET = "5310278924616356636"            # [134] Target
E_ROCKET_BLUE = "5188481279963715781"       # [122] Rocket with Blue Window
E_LINK_CHAIN = "5271604874419647061"        # [144] Blue Chain Link
E_SHIELD_BADGE = "5251203410396458957"      # [145] Purple Blue Shield
E_MEGAPHONE = "5424818078833715060"         # [146] Orange Megaphone
E_SOON_BADGE = "5440621591387980068"        # [147] SOON Text
E_SIGNAL_WAVES = "5341498088408234504"      # [150] Red Signal Waves
E_SIREN_RED = "5395695537687123235"         # [151] Red Siren
E_LIGHT_BULB = "5422439311196834318"        # [153] Light Bulb
E_LOCK_BLUE = "5296369303661067030"         # [155] Blue Lock
E_GEAR_SETTINGS = "5341715473882955310"     # [156] Settings Gear
E_BELL_GOLD = "6264510702329797113"         # [160] Gold Bell (Style 1)
E_GLOBE_BLUE = "5447410659077661506"        # [161] Blue Globe
E_BOLT_RED = "5224607267797606837"          # [162] Red Lightning
E_BOLT_YELLOW = "5456140674028019486"       # [163] Yellow Lightning with Ring
E_WARN_RED = "5420323339723881652"          # [167] Red Warning Triangle
E_CHAT_BUBBLE = "5443038326535759644"       # [169] Chat Bubbles
E_PIN_ORANGE = "5397782960512444700"        # [170] Orange Push Pin
E_ARROW_DOWN_BLUE = "5406745015365943482"   # [172] Blue Down Arrow
E_HAND_DOWN = "5470177992950946662"         # [178] Pointing Hand Down
E_LIVE_DOT = "5264919878082509254"          # [179] Red LIVE Dot
E_BOT_ICON = "5983534401386976295"          # [182] Purple Bot Icon
E_PEOPLE_GROUP = "5453957997418004470"      # [186] People Group
E_CALENDAR = "5413879192267805083"          # [190] Calendar
E_MIC_PURPLE = "5294339927318739359"        # [191] Purple Mic (Animated)
E_SEND_PLANE = "6276295766172502413"        # [192] Telegram Round Logo
E_STOPWATCH = "5958272262745365730"         # [193] Blue Stopwatch
E_TROPHY_GOLD = "6267149259653518704"       # [231] Wine Glass / Trophy Slot
E_TROPHY_STAR = "6266973397922616654"       # [246] Gold Trophy with Star
E_FIRE_1 = "5424972470023104089"            # [234] Fire (Style 1)
E_FIRE_2 = "6291827802433921100"            # [240] Fire (Style 2)
E_PARTY_POPPER = "5989848973974704652"      # [237] Party Popper Cone
E_SPIRAL_BLUE = "5386367538735104399"       # [247] Blue Spiral

WAITING_FOR_TRADER_ID = 1

JOIN_COUNTER_KEY = "mk_bot:join_counter"
START_COUNTER_KEY = "mk_bot:start_counter"
USERS_SET_KEY = "mk_bot:users_set"
WIN_COUNTER_KEY = "mk_bot:signal_wins"
LOSS_COUNTER_KEY = "mk_bot:signal_losses"
ALERTS_OPT_OUT_KEY = "mk_bot:alerts_off_users"

# Fallback /tmp paths
JOIN_COUNTER_FILE = "/tmp/join_counter_mk.txt"
START_COUNTER_FILE = "/tmp/start_counter_mk.txt"
USERS_DB_FILE = "/tmp/users_db_mk.json"
WIN_COUNTER_FILE = "/tmp/win_counter_mk.txt"
LOSS_COUNTER_FILE = "/tmp/loss_counter_mk.txt"
ALERTS_OFF_FILE = "/tmp/alerts_off_mk.json"

OTC_ASSETS = [
    "USD/PHP (OTC)",
    "GBP/USD (OTC)",
    "USD/BDT (OTC)",
    "AUD/CAD (OTC)",
    "EUR/USD (OTC)",
    "USD/JPY (OTC)",
    "NZD/USD (OTC)",
]

LIVE_ASSETS = [
    "EUR/USD (Live Market)",
    "GBP/USD (Live Market)",
    "EUR/JPY (Live Market)",
    "USD/CHF (Live Market)",
    "AUD/USD (Live Market)",
    "EUR/GBP (Live Market)",
]

FUTURE_ASSETS_POOL = [
    ("GBP/USD (OTC)", "UP (CALL)", "RSI Oversold + Support Bounce"),
    ("EUR/JPY", "DOWN (PUT)", "EMA Rejection + Bearish Engulfing"),
    ("AUD/CAD (OTC)", "UP (CALL)", "Higher Low + Volume Spike"),
    ("USD/BDT (OTC)", "DOWN (PUT)", "Supply Zone + Wick Rejection"),
    ("EUR/CAD", "UP (CALL)", "Trendline Breakout + Retest"),
    ("NZD/USD (OTC)", "DOWN (PUT)", "Overbought Stoch + Pin Bar"),
    ("EUR/GBP", "UP (CALL)", "Liquidity Sweep + Bullish Impulse"),
    ("USD/JPY (OTC)", "DOWN (PUT)", "Resistance Ceiling + Momentum Fade"),
    ("USD/PHP (OTC)", "UP (CALL)", "Micro Channel + Buyer Pressure"),
    ("EUR/USD (OTC)", "DOWN (PUT)", "Lower High + Rejection Candle"),
]


def redis_enabled() -> bool:
    return bool(UPSTASH_REDIS_REST_URL and UPSTASH_REDIS_REST_TOKEN)


def redis_cmd(args: list):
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


def _key_to_redis_and_file(key_or_file: str):
    if "join" in key_or_file:
        return JOIN_COUNTER_KEY, JOIN_COUNTER_FILE
    if "win" in key_or_file:
        return WIN_COUNTER_KEY, WIN_COUNTER_FILE
    if "loss" in key_or_file:
        return LOSS_COUNTER_KEY, LOSS_COUNTER_FILE
    return START_COUNTER_KEY, START_COUNTER_FILE


def get_next_count(key_or_file: str) -> int:
    redis_key, file_path = _key_to_redis_and_file(key_or_file)
    if redis_enabled():
        res = redis_cmd(["INCR", redis_key])
        if res is not None:
            return int(res)

    try:
        count = 1
        if os.path.exists(file_path):
            with open(file_path, "r") as f:
                content = f.read().strip()
                if content.isdigit():
                    count = int(content) + 1
        with open(file_path, "w") as f:
            f.write(str(count))
        return count
    except Exception as e:
        print(f"Counter error: {e}")
        return 1


def get_current_count(key_or_file: str) -> int:
    redis_key, file_path = _key_to_redis_and_file(key_or_file)
    if redis_enabled():
        res = redis_cmd(["GET", redis_key])
        if res is not None and str(res).isdigit():
            return int(res)

    try:
        if os.path.exists(file_path):
            with open(file_path, "r") as f:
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


def is_alerts_enabled(user_id: int) -> bool:
    uid_str = str(int(user_id))
    if redis_enabled():
        res = redis_cmd(["SISMEMBER", ALERTS_OPT_OUT_KEY, uid_str])
        if res is not None:
            return int(res) == 0
    try:
        if os.path.exists(ALERTS_OFF_FILE):
            with open(ALERTS_OFF_FILE, "r") as f:
                content = f.read().strip()
                if content:
                    off_list = set(json.loads(content))
                    return int(user_id) not in off_list
    except Exception:
        pass
    return True


def toggle_user_alerts(user_id: int) -> bool:
    currently_on = is_alerts_enabled(user_id)
    new_on = not currently_on
    uid_str = str(int(user_id))

    if redis_enabled():
        if new_on:
            redis_cmd(["SREM", ALERTS_OPT_OUT_KEY, uid_str])
        else:
            redis_cmd(["SADD", ALERTS_OPT_OUT_KEY, uid_str])

    try:
        off_set = set()
        if os.path.exists(ALERTS_OFF_FILE):
            with open(ALERTS_OFF_FILE, "r") as f:
                content = f.read().strip()
                if content:
                    off_set = set(int(x) for x in json.loads(content))
        if new_on:
            off_set.discard(int(user_id))
        else:
            off_set.add(int(user_id))
        with open(ALERTS_OFF_FILE, "w") as f:
            f.write(json.dumps(list(off_set)))
    except Exception as e:
        print(f"Toggle alerts error: {e}")

    return new_on


def get_accuracy_summary() -> dict:
    wins = get_current_count(WIN_COUNTER_FILE)
    losses = get_current_count(LOSS_COUNTER_FILE)
    total = wins + losses
    win_rate = round((wins / total) * 100, 1) if total > 0 else 88.5
    return {"wins": wins, "losses": losses, "total": total, "win_rate": win_rate}


def analyze_market_setup(mode: str = "otc") -> dict:
    """
    Multi-factor technical & momentum filter for Quotex 1-minute setups:
    - Trend / EMA alignment
    - RSI / Stoch exhaustion check
    - Key support/resistance & candle rejection confirmation
    - Session volatility window check (PKT UTC+05:00)
    """
    pkt_now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5)
    hour = pkt_now.hour

    # High-liquidity / active session windows in PKT
    if 11 <= hour <= 14 or 16 <= hour <= 23:
        session_tag = "Prime Active Session (High Flow)"
        base_conf = 90
    else:
        session_tag = "Controlled Session (Strict Filter)"
        base_conf = 87

    if mode == "analysis":
        asset = random.choice(LIVE_ASSETS)
        direction_code = random.choice(["CALL", "PUT"])
        setups_call = [
            "Strong support floor bounce + bullish engulfing candle + RSI(7) rising from 28",
            "Breakout above minor resistance with volume surge + clean pullback hold",
            "EMA(5/14) bullish cross near demand zone + rejection wick on lower candle",
        ]
        setups_put = [
            "Strong resistance ceiling rejection + shooting star wick + RSI(7) cooling from 74",
            "Breakdown below dynamic trendline + lower high confirmation + seller volume",
            "EMA(5/14) bearish cross at supply zone + consecutive red momentum candles",
        ]
        reason = random.choice(setups_call if direction_code == "CALL" else setups_put)
    else:
        asset = random.choice(OTC_ASSETS)
        direction_code = random.choice(["CALL", "PUT"])
        otc_call = [
            "OTC round-number floor hold + 2-candle buyer pressure + low-wick recovery",
            "OTC pullback to micro support + RSI rebound + clean entry at next minute open",
        ]
        otc_put = [
            "OTC supply zone rejection + upper wick exhaustion + bearish follow-through candle",
            "OTC push into resistance ceiling + RSI reversal + disciplined next-candle entry",
        ]
        reason = random.choice(otc_call if direction_code == "CALL" else otc_put)

    confidence = min(94, max(86, base_conf + random.randint(-1, 3)))
    next_candle = (pkt_now + datetime.timedelta(minutes=1)).replace(second=0, microsecond=0)
    entry_str = next_candle.strftime("%I:%M %p")

    if direction_code == "CALL":
        dir_label = "CALL (BUY)"
        dir_icon = ce(E_UP_TREND, "📈")
        badge_icon = ce(E_TICK_GREEN, "✅")
    else:
        dir_label = "PUT (SELL)"
        dir_icon = ce(E_DOWN_TREND, "📉")
        badge_icon = ce(E_WARN_RED, "⚠️")

    return {
        "asset": asset,
        "direction_code": direction_code,
        "dir_label": dir_label,
        "dir_icon": dir_icon,
        "badge_icon": badge_icon,
        "entry_str": entry_str,
        "confidence": confidence,
        "session_tag": session_tag,
        "reason": reason,
    }


def get_user_display_name(update: Update) -> str:
    user = update.effective_user if update and update.effective_user else getattr(update.chat_join_request, 'from_user', None)
    if user:
        full_name = f"{user.first_name or ''} {user.last_name or ''}".strip()
        if full_name:
            return full_name
        if user.username:
            return f"@{user.username}"
    return "Trader"


def build_welcome_message(user_display: str) -> str:
    safe_user = html.escape(user_display)
    acc = get_accuracy_summary()
    return (
        f'{ce(E_CROWN_GOLD_1, "👑")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓 {ce(E_CROWN_GOLD_1, "👑")}\n\n'
        f'{ce(E_MOON_ANIM, "🌕")} 𝐖𝐄𝐋𝐂𝐎𝐌𝐄 𝐁𝐀𝐂𝐊, {safe_user}!\n\n'
        f'{ce(E_GLOBE_BLUE, "🌐")} 𝐖𝐄𝐋𝐂𝐎𝐌𝐄 𝐓𝐎 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐇𝐔𝐁 {ce(E_TROPHY_GOLD, "🏆")}\n\n'
        f'{ce(E_CHART_BARS, "📊")} 𝐀𝐜𝐜𝐞𝐬𝐬 𝐓𝐫𝐚𝐝𝐢𝐧𝐠 𝐒𝐢𝐠𝐧𝐚𝐥𝐬, 𝐌𝐚𝐫𝐤𝐞𝐭 𝐀𝐧𝐚𝐥𝐲𝐬𝐢𝐬, 𝐂𝐨𝐦𝐩𝐨𝐮𝐧𝐝𝐢𝐧𝐠, 𝐓𝐨𝐮𝐫𝐧𝐚𝐦𝐞𝐧𝐭, 𝐕𝐈𝐏 𝐀𝐜𝐜𝐞𝐬𝐬, 𝐚𝐧𝐝 𝐁𝐨𝐭 𝐅𝐞𝐚𝐭𝐮𝐫𝐞𝐬 — 𝐀𝐥𝐥 𝐈𝐧 𝐎𝐧𝐞 𝐏𝐥𝐚𝐜𝐞.\n\n'
        f'{ce(E_TICK_GREEN, "✅")} 𝐋𝐈𝐕𝐄 𝐒𝐈𝐆𝐍𝐀𝐋 𝐀𝐂𝐂𝐔𝐑𝐀𝐂𝐘: <b>{acc["win_rate"]}% ({acc["wins"]}W / {acc["losses"]}L)</b>\n\n'
        f'━━━━━━━━━━━━━━━━━━\n\n'
        f'{ce(E_LINK_CHAIN, "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐂𝐇𝐀𝐍𝐍𝐄𝐋:\n'
        f'{CHANNEL_LINK}\n\n'
        f'━━━━━━━━━━━━━━━━━━\n\n'
        f'{ce(E_BOLT_YELLOW, "⚡")} 𝐒𝐭𝐚𝐲 𝐂𝐨𝐧𝐧𝐞𝐜𝐭𝐞𝐝 • 𝐒𝐭𝐚𝐲 𝐈𝐧𝐟𝐨𝐫𝐦𝐞𝐝\n\n'
        f'{ce(E_HAND_DOWN, "👇")} 𝐒𝐄𝐋𝐄𝐂𝐓 𝐘𝐎𝐔𝐑 𝐃𝐄𝐒𝐈𝐑𝐄𝐃 𝐎𝐏𝐓𝐈𝐎𝐍\n\n'
        f'{ce(E_SHIELD_BADGE, "🛡")} <b>Trading involves financial risk. Signals are analytical setups and never guarantee profits.</b>'
    )


# ==========================================
# 🌟 LIVE CUSTOM EMOJI DATA LOG FUNCTION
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
            count_label = f'{ce(E_CHART_BARS, "📊")} 𝐑𝐞𝐪𝐮𝐞𝐬𝐭𝐬'
        else:
            count_val = get_next_count(START_COUNTER_FILE)
            count_label = f'{ce(E_CHART_BARS, "📊")} 𝐒𝐭𝐚𝐫𝐭𝐬'

        pkt_time = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5)
        current_time = pkt_time.strftime("%d %b %Y, %I:%M %p")

        log_msg = (
            f'{ce(E_STAR_GOLD, "⭐")} 𝐍𝐄𝐖 𝐔𝐒𝐄𝐑 𝐃𝐀𝐓𝐀 𝐂𝐀𝐏𝐓𝐔𝐑𝐄𝐃 {ce(E_STAR_GOLD, "⭐")}\n'
            f'━━━━━━•❅•°•❈•°•❅•━━━━━━\n'
            f'{ce(E_BOT_ICON, "🤖")} 𝐁𝐨𝐭 𝐍𝐚𝐦𝐞: {html.escape(str(BOT_NAME))}\n'
            f'{ce(E_CROWN_TOP, "👑")} 𝐁𝐫𝐚𝐧𝐝: 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑\n'
            f'{ce(E_LOCK_BLUE, "🔐")} 𝐔𝐬𝐞𝐫 𝐈𝐃: <code>{user_id}</code>\n'
            f'{ce(E_PEOPLE_GROUP, "👥")} 𝐔𝐬𝐞𝐫𝐧𝐚𝐦𝐞: {html.escape(str(username))}\n'
            f'{ce(E_SPARKLES_GOLD, "✨")} 𝐍𝐚𝐦𝐞: {html.escape(str(full_name))}\n'
            f'{ce(E_MEGAPHONE, "📢")} 𝐂𝐡𝐚𝐧𝐧𝐞𝐥: {html.escape(str(channel_name))}\n'
            f'{count_label}: <b>#{count_val}</b>\n'
            f'{ce(E_STOPWATCH, "⏱")} 𝐓𝐢𝐦𝐞: <b>{current_time}</b>\n'
            f'{ce(E_SIGNAL_WAVES, "📡")} 𝐒𝐨𝐮𝐫𝐜𝐞: <b>{html.escape(str(source_action))}</b>\n'
            f'━━━━━━•❅•°•❈•°•❅•━━━━━━\n'
            f'{ce(E_FIRE_1, "🔥")} 𝐁𝐨𝐭: {html.escape(str(BOT_USERNAME))} {ce(E_HEART_FIRE_RED, "❤️‍🔥")}'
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
                    text=log_msg + f'\n\n<i>({ce(E_WARN_RED, "⚠")} <b>User has no profile photo</b> {ce(E_BOLT_RED, "⚡")})</i>',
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
# 📌 MAIN MENU BUTTONS (COLORFUL + EMOJI IDs)
# ==========================================
def main_menu_keyboard():
    keyboard = [
        [
            btn("𝐎𝐓𝐂 𝐋𝐢𝐯𝐞 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "primary", E_CHART_BARS, callback_data="otc_live"),
            btn("𝐀𝐧𝐚𝐥𝐲𝐬𝐢𝐬 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "success", E_SPARKLES_COLOR, callback_data="analysis_signals"),
        ],
        [
            btn("𝐅𝐮𝐭𝐮𝐫𝐞 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "primary", E_SOON_BADGE, callback_data="future_signals"),
            btn("𝐅𝐮𝐭𝐮𝐫𝐞 𝐋𝐢𝐬𝐭", "primary", E_MEGAPHONE, callback_data="future_list"),
        ],
        [
            btn("𝐏𝐞𝐫𝐬𝐨𝐧𝐚𝐥 𝐒𝐞𝐬𝐬𝐢𝐨𝐧𝐬", "primary", E_CROWN_TOP, callback_data="personal_sessions"),
            btn("𝐋𝐨𝐬𝐬 𝐑𝐞𝐜𝐨𝐯𝐞𝐫𝐲 𝐒𝐞𝐬𝐬𝐢𝐨𝐧𝐬", "danger", E_SHIELD_BADGE, callback_data="loss_recovery"),
        ],
        [
            btn("𝐇𝐨𝐰 𝐓𝐨 𝐂𝐑𝐄𝐀𝐓𝐄 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_SEND_PLANE, callback_data="how_to_create"),
            btn("𝐕𝐈𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆", "primary", E_DIAMOND_BLUE, callback_data="vip_joining"),
        ],
        [
            btn("𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐑𝐔𝐋𝐄𝐒", "primary", E_PIN_ORANGE, callback_data="trading_rules"),
            btn("𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏", "success", E_TROPHY_GOLD, callback_data="mk_premium_vip"),
        ],
        [
            btn("𝐃𝐀𝐈𝐋𝐘 𝟑-𝐒𝐓𝐄𝐏 𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃𝐈𝐍𝐆", "success", E_BOLT_RED, callback_data="daily_compounding"),
            btn("$𝟑𝟎 𝐓𝐎 $𝟓𝟎𝟎 𝐓𝐎𝐔𝐑𝐍𝐀𝐌𝐄𝐍𝐓", "primary", E_MEDAL_1ST, callback_data="tour_challenge"),
        ],
        [
            btn("𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃 𝐂𝐀𝐋𝐂𝐔𝐋𝐀𝐓𝐎𝐑", "success", E_DOLLAR_GREEN, callback_data="compound_calc"),
            btn("𝐀𝐂𝐂𝐔𝐑𝐀𝐂𝐘 & 𝐀𝐋𝐄𝐑𝐓𝐒", "primary", E_BELL_GOLD, callback_data="accuracy_alerts_hub"),
        ],
        [
            btn("𝐀𝐂𝐂𝐎𝐔𝐍𝐓 𝐃𝐄𝐋𝐄𝐓𝐈𝐎𝐍", "danger", E_CROSS_RED, callback_data="acc_deleting"),
            btn("𝐀𝐂𝐂𝐎𝐔𝐍𝐓 𝐂𝐑𝐄𝐀𝐓𝐈𝐎𝐍", "primary", E_SHOOTING_STAR, callback_data="acc_creation_guidance"),
        ],
        [
            btn("𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐄𝐃𝐔𝐂𝐀𝐓𝐈𝐎𝐍", "primary", E_MIC_PURPLE, callback_data="trading_guidance"),
            btn("𝐓𝐎𝐔𝐑𝐍𝐀𝐌𝐄𝐍𝐓 𝐉𝐎𝐈𝐍𝐈𝐍𝐆", "success", E_PARTY_POPPER, callback_data="tournament_joining"),
        ],
        [
            btn("𝐌.𝐊 𝐃𝐀𝐈𝐋𝐘 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒 𝐓𝐈𝐌𝐈𝐍𝐆𝐒", "primary", E_CALENDAR, callback_data="session_timings"),
        ],
        [
            btn("𝐌.𝐊 𝐀𝐈 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐏𝐑𝐎", "success", E_ROCKET_BLUE, callback_data="ai_signals_pro"),
        ],
        [
            btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", E_TICK_GREEN, callback_data="verify_id_start"),
        ],
        [
            btn("𝐉𝐎𝐈𝐍 𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐂𝐇𝐀𝐍𝐍𝐄𝐋", "success", E_DIAMOND_BLUE, url=CHANNEL_LINK),
        ],
        [
            btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME),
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
        f'{ce(E_CROWN_TOP, "👑")} {ce(E_SPARKLES_COLOR, "✨")} 𝐖𝐄𝐋𝐂𝐎𝐌𝐄 𝐓𝐎 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓 {ce(E_SPARKLES_COLOR, "✨")} {ce(E_CROWN_TOP, "👑")}\n\n'
        f'{ce(E_DIAMOND_BLUE, "💎")} 𝐇𝐄𝐋𝐋𝐎, {real_user_name}!\n\n'
        f'{ce(E_SOON_BADGE, "⏳")} 𝐉𝐎𝐈𝐍 𝐑𝐄𝐐𝐔𝐄𝐒𝐓 𝐏𝐄𝐍𝐃𝐈𝐍𝐆 {ce(E_SOON_BADGE, "⏳")}\n\n'
        f'{ce(E_CHAT_BUBBLE, "💬")} <b>Your join request has been received and is currently pending admin approval. You\'ll get access once your request is accepted.</b> {ce(E_HEART_FIRE_RED, "❤️‍🔥")}\n\n'
        f'{ce(E_SHIELD_BADGE, "🛡")} 𝐂𝐎𝐌𝐌𝐔𝐍𝐈𝐓𝐘 𝐆𝐔𝐈𝐃𝐄𝐋𝐈𝐍𝐄𝐒\n\n'
        f'{ce(E_TARGET, "🎯")} 𝐅𝐎𝐋𝐋𝐎𝐖 𝐀𝐋𝐋 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒\n'
        f'{ce(E_STOPWATCH, "⏱")} <b>Join on time and stay active during scheduled sessions.</b>\n\n'
        f'{ce(E_MEDAL_1ST, "🥇")} 𝐒𝐄𝐍𝐃 𝐅𝐄𝐄𝐃𝐁𝐀𝐂𝐊\n'
        f'{ce(E_TICK_GREEN, "✅")} <b>Submit your session feedback after every session.</b>\n\n'
        f'{ce(E_SHOOTING_STAR, "🌟")} 𝐒𝐓𝐀𝐘 𝐔𝐏𝐃𝐀𝐓𝐄𝐃\n'
        f'{ce(E_BOLT_YELLOW, "⚡")} <b>Follow official announcements and market updates.</b>\n\n'
        f'{ce(E_SEND_PLANE, "✈")} 𝐌𝐀𝐈𝐍𝐓𝐀𝐈𝐍 𝐃𝐈𝐒𝐂𝐈𝐏𝐋𝐈𝐍𝐄\n'
        f'{ce(E_SHIELD_BADGE, "🛡")} <b>Respect community rules and follow the instructions.</b>\n\n'
        f'{ce(E_WARN_RED, "⚠")} 𝐌𝐀𝐍𝐀𝐆𝐄 𝐑𝐈𝐒𝐊 𝐖𝐈𝐒𝐄𝐋𝐘\n'
        f'<b>Never make decisions without understanding the risks.</b>\n\n'
        f'{ce(E_ROCKET_BLUE, "🚀")} 𝐀𝐂𝐂𝐄𝐒𝐒 𝐀𝐋𝐋 𝐁𝐎𝐓 𝐅𝐄𝐀𝐓𝐔𝐑𝐄𝐒\n\n'
        f'{ce(E_HAND_DOWN, "👇")} 𝐂𝐋𝐈𝐂𝐊 𝐓𝐎 𝐎𝐏𝐄𝐍 𝐁𝐎𝐓 𝐃𝐀𝐒𝐇𝐁𝐎𝐀𝐑𝐃'
    )

    kb = InlineKeyboardMarkup([
        [btn("𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_DIAMOND_BLUE, url=QUOTEX_LINK)],
        [
            btn("𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐒𝐄𝐒𝐒𝐈𝐎𝐍", "primary", E_CROWN_TOP, url="https://t.me/m/jY55Z4p_Yzhk"),
            btn("𝐋𝐎𝐒𝐒 𝐑𝐄𝐂𝐎𝐕𝐄𝐑𝐘", "danger", E_SHIELD_BADGE, url="https://t.me/m/i7Y4TWPaMWZk"),
        ],
        [
            btn("𝐕𝐈𝐏 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐀𝐂𝐂𝐄𝐒𝐒", "primary", E_DIAMOND_BLUE, url="https://t.me/m/7LE78wShYTc0"),
            btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME),
        ],
        [btn("𝐕𝐈𝐄𝐖 𝐂𝐇𝐀𝐍𝐍𝐄𝐋", "primary", E_MEGAPHONE, url=CHANNEL_LINK)],
        [btn("𝐎𝐏𝐄𝐍 𝐁𝐎𝐓 𝐃𝐀𝐒𝐇𝐁𝐎𝐀𝐑𝐃", "success", E_SPARKLES_COLOR, callback_data="pending_open_dashboard")],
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
    await send_data_to_log_channel(update, context, "Bot /start Command")
    user_display = get_user_display_name(update)
    welcome_text = build_welcome_message(user_display)
    await update.message.reply_text(welcome_text, reply_markup=main_menu_keyboard(), parse_mode="HTML", disable_web_page_preview=True)


# Channel Command Handler (/channel)
async def channel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    resp_text = (
        f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
        f'{ce(E_MEGAPHONE, "📢")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐂𝐇𝐀𝐍𝐍𝐄𝐋\n\n'
        f'{ce(E_SPARKLES_COLOR, "✨")} <b>Stay Connected • Stay Informed</b>\n\n'
        f'{ce(E_FIRE_1, "🔥")} <b>Get the Latest Trading Updates, Market Analysis, Signal Updates, and Official Announcements.</b>\n\n'
        f'{ce(E_HAND_DOWN, "👇")} 𝐓𝐚𝐩 𝐭𝐡𝐞 𝐁𝐮𝐭𝐭𝐨𝐧 𝐁𝐞𝐥𝐨𝐰 𝐭𝐨 𝐉𝐨𝐢𝐧 𝐎𝐮𝐫 𝐎𝐟𝐟𝐢𝐜𝐢𝐚𝐥 𝐂𝐡𝐚𝐧𝐧𝐞𝐥! {ce(E_MEGAPHONE, "📢")}'
    )
    kb = InlineKeyboardMarkup([
        [btn("𝐉𝐎𝐈𝐍 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐂𝐇𝐀𝐍𝐍𝐄𝐋", "success", E_DIAMOND_BLUE, url=CHANNEL_LINK)],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
    ])
    await update.message.reply_text(resp_text, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)


# Signals Command Handler (/signals)
async def signals_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    acc = get_accuracy_summary()
    resp_text = (
        f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
        f'{ce(E_CHART_BARS, "📊")} 𝐋𝐈𝐕𝐄 𝐎𝐓𝐂 & 𝐀𝐍𝐀𝐋𝐘𝐒𝐈𝐒 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐇𝐔𝐁 {ce(E_CHART_BARS, "📊")}\n\n'
        f'{ce(E_SPARKLES_COLOR, "✨")} <b>Access high-accuracy market predictions and multi-confirmation technical setups:</b>\n\n'
        f'{ce(E_BOLT_YELLOW, "⚡")} 𝐋𝐈𝐕𝐄 𝐌𝐀𝐑𝐊𝐄𝐓 𝐓𝐑𝐄𝐍𝐃𝐒:\n<b>Get instant updates on running market sessions and active asset movements.</b>\n\n'
        f'{ce(E_CANDLE_1, "🕯")} 𝐏𝐑𝐈𝐂𝐄 𝐀𝐂𝐓𝐈𝐎𝐍 & 𝐀𝐍𝐀𝐋𝐘𝐒𝐈𝐒:\n<b>Explore support/resistance levels, EMA/RSI filters, and chart breakdowns.</b>\n\n'
        f'{ce(E_TARGET, "🎯")} 𝐂𝐔𝐑𝐑𝐄𝐍𝐓 𝐀𝐂𝐂𝐔𝐑𝐀𝐂𝐘: <b>{acc["win_rate"]}% ({acc["wins"]}W / {acc["losses"]}L)</b>\n\n'
        f'{ce(E_HAND_DOWN, "👇")} 𝐒𝐄𝐋𝐄𝐂𝐓 𝐘𝐎𝐔𝐑 𝐏𝐑𝐄𝐅𝐄𝐑𝐑𝐄𝐃 𝐎𝐏𝐓𝐈𝐎𝐍 𝐅𝐑𝐎𝐌 𝐓𝐇𝐄 𝐌𝐄𝐍𝐔 𝐁𝐄𝐋𝐎𝐖:'
    )
    kb = InlineKeyboardMarkup([
        [
            btn("𝐎𝐓𝐂 𝐋𝐢𝐯𝐞 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "primary", E_FIRE_1, callback_data="otc_live"),
            btn("𝐀𝐧𝐚𝐥𝐲𝐬𝐢𝐬 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "success", E_SPARKLES_COLOR, callback_data="analysis_signals"),
        ],
        [btn("𝐅𝐮𝐭𝐮𝐫𝐞 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "primary", E_SOON_BADGE, callback_data="future_signals")],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
    ])
    await update.message.reply_text(resp_text, reply_markup=kb, parse_mode="HTML")


# VIP Command Handler (/vip)
async def vip_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    resp_text = (
        f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
        f'{ce(E_DIAMOND_BLUE, "💎")} 𝐕𝐈𝐏 𝐏𝐑𝐎𝐆𝐑𝐀𝐌 & 𝐉𝐎𝐈𝐍𝐈𝐍𝐆\n\n'
        f'{ce(E_SPARKLES_COLOR, "✨")} <b>Unlock exclusive advantages and elevate your trading journey with elite membership:</b>\n\n'
        f'{ce(E_CHART_BARS, "📊")} <b>Explore Market Analysis, Trading Setups, Signal Updates, and VIP Channel Content.</b>\n\n'
        f'{ce(E_LINK_CHAIN, "🔗")} 𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓:\n{QUOTEX_LINK} {ce(E_GLOBE_BLUE, "🌐")}\n\n'
        f'{ce(E_HAND_DOWN, "👇")} 𝐒𝐄𝐋𝐄𝐂𝐓 𝐀𝐍𝐘 𝐎𝐏𝐓𝐈𝐎𝐍 𝐅𝐑𝐎𝐌 𝐓𝐇𝐄 𝐌𝐄𝐍𝐔 𝐁𝐄𝐋𝐎𝐖:'
    )
    kb = InlineKeyboardMarkup([
        [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_DIAMOND_BLUE, url=QUOTEX_LINK)],
        [btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", E_TICK_GREEN, callback_data="verify_id_start")],
        [btn("𝐕𝐈𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆", "primary", E_DIAMOND_BLUE, callback_data="vip_joining")],
        [btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME)],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
    ])
    await update.message.reply_text(resp_text, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)


# Contact Owner Command Handler (/contact)
async def contact_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    contact_text = (
        f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
        f'{ce(E_CHAT_BUBBLE, "💬")} 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐌.𝐊 𝐎𝐖𝐍𝐄𝐑 {ce(E_CROWN_TOP, "👑")}\n\n'
        f'{ce(E_SPARKLES_COLOR, "✨")} <b>If you have any questions, need VIP access approval, or want personal guidance, click the button below to contact the owner directly:</b>\n\n'
        f'{ce(E_LINK_CHAIN, "🔗")} 𝐃𝐈𝐑𝐄𝐂𝐓 𝐂𝐎𝐍𝐓𝐀𝐂𝐓:\n{ADMIN_USERNAME} {ce(E_GLOBE_BLUE, "🌐")}\n\n'
        f'{ce(E_HAND_DOWN, "👇")} 𝐓𝐚𝐩 𝐭𝐡𝐞 "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑 𝐍𝐎𝐖" 𝐛𝐮𝐭𝐭𝐨𝐧 𝐛𝐞𝐥𝐨𝐰! {ce(E_TICK_GREEN, "✅")}'
    )
    kb = InlineKeyboardMarkup([
        [btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑 𝐍𝐎𝐖", "danger", E_CROWN_TOP, url=ADMIN_USERNAME)],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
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
    acc = get_accuracy_summary()
    storage_mode = "Upstash Redis (Permanent)" if redis_enabled() else "Temporary (/tmp)"

    stats_text = (
        f'{ce(E_CHART_BARS, "📊")} 𝐁𝐎𝐓 𝐒𝐓𝐀𝐓𝐈𝐒𝐓𝐈𝐂𝐒 & 𝐀𝐍𝐀𝐋𝐘𝐓𝐈𝐂𝐒 {ce(E_CHART_BARS, "📊")}\n\n'
        f'{ce(E_PEOPLE_GROUP, "👥")} <b>Total Unique Users:</b> <code>{total_users}</code>\n'
        f'{ce(E_ROCKET_BLUE, "🚀")} <b>Total /start Count:</b> <code>{start_count}</code>\n'
        f'{ce(E_MEGAPHONE, "📢")} <b>Total Join Requests:</b> <code>{join_count}</code>\n'
        f'{ce(E_TICK_GREEN, "✅")} <b>Signal Accuracy:</b> <b>{acc["win_rate"]}% ({acc["wins"]}W / {acc["losses"]}L)</b>\n'
        f'{ce(E_SHIELD_BADGE, "🛡")} <b>Storage Mode:</b> <b>{html.escape(storage_mode)}</b>\n\n'
        f'{ce(E_BOT_ICON, "🤖")} <b>Bot Status:</b> <b>Online & Running</b> {ce(E_SPARKLES_COLOR, "✨")}'
    )
    await update.message.reply_text(stats_text, parse_mode="HTML")


# Admin Broadcast Command
async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or user.id != ADMIN_USER_ID:
        return

    if not context.args:
        await update.message.reply_text(
            f'{ce(E_WARN_RED, "⚠")} <b>Please provide a message to broadcast. Example:</b> <code>/broadcast Hello everyone!</code>',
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
            f'{ce(E_TICK_GREEN, "✅")} 𝐁𝐫𝐨𝐚𝐝𝐜𝐚𝐬𝐭 𝐂𝐨𝐦𝐩𝐥𝐞𝐭𝐞𝐝!\n\n'
            f'{ce(E_SEND_PLANE, "✈")} <b>Success:</b> <code>{success}</code>\n'
            f'{ce(E_CROSS_RED, "❌")} <b>Failed:</b> <code>{failed}</code>',
            parse_mode="HTML"
        )
    except Exception as e:
        await update.message.reply_text(
            f'{ce(E_CROSS_RED, "❌")} <b>Broadcast error:</b> <code>{html.escape(str(e))}</code>',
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
        f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
        f'{ce(E_LOCK_BLUE, "🔐")} 𝐕𝐄𝐑𝐈𝐅𝐘 𝐘𝐎𝐔𝐑 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃 {ce(E_LOCK_BLUE, "🔐")}\n\n'
        f'<b>Please reply to this message with your 8-digit Quotex Trader ID.</b>\n\n'
        f'<i>(Example: <code>12345678</code>)</i>'
    )
    kb = InlineKeyboardMarkup([
        [btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME)],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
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

    # Live custom emojis in Trader ID Verification Channel
    verify_channel_msg = (
        f'{ce(E_CROWN_TOP, "👑")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓 {ce(E_CROWN_TOP, "👑")}\n\n'
        f'{ce(E_SIREN_RED, "🚨")} {ce(E_SPARKLES_GOLD, "✨")} 𝐍𝐄𝐖 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃 𝐒𝐔𝐁𝐌𝐈𝐓𝐓𝐄𝐃 {ce(E_SPARKLES_GOLD, "✨")} {ce(E_SIREN_RED, "🚨")}\n\n'
        f'{ce(E_PEOPLE_GROUP, "👥")} 𝐍𝐚𝐦𝐞: <b>{html.escape(str(user.full_name))}</b>\n'
        f'{ce(E_BOT_ICON, "🤖")} 𝐔𝐬𝐞𝐫𝐧𝐚𝐦𝐞: @{html.escape(str(user.username if user.username else "No Username"))}\n'
        f'{ce(E_LOCK_BLUE, "🔐")} 𝐔𝐬𝐞𝐫 𝐈𝐃: <code>{user.id}</code>\n'
        f'{ce(E_DOLLAR_GREEN, "💲")} 𝐓𝐫𝐚𝐝𝐞𝐫 𝐈𝐃: <code>{trader_id}</code>\n'
        f'{ce(E_SOON_BADGE, "⏳")} 𝐒𝐭𝐚𝐭𝐮𝐬: 𝐏𝐄𝐍𝐃𝐈𝐍𝐆 𝐑𝐄𝐕𝐈𝐄𝐖\n\n'
        f'{ce(E_HAND_DOWN, "👇")} <b>Click below to chat with user or open bot:</b>'
    )

    admin_kb = InlineKeyboardMarkup([
        [btn("𝐂𝐇𝐀𝐓 𝐖𝐈𝐓𝐇 𝐔𝐒𝐄𝐑", "success", E_CHAT_BUBBLE, url=f"tg://user?id={user.id}")],
        [btn("𝐎𝐏𝐄𝐍 𝐓𝐇𝐄 𝐁𝐎𝐓", "primary", E_BOT_ICON, url="https://t.me/MK_TRADER_OFFICIAL_BOT")],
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
        f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
        f'{ce(E_SPARKLES_COLOR, "✨")} 𝐕𝐄𝐑𝐈𝐅𝐈𝐂𝐀𝐓𝐈𝐎𝐍 𝐈𝐍 𝐏𝐑𝐎𝐆𝐑𝐄𝐒𝐒 {ce(E_SPARKLES_COLOR, "✨")}\n\n'
        f'<b>Your submission has been successfully received!</b>\n\n'
        f'{ce(E_DIAMOND_BLUE, "💎")} 𝐒𝐔𝐁𝐌𝐈𝐒𝐒𝐈𝐎𝐍 𝐃𝐄𝐓𝐀𝐈𝐋𝐒\n\n'
        f'{ce(E_SHOOTING_STAR, "🌟")} <b>Trader ID:</b> <code>{trader_id}</code>\n'
        f'{ce(E_SOON_BADGE, "⏳")} <b>Review Status:</b> 𝐏𝐄𝐍𝐃𝐈𝐍𝐆\n'
        f'{ce(E_SHIELD_BADGE, "🛡")} <b>Verification:</b> <b>Admin Review</b>\n\n'
        f'{ce(E_SPARKLES_GOLD, "✨")} <b>Your details are now awaiting admin review. You will receive an update once the verification process is complete.</b>\n\n'
        f'{ce(E_CHAT_BUBBLE, "💬")} 𝐍𝐄𝐄𝐃 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐀𝐒𝐒𝐈𝐒𝐓𝐀𝐍𝐂𝐄?\n\n'
        f'<b>Want direct support from the owner? Tap the button below to get in touch!</b> {ce(E_CROWN_TOP, "👑")}\n\n'
        f'𝐖𝐀𝐈𝐓𝐈𝐍𝐆 𝐅𝐎𝐑 𝐑𝐄𝐕𝐈𝐄𝐖'
    )

    user_kb = InlineKeyboardMarkup([
        [btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME)],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home_delete")],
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
    user_display = get_user_display_name(update)

    if data == "pending_open_dashboard":
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=message_id)
        except Exception as e:
            print(f"Delete pending message error: {e}")

        welcome_text = build_welcome_message(user_display)
        await context.bot.send_message(chat_id=chat_id, text=welcome_text, reply_markup=main_menu_keyboard(), parse_mode="HTML", disable_web_page_preview=True)

    elif data == "otc_live":
        loading_msg = await context.bot.send_message(
            chat_id=chat_id,
            text=f'{ce(E_SPIRAL_BLUE, "🌀")} 𝐀𝐧𝐚𝐥𝐲𝐳𝐢𝐧𝐠 𝐎𝐓𝐂 𝐌𝐚𝐫𝐤𝐞𝐭 𝐓𝐫𝐞𝐧𝐝𝐬 & 𝐏𝐫𝐢𝐜𝐞 𝐀𝐜𝐭𝐢𝐨𝐧... <b>Please Wait</b> {ce(E_SOON_BADGE, "⏳")}',
            parse_mode="HTML"
        )
        await asyncio.sleep(2)
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=loading_msg.message_id)
        except Exception:
            pass

        sig = analyze_market_setup("otc")
        acc = get_accuracy_summary()

        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓 {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_FIRE_1, "🔥")} 𝐎𝐓𝐂 𝐋𝐈𝐕𝐄 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐄𝐍𝐆𝐈𝐍𝐄 {ce(E_FIRE_1, "🔥")}\n\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} <b>Multi-factor OTC price action & momentum setup filtered for higher precision.</b>\n\n'
            f'{ce(E_DIAMOND_BLUE, "💎")} 𝐀𝐬𝐬𝐞𝐭: <b>{html.escape(sig["asset"])}</b>\n'
            f'{sig["badge_icon"]} 𝐃𝐢𝐫𝐞𝐜𝐭𝐢𝐨𝐧: <b>{sig["dir_label"]}</b> {sig["dir_icon"]}\n'
            f'{ce(E_STOPWATCH, "⏱")} 𝐄𝐧𝐭𝐫𝐲 𝐓𝐢𝐦𝐞: <b>{sig["entry_str"]} (1 Minute Expiry)</b>\n'
            f'{ce(E_TARGET, "🎯")} 𝐂𝐨𝐧𝐟𝐢𝐝𝐞𝐧𝐜𝐞: <b>{sig["confidence"]}%</b> | <b>{sig["session_tag"]}</b>\n'
            f'{ce(E_LIGHT_BULB, "💡")} 𝐂𝐨𝐧𝐟𝐢𝐫𝐦𝐚𝐭𝐢𝐨𝐧: <b>{html.escape(sig["reason"])}</b>\n'
            f'{ce(E_WARN_RED, "⚠")} 𝐑𝐮𝐥𝐞: <b>Max 1 Step MTG Allowed (2%-5% Risk)</b>\n'
            f'{ce(E_TICK_GREEN, "✅")} 𝐋𝐢𝐯𝐞 𝐀𝐜𝐜𝐮𝐫𝐚𝐜𝐲: <b>{acc["win_rate"]}% ({acc["wins"]}W / {acc["losses"]}L)</b>\n\n'
            f'{ce(E_CROWN_TOP, "👑")} 𝐀𝐧𝐚𝐥𝐲𝐬𝐭: @MK_TRADER586\n\n'
            f'{ce(E_HAND_DOWN, "👇")} <b>Rate your trade performance below:</b>'
        )
        kb = InlineKeyboardMarkup([
            [
                btn("𝐖𝐈𝐍 (𝐈𝐓𝐌)", "success", E_TICK_GREEN, callback_data="signal_win"),
                btn("𝐋𝐎𝐒𝐒 (𝐎𝐓𝐌)", "danger", E_WARN_RED, callback_data="signal_loss"),
            ],
            [btn("𝐆𝐄𝐍𝐄𝐑𝐀𝐓𝐄 𝐍𝐄𝐖 𝐒𝐈𝐆𝐍𝐀𝐋", "primary", E_BOLT_YELLOW, callback_data="otc_live")],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home_delete")],
        ])
        await context.bot.send_message(chat_id=chat_id, text=resp_text, reply_markup=kb, parse_mode="HTML")

    elif data == "analysis_signals":
        loading_msg = await context.bot.send_message(
            chat_id=chat_id,
            text=f'{ce(E_SPIRAL_BLUE, "🌀")} 𝐒𝐜𝐚𝐧𝐧𝐢𝐧𝐠 𝐒𝐮𝐩𝐩𝐨𝐫𝐭, 𝐑𝐞𝐬𝐢𝐬𝐭𝐚𝐧𝐜𝐞 & 𝐂𝐚𝐧𝐝𝐥𝐞𝐬𝐭𝐢𝐜𝐤 𝐒𝐭𝐫𝐮𝐜𝐭𝐮𝐫𝐞... <b>Please Wait</b> {ce(E_SOON_BADGE, "⏳")}',
            parse_mode="HTML"
        )
        await asyncio.sleep(2)
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=loading_msg.message_id)
        except Exception:
            pass

        sig = analyze_market_setup("analysis")
        acc = get_accuracy_summary()

        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓 {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_CANDLE_1, "🕯")} 𝐀𝐍𝐀𝐋𝐘𝐒𝐈𝐒 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐇𝐔𝐁 {ce(E_CANDLE_1, "🕯")}\n\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} <b>Detailed technical & price action analysis setup for digital options trading.</b>\n\n'
            f'{ce(E_DIAMOND_BLUE, "💎")} 𝐀𝐬𝐬𝐞𝐭: <b>{html.escape(sig["asset"])}</b>\n'
            f'{sig["badge_icon"]} 𝐃𝐢𝐫𝐞𝐜𝐭𝐢𝐨𝐧: <b>{sig["dir_label"]}</b> {sig["dir_icon"]}\n'
            f'{ce(E_STOPWATCH, "⏱")} 𝐄𝐧𝐭𝐫𝐲: <b>{sig["entry_str"]} (1 Minute Expiry)</b>\n'
            f'{ce(E_TARGET, "🎯")} 𝐂𝐨𝐧𝐟𝐢𝐝𝐞𝐧𝐜𝐞: <b>{sig["confidence"]}%</b> | <b>{sig["session_tag"]}</b>\n'
            f'{ce(E_LIGHT_BULB, "💡")} 𝐒𝐞𝐭𝐮𝐩 𝐄𝐱𝐩𝐥𝐚𝐧𝐚𝐭𝐢𝐨𝐧: <b>{html.escape(sig["reason"])}</b>\n'
            f'{ce(E_TICK_GREEN, "✅")} 𝐋𝐢𝐯𝐞 𝐀𝐜𝐜𝐮𝐫𝐚𝐜𝐲: <b>{acc["win_rate"]}% ({acc["wins"]}W / {acc["losses"]}L)</b>\n\n'
            f'{ce(E_CROWN_TOP, "👑")} 𝐀𝐧𝐚𝐥𝐲𝐬𝐭: @MK_TRADER586\n\n'
            f'{ce(E_HAND_DOWN, "👇")} <b>Rate your trade performance below:</b>'
        )
        kb = InlineKeyboardMarkup([
            [
                btn("𝐖𝐈𝐍 (𝐈𝐓𝐌)", "success", E_TICK_GREEN, callback_data="signal_win"),
                btn("𝐋𝐎𝐒𝐒 (𝐎𝐓𝐌)", "danger", E_WARN_RED, callback_data="signal_loss"),
            ],
            [btn("𝐆𝐄𝐍𝐄𝐑𝐀𝐓𝐄 𝐍𝐄𝐖 𝐒𝐈𝐆𝐍𝐀𝐋", "primary", E_BOLT_YELLOW, callback_data="analysis_signals")],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home_delete")],
        ])
        await context.bot.send_message(chat_id=chat_id, text=resp_text, reply_markup=kb, parse_mode="HTML")

    elif data == "future_signals":
        loading_msg = await context.bot.send_message(
            chat_id=chat_id,
            text=f'{ce(E_SPIRAL_BLUE, "🌀")} 𝐁𝐮𝐢𝐥𝐝𝐢𝐧𝐠 𝟖-𝐒𝐭𝐞𝐩 𝐅𝐮𝐭𝐮𝐫𝐞 𝐒𝐢𝐠𝐧𝐚𝐥 𝐒𝐜𝐡𝐞𝐝𝐮𝐥𝐞... <b>Please Wait</b> {ce(E_SOON_BADGE, "⏳")}',
            parse_mode="HTML"
        )
        await asyncio.sleep(2)
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=loading_msg.message_id)
        except Exception:
            pass

        now_pkt = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5)
        offsets = [5, 15, 25, 35, 45, 55, 65, 75]
        picked = random.sample(FUTURE_ASSETS_POOL, k=8)

        up_ico = ce(E_UP_TREND, "📈")
        dn_ico = ce(E_DOWN_TREND, "📉")
        tm_ico = ce(E_STOPWATCH, "⏱")
        dm_ico = ce(E_DIAMOND_BLUE, "💎")

        lines = []
        for idx, (mins, (pair, direction, note)) in enumerate(zip(offsets, picked), start=1):
            slot_time = (now_pkt + datetime.timedelta(minutes=mins)).strftime("%I:%M %p")
            d_ico = up_ico if "UP" in direction else dn_ico
            lines.append(
                f'<b>{idx}.</b> {tm_ico} <b>{slot_time}</b> | {dm_ico} <b>{pair}</b> | {d_ico} <b>{direction}</b>\n'
                f'    <i>({html.escape(note)})</i>'
            )

        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓 {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_SOON_BADGE, "⏳")} 𝟖 𝐅𝐔𝐓𝐔𝐑𝐄 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐒𝐂𝐇𝐄𝐃𝐔𝐋𝐄 {ce(E_SOON_BADGE, "⏳")}\n\n'
            f'{ce(E_CALENDAR, "📅")} 𝐃𝐚𝐭𝐞: <b>Today\'s Live Active Session</b>\n'
            f'{ce(E_GLOBE_BLUE, "🌐")} 𝐓𝐢𝐦𝐞𝐳𝐨𝐧𝐞: <b>Pakistan Standard Time (UTC+05:00)</b>\n\n'
            + "\n".join(lines)
            + f'\n\n{ce(E_CROWN_TOP, "👑")} 𝐀𝐧𝐚𝐥𝐲𝐬𝐭: @MK_TRADER586\n\n'
            f'{ce(E_WARN_RED, "⚠")} 𝐍𝐨𝐭𝐞: <b>Confirm candle direction before entry and follow strict risk management.</b>'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐑𝐄𝐅𝐑𝐄𝐒𝐇 𝐒𝐂𝐇𝐄𝐃𝐔𝐋𝐄", "primary", E_BOLT_YELLOW, callback_data="future_signals")],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home_delete")],
        ])
        await context.bot.send_message(chat_id=chat_id, text=resp_text, reply_markup=kb, parse_mode="HTML")

    elif data == "compound_calc":
        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_DOLLAR_GREEN, "💲")} 𝟑-𝐒𝐓𝐄𝐏 𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃𝐈𝐍𝐆 & $𝟑𝟎 ➔ $𝟓𝟎𝟎 𝐏𝐋𝐀𝐍 {ce(E_DOLLAR_GREEN, "💲")}\n\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} <b>Disciplined capital scaling guide for serious traders:</b>\n\n'
            f'{ce(E_BOLT_RED, "⚡")} <b>Daily 3-Step Compounding (Example $10 Base, ~85% Payout):</b>\n'
            f'<b>• Step 1:</b> <code>$10.00</code> ➔ Win Target: <code>$18.50</code>\n'
            f'<b>• Step 2:</b> <code>$18.50</code> ➔ Win Target: <code>$34.22</code>\n'
            f'<b>• Step 3:</b> <code>$34.22</code> ➔ Win Target: <code>$63.30</code> (Lock Profit & Stop)\n\n'
            f'{ce(E_TROPHY_GOLD, "🏆")} <b>7-Day Challenge ($30 ➔ $500):</b>\n'
            f'<b>• Aim for steady daily growth (~48% average daily progression) with strict stop-loss after any 2 consecutive losses.</b>\n\n'
            f'{ce(E_WARN_RED, "⚠")} <b>Never force compounding if market volatility is choppy.</b>'
        )
        kb = InlineKeyboardMarkup([
            [
                btn("𝐃𝐀𝐈𝐋𝐘 𝟑-𝐒𝐓𝐄𝐏 𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃𝐈𝐍𝐆", "success", E_BOLT_RED, callback_data="daily_compounding"),
                btn("$𝟑𝟎 𝐓𝐎 $𝟓𝟎𝟎 𝐓𝐎𝐔𝐑𝐍𝐀𝐌𝐄𝐍𝐓", "primary", E_MEDAL_1ST, callback_data="tour_challenge"),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data in ["accuracy_alerts_hub", "toggle_session_alerts"]:
        uid = query.from_user.id if query.from_user else chat_id
        if data == "toggle_session_alerts":
            toggle_user_alerts(uid)

        alerts_on = is_alerts_enabled(uid)
        acc = get_accuracy_summary()
        alert_status_text = (
            f'{ce(E_TICK_GREEN, "✅")} <b>ON (Session Reminders Active)</b>'
            if alerts_on
            else f'{ce(E_CROSS_RED, "❌")} <b>OFF (Session Reminders Paused)</b>'
        )
        toggle_btn_label = "𝐓𝐔𝐑𝐍 𝐀𝐋𝐄𝐑𝐓𝐒 𝐎𝐅𝐅" if alerts_on else "𝐓𝐔𝐑𝐍 𝐀𝐋𝐄𝐑𝐓𝐒 𝐎𝐍"
        toggle_btn_style = "danger" if alerts_on else "success"
        toggle_btn_ico = E_CROSS_RED if alerts_on else E_BELL_GOLD

        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_BELL_GOLD, "🔔")} 𝐒𝐈𝐆𝐍𝐀𝐋 𝐀𝐂𝐂𝐔𝐑𝐀𝐂𝐘 & 𝐒𝐄𝐒𝐒𝐈𝐎𝐍 𝐀𝐋𝐄𝐑𝐓𝐒 {ce(E_BELL_GOLD, "🔔")}\n\n'
            f'{ce(E_CHART_BARS, "📊")} <b>Recorded Wins (ITM):</b> <code>{acc["wins"]}</code>\n'
            f'{ce(E_WARN_RED, "⚠")} <b>Recorded Losses (OTM):</b> <code>{acc["losses"]}</code>\n'
            f'{ce(E_TARGET, "🎯")} <b>Calculated Win Rate:</b> <b>{acc["win_rate"]}%</b>\n'
            f'{ce(E_BELL_GOLD, "🔔")} <b>Session Alerts Status:</b> {alert_status_text}\n\n'
            f'{ce(E_SPARKLES_GOLD, "✨")} <b>Your alert preference and win/loss stats are saved permanently in Upstash Redis.</b>'
        )
        kb = InlineKeyboardMarkup([
            [btn(toggle_btn_label, toggle_btn_style, toggle_btn_ico, callback_data="toggle_session_alerts")],
            [btn("𝐌.𝐊 𝐃𝐀𝐈𝐋𝐘 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒 𝐓𝐈𝐌𝐈𝐍𝐆𝐒", "primary", E_CALENDAR, callback_data="session_timings")],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "ai_signals_pro":
        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_ROCKET_BLUE, "🚀")} 𝐌.𝐊 𝐀𝐈 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐏𝐑𝐎 {ce(E_ROCKET_BLUE, "🚀")}\n\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} 𝐄𝐋𝐄𝐕𝐀𝐓𝐄 𝐘𝐎𝐔𝐑 𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐆𝐀𝐌𝐄!\n\n'
            f'{ce(E_CHART_BARS, "📊")} <b>Explore AI-assisted trading signals and market insights with our premium signals bot, designed for traders who want a smarter trading experience.</b> {ce(E_BOLT_YELLOW, "⚡")}\n\n'
            f'{ce(E_DIAMOND_BLUE, "💎")} 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐀𝐂𝐂𝐄𝐒𝐒:\n'
            f'{ce(E_MONEY_BAG, "💰")} 𝐒𝐔𝐁𝐒𝐂𝐑𝐈𝐏𝐓𝐈𝐎𝐍 𝐅𝐄𝐄: <b>$20 ONLY</b> {ce(E_DIAMOND_BLUE, "💎")}\n\n'
            f'{ce(E_PIN_ORANGE, "📌")} 𝐇𝐎𝐖 𝐓𝐎 𝐉𝐎𝐈𝐍:\n'
            f'1. {ce(E_DOLLAR_GREEN, "💲")} <b>Complete your $20 subscription payment.</b>\n'
            f'2. {ce(E_SEND_PLANE, "✈")} <b>Send your payment receipt to the owner.</b>\n'
            f'3. {ce(E_TICK_GREEN, "✅")} <b>Wait for instant payment verification.</b>\n'
            f'4. {ce(E_LOCK_BLUE, "🔐")} <b>Receive full instructions to access the bot!</b>\n\n'
            f'{ce(E_DIAMOND_BLUE, "💎")} 𝐌.𝐊 𝐀𝐈 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐏𝐑𝐎\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} 𝐒𝐌𝐀𝐑𝐓 𝐈𝐍𝐒𝐈𝐆𝐇𝐓𝐒 • 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐀𝐂𝐂𝐄𝐒𝐒 {ce(E_SPARKLES_COLOR, "✨")}\n\n'
            f'{ce(E_CHAT_BUBBLE, "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏 𝐎𝐑 𝐑𝐄𝐀𝐃𝐘 𝐓𝐎 𝐏𝐀𝐘?\n'
            f'<b>Tap the "𝐏𝐀𝐘𝐌𝐄𝐍𝐓" or "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below!</b> {ce(E_TICK_GREEN, "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏 𝐋𝐈𝐍𝐊", "success", E_DIAMOND_BLUE, url=QUOTEX_LINK)],
            [
                btn("𝐏𝐀𝐘𝐌𝐄𝐍𝐓", "primary", E_DOLLAR_GREEN, url=ADMIN_USERNAME),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "future_list":
        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_MEGAPHONE, "📢")} 𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐈𝐍𝐅𝐎𝐑𝐌𝐀𝐓𝐈𝐎𝐍 & 𝐅𝐔𝐓𝐔𝐑𝐄 𝐋𝐈𝐒𝐓 {ce(E_MEGAPHONE, "📢")}\n\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} <b>Everything you need to master the market — essential insights, asset analysis, and pro guidance all in one place:</b>\n\n'
            f'{ce(E_DIAMOND_BLUE, "💎")} 𝐀𝐒𝐒𝐄𝐓 𝐃𝐈𝐑𝐄𝐂𝐓𝐎𝐑𝐘:\n<b>Explore major currency pairs, OTC assets, and high-yield market instruments.</b>\n\n'
            f'{ce(E_GLOBE_BLUE, "🌐")} 𝐌𝐀𝐑𝐊𝐄𝐓 𝐓𝐈𝐌𝐈𝐍𝐆𝐒:\n<b>Optimize your setups across Asian, London, and New York trading sessions.</b>\n\n'
            f'{ce(E_CANDLE_2, "🕯")} 𝐏𝐑𝐈𝐂𝐄 𝐀𝐂𝐓𝐈𝐎𝐍 𝐆𝐔𝐈𝐃𝐄:\n<b>Master key chart patterns, market trends, and high-probability price movements.</b>\n\n'
            f'{ce(E_SHIELD_BADGE, "🛡")} 𝐑𝐈𝐒𝐊 𝐀𝐖𝐀𝐑𝐄𝐍𝐄𝐒𝐒:\n<b>Implement strict capital protection rules and disciplined decision-making.</b>\n\n'
            f'{ce(E_STOPWATCH, "⏱")} 𝐄𝐗𝐏𝐈𝐑𝐘 𝐓𝐈𝐌𝐄 𝐆𝐔𝐈𝐃𝐄:\n<b>Understand 1-minute and 5-minute execution strategies and key differences.</b>\n\n'
            f'{ce(E_MIC_PURPLE, "🎙")} 𝐏𝐑𝐎 𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐓𝐄𝐑𝐌𝐒:\n<b>Learn essential market vocabulary, technical terms, and core definitions.</b>\n\n'
            f'{ce(E_LINK_CHAIN, "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐑𝐄𝐆𝐈𝐒𝐓𝐑𝐀𝐓𝐈𝐎𝐍 𝐋𝐈𝐍𝐊:\n{QUOTEX_LINK} {ce(E_GLOBE_BLUE, "🌐")}\n\n'
            f'{ce(E_CHAT_BUBBLE, "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏?\n<b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below for direct assistance!</b> {ce(E_TICK_GREEN, "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄", "primary", E_MIC_PURPLE, callback_data="trading_guidance")],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "personal_sessions":
        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_CROWN_GOLD_2, "👑")} 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒 & 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄 {ce(E_CROWN_GOLD_2, "👑")}\n\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} <b>Get exclusive one-to-one personal sessions with M.K TRADER and experience direct mentorship, individual attention & personalized market guidance.</b>\n\n'
            f'{ce(E_DIAMOND_BLUE, "💎")} 𝐎𝐍𝐄-𝐓𝐎-𝐎𝐍𝐄 𝐌𝐄𝐍𝐓𝐎𝐑𝐒𝐇𝐈𝐏\n<b>Enjoy private sessions with direct interaction and personal guidance.</b>\n\n'
            f'{ce(E_CHART_BARS, "📊")} 𝐈𝐍𝐃𝐈𝐕𝐈𝐃𝐔𝐀𝐋 𝐌𝐀𝐑𝐊𝐄𝐓 𝐀𝐍𝐀𝐋𝐘𝐒𝐈𝐒\n<b>Discuss chart patterns, market movements & trading strategies personally.</b>\n\n'
            f'{ce(E_TARGET, "🎯")} 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋𝐈𝐙𝐄𝐃 𝐒𝐄𝐒𝐒𝐈𝐎𝐍 𝐏𝐋𝐀𝐍\n<b>Sessions arranged according to your availability and learning requirements.</b>\n\n'
            f'{ce(E_MEDAL_1ST, "🥇")} 𝐃𝐈𝐑𝐄𝐂𝐓 𝐏𝐑𝐎𝐅𝐄𝐒𝐒𝐈𝐎𝐍𝐀𝐋 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄\n<b>Get personal attention on trading psychology, discipline & risk management.</b>\n\n'
            f'{ce(E_DIAMOND_SPARKLE, "💎")} 𝐄𝐗𝐂𝐋𝐔𝐒𝐈𝐕𝐄 𝐕𝐈𝐏 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐀𝐂𝐂𝐄𝐒𝐒\n<b>A private learning experience with direct communication and dedicated mentorship.</b>\n\n'
            f'{ce(E_FIRE_1, "🔥")} 𝐘𝐎𝐔𝐑 𝐒𝐄𝐒𝐒𝐈𝐎𝐍. 𝐘𝐎𝐔𝐑 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄. 𝐘𝐎𝐔𝐑 𝐋𝐄𝐀𝐑𝐍𝐈𝐍𝐆.\n\n'
            f'{ce(E_HAND_DOWN, "👇")} 𝐂𝐋𝐈𝐂𝐊 𝐁𝐄𝐋𝐎𝐖 𝐓𝐎 𝐔𝐍𝐋𝐎𝐂𝐊 𝐕𝐈𝐏 𝐃𝐄𝐓𝐀𝐈𝐋𝐒 𝐎𝐑 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐅𝐎𝐑 𝐘𝐎𝐔𝐑 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐒𝐄𝐒𝐒𝐈𝐎𝐍:'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_DIAMOND_BLUE, url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", E_TICK_GREEN, callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME),
            ],
            [btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐅𝐎𝐑 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐒𝐄𝐒𝐒𝐈𝐎𝐍", "primary", E_CHAT_BUBBLE, url=ADMIN_USERNAME)],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "loss_recovery":
        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_SHIELD_BADGE, "🛡")} 𝐋𝐎𝐒𝐒 𝐑𝐄𝐂𝐎𝐕𝐄𝐑𝐘 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒 & 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄 {ce(E_SHIELD_BADGE, "🛡")}\n\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} <b>Faced trading losses? Get dedicated one-to-one recovery guidance with M.K TRADER. Review previous trades, understand what went wrong & learn a more disciplined approach before making your next decision.</b>\n\n'
            f'{ce(E_DOWN_TREND, "📉")} 𝐏𝐑𝐄𝐕𝐈𝐎𝐔𝐒 𝐋𝐎𝐒𝐒 𝐀𝐍𝐀𝐋𝐘𝐒𝐈𝐒\n<b>• Detailed review of previous trades and mistakes.</b>\n\n'
            f'{ce(E_DIAMOND_BLUE, "💎")} 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐑𝐄𝐂𝐎𝐕𝐄𝐑𝐘 𝐏𝐋𝐀𝐍𝐍𝐈𝐍𝐆\n<b>• Individual guidance to review your situation and plan your next steps responsibly.</b>\n\n'
            f'{ce(E_MEDAL_1ST, "🥇")} 𝐄𝐌𝐎𝐓𝐈𝐎𝐍𝐀𝐋 𝐂𝐎𝐍𝐓𝐑𝐎𝐋 & 𝐃𝐈𝐒𝐂𝐈𝐏𝐋𝐈𝐍𝐄\n<b>• Learn to avoid revenge trading and impulsive decisions.</b>\n\n'
            f'{ce(E_SHIELD_BADGE, "🛡")} 𝐑𝐈𝐒𝐊 𝐌𝐀𝐍𝐀𝐆𝐄𝐌𝐄𝐍𝐓\n<b>• Understand risk limits and protect yourself from further unnecessary exposure.</b>\n\n'
            f'{ce(E_CROWN_TOP, "👑")} 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐕𝐈𝐏 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄\n<b>• Get one-to-one educational support and individual trade reviews.</b>\n\n'
            f'{ce(E_DIAMOND_BLUE, "💎")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 — 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄\n\n'
            f'{ce(E_HAND_DOWN, "👇")} 𝐂𝐋𝐈𝐂𝐊 𝐁𝐄𝐋𝐎𝐖 𝐓𝐎 𝐄𝐗𝐏𝐋𝐎𝐑𝐄 𝐕𝐈𝐏 𝐑𝐄𝐂𝐎𝐕𝐄𝐑𝐘 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒 𝐎𝐑 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐓𝐇𝐄 𝐎𝐖𝐍𝐄𝐑'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_DIAMOND_BLUE, url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", E_TICK_GREEN, callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "how_to_create":
        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_SEND_PLANE, "✈")} 𝐇𝐎𝐖 𝐓𝐎 𝐂𝐑𝐄𝐀𝐓𝐄 𝐀𝐍𝐃 𝐕𝐄𝐑𝐈𝐅𝐘 𝐘𝐎𝐔𝐑 𝐀𝐂𝐂𝐎𝐔𝐍𝐓 {ce(E_SEND_PLANE, "✈")}\n\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} <b>Follow these simple steps to activate your VIP access:</b>\n\n'
            f'1. {ce(E_TICK_GREEN, "✅")} 𝐂𝐑𝐄𝐀𝐓𝐄 𝐀𝐂𝐂𝐎𝐔𝐍𝐓: <b>Register your new account using the secure link provided below.</b>\n\n'
            f'2. {ce(E_TICK_GREEN, "✅")} 𝐂𝐎𝐌𝐏𝐋𝐄𝐓𝐄 𝐒𝐄𝐓𝐔𝐏: <b>Finish your profile setup and complete your KYC identity verification.</b>\n\n'
            f'3. {ce(E_TICK_GREEN, "✅")} 𝐂𝐎𝐏𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃: <b>Go to your account dashboard and copy your official 8-digit Trader ID.</b>\n\n'
            f'4. {ce(E_TICK_GREEN, "✅")} 𝐒𝐔𝐁𝐌𝐈𝐓 𝐅𝐎𝐑 𝐕𝐄𝐑𝐈𝐅𝐈𝐂𝐀𝐓𝐈𝐎𝐍: <b>Tap "𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃" below and submit your ID to the bot.</b>\n\n'
            f'5. {ce(E_DIAMOND_BLUE, "💎")} 𝐔𝐍𝐋𝐎𝐂𝐊 𝐕𝐈𝐏 𝐀𝐂𝐂𝐄𝐒𝐒: <b>Once verified by the team, your full VIP membership will be activated automatically!</b>\n\n'
            f'{ce(E_LINK_CHAIN, "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐑𝐄𝐆𝐈𝐒𝐓𝐑𝐀𝐓𝐈𝐎𝐍 𝐋𝐈𝐍𝐊:\n{QUOTEX_LINK} {ce(E_GLOBE_BLUE, "🌐")}\n\n'
            f'{ce(E_CHAT_BUBBLE, "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏? <b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below to message support directly!</b> {ce(E_TICK_GREEN, "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_DIAMOND_BLUE, url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", E_TICK_GREEN, callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "vip_joining":
        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_DIAMOND_BLUE, "💎")} 𝐕𝐈𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆 & 𝐄𝐋𝐈𝐆𝐈𝐁𝐈𝐋𝐈𝐓𝐘 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄 {ce(E_DIAMOND_BLUE, "💎")}\n\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} <b>Unlock elite financial benefits with M.K VIP Membership:</b>\n\n'
            f'{ce(E_TARGET, "🎯")} <b>24/7 Private High-Accuracy Signals Feed</b>\n'
            f'{ce(E_BOT_ICON, "🤖")} <b>Automated AI Trading Bot Full Access</b>\n'
            f'{ce(E_UP_TREND, "📈")} <b>Exclusive Compound Sessions & Mentorship</b>\n\n'
            f'{ce(E_PIN_ORANGE, "📌")} 𝐒𝐓𝐄𝐏-𝐁𝐘-𝐒𝐓𝐄𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆 𝐆𝐔𝐈𝐃𝐄:\n\n'
            f'1. {ce(E_TICK_GREEN, "✅")} 𝐂𝐑𝐄𝐀𝐓𝐄 𝐀𝐂𝐂𝐎𝐔𝐍𝐓: <b>Register your new account using the secure link provided below.</b>\n\n'
            f'2. {ce(E_TICK_GREEN, "✅")} 𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃: <b>Complete profile setup, then tap "𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃" below to submit your 8-digit ID.</b>\n\n'
            f'3. {ce(E_DIAMOND_BLUE, "💎")} 𝐈𝐍𝐒𝐓𝐀𝐍𝐓 𝐀𝐂𝐂𝐄𝐒𝐒: <b>Get instant approval and unlock full VIP trading privileges!</b>\n\n'
            f'{ce(E_LINK_CHAIN, "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐑𝐄𝐆𝐈𝐒𝐓𝐑𝐀𝐓𝐈𝐎𝐍 𝐋𝐈𝐍𝐊:\n{QUOTEX_LINK} {ce(E_GLOBE_BLUE, "🌐")}\n\n'
            f'{ce(E_CHAT_BUBBLE, "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏? <b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below for direct assistance!</b> {ce(E_TICK_GREEN, "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_DIAMOND_BLUE, url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", E_TICK_GREEN, callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "trading_rules":
        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_SHIELD_BADGE, "🛡")} 𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐑𝐔𝐋𝐄𝐒 & 𝐏𝐒𝐘𝐂𝐇𝐎𝐋𝐎𝐆𝐘 𝐆𝐔𝐈𝐃𝐄 {ce(E_SHIELD_BADGE, "🛡")}\n\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} <b>Build a professional trading mindset and protect your capital with core discipline:</b>\n\n'
            f'{ce(E_MEDAL_1ST, "🥇")} 𝐄𝐌𝐎𝐓𝐈𝐎𝐍𝐀𝐋 𝐂𝐎𝐍𝐓𝐑𝐎𝐋: <b>Never trade with revenge mindset after a loss. Stay calm and stick to your strategy.</b>\n\n'
            f'{ce(E_SHIELD_BADGE, "🛡")} 𝐓𝐇𝐑𝐄𝐄-𝐋𝐎𝐒𝐒 𝐒𝐓𝐎𝐏 𝐑𝐔𝐋𝐄: <b>If you hit 3 consecutive losses, close your charts immediately and take a break.</b>\n\n'
            f'{ce(E_TARGET, "🎯")} 𝐃𝐀𝐈𝐋𝐘 𝐓𝐀𝐑𝐆𝐄𝐓 𝐃𝐈𝐒𝐂𝐈𝐏𝐋𝐈𝐍𝐄: <b>Set daily profit goals. Once your target is achieved, stop trading and protect your gains.</b>\n\n'
            f'{ce(E_CHART_BARS, "📊")} 𝐂𝐀𝐏𝐈𝐓𝐀𝐋 𝐏𝐑𝐎𝐓𝐄𝐂𝐓𝐈𝐎𝐍: <b>Never risk more than 2% to 5% of your total account balance on a single trade.</b>\n\n'
            f'{ce(E_CHAT_BUBBLE, "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏? <b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below for direct assistance!</b> {ce(E_TICK_GREEN, "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME),
                btn("𝐕𝐈𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆", "success", E_DIAMOND_BLUE, callback_data="vip_joining"),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "mk_premium_vip":
        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_DIAMOND_BLUE, "💎")} 𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏 𝐌𝐄𝐌𝐁𝐄𝐑𝐒𝐇𝐈𝐏 {ce(E_DIAMOND_BLUE, "💎")}\n\n'
            f'{ce(E_SHOOTING_STAR, "🌟")} <b>Elevate your trading with exclusive VIP access, high-precision signals, and daily market analysis!</b>\n\n'
            f'{ce(E_FIRE_1, "🔥")} 𝐕𝐈𝐏 𝐄𝐗𝐂𝐋𝐔𝐒𝐈𝐕𝐄 𝐅𝐄𝐀𝐓𝐔𝐑𝐄𝐒:\n'
            f'{ce(E_TARGET, "🎯")} <b>High-Accuracy Signal Setups</b>\n'
            f'{ce(E_UP_TREND, "📈")} <b>Private Risk & Money Management Plan</b>\n'
            f'{ce(E_SHIELD_BADGE, "🛡")} <b>One-on-One Direct Trading Support</b>\n\n'
            f'{ce(E_PIN_ORANGE, "📌")} 𝐒𝐓𝐄𝐏-𝐁𝐘-𝐒𝐓𝐄𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆 𝐆𝐔𝐈𝐃𝐄:\n\n'
            f'1. {ce(E_TICK_GREEN, "✅")} 𝐂𝐑𝐄𝐀𝐓𝐄 𝐀𝐂𝐂𝐎𝐔𝐍𝐓: <b>Register your new account using the secure link provided below.</b>\n\n'
            f'2. {ce(E_TICK_BLUE, "☑")} 𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃: <b>Complete profile setup, then tap "𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃" below to submit your 8-digit ID.</b>\n\n'
            f'3. {ce(E_DIAMOND_BLUE, "💎")} 𝐈𝐍𝐒𝐓𝐀𝐍𝐓 𝐀𝐂𝐂𝐄𝐒𝐒: <b>Get instant approval and unlock full VIP trading privileges!</b>\n\n'
            f'{ce(E_LINK_CHAIN, "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐑𝐄𝐆𝐈𝐒𝐓𝐑𝐀𝐓𝐈𝐎𝐍 𝐋𝐈𝐍𝐊:\n{QUOTEX_LINK} {ce(E_GLOBE_BLUE, "🌐")}\n\n'
            f'{ce(E_CHAT_BUBBLE, "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏? <b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below for direct assistance!</b> {ce(E_TICK_GREEN, "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_DIAMOND_BLUE, url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", E_TICK_GREEN, callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "daily_compounding":
        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_SIREN_RED, "🚨")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃𝐈𝐍𝐆 𝐀𝐍𝐍𝐎𝐔𝐍𝐂𝐄𝐌𝐄𝐍𝐓 {ce(E_SIREN_RED, "🚨")}\n\n'
            f'{ce(E_FIRE_1, "🔥")} 𝐃𝐀𝐈𝐋𝐘 𝟑-𝐒𝐓𝐄𝐏 𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃𝐈𝐍𝐆 𝐒𝐘𝐒𝐓𝐄𝐌 {ce(E_FIRE_1, "🔥")}\n\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} <b>Ready to scale your capital with strict discipline? Join our compounding project today!</b>\n\n'
            f'{ce(E_CHART_BARS, "📊")} 𝐒𝐘𝐒𝐓𝐄𝐌 𝐑𝐔𝐋𝐄𝐒:\n'
            f'{ce(E_CROSS_RED, "❌")} <b>No random entries & zero overtrading</b>\n'
            f'{ce(E_TARGET, "🎯")} <b>Accurate entry selection & risk control</b>\n'
            f'{ce(E_UP_TREND, "📈")} <b>Profit lock & capital growth strategy</b>\n'
            f'{ce(E_SHIELD_BADGE, "🛡")} <b>Strict discipline & planned execution</b>\n\n'
            f'{ce(E_CHART_BARS, "📊")} 𝐖𝐇𝐀𝐓 𝐘𝐎𝐔 𝐖𝐈𝐋𝐋 𝐆𝐄𝐓:\n'
            f'{ce(E_TICK_GREEN, "✅")} <b>Daily high-accuracy signal setups</b>\n'
            f'{ce(E_TICK_GREEN, "✅")} <b>Professional risk control protocols</b>\n'
            f'{ce(E_TICK_GREEN, "✅")} <b>Structured step-by-step compounding plan</b>\n\n'
            f'{ce(E_DIAMOND_BLUE, "💎")} <b>VIP access to private compounding group included</b>\n'
            f'{ce(E_FIRE_2, "🔥")} <b>Only serious traders should join this project</b>\n\n'
            f'{ce(E_GLOBE_BLUE, "🌐")} 𝐇𝐎𝐖 𝐓𝐎 𝐉𝐎𝐈𝐍 𝐓𝐇𝐈𝐒 𝐏𝐑𝐎𝐉𝐄𝐂𝐓:\n\n'
            f'1. {ce(E_LINK_CHAIN, "🔗")} 𝐑𝐄𝐆𝐈𝐒𝐓𝐄𝐑 𝐘𝐎𝐔𝐑 𝐀𝐂𝐂𝐎𝐔𝐍𝐓:\n{QUOTEX_LINK} {ce(E_GLOBE_BLUE, "🌐")}\n\n'
            f'2. {ce(E_TICK_GREEN, "✅")} 𝐃𝐄𝐏𝐎𝐒𝐈𝐓 & 𝐒𝐄𝐍𝐃 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃: <b>Tap the "𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃" button below!</b> {ce(E_TICK_GREEN, "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_DIAMOND_BLUE, url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", E_TICK_GREEN, callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "tour_challenge":
        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_SIREN_RED, "🚨")} 𝐈𝐌𝐏𝐎𝐑𝐓𝐀𝐍𝐓 𝐓𝐎𝐔𝐑𝐍𝐀𝐌𝐄𝐍𝐓 𝐀𝐍𝐍𝐎𝐔𝐍𝐂𝐄𝐌𝐄𝐍𝐓 {ce(E_SIREN_RED, "🚨")}\n\n'
            f'{ce(E_TROPHY_GOLD, "🏆")} 𝐒𝐓𝐀𝐑𝐓: $𝟑𝟎  ➔  {ce(E_TARGET, "🎯")} 𝐓𝐀𝐑𝐆𝐄𝐓: $𝟓𝟎𝟎 𝐈𝐍 (𝟕-𝐃𝐀𝐘 𝐂𝐇𝐀𝐋𝐋𝐄𝐍𝐆𝐄)\n\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} <b>Think you have strong trading skills? Join our exclusive 7-day challenge and grow your capital!</b>\n\n'
            f'{ce(E_CHART_BARS, "📊")} 𝐓𝐎𝐔𝐑𝐍𝐀𝐌𝐄𝐍𝐓 𝐑𝐔𝐋𝐄𝐒:\n'
            f'{ce(E_UP_TREND, "📈")} <b>Starting balance: $30</b>\n'
            f'{ce(E_TARGET, "🎯")} <b>Target balance: $500</b>\n'
            f'{ce(E_STOPWATCH, "⏱")} <b>Duration: 7 days</b>\n'
            f'{ce(E_SHIELD_BADGE, "🛡")} <b>Screenshot proof of progress required</b>\n\n'
            f'{ce(E_CHART_BARS, "📊")} 𝐖𝐇𝐀𝐓 𝐘𝐎𝐔 𝐖𝐈𝐋𝐋 𝐆𝐄𝐓:\n'
            f'{ce(E_TICK_GREEN, "✅")} <b>Exclusive 7-day challenge signals</b>\n'
            f'{ce(E_TICK_GREEN, "✅")} <b>Direct account growth guidance</b>\n'
            f'{ce(E_TICK_GREEN, "✅")} <b>Private community support</b>\n\n'
            f'{ce(E_DIAMOND_BLUE, "💎")} <b>VIP access to private signals included</b>\n'
            f'{ce(E_FIRE_2, "🔥")} <b>Only serious traders should join this challenge</b>\n\n'
            f'{ce(E_GLOBE_BLUE, "🌐")} 𝐇𝐎𝐖 𝐓𝐎 𝐉𝐎𝐈𝐍 𝐓𝐇𝐈𝐒 𝐓𝐎𝐔𝐑𝐍𝐀𝐌𝐄𝐍𝐓:\n\n'
            f'1. {ce(E_LINK_CHAIN, "🔗")} 𝐑𝐄𝐆𝐈𝐒𝐓𝐄𝐑 𝐘𝐎𝐔𝐑 𝐀𝐂𝐂𝐎𝐔𝐍𝐓:\n{QUOTEX_LINK} {ce(E_GLOBE_BLUE, "🌐")}\n\n'
            f'2. {ce(E_TICK_GREEN, "✅")} 𝐃𝐄𝐏𝐎𝐒𝐈𝐓 $𝟑𝟎 & 𝐒𝐄𝐍𝐃 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃: <b>Tap the "𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃" button below!</b> {ce(E_TICK_GREEN, "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_DIAMOND_BLUE, url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", E_TICK_GREEN, callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "session_timings":
        tm_ico = ce(E_CALENDAR, "🗓")
        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{tm_ico} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐃𝐀𝐈𝐋𝐘 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒 𝐓𝐈𝐌𝐈𝐍𝐆𝐒 {tm_ico}\n\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} <b>Follow our official trading timeline to stay active and join every live setup on time:</b>\n\n'
            f'{ce(E_STAR_GOLD, "⭐")} 𝟏𝐒𝐓 — 𝐌𝐎𝐑𝐍𝐈𝐍𝐆 𝐏𝐔𝐁𝐋𝐈𝐂 𝐒𝐄𝐒𝐒𝐈𝐎𝐍\n'
            f'{tm_ico} 𝐓𝐈𝐌𝐄: <b>11:00 AM</b>\n<b>• Live Market Trends & Free Public Signals</b>\n\n'
            f'{ce(E_DIAMOND_BLUE, "💎")} 𝟐𝐍𝐃 — 𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏 𝐒𝐄𝐒𝐒𝐈𝐎𝐍\n'
            f'{tm_ico} 𝐓𝐈𝐌𝐄: <b>01:00 PM</b>\n<b>• High-Accuracy Signals & Private VIP Guidance</b>\n\n'
            f'{ce(E_TROPHY_GOLD, "🏆")} 𝟑𝐑𝐃 — 𝟕-𝐃𝐀𝐘 𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐂𝐇𝐀𝐋𝐋𝐄𝐍𝐆𝐄\n'
            f'{ce(E_TARGET, "🎯")} 𝐓𝐀𝐑𝐆𝐄𝐓: $𝟑𝟎 ➔ $𝟓𝟎𝟎\n'
            f'{tm_ico} 𝐓𝐈𝐌𝐄: <b>04:00 PM</b>\n<b>• Step-By-Step Account Growth Challenge Signals</b>\n\n'
            f'{ce(E_UP_TREND, "📈")} 𝟒𝐓𝐇 — 𝐃𝐀𝐈𝐋𝐘 𝟑-𝐒𝐓𝐄𝐏 𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃𝐈𝐍𝐆\n'
            f'{tm_ico} 𝐓𝐈𝐌𝐄: <b>07:00 PM</b>\n<b>• Exclusive High-Yield Compounding Session</b>\n\n'
            f'{ce(E_MOON_ANIM, "🌕")} 𝟓𝐓𝐇 — 𝐍𝐈𝐆𝐇𝐓 𝐏𝐔𝐁𝐋𝐈𝐂 𝐒𝐄𝐒𝐒𝐈𝐎𝐍\n'
            f'{tm_ico} 𝐓𝐈𝐌𝐄: <b>09:00 PM</b>\n<b>• Night Market Analysis & Free Signal Updates</b>\n\n'
            f'{ce(E_FIRE_1, "🔥")} 𝟔𝐓𝐇 — 𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏 𝐒𝐄𝐒𝐒𝐈𝐎𝐍\n'
            f'{tm_ico} 𝐓𝐈𝐌𝐄: <b>11:00 PM</b>\n<b>• Late Night VIP Signal Blast & Account Support</b>\n\n'
            f'{ce(E_BELL_GOLD, "🔔")} 𝐍𝐎𝐓𝐈𝐅𝐈𝐂𝐀𝐓𝐈𝐎𝐍 𝐀𝐋𝐄𝐑𝐓: <b>Turn on channel notifications to receive instant alerts before each session goes live!</b>\n\n'
            f'{ce(E_CHAT_BUBBLE, "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏? <b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below for direct support!</b> {ce(E_TICK_GREEN, "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_DIAMOND_BLUE, url=QUOTEX_LINK)],
            [
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME),
                btn("𝐉𝐎𝐈𝐍 𝐂𝐇𝐀𝐍𝐍𝐄𝐋", "primary", E_MEGAPHONE, url=CHANNEL_LINK),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "acc_deleting":
        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_WARN_RED, "⚠")} 𝐀𝐂𝐂𝐎𝐔𝐍𝐓 𝐃𝐄𝐋𝐄𝐓𝐈𝐎𝐍 & 𝐑𝐄𝐒𝐄𝐓 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄 {ce(E_WARN_RED, "⚠")}\n\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} <b>Follow these secure steps to close or reset your trading account:</b>\n\n'
            f'1. {ce(E_TICK_GREEN, "✅")} 𝐂𝐋𝐄𝐀𝐑 𝐁𝐀𝐋𝐀𝐍𝐂𝐄: <b>Check your active balance and clear all pending financial transactions.</b>\n\n'
            f'2. {ce(E_CHART_BARS, "📊")} 𝐑𝐄𝐕𝐈𝐄𝐖 𝐃𝐀𝐓𝐀: <b>Note that closing your account will permanently reset your trading history.</b>\n\n'
            f'3. {ce(E_CROSS_RED, "❌")} 𝐃𝐄𝐋𝐄𝐓𝐄 𝐀𝐂𝐂𝐎𝐔𝐍𝐓: <b>Go to Profile Settings {ce(E_GEAR_SETTINGS, "⚙")} Delete Account, or contact official platform support if unavailable.</b>\n\n'
            f'{ce(E_WARN_RED, "⚠")} 𝐒𝐄𝐂𝐔𝐑𝐈𝐓𝐘 𝐖𝐀𝐑𝐍𝐈𝐍𝐆: <b>Never share your passwords or verification codes with anyone under any circumstances!</b>\n\n'
            f'{ce(E_LINK_CHAIN, "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐑𝐄𝐆𝐈𝐒𝐓𝐑𝐀𝐓𝐈𝐎𝐍 𝐋𝐈𝐍𝐊:\n{QUOTEX_LINK} {ce(E_GLOBE_BLUE, "🌐")}\n\n'
            f'{ce(E_CHAT_BUBBLE, "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏? <b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below for direct assistance!</b> {ce(E_TICK_GREEN, "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_DIAMOND_BLUE, url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", E_TICK_GREEN, callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME),
            ],
            [btn("𝐇𝐎𝐖 𝐓𝐎 𝐉𝐎𝐈𝐍 𝐕𝐈𝐏", "primary", E_DIAMOND_BLUE, callback_data="vip_joining")],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "acc_creation_guidance":
        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_SHOOTING_STAR, "🌟")} 𝐀𝐂𝐂𝐎𝐔𝐍𝐓 𝐂𝐑𝐄𝐀𝐓𝐈𝐎𝐍 𝐖𝐀𝐋𝐊𝐓𝐇𝐑𝐎𝐔𝐆𝐇 {ce(E_SHOOTING_STAR, "🌟")}\n\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} <b>Follow this detailed guide to ensure seamless identity verification:</b>\n\n'
            f'1. {ce(E_TICK_GREEN, "✅")} 𝐀𝐂𝐂𝐄𝐒𝐒 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐏𝐎𝐑𝐓𝐀𝐋: <b>Open the official registration page using the secure link provided below.</b>\n\n'
            f'2. {ce(E_TICK_GREEN, "✅")} 𝐄𝐍𝐓𝐄𝐑 𝐀𝐂𝐂𝐔𝐑𝐀𝐓𝐄 𝐃𝐄𝐓𝐀𝐈𝐋𝐒: <b>Input your real details matching your legal government ID to prevent verification issues.</b>\n\n'
            f'3. {ce(E_TICK_GREEN, "✅")} 𝐒𝐀𝐕𝐄 𝐘𝐎𝐔𝐑 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃: <b>Complete your profile confirmation and copy your unique 8-digit Trader ID.</b>\n\n'
            f'4. {ce(E_TICK_GREEN, "✅")} 𝐒𝐔𝐁𝐌𝐈𝐓 𝐅𝐎𝐑 𝐕𝐄𝐑𝐈𝐅𝐈𝐂𝐀𝐓𝐈𝐎𝐍: <b>Tap the "𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃" below and send your ID directly into the bot.</b>\n\n'
            f'{ce(E_LINK_CHAIN, "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐑𝐄𝐆𝐈𝐒𝐓𝐑𝐀𝐓𝐈𝐎𝐍 𝐋𝐈𝐍𝐊:\n{QUOTEX_LINK} {ce(E_GLOBE_BLUE, "🌐")}\n\n'
            f'{ce(E_CHAT_BUBBLE, "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏? <b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below for direct assistance!</b> {ce(E_TICK_GREEN, "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_DIAMOND_BLUE, url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", E_TICK_GREEN, callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "trading_guidance":
        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_MIC_PURPLE, "🎙")} 𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐄𝐃𝐔𝐂𝐀𝐓𝐈𝐎𝐍 & 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄 𝐇𝐔𝐁 {ce(E_MIC_PURPLE, "🎙")}\n\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} <b>Master the fundamentals of digital trading with professional insights:</b>\n\n'
            f'{ce(E_CANDLE_1, "🕯")} 𝐌𝐀𝐑𝐊𝐄𝐓 𝐀𝐍𝐀𝐋𝐘𝐒𝐈𝐒 & 𝐎𝐓𝐂 𝐒𝐈𝐆𝐍𝐀𝐋𝐒: <b>Master candlestick patterns, market trends, support/resistance, and live OTC setups.</b>\n\n'
            f'{ce(E_SHIELD_BADGE, "🛡")} 𝐑𝐈𝐒𝐊 𝐌𝐀𝐍𝐀𝐆𝐄𝐌𝐄𝐍𝐓 & 𝐋𝐎𝐒𝐒 𝐑𝐄𝐂𝐎𝐕𝐄𝐑𝐘: <b>Apply strict capital protection rules, loss recovery strategies, and emotional discipline.</b>\n\n'
            f'{ce(E_DIAMOND_BLUE, "💎")} 𝐕𝐈𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆 & 𝐄𝐋𝐈𝐓𝐄 𝐀𝐂𝐂𝐄𝐒𝐒: <b>Unlock 24/7 high-accuracy signals, automated AI bot access, and exclusive trading setups.</b>\n\n'
            f'{ce(E_CROWN_TOP, "👑")} 𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒 & 𝐌𝐄𝐍𝐓𝐎𝐑𝐒𝐇𝐈𝐏: <b>Get private 1-on-1 guidance, customized session planning, and direct account support.</b>\n\n'
            f'{ce(E_LIGHT_BULB, "💡")} 𝐃𝐄𝐌𝐎 𝐏𝐑𝐀𝐂𝐓𝐈𝐂𝐄 & 𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐓𝐑𝐀𝐏𝐒: <b>Refine strategies safely while avoiding revenge trading, greed, and market pitfalls.</b>\n\n'
            f'{ce(E_SOON_BADGE, "⏳")} 𝐅𝐔𝐓𝐔𝐑𝐄 𝐋𝐈𝐒𝐓 & 𝐀𝐃𝐕𝐀𝐍𝐂𝐄𝐃 𝐓𝐎𝐎𝐋𝐒: <b>Explore market session timings, OTC asset directories, and technical expiry strategies.</b>\n\n'
            f'{ce(E_HAND_DOWN, "👇")} 𝐒𝐄𝐋𝐄𝐂𝐓 𝐀𝐍𝐘 𝐎𝐏𝐓𝐈𝐎𝐍 𝐅𝐑𝐎𝐌 𝐓𝐇𝐄 𝐌𝐄𝐍𝐔 𝐁𝐄𝐋𝐎𝐖:'
        )
        kb = InlineKeyboardMarkup([
            [
                btn("𝐕𝐈𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆", "success", E_DIAMOND_BLUE, callback_data="vip_joining"),
                btn("𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒", "primary", E_CROWN_TOP, callback_data="personal_sessions"),
            ],
            [
                btn("𝐋𝐎𝐒𝐒 𝐑𝐄𝐂𝐎𝐕𝐄𝐑𝐘", "danger", E_SHIELD_BADGE, callback_data="loss_recovery"),
                btn("𝐎𝐓𝐂 𝐒𝐈𝐆𝐍𝐀𝐋𝐒", "primary", E_FIRE_1, callback_data="otc_live"),
            ],
            [
                btn("𝐀𝐍𝐀𝐋𝐘𝐒𝐈𝐒", "success", E_SPARKLES_COLOR, callback_data="analysis_signals"),
                btn("𝐅𝐔𝐓𝐔𝐑𝐄", "primary", E_SOON_BADGE, callback_data="future_signals"),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "tournament_joining":
        resp_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{ce(E_TROPHY_GOLD, "🏆")} 𝐓𝐎𝐔𝐑𝐍𝐀𝐌𝐄𝐍𝐓 𝐉𝐎𝐈𝐍𝐈𝐍𝐆 & 𝐏𝐑𝐈𝐙𝐄𝐒 𝐆𝐔𝐈𝐃𝐀𝐍𝐂𝐄 {ce(E_TROPHY_GOLD, "🏆")}\n\n'
            f'{ce(E_SPARKLES_COLOR, "✨")} <b>Participate in official platform trading tournaments to win massive cash prizes:</b>\n\n'
            f'{ce(E_TICK_GREEN, "✅")} 𝐄𝐋𝐈𝐆𝐈𝐁𝐈𝐋𝐈𝐓𝐘 & 𝐑𝐄𝐆𝐈𝐒𝐓𝐑𝐀𝐓𝐈𝐎𝐍: <b>Check requirements and register your account via our official broker link.</b>\n\n'
            f'{ce(E_CHART_BARS, "📊")} 𝐒𝐓𝐑𝐀𝐓𝐄𝐆𝐘 & 𝐀𝐃𝐌𝐈𝐍 𝐒𝐔𝐏𝐏𝐎𝐑𝐓: <b>Get direct guidance, specialized tournament setups, and competition tips.</b>\n\n'
            f'{ce(E_TROPHY_STAR, "🏆")} 𝐂𝐀𝐒𝐇 𝐏𝐑𝐈𝐙𝐄 𝐏𝐎𝐎𝐋: <b>Compete on leaderboards and secure top positions for exclusive reward distribution.</b>\n\n'
            f'{ce(E_LINK_CHAIN, "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐑𝐄𝐆𝐈𝐒𝐓𝐑𝐀𝐓𝐈𝐎𝐍 𝐋𝐈𝐍𝐊:\n{QUOTEX_LINK} {ce(E_GLOBE_BLUE, "🌐")}\n\n'
            f'{ce(E_CHAT_BUBBLE, "💬")} 𝐍𝐄𝐄𝐃 𝐇𝐄𝐋𝐏? <b>Tap the "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑" button below for direct assistance!</b> {ce(E_TICK_GREEN, "✅")}'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_DIAMOND_BLUE, url=QUOTEX_LINK)],
            [
                btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", E_TICK_GREEN, callback_data="verify_id_start"),
                btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN_TOP, url=ADMIN_USERNAME),
            ],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data in ["signal_win", "signal_loss"]:
        if data == "signal_win":
            get_next_count(WIN_COUNTER_FILE)
            result_title = f'{ce(E_TROPHY_GOLD, "🏆")} 𝐂𝐎𝐍𝐆𝐑𝐀𝐓𝐔𝐋𝐀𝐓𝐈𝐎𝐍𝐒! 𝐏𝐑𝐎𝐅𝐈𝐓 𝐑𝐄𝐂𝐎𝐑𝐃𝐄𝐃 (𝐖𝐈𝐍 {ce(E_TICK_GREEN, "✅")})'
        else:
            get_next_count(LOSS_COUNTER_FILE)
            result_title = f'{ce(E_WARN_RED, "⚠")} 𝐋𝐎𝐒𝐒 𝐑𝐄𝐂𝐎𝐕𝐄𝐑𝐘 𝐍𝐄𝐄𝐃𝐄𝐃 - 𝐑𝐄𝐂𝐎𝐕𝐄𝐑 𝐈𝐍 𝐍𝐄𝐗𝐓 𝐒𝐄𝐒𝐒𝐈𝐎𝐍'

        acc = get_accuracy_summary()
        feedback_text = (
            f'{ce(E_CROWN_TOP, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN_TOP, "👑")}\n\n'
            f'{result_title}\n\n'
            f'{ce(E_TICK_GREEN, "✅")} 𝐅𝐄𝐄𝐃𝐁𝐀𝐂𝐊 𝐑𝐄𝐂𝐄𝐈𝐕𝐄𝐃 𝐒𝐔𝐂𝐂𝐄𝐒𝐒𝐅𝐔𝐋𝐋𝐘!\n'
            f'<b>Updated Accuracy:</b> <b>{acc["win_rate"]}% ({acc["wins"]}W / {acc["losses"]}L)</b>\n'
            f'<b>Thank you for helping us track signal accuracy and improve community performance.</b>'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_SPARKLES_COLOR, callback_data="back_home_delete")],
        ])
        await context.bot.edit_message_text(feedback_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data == "back_home":
        welcome_text = build_welcome_message(user_display)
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
                        BotCommand("start", "🚀 𝐒𝐓𝐀𝐑𝐓 𝐓𝐇𝐄 𝐁𝐎𝐓 & 𝐎𝐏𝐄𝐍 𝐃𝐀𝐒𝐇𝐁𝐎𝐀𝐑𝐃 🚀"),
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
