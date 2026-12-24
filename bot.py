import logging
import os
import random
import re

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

TOKEN = os.getenv("TELEGRAM_BOT_TOKEN") or os.getenv("TOKEN")

DEFAULT_INTERVAL = 300
MIN_INTERVAL = 30
MAX_INTERVAL = 3600

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)
log = logging.getLogger(__name__)


# =========================
# Romantic messages
# =========================

PERSIAN_MESSAGES = [
    "علی جان، قربون اون چشم‌های قشنگت برم. 😍🥹❤️",
    "الهی فدای خنده‌های شیرینت بشم علی. 🥰😘💗",
    "علی خوشگلم، دلم یه بغل محکم ازت می‌خواد. 🫂💕",
    "قربون صدات برم که دلم براش ضعف می‌ره. 🥹💓🎀",
    "علی جان، کاش الان می‌تونستم ببوسمت. 😘💋❤️",
    "فدات بشم که این‌قدر تو دل برویی. 😍🌹💕",
    "علی قشنگم، یه عالمه بوس طلبت دارم. 💋💋🥰",
    "الهی قربون اون صورت ماهت برم. 🥹🌙❤️",
    "علی، دلم برای خود خودت تنگ شده. 🥺💗🫂",
    "قربون اون لبخندت برم که قند تو دلم آب می‌کنه. 😍🍯💕",
    "علی جان، تو خوشگل‌ترین بهونه‌ی لبخند منی. 🥰🌷❤️",
    "فدای اون نگاه نازت بشم. 🥹😍💞",
    "علی عزیز دلم، کاش الان بغلم بودی. 🫂💗😘",
    "الهی من فدای مهربونی‌هات بشم. 🥰🧸💕",
    "علی جان، دلم می‌خواد هزار بار ببوسمت. 😘💋💋",
    "قربون اون شیطنت‌های بامزه‌ات برم. 🤭😍💗",
    "علی خوش‌قلبم، چقدر دوست‌داشتنی‌ای تو. 🥹❤️🌹",
    "فدات شم که انقدر نازی. 😚💕🎀",
    "علی، یه بوس از اون لپ‌های خوشگلت می‌خوام. 😘💋🥰",
    "الهی قربونت برم که این‌قدر عزیزی. 🥹💓🫂",
    "علی جان، دلم برای بغل کردنت پر می‌کشه. 🫂🥺❤️",
    "قربون اون خنده‌ی از ته دلت بشم. 😍😂💕",
    "فدای موهای قشنگت بشم علی. 🥰💗✨",
    "علی خوشگلم، تو خودِ قشنگی‌ای. 😍🌷💞",
    "الهی من قربون اون دل مهربونت برم. 🥹❤️🧸",
    "علی جان، یه عالمه بوس ریز و درشت برات. 😘💋🌸",
    "قربون اون ناز کردنت برم. 🤭🥰💕",
    "علی، دلم می‌خواد فقط نگات کنم و لبخند بزنم. 😍🥹💗",
    "فدای اون صدای دوست‌داشتنی‌ات بشم. 🥺🎀❤️",
    "علی جان، تو شیرین‌ترین آدم دنیای منی. 🥰🍓💞",
    "الهی قربون اون لپ‌های نازت برم. 😚💋🌷",
    "علی عزیزم، کاش فاصله‌مون فقط یه قدم بود. 🥺🫂💗",
    "فدات بشم که با بودنت دلم قنج می‌ره. 😍💓✨",
    "علی جان، یه بغل گرم و هزار تا بوس تقدیمت. 🫂😘💋",
    "قربون اون چشمات که آدم توشون گم می‌شه. 😍👀❤️",
    "علی خوشگلم، دلم برات یه ذره شده. 🥺💗🧸",
    "الهی بمیرم برات، چقدر نازی تو. 🥹😘💕",
    "فدای اون لبخند دلبرانه‌ات بشم. 😍🌹💋",
    "علی جان، تو رو باید هی بوسید و قربون‌صدقه‌ات رفت. 😘💋🥰",
    "قربون اون اخم‌های بانمکت برم. 🤭💗😍",
    "علی، دلم یه عالمه ناز کردنت رو می‌خواد. 🥺💕🫂",
    "الهی فدای تک‌تک تار موهات بشم. 😚❤️✨",
    "علی قشنگم، تو دلبرترین آدم منی. 😍🌷💞",
    "قربون اون دستای قشنگت برم. 🥹🤲💗",
    "فدات شم که این‌قدر شیرین و خواستنی‌ای. 🥰🍯😘",
    "علی جان، دلم می‌خواد محکم بچسبمت به خودم. 🫂💓🥺",
    "الهی قربون اون خنده‌های بی‌هوا برم. 😂😍💗",
    "علی خوش‌تیپ من، چقدر بهت میاد قشنگ باشی. 😎😍❤️",
    "فدای اون نگاه پر از نازت بشم. 🥹👀💕",
    "علی جان، یه بوس روی پیشونیت، یکی هم روی لپت. 😘💋🌸",
    "قربونت برم که اسمتم قشنگه. 🥰💗🎀",
    "علی عزیز دلم، دلم برای صدات ضعف رفته. 🥺💓😘",
    "الهی فدای اون قلب قشنگت بشم. ❤️🧸🥹",
    "علی، کاش الان کنار هم بودیم و بغلت می‌کردم. 🫂💕🥺",
    "قربون اون ناز و اداهای دوست‌داشتنی‌ات برم. 🤭💗😘",
    "فدای خنده‌هات که از هر آهنگی قشنگ‌ترن. 🥰🎶❤️",
    "علی جان، تو خودِ قند و عسلی. 🍯😍💋",
    "الهی قربون اون صورت دوست‌داشتنی‌ات برم. 🥹🌷💕",
    "علی خوشگلم، یه عالمه دلم برات تنگ شده. 🥺💗🫂",
    "فدات بشم که انقدر به دلم می‌شینی. 😍❤️✨",
    "قربون اون چشم‌های شیطونت برم علی. 🤭👀💞",
    "علی جان، دلم می‌خواد لپت رو بکشم و ببوسمت. 😚💋🥰",
    "الهی قربونت برم، دلبر نازنین من. 🥹🌹❤️",
    "فدای اون صدای آرومت بشم. 🥺🎀💗",
    "علی، تو قشنگ‌ترین فکر هر لحظه‌ی منی. 😍💭💕",
    "قربون اون لب‌های خندونت برم. 😘💋❤️",
    "علی جان، دلم یه شب طولانی کنار تو می‌خواد. 🌙🫂💗",
    "الهی فدای ناز نگاهت بشم. 🥹😍💞",
    "فدات بشم، خوشگل‌ترین پسر دنیا. 😍🌷😘",
    "علی عزیزم، کاش می‌شد همین الان دستاتو بگیرم. 🤝🥺❤️",
    "قربون اون خنده‌های شیرین و دلبرانه‌ات برم. 🥰😂💗",
    "علی جان، تو رو باید توی بغل نگه داشت و هی بوسید. 🫂💋💕",
    "الهی قربون اون دلبر بودنت برم. 😍🥹🌹",
    "فدای اون قیافه‌ی بانمکت بشم علی. 🤭😘💞",
    "علی خوشگلم، یه بوس محکم مهمون منی. 💋💋❤️",
    "قربون ناز صدات برم. 🥺🎀💕",
    "علی جان، دلم برای دیدنت پر می‌زنه. 🥹🫂💗",
    "الهی من فدای اون لبخندت بشم. 😍❤️🌷",
    "علی، تو از اون خوشگلایی که آدم دلش نمیاد چشم برداره. 👀😍💋",
    "قربون اون مهربونی و نازنین بودنت برم. 🥰🧸💞",
    "علی جان، بیا که دلم یه بغل حسابی می‌خواد. 🫂🥺❤️",
    "فدات بشم که حتی اسمت هم لبخند میاره. 😚💗✨",
    "الهی قربون اون چشم‌های قشنگ و دوست‌داشتنی‌ات برم. 🥹😍💓",
    "علی، دلم می‌خواد موهات رو نوازش کنم. 🫶💗😘",
    "قربون اون خنده‌ی قشنگت که دلم رو می‌بره. 😍😂❤️",
    "علی جان، تو عزیزترین دلبر منی. 🥰🌹💕",
    "فدای اون لپ‌های تپل و نازت بشم. 😚🧸💋",
    "الهی قربونت برم، چقدر شیرینی تو. 🍓🥹💗",
    "علی خوشگلم، یه دنیا بوس برای تو. 💋💋🌷",
    "قربون اون نگاهت برم که دلم رو می‌لرزونه. 😍🥺❤️",
    "علی جان، دلم می‌خواد زمان کنار تو وایسه. 🫂⏳💕",
    "فدات بشم که این‌قدر دلنشینی. 🥰💗😘",
    "الهی قربون اون خنده‌های قشنگت برم. 😂💋❤️",
    "علی، تو همون کسی هستی که دلم می‌خواد هی نازش کنم. 🥹🧸💕",
    "قربونت برم، خوشگل‌ترین اتفاق قلب من. 😍💓🌹",
    "علی جان، یه بغل و هزار تا بوس کمترین چیزیه که ازت می‌خوام. 🫂😘💋",
    "فدای اون صورت ماهت بشم، علی جان. 🌙🥹❤️",
    "الهی قربونت برم، دلم برات ضعف می‌ره. 🥺💗😘",
    "علی عزیزم، کاش الان سرم روی شونه‌ات بود. 🫂💕🌙",
    "قربون اون همه قشنگی و ناز بودنت برم. 😍🌷💞",
    "علی جان، دوست دارم تا دلم می‌خواد ببوسمت. 😘💋❤️",
]

