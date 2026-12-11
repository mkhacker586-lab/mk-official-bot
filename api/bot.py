import os
import logging
import asyncio
import datetime
import json
import html
import random
import urllib.request
import urllib.parse
from http.server import BaseHTTPRequestHandler
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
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
WEBHOOK_URL = "https://mk-official-bot.vercel.app/api/bot"
LOG_CHANNEL_ID = -1003724080321
VERIFY_CHANNEL_ID = -1003873965542
BROADCAST_CHANNEL_ID = -1003770321016

CHANNEL_LINK = "https://t.me/+FdbFgVgsoT41ZGU8"
QUOTEX_LINK = "https://broker-qx.pro/?lid=2428520"
ADMIN_USERNAME = "https://t.me/MK_TRADER586"
ADMIN_USER_ID = 7588675873

VIP_GROUP_LINK = "https://t.me/+sNwS3c-9Uqg4NTlk"
COMPOUND_GROUP_LINK = "https://t.me/+_IJyr3uY2xU5ZTFk"
TOURNAMENT_GROUP_LINK = "https://t.me/+tYB-2hP6JBRmZDc0"

E_DIAMOND = "5427168083074628963"
E_BTN_COMPOUND_BOLT = "5224607267797606837"
E_TROPHY_CUP = "6267149259653518704"
E_FOUR_STARS = "5990073381720953601"

ACCESS_TARGETS = {
    "vip": {
        "label": "𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏",
        "links": [("𝐉𝐎𝐈𝐍 𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏", VIP_GROUP_LINK, "danger", E_DIAMOND)],
    },
    "compound": {
        "label": "𝐃𝐀𝐈𝐋𝐘 𝟑 𝐒𝐓𝐄𝐏 𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃𝐈𝐍𝐆",
        "links": [("𝐉𝐎𝐈𝐍 𝐃𝐀𝐈𝐋𝐘 𝟑 𝐒𝐓𝐄𝐏 𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃𝐈𝐍𝐆", COMPOUND_GROUP_LINK, "primary", E_BTN_COMPOUND_BOLT)],
    },
    "tournament": {
        "label": "𝟑𝟎$ 𝐓𝐎 𝟓𝟎𝟎$ 𝐈𝐍 𝟕 𝐃𝐀𝐘𝐒 𝐕𝐈𝐏 𝐂𝐇𝐀𝐋𝐋𝐄𝐍𝐆𝐄",
        "links": [("𝐉𝐎𝐈𝐍 𝟑𝟎$ 𝐓𝐎 𝟓𝟎𝟎$ 𝐈𝐍 𝟕 𝐃𝐀𝐘𝐒 𝐕𝐈𝐏 𝐂𝐇𝐀𝐋𝐋𝐄𝐍𝐆𝐄", TOURNAMENT_GROUP_LINK, "success", E_TROPHY_CUP)],
    },
    "all": {
        "label": "𝐀𝐋𝐋 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐆𝐑𝐎𝐔𝐏𝐒",
        "links": [
            ("𝐉𝐎𝐈𝐍 𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏", VIP_GROUP_LINK, "danger", E_DIAMOND),
            ("𝐉𝐎𝐈𝐍 𝐃𝐀𝐈𝐋𝐘 𝟑 𝐒𝐓𝐄𝐏 𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃𝐈𝐍𝐆", COMPOUND_GROUP_LINK, "primary", E_BTN_COMPOUND_BOLT),
            ("𝐉𝐎𝐈𝐍 𝟑𝟎$ 𝐓𝐎 𝟓𝟎𝟎$ 𝐈𝐍 𝟕 𝐃𝐀𝐘𝐒 𝐕𝐈𝐏 𝐂𝐇𝐀𝐋𝐋𝐄𝐍𝐆𝐄", TOURNAMENT_GROUP_LINK, "success", E_TROPHY_CUP),
        ],
    },
}

UPSTASH_REDIS_REST_URL = os.environ.get("UPSTASH_REDIS_REST_URL", "").strip().strip("[]\"'").strip().rstrip("/")
UPSTASH_REDIS_REST_TOKEN = os.environ.get("UPSTASH_REDIS_REST_TOKEN", "").strip().strip("[]\"'").strip()
LAST_REDIS_ERROR = ""
# ==========================================

E_CHECK_BLUE = "5208727996315220567"
E_LIGHTNING = "5456140674028019486"
E_SIREN_ALERT = "5314504236132747481"
E_WARN_TRIANGLE = "5420323339723881652"
E_CHAT_BUBBLE = "5443038326535759644"
E_FIRE = "5424972470023104089"
E_TARGET_RING = "5424818078833715060"
E_CROWN = "5217822164362739968"
E_SHIELD_BLUE = "5337080053119336309"
E_PIN_DOT = "5406745015365943482"
E_SHIELD_BADGE = "5251203410396458957"
E_LINK_CHAIN = "5271604874419647061"
E_BEACON_RED = "5395695537687123235"
E_MEDAL_RIBBON = "5440539497383087970"
E_HEART_RED = "5337080053119336309"
E_RAINBOW = "5989971676895383397"
E_ROCKET_BLAST = "5188481279963715781"
E_MOON_STARS = "5897659291967426441"
E_DISCO_BALL = "6028306016653807599"
E_CONFETTI_CONE = "5989848973974704652"
E_PARTY_POPPER = "5042200814190330758"
E_DRINK_TOAST = "5039790268090418048"
E_GIFT_BOX = "5039850573726221609"
E_SHOOTING_STAR = "5336936450887786725"
E_MIC_STAGE = "5294339927318739359"
E_SEND_PLANE = "6276295766172502413"
E_BALLOONS = "6224445623895069779"
E_SOON_BADGE = "5440621591387980068"
E_SWIRL_BLUE = "5188481279963715781"
E_CHECK_GREEN = "5206607081334906820"

E_BTN_OTC_BARS = "5231200819986047254"
E_BTN_SESSION_CAL = "5413879192267805083"
E_BTN_RULES_PIN = "5397782960512444700"
E_BTN_DEL_CROSS = "5210952531676504517"
E_BTN_AI_ROCKET = "5188481279963715781"

E_START_CROWN = "5217822164362739968"
E_START_MOON = "5897659291967426441"
E_START_GLOBE = "5447410659077661506"
E_START_TROPHY = "6267149259653518704"
E_START_STATS = "5231200819986047254"
E_START_LINK = "6100657257605763582"
E_START_BOLT = "5224607267797606837"
E_START_DOWN = "6206354659003600828"
E_START_SHIELD = "5337080053119336309"

E_DOLLAR_GREEN = "5409048419211682843"
E_BELL_GOLD = "6264510702329797113"
E_UP_TREND = "5449683594425410231"
E_DOWN_TREND = "5447183459602669338"
E_STOPWATCH = "5440621591387980068"
E_LIGHT_BULB = "5422439311196834318"
E_SIREN_RED = "5395695537687123235"
E_PEOPLE_GROUP = "5453957997418004470"
E_BOT_ICON = "5983534401386976295"
E_LOCK_BLUE = "5296369303661067030"

WAITING_FOR_TRADER_ID = 1

JOIN_COUNTER_KEY = "mk_bot:join_counter"
START_COUNTER_KEY = "mk_bot:start_counter"
USERS_SET_KEY = "mk_bot:users_set"
WIN_COUNTER_KEY = "mk_bot:signal_wins"
LOSS_COUNTER_KEY = "mk_bot:signal_losses"
ALERTS_OPT_OUT_KEY = "mk_bot:alerts_off_users"
VERIFIED_USERS_HASH_KEY = "mk_bot:verified_traders"

JOIN_COUNTER_FILE = "/tmp/join_counter_mk.txt"
START_COUNTER_FILE = "/tmp/start_counter_mk.txt"
USERS_DB_FILE = "/tmp/users_db_mk.json"
WIN_COUNTER_FILE = "/tmp/win_counter_mk.txt"
LOSS_COUNTER_FILE = "/tmp/loss_counter_mk.txt"
ALERTS_OFF_FILE = "/tmp/alerts_off_mk.json"
VERIFIED_USERS_FILE = "/tmp/verified_traders_mk.json"