ENGLISH_MESSAGES = [
    "Ali, I wish I could kiss your cute face right now. 😍🥹❤️",
    "My sweet Ali, you deserve a million kisses. 😘💋💕",
    "Ali, I miss your hugs more than words can say. 🫂🥺💗",
    "Oh Ali, you are ridiculously adorable. 🥰🧸💞",
    "My handsome Ali, sending you the biggest hug. 🫂❤️😘",
    "Ali, I could spend hours just looking into your eyes. 😍👀💕",
    "Sweet Ali, I wish you were here in my arms. 🥺🫂💗",
    "Ali, you make my heart melt every single time. 🥹💓✨",
    "I would cover your cute cheeks with kisses, Ali. 😘💋🥰",
    "My lovely Ali, you are such a sweetheart. 🍯💕🌷",
    "Ali, I miss that beautiful smile of yours. 🥺😍❤️",
    "Baby Ali, you are my favorite person to adore. 🧸💗😘",
    "Ali, can I steal a thousand kisses from you? 💋💋🥰",
    "My dear Ali, you are sweeter than honey. 🍯😍💕",
    "Ali, I wish I could hold your hand right now. 🫶🥺❤️",
    "You are so precious to me, Ali. 🥹💎💗",
    "Ali, I want to hug you and never let go. 🫂💕😘",
    "My gorgeous Ali, you make my heart skip a beat. 😍💓🌹",
    "Ali, sending kisses to your lovely face. 😘💋🌸",
    "I just want to cuddle with you, Ali. 🧸🫂💗",
    "Ali, your smile is my favorite view. 😍🌷❤️",
    "My cutie Ali, I wish I could pinch your cheeks. 🤭😘💕",
    "Ali, I am sending you endless love and kisses. 💋💋❤️",
    "You are my sweetest thought, Ali. 🥹💭💞",
    "Ali, I wish I could fall asleep in your arms. 🌙🫂💗",
    "My beautiful Ali, I adore every little thing about you. 🥰🌹💕",
    "Ali, your eyes are dangerously charming. 😍👀❤️",
    "I miss you, my lovely Ali. Come here for a hug. 🥺🫂😘",
    "Ali, you are the cutest reason for my smile. 🥰💗✨",
    "My sweet boy Ali, you deserve all the kisses. 😚💋💞",
    "Ali, I wish I could kiss your forehead. 😘🌸❤️",
    "You are my favorite kind of beautiful, Ali. 😍🌷💕",
    "Ali, I want to spoil you with hugs and kisses. 🫂💋🥰",
    "My darling Ali, you are so incredibly lovable. 🥹💗🌹",
    "Ali, I could listen to your voice all day. 🥺🎧💕",
    "I wish I could cuddle you right now, Ali. 🧸🫂😘",
    "Ali, you are a whole heart full of sweetness. ❤️🍯🥰",
    "My handsome boy, I am sending you a kiss. 😘💋💗",
    "Ali, I want to hold your face and kiss your cheeks. 🥹💋💕",
    "You are too cute for my heart, Ali. 😍🫶❤️",
    "Ali, I wish I could be next to you tonight. 🌙🥺🫂",
    "My precious Ali, I miss you so much. 🥹💗😘",
    "Ali, your laugh is sweeter than any melody. 😂🎶💕",
    "I would choose your hug over a thousand things, Ali. 🫂❤️🥰",
    "My lovely Ali, you make affection feel effortless. 💞🌷😘",
    "Ali, I want to shower you with kisses. 💋💋💋",
    "You are my favorite person to miss, Ali. 🥺💗🧸",
    "Ali, I wish I could rest my head on your shoulder. 🫂💕🌙",
    "My sweet handsome Ali, I adore you. 😍🥹❤️",
    "Ali, one hug from you would make my whole day. 🫂💓😘",
    "I want to kiss your nose, your cheeks, and your forehead, Ali. 😚💋🥰",
    "Ali, you are the definition of adorable. 🧸😍💕",
    "My darling, I wish I could hold you close, Ali. 🫂💗❤️",
    "Ali, I miss your face and your lovely smile. 🥺😍😘",
    "You have the sweetest place in my heart, Ali. 💗🌹🥹",
    "Ali, I could never get tired of your kisses. 💋😘💕",
    "My cutie, come here and let me hug you, Ali. 🫂🥰💗",
    "Ali, you are so handsome it should be illegal. 😎😍❤️",
    "I wish I could steal a kiss from you, Ali. 😘💋🤭",
    "My sweet Ali, you make me want to smile for no reason. 🥰💞🌷",
    "Ali, I am completely fond of your adorable self. 🥹🧸💕",
    "I want to wrap my arms around you, Ali. 🫂💗😘",
    "My lovely boy, you are so easy to adore, Ali. 😍🌹❤️",
    "Ali, I wish I could play with your hair right now. 🫶🥺💞",
    "Your cheeks need a thousand kisses, Ali. 😚💋💋",
    "Ali, you are my favorite daydream. 💭😍💕",
    "My sweetheart Ali, I am sending you a warm hug. 🫂❤️🌷",
    "Ali, I wish I could whisper how much I adore you. 🥹💗😘",
    "You are so dear to me, my sweet Ali. 💞🧸❤️",
    "Ali, I want to cuddle you until we fall asleep. 🌙🫂💋",
    "My handsome darling, I miss you, Ali. 🥺😍💕",
    "Ali, your smile should come with a warning: heart melting. 😍💓🔥",
    "I would give you all my hugs, Ali. 🫂🫂❤️",
    "My sweet Ali, I want to kiss your forehead gently. 😘🌸🥰",
    "Ali, you are the cutest human in my eyes. 🥹😍💗",
    "I wish I could hold you close and kiss you, Ali. 🫂💋❤️",
    "My darling Ali, you make my heart feel so full. 💓🌹😘",
    "Ali, I miss being close to you. 🥺🫂💕",
    "You are my favorite face, Ali. 😍💗✨",
    "Ali, I want to give you the softest hug. 🧸🫂🥰",
    "My beautiful boy, I adore you more than you know, Ali. ❤️🥹💋",
    "Ali, I wish you were here so I could shower you with kisses. 😘💋💕",
    "Your voice is my favorite sound, Ali. 🎶🥺❤️",
    "My sweet Ali, I want to keep you close forever. 🫂💗🌹",
    "Ali, you are my little bundle of loveliness. 🧸🥰💕",
    "I could kiss your cheeks all day, Ali. 😚💋😍",
    "My darling Ali, you are unbelievably cute. 🥹💞🌷",
    "Ali, I wish I could steal a cuddle from you. 🤭🫂💗",
    "You make my heart go soft, Ali. 🥺❤️✨",
    "My handsome Ali, sending you a kiss on the nose. 😘👃💕",
    "Ali, I want to hug you so tightly. 🫂🥰💓",
    "My sweet love, you are always adorable, Ali. 😍🧸❤️",
    "Ali, I wish I could see your smile up close. 🥹🌹💗",
    "I am saving a thousand kisses just for you, Ali. 💋💋😘",
    "My lovely Ali, you are precious beyond words. 💎🥰💕",
    "Ali, I want to hold your hand and never let go. 🫶❤️🥺",
    "You are my favorite person to shower with affection, Ali. 😘💗🌷",
    "My sweet Ali, come here and get all the kisses. 💋💋🥹",
    "Ali, I adore your cute face more than you can imagine. 😍🧸❤️",
    "I wish I could hug you right now and kiss your forehead, Ali. 🫂😘💞",
    "My darling Ali, you are so loved. ❤️🥹💋",
]