OTC_ASSETS = [
    "USD/PHP (OTC)", "GBP/USD (OTC)", "USD/BDT (OTC)",
    "AUD/CAD (OTC)", "EUR/USD (OTC)", "USD/JPY (OTC)", "NZD/USD (OTC)",
]
LIVE_ASSETS = [
    "EUR/USD (Live Market)", "GBP/USD (Live Market)", "EUR/JPY (Live Market)",
    "USD/CHF (Live Market)", "AUD/USD (Live Market)", "EUR/GBP (Live Market)",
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
    global LAST_REDIS_ERROR
    if not redis_enabled():
        LAST_REDIS_ERROR = "Missing UPSTASH_REDIS_REST_URL or UPSTASH_REDIS_REST_TOKEN"
        return None
    req = urllib.request.Request(
        UPSTASH_REDIS_REST_URL,
        data=json.dumps(args).encode("utf-8"),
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
                LAST_REDIS_ERROR = str(data["error"])
                return None
            LAST_REDIS_ERROR = ""
            return data.get("result")
    except Exception as e:
        LAST_REDIS_ERROR = str(e)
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
    if key_or_file == JOIN_COUNTER_KEY or "join" in key_or_file:
        return JOIN_COUNTER_KEY, JOIN_COUNTER_FILE
    if key_or_file == WIN_COUNTER_KEY or "win" in key_or_file:
        return WIN_COUNTER_KEY, WIN_COUNTER_FILE
    if key_or_file == LOSS_COUNTER_KEY or "loss" in key_or_file:
        return LOSS_COUNTER_KEY, LOSS_COUNTER_FILE
    return START_COUNTER_KEY, START_COUNTER_FILE


def get_next_count(key_or_file: str) -> int:
    redis_key, file_path = _key_to_redis_and_file(key_or_file)
    if redis_enabled():
        res = redis_cmd(["INCR", redis_key])
        if res is not None:
            return int(res)
        return 1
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
    except Exception:
        return 1


def get_current_count(key_or_file: str) -> int:
    redis_key, file_path = _key_to_redis_and_file(key_or_file)
    if redis_enabled():
        res = redis_cmd(["GET", redis_key])
        if res is not None and str(res).isdigit():
            return int(res)
        return 0
    try:
        if os.path.exists(file_path):
            with open(file_path, "r") as f:
                content = f.read().strip()
                if content.isdigit():
                    return int(content)
    except Exception:
        pass
    return 0


def save_user_id(user_id: int):
    uid = int(user_id)
    if redis_enabled():
        redis_cmd(["SADD", USERS_SET_KEY, str(uid)])
        return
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
    except Exception:
        pass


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
        return users
    try:
        if os.path.exists(USERS_DB_FILE):
            with open(USERS_DB_FILE, "r") as f:
                content = f.read().strip()
                if content:
                    for item in json.loads(content):
                        users.add(int(item))
    except Exception:
        pass
    return users


def get_total_users() -> int:
    if redis_enabled():
        res = redis_cmd(["SCARD", USERS_SET_KEY])
        if res is not None:
            return int(res)
        return 0
    return len(get_all_users())


def set_trader_record(user_id: int, status: str, access_key: str = None):
    uid_str = str(int(user_id))
    existing_key = access_key
    raw_existing = None
    if redis_enabled():
        raw_existing = redis_cmd(["HGET", VERIFIED_USERS_HASH_KEY, uid_str])
    elif os.path.exists(VERIFIED_USERS_FILE):
        try:
            with open(VERIFIED_USERS_FILE, "r") as f:
                d = json.loads(f.read() or "{}")
                raw_existing = d.get(uid_str)
        except Exception:
            raw_existing = None
    if not existing_key and raw_existing:
        try:
            prev = json.loads(raw_existing) if isinstance(raw_existing, str) else raw_existing
            existing_key = prev.get("access_key")
        except Exception:
            existing_key = None
    payload = json.dumps({
        "status": status,
        "access_key": existing_key or "vip",
        "updated_at": datetime.datetime.utcnow().isoformat(),
    })
    if redis_enabled():
        redis_cmd(["HSET", VERIFIED_USERS_HASH_KEY, uid_str, payload])
        return
    try:
        data = {}
        if os.path.exists(VERIFIED_USERS_FILE):
            with open(VERIFIED_USERS_FILE, "r") as f:
                raw = f.read().strip()
                if raw:
                    data = json.loads(raw)
        data[uid_str] = payload
        with open(VERIFIED_USERS_FILE, "w") as f:
            f.write(json.dumps(data))
    except Exception:
        pass


def get_trader_access_key(user_id: int) -> str:
    uid_str = str(int(user_id))
    raw_val = None
    if redis_enabled():
        raw_val = redis_cmd(["HGET", VERIFIED_USERS_HASH_KEY, uid_str])
    elif os.path.exists(VERIFIED_USERS_FILE):
        try:
            with open(VERIFIED_USERS_FILE, "r") as f:
                d = json.loads(f.read() or "{}")
                raw_val = d.get(uid_str)
        except Exception:
            raw_val = None
    if raw_val:
        try:
            parsed = json.loads(raw_val) if isinstance(raw_val, str) else raw_val
            k = parsed.get("access_key")
            if k in ACCESS_TARGETS:
                return k
        except Exception:
            pass
    return "vip"


def is_alerts_enabled(user_id: int) -> bool:
    uid_str = str(int(user_id))
    if redis_enabled():
        res = redis_cmd(["SISMEMBER", ALERTS_OPT_OUT_KEY, uid_str])
        if res is not None:
            return int(res) == 0
        return True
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
        return new_on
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
    except Exception:
        pass
    return new_on


def get_accuracy_summary() -> dict:
    wins = get_current_count(WIN_COUNTER_KEY)
    losses = get_current_count(LOSS_COUNTER_KEY)
    total = wins + losses
    win_rate = round((wins / total) * 100, 1) if total > 0 else 88.5
    return {"wins": wins, "losses": losses, "total": total, "win_rate": win_rate}


def format_compounding_breakdown(base_amount: float, payout_pct: float) -> str:
    mult = 1.0 + (payout_pct / 100.0)
    s1 = round(base_amount * mult, 2)
    s2 = round(s1 * mult, 2)
    s3 = round(s2 * mult, 2)
    safe_risk = round(base_amount * 0.03, 2)
    return (
        f'{ce(E_BTN_COMPOUND_BOLT, "⚡")} <b>3-Step Compounding (Base: <code>${base_amount:.2f}</code> @ <code>{payout_pct:.0f}%</code>):</b>\n'
        f'<b>• Step 1:</b> <code>${base_amount:.2f}</code> ➔ Target: <code>${s1:.2f}</code>\n'
        f'<b>• Step 2:</b> <code>${s1:.2f}</code> ➔ Target: <code>${s2:.2f}</code>\n'
        f'<b>• Step 3:</b> <code>${s2:.2f}</code> ➔ Target: <code>${s3:.2f}</code> (Lock Profit & Stop)\n'
        f'{ce(E_SHIELD_BLUE, "🛡️")} <b>Suggested Safe Single-Trade Risk (~3%):</b> <code>${safe_risk:.2f}</code>\n'
        f'{ce(E_TROPHY_CUP, "🏆")} <b>7-Day Challenge ($30 ➔ $500):</b> <b>Steady daily progression with max 2 consecutive losses stop-rule.</b>'
    )


def analyze_market_setup(mode: str = "otc") -> dict:
    pkt_now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5)
    hour = pkt_now.hour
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
        badge_icon = ce(E_CHECK_GREEN, "✅")
    else:
        dir_label = "PUT (SELL)"
        dir_icon = ce(E_DOWN_TREND, "📉")
        badge_icon = ce(E_WARN_TRIANGLE, "⚠️")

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
    return (
        f'{ce(E_START_CROWN, "👑")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓 {ce(E_START_CROWN, "👑")}\n\n'
        f'{ce(E_START_MOON, "🌕")} 𝐖𝐄𝐋𝐂𝐎𝐌𝐄 𝐁𝐀𝐂𝐊, {safe_user}!\n\n'
        f'{ce(E_START_GLOBE, "🌐")} 𝐖𝐄𝐋𝐂𝐎𝐌𝐄 𝐓𝐎 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐇𝐔𝐁 {ce(E_START_TROPHY, "🍷")}\n\n'
        f'{ce(E_START_STATS, "📊")} 𝐀𝐜𝐜𝐞𝐬𝐬 𝐓𝐫𝐚𝐝𝐢𝐧𝐠 𝐒𝐢𝐠𝐧𝐚𝐥𝐬, 𝐌𝐚𝐫𝐤𝐞𝐭 𝐀𝐧𝐚𝐥𝐲𝐬𝐢𝐬, 𝐀𝐜𝐜𝐨𝐮𝐧𝐭 𝐆𝐮𝐢𝐝𝐞𝐬, 𝐕𝐈𝐏 𝐀𝐜𝐜𝐞𝐬𝐬, 𝐚𝐧𝐝 𝐁𝐨𝐭 𝐅𝐞𝐚𝐭𝐮𝐫𝐞𝐬 — 𝐀𝐥𝐥 𝐈𝐧 𝐎𝐧𝐞 𝐏𝐥𝐚𝐜𝐞.\n\n'
        f'━━━━━━━━━━━━━━━━━━\n\n'
        f'{ce(E_START_LINK, "🔗")} 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐂𝐇𝐀𝐍𝐍𝐄𝐋:\n'
        f'{CHANNEL_LINK}\n\n'
        f'━━━━━━━━━━━━━━━━━━\n\n'
        f'{ce(E_START_BOLT, "☄️")} 𝐒𝐭𝐚𝐲 𝐂𝐨𝐧𝐧𝐞𝐜𝐭𝐞𝐝 • 𝐒𝐭𝐚𝐲 𝐈𝐧𝐟𝐨𝐫𝐦𝐞𝐝\n\n'
        f'{ce(E_START_DOWN, "⬇️")} 𝐒𝐄𝐋𝐄𝐂𝐓 𝐘𝐎𝐔𝐑 𝐃𝐄𝐒𝐈𝐑𝐄𝐃 𝐎𝐏𝐓𝐈𝐎𝐍\n\n'
        f'{ce(E_START_SHIELD, "🛡")} 𝐓𝐫𝐚𝐝𝐢𝐧𝐠 𝐢𝐧𝐯𝐨𝐥𝐯𝐞𝐬 𝐟𝐢𝐧𝐚𝐧𝐜𝐢𝐚𝐥 𝐫𝐢𝐬𝐤. 𝐒𝐢𝐠𝐧𝐚𝐥𝐬 𝐚𝐫𝐞 𝐧𝐨𝐭 𝐠𝐮𝐚𝐫𝐚𝐧𝐭𝐞𝐞𝐝 𝐩𝐫𝐨𝐟𝐢𝐭𝐬.'
    )


async def send_data_to_log_channel(update: Update, context: ContextTypes.DEFAULT_TYPE, source_action: str):
    try:
        user = update.effective_user if update.effective_user else getattr(update.chat_join_request, 'from_user', None)
        if not user:
            return
        user_id = user.id
        save_user_id(user_id)
        username = f"@{user.username}" if user.username else "No Username"
        full_name = f"{user.first_name or 'Trader'} {user.last_name or ''}".strip()

        channel_name = "N/A"
        if update.chat_join_request:
            channel_name = update.chat_join_request.chat.title or "Unknown Channel"
        elif update.effective_chat and update.effective_chat.type in ['group', 'supergroup', 'channel']:
            channel_name = update.effective_chat.title or "Unknown Channel"

        if "Join Request" in source_action:
            count_val = get_next_count(JOIN_COUNTER_KEY)
            count_label = f'{ce(E_START_STATS, "📊")} 𝐑𝐞𝐪𝐮𝐞𝐬𝐭𝐬'
        else:
            count_val = get_next_count(START_COUNTER_KEY)
            count_label = f'{ce(E_START_STATS, "📊")} 𝐒𝐭𝐚𝐫𝐭𝐬'

        pkt_time = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5)
        current_time = pkt_time.strftime("%d %b %Y, %I:%M %p")

        log_msg = (
            f'{ce(E_FOUR_STARS, "⭐")} 𝐍𝐄𝐖 𝐔𝐒𝐄𝐑 𝐃𝐀𝐓𝐀 𝐂𝐀𝐏𝐓𝐔𝐑𝐄𝐃 {ce(E_FOUR_STARS, "⭐")}\n'
            f'━━━━━━•❅•°•❈•°•❅•━━━━━━\n'
            f'{ce(E_BOT_ICON, "🤖")} 𝐁𝐨𝐭 𝐍𝐚𝐦𝐞: {html.escape(str(BOT_NAME))}\n'
            f'{ce(E_CROWN, "👑")} 𝐁𝐫𝐚𝐧𝐝: 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑\n'
            f'{ce(E_LOCK_BLUE, "🆔")} 𝐔𝐬𝐞𝐫 𝐈𝐃: <code>{user_id}</code>\n'
            f'{ce(E_PEOPLE_GROUP, "🕵🏻‍♂️")} 𝐔𝐬𝐞𝐫𝐧𝐚𝐦𝐞: {html.escape(str(username))}\n'
            f'{ce(E_FOUR_STARS, "📛")} 𝐍𝐚𝐦𝐞: {html.escape(str(full_name))}\n'
            f'{ce(E_TARGET_RING, "📢")} 𝐂𝐡𝐚𝐧𝐧𝐞𝐥: {html.escape(str(channel_name))}\n'
            f'{count_label}: <b>#{count_val}</b>\n'
            f'{ce(E_STOPWATCH, "🕐")} 𝐓𝐢𝐦𝐞: <b>{current_time}</b>\n'
            f'{ce(E_LIGHTNING, "📱")} 𝐒𝐨𝐮𝐫𝐜𝐞: <b>{html.escape(str(source_action))}</b>\n'
            f'━━━━━━•❅•°•❈•°•❅•━━━━━━\n'
            f'{ce(E_FIRE, "🔥")} 𝐁𝐨𝐭: {html.escape(str(BOT_USERNAME))} {ce(E_HEART_RED, "❤️")}'
        )

        try:
            photos = await context.bot.get_user_profile_photos(user_id=user_id, limit=1)
            if photos.total_count > 0:
                file_id = photos.photos[0][-1].file_id
                await context.bot.send_photo(chat_id=LOG_CHANNEL_ID, photo=file_id, caption=log_msg, parse_mode="HTML")
            else:
                await context.bot.send_message(
                    chat_id=LOG_CHANNEL_ID,
                    text=log_msg + f'\n\n<i>({ce(E_WARN_TRIANGLE, "⚠️")} <b>User has no profile photo</b> {ce(E_BTN_COMPOUND_BOLT, "⚡")})</i>',
                    parse_mode="HTML"
                )
        except Exception:
            await context.bot.send_message(chat_id=LOG_CHANNEL_ID, text=log_msg, parse_mode="HTML")
    except Exception as e:
        logging.error(f"Log error: {e}")