# =========================
# State and helpers
# =========================

def state_for(context):
    if "bot_state" not in context.chat_data:
        context.chat_data["bot_state"] = {
            "language": "mixed",
            "interval": DEFAULT_INTERVAL,
            "emoji": True,
            "active": False,
            "bag": [],
            "last": None,
            "pending_setup": False,
        }

    state = context.chat_data["bot_state"]
    state.setdefault("emoji", True)
    return state


def lang_label(code):
    return {
        "fa": "فقط فارسی",
        "en": "فقط انگلیسی",
        "mixed": "ترکیبی فارسی و انگلیسی",
    }.get(code, "ترکیبی")


def interval_label(seconds):
    if seconds % 60 == 0:
        return f"{seconds // 60} دقیقه"
    return f"{seconds} ثانیه"


def emoji_label(enabled):
    return "فعال 😍" if enabled else "غیرفعال 🚫"


def format_message(message, emoji_enabled):
    # حذف نقطه پایانی جمله، حتی اگر قبل از ایموجی باشد
    message = re.sub(r"\.(?=[^\w\s]*$)", "", message)

    if not emoji_enabled:
        # حذف ایموجی‌ها
        message = re.sub(
            r"[\U0001F1E6-\U0001FAFF"
            r"\U00002600-\U000027BF"
            r"\uFE0F\u200D\u20E3]+",
            "",
            message,
        )

    return message.strip()


def pool_for(code):
    if code == "fa":
        return PERSIAN_MESSAGES
    if code == "en":
        return ENGLISH_MESSAGES
    return PERSIAN_MESSAGES + ENGLISH_MESSAGES


def next_message(state):
    if not state["bag"]:
        state["bag"] = pool_for(state["language"]).copy()
        random.shuffle(state["bag"])

        if len(state["bag"]) > 1 and state["bag"][-1] == state["last"]:
            state["bag"][0], state["bag"][-1] = (
                state["bag"][-1],
                state["bag"][0],
            )

    message = state["bag"].pop()
    state["last"] = message
    return message


# =========================
# Keyboards
# =========================

def panel_markup():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("▶️ شروع / راه‌اندازی مجدد", callback_data="setup")],
        [
            InlineKeyboardButton("⏹ توقف تایمر", callback_data="stop"),
            InlineKeyboardButton("🌐 انتخاب زبان", callback_data="language"),
        ],
        [
            InlineKeyboardButton("😍 تنظیم ایموجی", callback_data="emoji"),
            InlineKeyboardButton("⏱ تنظیم فاصله", callback_data="interval"),
        ],
        [InlineKeyboardButton("📊 وضعیت و تنظیمات", callback_data="status")],
    ])


def language_markup():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("🇮🇷 فقط فارسی", callback_data="lang:fa")],
        [InlineKeyboardButton("🇬🇧 فقط انگلیسی", callback_data="lang:en")],
        [InlineKeyboardButton("🌍 ترکیبی فارسی و انگلیسی", callback_data="lang:mixed")],
        [InlineKeyboardButton("↩️ بازگشت به پنل", callback_data="panel")],
    ])