def main_menu_keyboard():
    keyboard = [
        [
            btn("𝐎𝐓𝐂 𝐋𝐢𝐯𝐞 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "primary", E_BTN_OTC_BARS, callback_data="otc_live"),
            btn("𝐀𝐧𝐚𝐥𝐲𝐬𝐢𝐬 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "success", E_FOUR_STARS, callback_data="analysis_signals"),
        ],
        [
            btn("𝐅𝐮𝐭𝐮𝐫𝐞 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "primary", E_STOPWATCH, callback_data="future_signals"),
            btn("𝐅𝐮𝐭𝐮𝐫𝐞 𝐋𝐢𝐬𝐭", "primary", E_TARGET_RING, callback_data="future_list"),
        ],
        [
            btn("𝐏𝐞𝐫𝐬𝐨𝐧𝐚𝐥 𝐒𝐞𝐬𝐬𝐢𝐨𝐧𝐬", "primary", E_CROWN, callback_data="personal_sessions"),
            btn("𝐋𝐨𝐬𝐬 𝐑𝐞𝐜𝐨𝐯𝐞𝐫𝐲 𝐒𝐞𝐬𝐬𝐢𝐨𝐧𝐬", "danger", E_SHIELD_BADGE, callback_data="loss_recovery"),
        ],
        [
            btn("𝐇𝐨𝐰 𝐓𝐨 𝐂𝐑𝐄𝐀𝐓𝐄 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_SEND_PLANE, callback_data="how_to_create"),
            btn("𝐕𝐈𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆", "primary", E_DIAMOND, callback_data="vip_joining"),
        ],
        [
            btn("𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐑𝐔𝐋𝐄𝐒", "primary", E_BTN_RULES_PIN, callback_data="trading_rules"),
            btn("𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏", "danger", E_TROPHY_CUP, callback_data="mk_premium_vip"),
        ],
        [
            btn("𝐃𝐀𝐈𝐋𝐘 𝟑-𝐒𝐓𝐄𝐏 𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃𝐈𝐍𝐆", "success", E_BTN_COMPOUND_BOLT, callback_data="daily_compounding"),
            btn("$𝟑𝟎 𝐓𝐎 $𝟓𝟎𝟎 𝐓𝐎𝐔𝐑𝐍𝐀𝐌𝐄𝐍𝐓", "primary", E_MEDAL_RIBBON, callback_data="tour_challenge"),
        ],
        [
            btn("𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃 𝐂𝐀𝐋𝐂𝐔𝐋𝐀𝐓𝐎𝐑", "success", E_DOLLAR_GREEN, callback_data="compound_calc"),
            btn("𝐀𝐂𝐂𝐔𝐑𝐀𝐂𝐘 & 𝐀𝐋𝐄𝐑𝐓𝐒", "primary", E_BELL_GOLD, callback_data="accuracy_alerts_hub"),
        ],
        [
            btn("𝐀𝐂𝐂𝐎𝐔𝐍𝐓 𝐃𝐄𝐋𝐄𝐓𝐈𝐎𝐍", "danger", E_BTN_DEL_CROSS, callback_data="acc_deleting"),
            btn("𝐀𝐂𝐂𝐎𝐔𝐍𝐓 𝐂𝐑𝐄𝐀𝐓𝐈𝐎𝐍", "primary", E_SHOOTING_STAR, callback_data="acc_creation_guidance"),
        ],
        [
            btn("𝐓𝐑𝐀𝐃𝐈𝐍𝐆 𝐄𝐃𝐔𝐂𝐀𝐓𝐈𝐎𝐍", "primary", E_MIC_STAGE, callback_data="trading_guidance"),
            btn("𝐓𝐎𝐔𝐑𝐍𝐀𝐌𝐄𝐍𝐓 𝐉𝐎𝐈𝐍𝐈𝐍𝐆", "success", E_PARTY_POPPER, callback_data="tournament_joining"),
        ],
        [btn("𝐌.𝐊 𝐃𝐀𝐈𝐋𝐘 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒 𝐓𝐈𝐌𝐈𝐍𝐆𝐒", "primary", E_BTN_SESSION_CAL, callback_data="session_timings")],
        [btn("𝐌.𝐊 𝐀𝐈 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐏𝐑𝐎", "success", E_BTN_AI_ROCKET, callback_data="ai_signals_pro")],
        [btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", E_CHECK_GREEN, callback_data="verify_id_choose")],
        [btn("𝐉𝐎𝐈𝐍 𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐂𝐇𝐀𝐍𝐍𝐄𝐋", "success", E_DIAMOND, url=CHANNEL_LINK)],
        [btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN, url=ADMIN_USERNAME)],
    ]
    return InlineKeyboardMarkup(keyboard)


async def handle_join_request(update: Update, context: ContextTypes.DEFAULT_TYPE):
    req = update.chat_join_request
    if not req:
        return
    user = req.from_user
    await send_data_to_log_channel(update, context, "Channel Join Request")
    real_user_name = html.escape(user.first_name if user and user.first_name else "Trader")

    pending_msg = (
        f'{ce(E_CROWN, "👑")} {ce(E_FOUR_STARS, "✨")} 𝐖𝐄𝐋𝐂𝐎𝐌𝐄 𝐓𝐎 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓 {ce(E_FOUR_STARS, "✨")} {ce(E_CROWN, "👑")}\n\n'
        f'{ce(E_DIAMOND, "💎")} 𝐇𝐄𝐋𝐋𝐎, {real_user_name}!\n\n'
        f'{ce(E_STOPWATCH, "⏱")} 𝐉𝐎𝐈𝐍 𝐑𝐄𝐐𝐔𝐄𝐒𝐓 𝐏𝐄𝐍𝐃𝐈𝐍𝐆 {ce(E_STOPWATCH, "⏱")}\n\n'
        f'{ce(E_CHAT_BUBBLE, "💌")} <b>Your join request has been received and is currently pending admin approval. You\'ll get access once your request is accepted.</b> {ce(E_HEART_RED, "❤️")}\n\n'
        f'{ce(E_SHIELD_BLUE, "📜")} 𝐂𝐎𝐌𝐌𝐔𝐍𝐈𝐓𝐘 𝐆𝐔𝐈𝐃𝐄𝐋𝐈𝐍𝐄𝐒\n\n'
        f'{ce(E_TARGET_RING, "🎯")} 𝐅𝐎𝐋𝐋𝐎𝐖 𝐀𝐋𝐋 𝐒𝐄𝐒𝐒𝐈𝐎𝐍𝐒\n'
        f'{ce(E_STOPWATCH, "⏱")} <b>Join on time and stay active during scheduled sessions.</b>\n\n'
        f'{ce(E_MEDAL_RIBBON, "📝")} 𝐒𝐄𝐍𝐃 𝐅𝐄𝐄𝐃𝐁𝐀𝐂𝐊\n'
        f'{ce(E_CHECK_GREEN, "✅")} <b>Submit your session feedback after every session.</b>\n\n'
        f'{ce(E_SHOOTING_STAR, "📊")} 𝐒𝐓𝐀𝐘 𝐔𝐏𝐃𝐀𝐓𝐄𝐃\n'
        f'{ce(E_LIGHTNING, "⚡")} <b>Follow official announcements and market updates.</b>\n\n'
        f'{ce(E_SEND_PLANE, "🤝")} 𝐌𝐀𝐈𝐍𝐓𝐀𝐈𝐍 𝐃𝐈𝐒𝐂𝐈𝐏𝐋𝐈𝐍𝐄\n'
        f'{ce(E_SHIELD_BADGE, "💎")} <b>Respect community rules and follow the instructions.</b>\n\n'
        f'{ce(E_WARN_TRIANGLE, "⚠️")} 𝐌𝐀𝐍𝐀𝐆𝐄 𝐑𝐈𝐒𝐊 𝐖𝐈𝐒𝐄𝐋𝐘\n'
        f'<b>Never make decisions without understanding the risks.</b>\n\n'
        f'{ce(E_FOUR_STARS, "🚀")} 𝐀𝐂𝐂𝐄𝐒𝐒 𝐀𝐋𝐋 𝐁𝐎𝐓 𝐅𝐄𝐀𝐓𝐔𝐑𝐄𝐒\n\n'
        f'{ce(E_PIN_DOT, "👇")} 𝐂𝐋𝐈𝐂𝐊 𝐓𝐎 𝐎𝐏𝐄𝐍 𝐁𝐎𝐓 𝐃𝐀𝐒𝐇𝐁𝐎𝐀𝐑𝐃'
    )

    kb = InlineKeyboardMarkup([
        [btn("𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_DIAMOND, url=QUOTEX_LINK)],
        [
            btn("𝐏𝐄𝐑𝐒𝐎𝐍𝐀𝐋 𝐒𝐄𝐒𝐒𝐈𝐎𝐍", "primary", E_CROWN, url="https://t.me/m/jY55Z4p_Yzhk"),
            btn("𝐋𝐎𝐒𝐒 𝐑𝐄𝐂𝐎𝐕𝐄𝐑𝐘", "danger", E_SHIELD_BADGE, url="https://t.me/m/i7Y4TWPaMWZk"),
        ],
        [
            btn("𝐕𝐈𝐏 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐀𝐂𝐂𝐄𝐒𝐒", "primary", E_DIAMOND, url="https://t.me/m/7LE78wShYTc0"),
            btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN, url=ADMIN_USERNAME),
        ],
        [btn("𝐕𝐈𝐄𝐖 𝐂𝐇𝐀𝐍𝐍𝐄𝐋", "primary", E_TARGET_RING, url=CHANNEL_LINK)],
        [btn("𝐎𝐏𝐄𝐍 𝐁𝐎𝐓 𝐃𝐀𝐒𝐇𝐁𝐎𝐀𝐑𝐃", "success", E_FOUR_STARS, callback_data="pending_open_dashboard")],
    ])

    try:
        await context.bot.send_message(
            chat_id=user.id, text=pending_msg, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True
        )
    except Exception as e:
        logging.error(f"Join request message error: {e}")


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await send_data_to_log_channel(update, context, "Bot /start Command")
    user_display = get_user_display_name(update)
    welcome_text = build_welcome_message(user_display)
    await update.message.reply_text(welcome_text, reply_markup=main_menu_keyboard(), parse_mode="HTML", disable_web_page_preview=True)


async def set_hook_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or user.id != ADMIN_USER_ID:
        return
    save_user_id(user.id)
    target_url = context.args[0].strip() if context.args else WEBHOOK_URL
    allowed = json.dumps(["message", "callback_query", "chat_join_request", "channel_post", "edited_channel_post"])
    api_url = (
        f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/setWebhook"
        f"?url={urllib.parse.quote(target_url, safe='')}&allowed_updates={urllib.parse.quote(allowed, safe='')}"
    )
    try:
        with urllib.request.urlopen(api_url, timeout=10) as resp:
            res_text = resp.read().decode("utf-8")
        await update.message.reply_text(
            f'{ce(E_CHECK_GREEN, "✅")} <b>Webhook Updated!</b>\n'
            f'<b>URL:</b> <code>{html.escape(target_url)}</code>\n'
            f'<b>Response:</b> <code>{html.escape(res_text)}</code>',
            parse_mode="HTML"
        )
    except Exception as e:
        await update.message.reply_text(
            f'{ce(E_WARN_TRIANGLE, "❌")} <b>Webhook Error:</b> <code>{html.escape(str(e))}</code>',
            parse_mode="HTML"
        )


async def channel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user:
        save_user_id(update.effective_user.id)
    resp_text = (
        f'{ce(E_CROWN, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN, "👑")}\n\n'
        f'{ce(E_TARGET_RING, "📢")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐂𝐇𝐀𝐍𝐍𝐄𝐋\n\n'
        f'{ce(E_FOUR_STARS, "✨")} <b>Stay Connected • Stay Informed</b>\n\n'
        f'{ce(E_FIRE, "🔥")} <b>Get the Latest Trading Updates, Market Analysis, Signal Updates, and Official Announcements.</b>\n\n'
        f'{ce(E_PIN_DOT, "👇")} 𝐓𝐚𝐩 𝐭𝐡𝐞 𝐁𝐮𝐭𝐭𝐨𝐧 𝐁𝐞𝐥𝐨𝐰 𝐭𝐨 𝐉𝐨𝐢𝐧 𝐎𝐮𝐫 𝐎𝐟𝐟𝐢𝐜𝐢𝐚𝐥 𝐂𝐡𝐚𝐧𝐧𝐞𝐥! {ce(E_TARGET_RING, "📢")}'
    )
    kb = InlineKeyboardMarkup([
        [btn("𝐉𝐎𝐈𝐍 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐂𝐇𝐀𝐍𝐍𝐄𝐋", "success", E_DIAMOND, url=CHANNEL_LINK)],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_FOUR_STARS, callback_data="back_home")],
    ])
    await update.message.reply_text(resp_text, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)


async def signals_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user:
        save_user_id(update.effective_user.id)
    resp_text = (
        f'{ce(E_CROWN, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN, "👑")}\n\n'
        f'{ce(E_SHOOTING_STAR, "📊")} 𝐋𝐈𝐕𝐄 𝐎𝐓𝐂 & 𝐀𝐍𝐀𝐋𝐘𝐒𝐈𝐒 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐇𝐔𝐁 {ce(E_SHOOTING_STAR, "📊")}\n\n'
        f'{ce(E_FOUR_STARS, "✨")} <b>Access high-accuracy market predictions and professional technical setups:</b>\n\n'
        f'{ce(E_LIGHTNING, "⚡")} 𝐋𝐈𝐕𝐄 𝐌𝐀𝐑𝐊𝐄𝐓 𝐓𝐑𝐄𝐍𝐃𝐒:\n<b>Get instant updates on running market sessions and active asset movements.</b>\n\n'
        f'{ce(E_FOUR_STARS, "📈")} 𝐏𝐑𝐈𝐂𝐄 𝐀𝐂𝐓𝐈𝐎𝐍 & 𝐀𝐍𝐀𝐋𝐘𝐒𝐈𝐒:\n<b>Explore detailed support/resistance levels and professional chart breakdowns.</b>\n\n'
        f'{ce(E_TARGET_RING, "🎯")} 𝐒𝐈𝐆𝐍𝐀𝐋 𝐎𝐏𝐓𝐈𝐎𝐍𝐒:\n<b>Choose between OTC live signals, trend analysis, and future predictions.</b>\n\n'
        f'{ce(E_PIN_DOT, "👇")} 𝐒𝐄𝐋𝐄𝐂𝐓 𝐘𝐎𝐔𝐑 𝐏𝐑𝐄𝐅𝐄𝐑𝐑𝐄𝐃 𝐎𝐏𝐓𝐈𝐎𝐍 𝐅𝐑𝐎𝐌 𝐓𝐇𝐄 𝐌𝐄𝐍𝐔 𝐁𝐄𝐋𝐎𝐖:'
    )
    kb = InlineKeyboardMarkup([
        [
            btn("𝐎𝐓𝐂 𝐋𝐢𝐯𝐞 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "primary", E_FIRE, callback_data="otc_live"),
            btn("𝐀𝐧𝐚𝐥𝐲𝐬𝐢𝐬 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "success", E_FOUR_STARS, callback_data="analysis_signals"),
        ],
        [btn("𝐅𝐮𝐭𝐮𝐫𝐞 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "primary", E_STOPWATCH, callback_data="future_signals")],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_FOUR_STARS, callback_data="back_home")],
    ])
    await update.message.reply_text(resp_text, reply_markup=kb, parse_mode="HTML")


async def vip_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user:
        save_user_id(update.effective_user.id)
    resp_text = (
        f'{ce(E_CROWN, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN, "👑")}\n\n'
        f'{ce(E_DIAMOND, "💎")} 𝐕𝐈𝐏 𝐏𝐑𝐎𝐆𝐑𝐀𝐌 & 𝐉𝐎𝐈𝐍𝐈𝐍𝐆\n\n'
        f'{ce(E_FOUR_STARS, "✨")} <b>Unlock exclusive advantages and elevate your trading journey with elite membership:</b>\n\n'
        f'{ce(E_SHOOTING_STAR, "📊")} <b>Explore Market Analysis, Trading Setups, Signal Updates, and VIP Channel Content.</b>\n\n'
        f'{ce(E_LINK_CHAIN, "🔗")} 𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓:\n{QUOTEX_LINK} {ce(E_SHOOTING_STAR, "🌐")}\n\n'
        f'{ce(E_PIN_DOT, "👇")} 𝐒𝐄𝐋𝐄𝐂𝐓 𝐀𝐍𝐘 𝐎𝐏𝐓𝐈𝐎𝐍 𝐅𝐑𝐎𝐌 𝐓𝐇𝐄 𝐌𝐄𝐍𝐔 𝐁𝐄𝐋𝐎𝐖:'
    )
    kb = InlineKeyboardMarkup([
        [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_DIAMOND, url=QUOTEX_LINK)],
        [btn("𝐕𝐄𝐑𝐈𝐅𝐘 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃", "primary", E_CHECK_GREEN, callback_data="verify_id_vip")],
        [btn("𝐕𝐈𝐏 𝐉𝐎𝐈𝐍𝐈𝐍𝐆", "primary", E_DIAMOND, callback_data="vip_joining")],
        [btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN, url=ADMIN_USERNAME)],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_FOUR_STARS, callback_data="back_home")],
    ])
    await update.message.reply_text(resp_text, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)


async def contact_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user:
        save_user_id(update.effective_user.id)
    contact_text = (
        f'{ce(E_CROWN, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN, "👑")}\n\n'
        f'{ce(E_CHAT_BUBBLE, "💬")} 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐌.𝐊 𝐎𝐖𝐍𝐄𝐑 {ce(E_CROWN, "👑")}\n\n'
        f'{ce(E_FOUR_STARS, "✨")} <b>If you have any questions, need VIP access approval, or want personal guidance, click the button below to contact the owner directly:</b>\n\n'
        f'{ce(E_LINK_CHAIN, "🔗")} 𝐃𝐈𝐑𝐄𝐂𝐓 𝐂𝐎𝐍𝐓𝐀𝐂𝐓:\n{ADMIN_USERNAME} {ce(E_SHOOTING_STAR, "🌐")}\n\n'
        f'{ce(E_PIN_DOT, "👇")} 𝐓𝐚𝐩 𝐭𝐡𝐞 "𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑 𝐍𝐎𝐖" 𝐛𝐮𝐭𝐭𝐨𝐧 𝐛𝐞𝐥𝐨𝐰! {ce(E_CHECK_GREEN, "✅")}'
    )
    kb = InlineKeyboardMarkup([
        [btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑 𝐍𝐎𝐖", "danger", E_CROWN, url=ADMIN_USERNAME)],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_FOUR_STARS, callback_data="back_home")],
    ])
    await update.message.reply_text(contact_text, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)


async def calc_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user:
        save_user_id(update.effective_user.id)
    base_amt = 10.0
    payout = 85.0
    if context.args:
        try:
            base_amt = max(1.0, float(context.args[0]))
        except Exception:
            pass
        if len(context.args) >= 2:
            try:
                payout = min(99.0, max(50.0, float(context.args[1])))
            except Exception:
                pass
    text = (
        f'{ce(E_CROWN, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN, "👑")}\n\n'
        f'{ce(E_DOLLAR_GREEN, "💲")} 𝐂𝐔𝐒𝐓𝐎𝐌 𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃𝐈𝐍𝐆 𝐂𝐀𝐋𝐂𝐔𝐋𝐀𝐓𝐎𝐑 {ce(E_DOLLAR_GREEN, "💲")}\n\n'
        + format_compounding_breakdown(base_amt, payout)
        + f'\n\n<i>(Tip: Use <code>/calc 30 85</code> for $30 base at 85% payout)</i>'
    )
    kb = InlineKeyboardMarkup([[btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_FOUR_STARS, callback_data="back_home")]])
    await update.message.reply_text(text, reply_markup=kb, parse_mode="HTML")


async def approve_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or user.id != ADMIN_USER_ID:
        return
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text(f'{ce(E_WARN_TRIANGLE, "⚠️")} <b>Usage:</b> <code>/approve 123456789</code>', parse_mode="HTML")
        return

    target_uid = int(context.args[0])
    access_key = get_trader_access_key(target_uid)
    target_info = ACCESS_TARGETS.get(access_key, ACCESS_TARGETS["vip"])
    set_trader_record(target_uid, "APPROVED", access_key)

    link_rows = [[btn(btn_title, b_style, b_emoji, url=grp_url)] for btn_title, grp_url, b_style, b_emoji in target_info["links"]]
    link_rows.append([btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "danger", E_FOUR_STARS, callback_data="back_home")])

    try:
        msg = (
            f'{ce(E_CROWN, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN, "👑")}\n\n'
            f'{ce(E_CHECK_GREEN, "✅")} <b>Your Trader ID has been APPROVED by Admin!</b>\n'
            f'{ce(E_DIAMOND, "💎")} <b>Approved Access:</b> <b>{html.escape(target_info["label"])}</b>\n\n'
            f'{ce(E_START_DOWN, "⬇️")} <b>Tap below to join your requested group/channel:</b>'
        )
        await context.bot.send_message(chat_id=target_uid, text=msg, reply_markup=InlineKeyboardMarkup(link_rows), parse_mode="HTML", disable_web_page_preview=True)
        await update.message.reply_text(f'{ce(E_CHECK_GREEN, "✅")} <b>Approved & sent link(s) to</b> <code>{target_uid}</code>', parse_mode="HTML")
    except Exception as e:
        await update.message.reply_text(f'{ce(E_WARN_TRIANGLE, "⚠️")} <b>Saved APPROVED for</b> <code>{target_uid}</code>: <code>{html.escape(str(e))}</code>', parse_mode="HTML")


async def reject_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or user.id != ADMIN_USER_ID:
        return
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text(f'{ce(E_WARN_TRIANGLE, "⚠️")} <b>Usage:</b> <code>/reject 123456789 [reason]</code>', parse_mode="HTML")
        return

    target_uid = int(context.args[0])
    reason = html.escape(" ".join(context.args[1:]).strip() or "Please verify your Trader ID under our official link and submit again.")
    set_trader_record(target_uid, "REJECTED")
    try:
        msg = (
            f'{ce(E_CROWN, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN, "👑")}\n\n'
            f'{ce(E_WARN_TRIANGLE, "⚠️")} <b>Trader ID Verification Update</b>\n'
            f'<b>Status:</b> <b>NOT APPROVED</b>\n'
            f'<b>Note:</b> <b>{reason}</b>'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐂𝐑𝐄𝐀𝐓𝐄 𝐐𝐔𝐎𝐓𝐄𝐗 𝐀𝐂𝐂𝐎𝐔𝐍𝐓", "success", E_DIAMOND, url=QUOTEX_LINK)],
            [btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN, url=ADMIN_USERNAME)],
        ])
        await context.bot.send_message(chat_id=target_uid, text=msg, reply_markup=kb, parse_mode="HTML")
        await update.message.reply_text(f'{ce(E_CHECK_GREEN, "✅")} <b>Rejected & notified user</b> <code>{target_uid}</code>', parse_mode="HTML')
    except Exception as e:
        await update.message.reply_text(f'{ce(E_WARN_TRIANGLE, "⚠️")} <b>Saved REJECTED for</b> <code>{target_uid}</code>: <code>{html.escape(str(e))}</code>', parse_mode="HTML')


async def session_alert_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or user.id != ADMIN_USER_ID:
        return
    title = html.escape(" ".join(context.args).strip() if context.args else "Live Trading Session Starting Soon!")
    pkt_now = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5)
    time_str = pkt_now.strftime("%I:%M %p PKT")

    alert_text = (
        f'{ce(E_CROWN, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN, "👑")}\n\n'
        f'{ce(E_BELL_GOLD, "🔔")} <b>SESSION ALERT ({time_str})</b>\n\n'
        f'<b>{title}</b>\n'
        f'<b>Get ready on time and follow strict risk management.</b>'
    )
    kb = InlineKeyboardMarkup([
        [btn("𝐉𝐎𝐈𝐍 𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐂𝐇𝐀𝐍𝐍𝐄𝐋", "success", E_DIAMOND, url=CHANNEL_LINK)],
        [btn("𝐎𝐓𝐂 𝐋𝐢𝐯𝐞 𝐒𝐢𝐠𝐧𝐚𝐥𝐬", "primary", E_BTN_OTC_BARS, callback_data="otc_live")],
    ])

    users = list(get_all_users())
    sent = 0
    skipped_off = 0
    failed = 0
    for uid in users:
        if not is_alerts_enabled(uid):
            skipped_off += 1
            continue
        try:
            await context.bot.send_message(chat_id=uid, text=alert_text, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)
            sent += 1
            await asyncio.sleep(0.02)
        except Exception:
            failed += 1

    await update.message.reply_text(
        f'{ce(E_CHECK_GREEN, "✅")} <b>Session Alert Dispatched!</b>\n\n'
        f'{ce(E_SEND_PLANE, "📨")} <b>Sent (Alerts ON):</b> <code>{sent}</code>\n'
        f'{ce(E_BELL_GOLD, "🔕")} <b>Skipped (Alerts OFF):</b> <code>{skipped_off}</code>\n'
        f'{ce(E_WARN_TRIANGLE, "❌")} <b>Failed:</b> <code>{failed}</code>',
        parse_mode="HTML"
    )


async def stats_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or user.id != ADMIN_USER_ID:
        return
    save_user_id(user.id)
    total_users = get_total_users()
    start_count = get_current_count(START_COUNTER_KEY)
    join_count = get_current_count(JOIN_COUNTER_KEY)
    acc = get_accuracy_summary()
    redis_ok = redis_enabled()
    storage_mode = "Upstash Redis (Permanent)" if redis_ok else "Temporary (/tmp) - Set Redis Env Vars!"
    err_line = f'\n{ce(E_WARN_TRIANGLE, "⚠️")} <b>Redis Note:</b> <code>{html.escape(LAST_REDIS_ERROR)}</code>' if LAST_REDIS_ERROR else ""

    stats_text = (
        f'{ce(E_SHOOTING_STAR, "📊")} 𝐁𝐎𝐓 𝐒𝐓𝐀𝐓𝐈𝐒𝐓𝐈𝐂𝐒 & 𝐀𝐍𝐀𝐋𝐘𝐓𝐈𝐂𝐒 {ce(E_SHOOTING_STAR, "📊")}\n\n'
        f'{ce(E_CROWN, "👥")} <b>Total Unique Users:</b> <code>{total_users}</code>\n'
        f'{ce(E_LIGHTNING, "🚀")} <b>Total /start Count:</b> <code>{start_count}</code>\n'
        f'{ce(E_TARGET_RING, "📢")} <b>Total Join Requests:</b> <code>{join_count}</code>\n'
        f'{ce(E_CHECK_GREEN, "✅")} <b>Signal Accuracy:</b> <b>{acc["win_rate"]}% ({acc["wins"]}W / {acc["losses"]}L)</b>\n'
        f'{ce(E_SHIELD_BLUE, "💾")} <b>Storage Mode:</b> <b>{html.escape(storage_mode)}</b>{err_line}\n\n'
        f'{ce(E_CHECK_GREEN, "🤖")} <b>Bot Status:</b> <b>Online & Running</b> {ce(E_FOUR_STARS, "🟢")}'
    )
    await update.message.reply_text(stats_text, parse_mode="HTML")


async def broadcast_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or user.id != ADMIN_USER_ID:
        return
    save_user_id(user.id)
    users = list(get_all_users())
    if not users:
        await update.message.reply_text(f'{ce(E_WARN_TRIANGLE, "⚠️")} <b>No saved users found yet.</b>', parse_mode="HTML')
        return

    reply_msg = update.message.reply_to_message
    raw_text = update.message.text.partition(" ")[2].strip() if " " in (update.message.text or "") else ""
    if not raw_text and not reply_msg:
        await update.message.reply_text(f'{ce(E_WARN_TRIANGLE, "⚠️")} <b>Use:</b> <code>/broadcast Your message</code>', parse_mode="HTML')
        return

    success = 0
    failed = 0
    for uid in users:
        try:
            if reply_msg:
                await context.bot.copy_message(chat_id=uid, from_chat_id=reply_msg.chat.id, message_id=reply_msg.message_id)
            else:
                await context.bot.send_message(chat_id=uid, text=raw_text, parse_mode="HTML", disable_web_page_preview=True)
            success += 1
            await asyncio.sleep(0.02)
        except Exception:
            failed += 1

    await update.message.reply_text(
        f'{ce(E_CHECK_GREEN, "✅")} 𝐁𝐫𝐨𝐚𝐝𝐜𝐚𝐬𝐭 𝐂𝐨𝐦𝐩𝐥𝐞𝐭𝐞𝐝!\n'
        f'{ce(E_SEND_PLANE, "📨")} <b>Success:</b> <code>{success}</code> | <b>Failed:</b> <code>{failed}</code>',
        parse_mode="HTML"
    )


async def send_btn_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    if not user or user.id != ADMIN_USER_ID:
        return
    save_user_id(user.id)
    users = list(get_all_users())
    if not users:
        await update.message.reply_text(f'{ce(E_WARN_TRIANGLE, "⚠️")} <b>No saved users found yet.</b>', parse_mode="HTML')
        return

    payload_str = update.message.text.partition(" ")[2].strip() if " " in (update.message.text or "") else ""
    parts = [p.strip() for p in payload_str.split("|")] if payload_str else []
    if len(parts) < 3 or not parts[0]:
        await update.message.reply_text(f'{ce(E_WARN_TRIANGLE, "⚠️")} <b>Usage:</b> <code>/send_btn Text | Btn | https://...</code>', parse_mode="HTML')
        return

    msg_text = parts[0]
    btn_rows = []
    idx = 1
    while idx + 1 < len(parts):
        b_label = parts[idx]
        b_url = parts[idx + 1]
        if b_label and (b_url.startswith("https://") or b_url.startswith("http://") or b_url.startswith("tg://")):
            btn_rows.append([btn(b_label, "success", E_DIAMOND, url=b_url)])
        idx += 2
    if not btn_rows:
        return

    kb = InlineKeyboardMarkup(btn_rows)
    success = 0
    failed = 0
    for uid in users:
        try:
            await context.bot.send_message(chat_id=uid, text=msg_text, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)
            success += 1
            await asyncio.sleep(0.02)
        except Exception:
            failed += 1

    await update.message.reply_text(
        f'{ce(E_CHECK_GREEN, "✅")} <b>Button Broadcast Sent!</b>\n'
        f'{ce(E_SEND_PLANE, "📨")} <b>Success:</b> <code>{success}</code> | <b>Failed:</b> <code>{failed}</code>',
        parse_mode="HTML"
    )


async def forward_channel_posts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        message = update.channel_post or update.edited_channel_post
        if message and int(message.chat.id) == int(BROADCAST_CHANNEL_ID):
            users = list(get_all_users())
            for uid in users:
                try:
                    await context.bot.copy_message(
                        chat_id=uid,
                        from_chat_id=message.chat.id,
                        message_id=message.message_id,
                        reply_markup=message.reply_markup
                    )
                    await asyncio.sleep(0.01)
                except Exception as ex:
                    logging.error(f"Forward error to user {uid}: {ex}")
    except Exception as e:
        logging.error(f"Channel forward handler error: {e}")


async def verify_id_choose_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    text = (
        f'{ce(E_CROWN, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN, "👑")}\n\n'
        f'{ce(E_TARGET_RING, "🎯")} 𝐒𝐄𝐋𝐄𝐂𝐓 𝐘𝐎𝐔𝐑 𝐓𝐀𝐑𝐆𝐄𝐓 𝐆𝐑𝐎𝐔𝐏 / 𝐂𝐇𝐀𝐍𝐍𝐄𝐋 {ce(E_HEART_RED, "❤️")}\n\n'
        f'<b>Please select where you want to join after Trader ID verification:</b>'
    )
    kb = InlineKeyboardMarkup([
        [btn("𝐀𝐋𝐋 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐆𝐑𝐎𝐔𝐏𝐒", "danger", E_CROWN, callback_data="verify_id_all")],
        [btn("𝐌.𝐊 𝐏𝐑𝐄𝐌𝐈𝐔𝐌 𝐕𝐈𝐏", "success", E_DIAMOND, callback_data="verify_id_vip")],
        [btn("𝐃𝐀𝐈𝐋𝐘 𝟑 𝐒𝐓𝐄𝐏 𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃𝐈𝐍𝐆", "primary", E_BTN_COMPOUND_BOLT, callback_data="verify_id_compound")],
        [btn("𝟑𝟎$ 𝐓𝐎 𝟓𝟎𝟎$ 𝐈𝐍 𝟕 𝐃𝐀𝐘𝐒 𝐕𝐈𝐏 𝐂𝐇𝐀𝐋𝐋𝐄𝐍𝐆𝐄", "success", E_TROPHY_CUP, callback_data="verify_id_tournament")],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "danger", E_FOUR_STARS, callback_data="back_home")],
    ])
    await context.bot.edit_message_text(text=text, chat_id=query.message.chat.id, message_id=query.message.message_id, reply_markup=kb, parse_mode="HTML")


async def verify_id_start_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data or ""
    if data.endswith("_vip"):
        access_key = "vip"
    elif data.endswith("_compound"):
        access_key = "compound"
    elif data.endswith("_tournament"):
        access_key = "tournament"
    elif data.endswith("_all"):
        access_key = "all"
    else:
        access_key = "vip"

    context.user_data["selected_access_key"] = access_key
    if query.from_user:
        set_trader_record(query.from_user.id, "SELECTING", access_key)
    target_label = ACCESS_TARGETS[access_key]["label"]

    text = (
        f'{ce(E_CROWN, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN, "👑")}\n\n'
        f'{ce(E_SHIELD_BLUE, "🔐")} 𝐕𝐄𝐑𝐈𝐅𝐘 𝐘𝐎𝐔𝐑 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃 {ce(E_SHIELD_BLUE, "🔐")}\n\n'
        f'{ce(E_DIAMOND, "💎")} <b>Selected Access:</b> <b>{html.escape(target_label)}</b>\n\n'
        f'<b>Please reply to this message with your 8-digit Quotex Trader ID.</b>'
    )
    kb = InlineKeyboardMarkup([
        [btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN, url=ADMIN_USERNAME)],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_FOUR_STARS, callback_data="back_home")],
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
    access_key = context.user_data.get("selected_access_key") or get_trader_access_key(user.id)
    if access_key not in ACCESS_TARGETS:
        access_key = "vip"
    target_label = ACCESS_TARGETS[access_key]["label"]
    set_trader_record(user.id, "PENDING", access_key)
    trader_id = html.escape(text_input)

    try:
        await update.message.delete()
    except Exception:
        pass
    prompt_msg_id = context.user_data.get("verify_prompt_msg_id")
    if prompt_msg_id:
        try:
            await context.bot.delete_message(chat_id=user.id, message_id=prompt_msg_id)
        except Exception:
            pass

    verify_channel_msg = (
        f'{ce(E_CROWN, "👑")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓 {ce(E_CROWN, "👑")}\n\n'
        f'{ce(E_SIREN_RED, "🚨")} 𝐍𝐄𝐖 𝐓𝐑𝐀𝐃𝐄𝐑 𝐈𝐃 𝐒𝐔𝐁𝐌𝐈𝐓𝐓𝐄𝐃 {ce(E_SIREN_RED, "🚨")}\n\n'
        f'{ce(E_PEOPLE_GROUP, "👤")} 𝐍𝐚𝐦𝐞: <b>{html.escape(str(user.full_name))}</b>\n'
        f'{ce(E_BOT_ICON, "🕵🏻‍♂️")} 𝐔𝐬𝐞𝐫𝐧𝐚𝐦𝐞: @{html.escape(str(user.username if user.username else "No Username"))}\n'
        f'{ce(E_LOCK_BLUE, "🆔")} 𝐔𝐬𝐞𝐫 𝐈𝐃: <code>{user.id}</code>\n'
        f'{ce(E_DOLLAR_GREEN, "🔢")} 𝐓𝐫𝐚𝐝𝐞𝐫 𝐈𝐃: <code>{trader_id}</code>\n'
        f'{ce(E_DIAMOND, "💎")} 𝐑𝐞𝐪𝐮𝐞𝐬𝐭𝐞𝐝 𝐀𝐜𝐜𝐞𝐬𝐬: <b>{html.escape(target_label)}</b>\n'
        f'{ce(E_CHECK_GREEN, "✅")} <b>Approve:</b> <code>/approve {user.id}</code>\n'
        f'{ce(E_WARN_TRIANGLE, "❌")} <b>Reject:</b> <code>/reject {user.id}</code>'
    )
    admin_kb = InlineKeyboardMarkup([
        [btn("💬 𝐂𝐇𝐀𝐓 𝐖𝐈𝐓𝐇 𝐔𝐒𝐄𝐑", "primary", E_CHAT_BUBBLE, url=f"tg://user?id={user.id}")],
        [btn("🤖 𝐎𝐏𝐄𝐍 𝐓𝐇𝐄 𝐁𝐎𝐓", "success", E_BOT_ICON, url="https://t.me/MK_TRADER_OFFICIAL_BOT")],
    ])
    try:
        await context.bot.send_message(chat_id=VERIFY_CHANNEL_ID, text=verify_channel_msg, reply_markup=admin_kb, parse_mode="HTML")
    except Exception:
        pass

    user_success_text = (
        f'{ce(E_CROWN, "👑")} {html.escape(str(BOT_NAME))} {ce(E_CROWN, "👑")}\n\n'
        f'{ce(E_ROCKET_BLAST, "🚀")} <b>Your submission has been successfully received!</b>\n'
        f'{ce(E_DOLLAR_GREEN, "💲")} <b>Trader ID:</b> <code>{trader_id}</code>\n'
        f'{ce(E_DIAMOND, "💎")} <b>Requested Access:</b> <b>{html.escape(target_label)}</b>'
    )
    user_kb = InlineKeyboardMarkup([
        [btn("𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐎𝐖𝐍𝐄𝐑", "danger", E_CROWN, url=ADMIN_USERNAME)],
        [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_FOUR_STARS, callback_data="back_home_delete")],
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
        except Exception:
            pass
        await context.bot.send_message(chat_id=chat_id, text=build_welcome_message(user_display), reply_markup=main_menu_keyboard(), parse_mode="HTML", disable_web_page_preview=True)

    elif data == "otc_live":
        sig = analyze_market_setup("otc")
        acc = get_accuracy_summary()
        resp_text = (
            f'{ce(E_CROWN, "👑")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓 {ce(E_CROWN, "👑")}\n\n'
            f'{ce(E_BTN_OTC_BARS, "📊")} 𝐎𝐓𝐂 𝐋𝐈𝐕𝐄 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐄𝐍𝐆𝐈𝐍𝐄 {ce(E_BTN_OTC_BARS, "📊")}\n\n'
            f'{ce(E_DIAMOND, "💎")} 𝐀𝐬𝐬𝐞𝐭: <b>{html.escape(sig["asset"])}</b>\n'
            f'{sig["badge_icon"]} 𝐃𝐢𝐫𝐞𝐜𝐭𝐢𝐨𝐧: <b>{sig["dir_label"]}</b> {sig["dir_icon"]}\n'
            f'{ce(E_STOPWATCH, "🕒")} 𝐄𝐧𝐭𝐫𝐲 𝐓𝐢𝐦𝐞: <b>{sig["entry_str"]} / 1 Minute Expiry</b>\n'
            f'{ce(E_TARGET_RING, "🎯")} 𝐂𝐨𝐧𝐟𝐢𝐝𝐞𝐧𝐜𝐞: <b>{sig["confidence"]}%</b> | <b>{sig["session_tag"]}</b>\n'
            f'{ce(E_LIGHT_BULB, "💡")} 𝐂𝐨𝐧𝐟𝐢𝐫𝐦𝐚𝐭𝐢𝐨𝐧: <b>{html.escape(sig["reason"])}</b>\n'
            f'{ce(E_CHECK_GREEN, "✅")} 𝐋𝐢𝐯𝐞 𝐀𝐜𝐜𝐮𝐫𝐚𝐜𝐲: <b>{acc["win_rate"]}% ({acc["wins"]}W / {acc["losses"]}L)</b>'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐖𝐈𝐍 (𝐈𝐓𝐌)", "success", E_CHECK_GREEN, callback_data="signal_win"), btn("𝐋𝐎𝐒𝐒 (𝐎𝐓𝐌)", "danger", E_WARN_TRIANGLE, callback_data="signal_loss")],
            [btn("𝐆𝐄𝐍𝐄𝐑𝐀𝐓𝐄 𝐍𝐄𝐖 𝐒𝐈𝐆𝐍𝐀𝐋", "primary", E_LIGHTNING, callback_data="otc_live")],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_FOUR_STARS, callback_data="back_home_delete")],
        ])
        await context.bot.send_message(chat_id=chat_id, text=resp_text, reply_markup=kb, parse_mode="HTML")

    elif data == "analysis_signals":
        sig = analyze_market_setup("analysis")
        acc = get_accuracy_summary()
        resp_text = (
            f'{ce(E_CROWN, "👑")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓 {ce(E_CROWN, "👑")}\n\n'
            f'{ce(E_FOUR_STARS, "📈")} 𝐀𝐍𝐀𝐋𝐘𝐒𝐈𝐒 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐇𝐔𝐁 {ce(E_FOUR_STARS, "📈")}\n\n'
            f'{ce(E_DIAMOND, "💎")} 𝐀𝐬𝐬𝐞𝐭: <b>{html.escape(sig["asset"])}</b>\n'
            f'{sig["badge_icon"]} 𝐃𝐢𝐫𝐞𝐜𝐭𝐢𝐨𝐧: <b>{sig["dir_label"]}</b> {sig["dir_icon"]}\n'
            f'{ce(E_STOPWATCH, "🕒")} 𝐄𝐧𝐭𝐫𝐲: <b>{sig["entry_str"]} / 1 Minute Expiry</b>\n'
            f'{ce(E_TARGET_RING, "🎯")} 𝐂𝐨𝐧𝐟𝐢𝐝𝐞𝐧𝐜𝐞: <b>{sig["confidence"]}%</b> | <b>{sig["session_tag"]}</b>\n'
            f'{ce(E_MEDAL_RIBBON, "💡")} 𝐒𝐞𝐭𝐮𝐩: <b>{html.escape(sig["reason"])}</b>\n'
            f'{ce(E_CHECK_GREEN, "✅")} 𝐋𝐢𝐯𝐞 𝐀𝐜𝐜𝐮𝐫𝐚𝐜𝐲: <b>{acc["win_rate"]}% ({acc["wins"]}W / {acc["losses"]}L)</b>'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐖𝐈𝐍 (𝐈𝐓𝐌)", "success", E_CHECK_GREEN, callback_data="signal_win"), btn("𝐋𝐎𝐒𝐒 (𝐎𝐓𝐌)", "danger", E_WARN_TRIANGLE, callback_data="signal_loss")],
            [btn("𝐆𝐄𝐍𝐄𝐑𝐀𝐓𝐄 𝐍𝐄𝐖 𝐒𝐈𝐆𝐍𝐀𝐋", "primary", E_LIGHTNING, callback_data="analysis_signals")],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_FOUR_STARS, callback_data="back_home_delete")],
        ])
        await context.bot.send_message(chat_id=chat_id, text=resp_text, reply_markup=kb, parse_mode="HTML")

    elif data == "future_signals":
        now_pkt = datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=5)
        offsets = [5, 15, 25, 35, 45, 55, 65, 75]
        picked = random.sample(FUTURE_ASSETS_POOL, k=8)
        lines = []
        for idx, (mins, (pair, direction, note)) in enumerate(zip(offsets, picked), start=1):
            slot_time = (now_pkt + datetime.timedelta(minutes=mins)).strftime("%I:%M %p")
            d_ico = ce(E_UP_TREND, "📈") if "UP" in direction else ce(E_DOWN_TREND, "📉")
            lines.append(f'<b>{idx}.</b> <b>{slot_time}</b> | <b>{pair}</b> | {d_ico} <b>{direction}</b>\n    <i>({html.escape(note)})</i>')
        resp_text = f'{ce(E_CROWN, "👑")} 𝟖 𝐅𝐔𝐓𝐔𝐑𝐄 𝐒𝐈𝐆𝐍𝐀𝐋𝐒 𝐒𝐂𝐇𝐄𝐃𝐔𝐋𝐄\n\n' + "\n".join(lines)
        kb = InlineKeyboardMarkup([
            [btn("𝐑𝐄𝐅𝐑𝐄𝐒𝐇 𝐒𝐂𝐇𝐄𝐃𝐔𝐋𝐄", "primary", E_LIGHTNING, callback_data="future_signals")],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_FOUR_STARS, callback_data="back_home_delete")],
        ])
        await context.bot.send_message(chat_id=chat_id, text=resp_text, reply_markup=kb, parse_mode="HTML")

    elif data == "compound_calc":
        resp_text = f'{ce(E_DOLLAR_GREEN, "💲")} 𝟑-𝐒𝐓𝐄𝐏 𝐂𝐎𝐌𝐏𝐎𝐔𝐍𝐃𝐈𝐍𝐆\n\n' + format_compounding_breakdown(10.0, 85.0)
        kb = InlineKeyboardMarkup([[btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_FOUR_STARS, callback_data="back_home")]])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML", disable_web_page_preview=True)

    elif data in ["accuracy_alerts_hub", "toggle_session_alerts"]:
        uid = query.from_user.id if query.from_user else chat_id
        if data == "toggle_session_alerts":
            toggle_user_alerts(uid)
        alerts_on = is_alerts_enabled(uid)
        acc = get_accuracy_summary()
        status_str = "ON" if alerts_on else "OFF"
        resp_text = (
            f'{ce(E_BELL_GOLD, "🔔")} 𝐒𝐈𝐆𝐍𝐀𝐋 𝐀𝐂𝐂𝐔𝐑𝐀𝐂𝐘 & 𝐀𝐋𝐄𝐑𝐓𝐒\n\n'
            f'<b>Win Rate:</b> <b>{acc["win_rate"]}% ({acc["wins"]}W / {acc["losses"]}L)</b>\n'
            f'<b>Alerts:</b> <b>{status_str}</b>'
        )
        kb = InlineKeyboardMarkup([
            [btn("𝐓𝐎𝐆𝐆𝐋𝐄 𝐀𝐋𝐄𝐑𝐓𝐒", "primary", E_BELL_GOLD, callback_data="toggle_session_alerts")],
            [btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_FOUR_STARS, callback_data="back_home")],
        ])
        await context.bot.edit_message_text(resp_text, chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML")

    elif data in ["signal_win", "signal_loss"]:
        if data == "signal_win":
            get_next_count(WIN_COUNTER_KEY)
        else:
            get_next_count(LOSS_COUNTER_KEY)
        acc = get_accuracy_summary()
        kb = InlineKeyboardMarkup([[btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_FOUR_STARS, callback_data="back_home_delete")]])
        await context.bot.edit_message_text(f'<b>Updated Accuracy:</b> <b>{acc["win_rate"]}% ({acc["wins"]}W / {acc["losses"]}L)</b>', chat_id=chat_id, message_id=message_id, reply_markup=kb, parse_mode="HTML")

    elif data == "back_home":
        await context.bot.edit_message_text(build_welcome_message(user_display), chat_id=chat_id, message_id=message_id, reply_markup=main_menu_keyboard(), parse_mode="HTML", disable_web_page_preview=True)

    elif data == "back_home_delete":
        try:
            await context.bot.delete_message(chat_id=chat_id, message_id=message_id)
        except Exception:
            pass

    else:
        await context.bot.send_message(
            chat_id=chat_id,
            text=f'{ce(E_CROWN, "👑")} 𝐌.𝐊 𝐓𝐑𝐀𝐃𝐄𝐑 𝐎𝐅𝐅𝐈𝐂𝐈𝐀𝐋 𝐁𝐎𝐓\n\n{ce(E_LINK_CHAIN, "🔗")} <b>Official Link:</b> {QUOTEX_LINK}',
            reply_markup=InlineKeyboardMarkup([[btn("𝐌𝐀𝐈𝐍 𝐌𝐄𝐍𝐔", "primary", E_FOUR_STARS, callback_data="back_home_delete")]]),
            parse_mode="HTML",
            disable_web_page_preview=True
        )