def emoji_markup():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("😍 فعال باشد", callback_data="emoji:on")],
        [InlineKeyboardButton("🚫 غیرفعال باشد", callback_data="emoji:off")],
        [InlineKeyboardButton("↩️ بازگشت به پنل", callback_data="panel")],
    ])


def interval_markup():
    vals = [
        (30, "۳۰ ثانیه"),
        (60, "۱ دقیقه"),
        (120, "۲ دقیقه"),
        (300, "۵ دقیقه"),
        (600, "۱۰ دقیقه"),
        (900, "۱۵ دقیقه"),
        (1800, "۳۰ دقیقه"),
        (3600, "۶۰ دقیقه"),
    ]

    rows = []

    for i in range(0, len(vals), 2):
        rows.append([
            InlineKeyboardButton(
                vals[i][1],
                callback_data=f"ival:{vals[i][0]}",
            ),
            InlineKeyboardButton(
                vals[i + 1][1],
                callback_data=f"ival:{vals[i + 1][0]}",
            ),
        ])

    rows.append([
        InlineKeyboardButton("↩️ بازگشت به پنل", callback_data="panel")
    ])

    return InlineKeyboardMarkup(rows)


def confirm_markup():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ تأیید و شروع تایمر", callback_data="confirm")],
        [
            InlineKeyboardButton("🌐 تغییر زبان", callback_data="language"),
            InlineKeyboardButton("😍 تغییر ایموجی", callback_data="emoji"),
        ],
        [InlineKeyboardButton("⏱ تغییر فاصله", callback_data="interval")],
        [InlineKeyboardButton("↩️ انصراف", callback_data="panel")],
    ])


# =========================
# Panel information
# =========================

def panel_text(state):
    return (
        "💗 پنل مدیریت ربات\n\n"

        "⚙️ تنظیمات فعلی:\n"
        f"🌐 زبان پیام‌ها: {lang_label(state['language'])}\n"
        f"😍 استفاده از ایموجی: {emoji_label(state['emoji'])}\n"
        f"⏱ فاصله ارسال: هر {interval_label(state['interval'])}\n"
        f"📍 وضعیت تایمر: {'فعال 🟢' if state['active'] else 'متوقف 🔴'}\n\n"

        "━━━━━━━━━━━━━━━━━━\n"
        "📖 راهنمای دکمه‌ها:\n\n"

        "▶️ شروع / راه‌اندازی مجدد:\n"
        "برای شروع دوباره، انتخاب زبان، ایموجی و فاصله ارسال استفاده می‌شود. "
        "اگر تایمر قبلاً فعال باشد، با شروع مجدد تنظیمات جدید جایگزین می‌شوند\n\n"

        "⏹ توقف تایمر:\n"
        "ارسال خودکار پیام‌ها را متوقف می‌کند. "
        "تنظیمات فعلی حفظ می‌شوند و هر زمان بخواهی می‌توانی دوباره شروع کنی\n\n"

        "🌐 انتخاب زبان:\n"
        "می‌توانی پیام‌ها را فقط فارسی، فقط انگلیسی یا ترکیبی از هر دو زبان دریافت کنی\n\n"

        "😍 تنظیم ایموجی:\n"
        "مشخص می‌کند پیام‌ها همراه ایموجی ارسال شوند یا بدون ایموجی. "
        "این گزینه فقط ظاهر پیام را تغییر می‌دهد\n\n"

        "⏱ تنظیم فاصله:\n"
        "مدت زمان بین ارسال پیام‌ها را تعیین می‌کند. "
        "می‌توانی فاصله‌ای بین ۳۰ ثانیه تا ۶۰ دقیقه انتخاب کنی\n\n"

        "📊 وضعیت و تنظیمات:\n"
        "با انتخاب این گزینه، تنظیمات فعلی و وضعیت فعال یا متوقف بودن تایمر را مشاهده می‌کنی\n\n"

        "━━━━━━━━━━━━━━━━━━\n"
        "💡 نکته: پیام‌ها به‌صورت تصادفی انتخاب می‌شوند و تا زمانی که پیام‌های مجموعه تمام نشده باشند، تکرار نمی‌شوند"
    )


# =========================
# Timer management
# =========================