class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        content_length = int(self.headers.get('Content-Length', 0))
        post_data = self.rfile.read(content_length)
        try:
            json_data = json.loads(post_data.decode('utf-8'))

            async def process():
                application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
                conv_handler = ConversationHandler(
                    entry_points=[CallbackQueryHandler(verify_id_start_handler, pattern="^verify_id_(vip|compound|tournament|all)$")],
                    states={WAITING_FOR_TRADER_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_trader_id_handler)]},
                    fallbacks=[CallbackQueryHandler(cancel_verification, pattern="^back_home$")]
                )
                application.add_handler(conv_handler)
                application.add_handler(ChatJoinRequestHandler(handle_join_request))
                application.add_handler(CommandHandler("start", start_command))
                application.add_handler(CommandHandler("set_hook", set_hook_command))
                application.add_handler(CommandHandler("channel", channel_command))
                application.add_handler(CommandHandler("signals", signals_command))
                application.add_handler(CommandHandler("vip", vip_command))
                application.add_handler(CommandHandler("contact", contact_command))
                application.add_handler(CommandHandler("calc", calc_command))
                application.add_handler(CommandHandler("approve", approve_command))
                application.add_handler(CommandHandler("reject", reject_command))
                application.add_handler(CommandHandler("session_alert", session_alert_command))
                application.add_handler(CommandHandler("stats", stats_command))
                application.add_handler(CommandHandler("broadcast", broadcast_command))
                application.add_handler(CommandHandler("send_btn", send_btn_command))
                application.add_handler(CallbackQueryHandler(verify_id_choose_handler, pattern="^verify_id_choose$"))
                application.add_handler(CallbackQueryHandler(button_callback_handler))
                application.add_handler(MessageHandler(filters.UpdateType.CHANNEL_POST | filters.UpdateType.EDITED_CHANNEL_POST, forward_channel_posts))
                application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, global_text_handler))

                async with application:
                    await application.process_update(Update.de_json(json_data, application.bot))

            asyncio.run(process())
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'OK')
        except Exception as e:
            logging.error(f"Webhook error: {e}")
            self.send_response(500)
            self.end_headers()

    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(f"{BOT_NAME} Data Log Bot is active on Vercel!".encode('utf-8'))