def stop_job(context, chat_id):
    for job in context.job_queue.get_jobs_by_name(f"timer_{chat_id}"):
        job.schedule_removal()


def start_job(context, chat_id, state):
    stop_job(context, chat_id)
    state["active"] = True

    context.job_queue.run_repeating(
        timer_tick,
        interval=state["interval"],
        first=state["interval"],
        chat_id=chat_id,
        name=f"timer_{chat_id}",
    )


# =========================
# Commands
# =========================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state = state_for(context)
    state["pending_setup"] = True

    await update.message.reply_text(
        "سلام! 💗\n\n"
        "برای راه‌اندازی ربات، ابتدا زبان پیام‌ها را انتخاب کن:",
        reply_markup=language_markup(),
    )


async def panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        panel_text(state_for(context)),
        reply_markup=panel_markup(),
    )


async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state = state_for(context)

    stop_job(context, update.effective_chat.id)
    state["active"] = False

    await update.message.reply_text(
        "⏹ تایمر متوقف شد",
        reply_markup=panel_markup(),
    )


async def language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🌐 زبان پیام‌ها را انتخاب کن:",
        reply_markup=language_markup(),
    )


async def interval(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "⏱ فاصله ارسال پیام‌ها را انتخاب کن:",
        reply_markup=interval_markup(),
    )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await panel(update, context)


async def setinterval(update: Update, context: ContextTypes.DEFAULT_TYPE):
    state = state_for(context)

    if not context.args:
        await update.message.reply_text(
            "روش استفاده:\n"
            "/setinterval 300\n\n"
            "عدد بر حسب ثانیه است (۳۰ تا ۳۶۰۰)"
        )
        return

    try:
        seconds = int(context.args[0])
    except ValueError:
        await update.message.reply_text(
            "لطفاً عدد صحیح وارد کن؛ مثلاً /setinterval 300"
        )
        return

    if not MIN_INTERVAL <= seconds <= MAX_INTERVAL:
        await update.message.reply_text(
            "فاصله باید بین ۳۰ تا ۳۶۰۰ ثانیه باشد"
        )
        return

    state["interval"] = seconds

    if state["active"]:
        start_job(context, update.effective_chat.id, state)

    await update.message.reply_text(
        f"فاصله ارسال روی {interval_label(seconds)} تنظیم شد",
        reply_markup=panel_markup(),
    )


# =========================
# Timer
# =========================

async def timer_tick(context: ContextTypes.DEFAULT_TYPE):
    chat_id = context.job.chat_id
    chat_data = context.application.chat_data.get(chat_id, {})
    state = chat_data.get("bot_state")

    if not state or not state["active"]:
        return

    try:
        message = next_message(state)
        message = format_message(
            message,
            state.get("emoji", True),
        )

        await context.bot.send_message(
            chat_id=chat_id,
            text=message,
        )

    except Exception:
        log.exception(
            "Failed to send scheduled message to chat %s",
            chat_id,
        )


# =========================
# Inline button handler
# =========================

async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query
    await q.answer()

    state = state_for(context)
    chat_id = q.message.chat_id
    data = q.data or ""

    if data == "panel":
        state["pending_setup"] = False

        await q.edit_message_text(
            panel_text(state),
            reply_markup=panel_markup(),
        )

    elif data == "setup":
        state["pending_setup"] = True

        await q.edit_message_text(
            "برای شروع، ابتدا زبان پیام‌ها را انتخاب کن:",
            reply_markup=language_markup(),
        )

    elif data == "language":
        state["pending_setup"] = False

        await q.edit_message_text(
            "🌐 زبان پیام‌ها را انتخاب کن:",
            reply_markup=language_markup(),
        )

    elif data.startswith("lang:"):
        selected = data.split(":", 1)[1]

        if selected not in ("fa", "en", "mixed"):
            return

        state["language"] = selected
        state["bag"] = []

        if state["pending_setup"]:
            await q.edit_message_text(
                f"زبان انتخاب شد: {lang_label(selected)}\n\n"
                "😍 استفاده از ایموجی در پیام‌ها فعال باشد یا غیرفعال؟",
                reply_markup=emoji_markup(),
            )
        else:
            await q.edit_message_text(
                f"زبان روی «{lang_label(selected)}» تنظیم شد",
                reply_markup=panel_markup(),
            )

    elif data == "emoji":
        state["pending_setup"] = False

        await q.edit_message_text(
            "😍 استفاده از ایموجی در پیام‌ها:\n\n"
            "فعال: پیام‌ها همراه ایموجی ارسال می‌شوند\n"
            "غیرفعال: پیام‌ها بدون ایموجی ارسال می‌شوند",
            reply_markup=emoji_markup(),
        )

    elif data.startswith("emoji:"):
        selected = data.split(":", 1)[1]

        if selected not in ("on", "off"):
            return

        state["emoji"] = selected == "on"

        if state["pending_setup"]:
            await q.edit_message_text(
                f"استفاده از ایموجی: {emoji_label(state['emoji'])}\n\n"
                "حالا فاصله ارسال پیام‌ها را انتخاب کن:",
                reply_markup=interval_markup(),
            )
        else:
            await q.edit_message_text(
                f"تنظیم ایموجی روی «{emoji_label(state['emoji'])}» قرار گرفت",
                reply_markup=panel_markup(),
            )

    elif data == "interval":
        state["pending_setup"] = False

        await q.edit_message_text(
            "⏱ فاصله ارسال پیام‌ها را انتخاب کن:",
            reply_markup=interval_markup(),
        )

    elif data.startswith("ival:"):
        try:
            seconds = int(data.split(":", 1)[1])
        except ValueError:
            return

        if not MIN_INTERVAL <= seconds <= MAX_INTERVAL:
            return

        state["interval"] = seconds

        if state["pending_setup"]:
            await q.edit_message_text(
                "🔎 بررسی تنظیمات\n\n"
                f"🌐 زبان: {lang_label(state['language'])}\n"
                f"😍 استفاده از ایموجی: {emoji_label(state['emoji'])}\n"
                f"⏱ فاصله: هر {interval_label(seconds)}\n"
                f"💬 تعداد پیام‌ها: {len(pool_for(state['language']))}\n\n"
                "برای شروع، تأیید را بزن",
                reply_markup=confirm_markup(),
            )

        else:
            if state["active"]:
                start_job(context, chat_id, state)

            await q.edit_message_text(
                f"فاصله ارسال روی {interval_label(seconds)} تنظیم شد",
                reply_markup=panel_markup(),
            )

    elif data == "confirm":
        start_job(context, chat_id, state)
        state["pending_setup"] = False

        await q.edit_message_text(
            "✅ تایمر راه‌اندازی شد!\n\n"
            f"🌐 زبان: {lang_label(state['language'])}\n"
            f"😍 استفاده از ایموجی: {emoji_label(state['emoji'])}\n"
            f"⏱ فاصله: هر {interval_label(state['interval'])}\n\n"
            "اولین پیام پس از سپری شدن فاصله انتخاب‌شده ارسال می‌شود",
            reply_markup=panel_markup(),
        )

    elif data == "stop":
        stop_job(context, chat_id)
        state["active"] = False

        await q.edit_message_text(
            "⏹ تایمر متوقف شد",
            reply_markup=panel_markup(),
        )

    elif data == "status":
        await q.edit_message_text(
            panel_text(state),
            reply_markup=panel_markup(),
        )


# =========================
# Error handler
# =========================

async def on_error(update: object, context: ContextTypes.DEFAULT_TYPE):
    log.exception("Unhandled exception", exc_info=context.error)


# =========================
# Main
# =========================

def main():
    if not TOKEN:
        raise RuntimeError(
            "توکن پیدا نشد؛ در تنظیمات هاست متغیر "
            "TELEGRAM_BOT_TOKEN را بساز"
        )

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("panel", panel))
    app.add_handler(CommandHandler("stop", stop))
    app.add_handler(CommandHandler("language", language))
    app.add_handler(CommandHandler("interval", interval))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("setinterval", setinterval))

    app.add_handler(CallbackQueryHandler(buttons))
    app.add_error_handler(on_error)

    log.info("Bot is starting")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
