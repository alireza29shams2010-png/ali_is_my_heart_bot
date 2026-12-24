
"""Telegram bot: sends varied affectionate messages on a customizable timer."""

import logging
import os
import re
import sys
import random

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.error import Forbidden, TelegramError
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
)

TOKEN_ENV_VAR = "TELEGRAM_BOT_TOKEN"
DEFAULT_INTERVAL_SECONDS = 300
MIN_INTERVAL_SECONDS = 30
MAX_INTERVAL_SECONDS = 3600

TIMER_MESSAGES = [
    "علی ایز مای هارت ❤️",
    "Ali, you are my heart. ❤️",
    "My heart belongs to Ali. 💗",
    "Ali is my favorite person. 🥰",
    "Every heartbeat says Ali. ❤️",
    "Ali makes everything better. ✨",
    "A little reminder: Ali is loved. 💞",
    "Ali, you are one of a kind. 🌹",
    "My world is brighter with Ali. ☀️",
    "Ali is always in my heart. 💖",
    "If love had a name, it would be Ali. 💘",
    "Sending a little love to Ali. 💌",
    "Ali makes my heart smile. 😊❤️",
    "No matter the distance, Ali is close to my heart. 💗",
    "Ali is my happy thought. 🌷",
    "One name, a thousand feelings: Ali. ❤️",
    "Ali, you make ordinary moments special. ✨",
    "A heart full of love for Ali. 💓",
    "Ali is the sweetest part of my day. 🍓",
    "Just in case you forgot: Ali is amazing. 🫶",
    "علی، تو قلب منی. ❤️",
    "قلبم فقط برای علی می‌تپه. 💗",
    "علی عزیزترین آدم دنیامه. 🥰",
    "هر ضربان قلبم اسم علی رو صدا می‌زنه. ❤️",
    "با علی همه‌چیز قشنگ‌تره. ✨",
    "یه یادآوری کوچیک: علی دوست‌داشتنیه. 💞",
    "علی، تو یکی‌دونه‌ای. 🌹",
    "دنیام با وجود علی روشن‌تره. ☀️",
    "علی همیشه توی قلبمه. 💖",
    "اگه عشق اسم داشت، اسمش علی بود. 💘",
    "یه عالمه عشق برای علی. 💌",
    "علی لبخند رو به قلبم میاره. 😊❤️",
    "حتی از دور هم علی به قلبم نزدیکه. 💗",
    "قشنگ‌ترین فکر امروز من، علیِ. 🌷",
    "یک اسم، هزار تا احساس: علی. ❤️",
    "علی، تو لحظه‌های معمولی رو خاص می‌کنی. ✨",
    "قلبی پر از عشق برای علی. 💓",
    "علی شیرین‌ترین بخش روزمه. 🍓",
    "اگه یادت رفته، بدون که علی فوق‌العاده‌ست. 🫶",
    "علی، تو تمام دنیای منی. ❤️",
]

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO,
)

logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)
logger = logging.getLogger("ali_is_my_heart_bot")


def timer_name(chat_id: int) -> str:
    return f"heart_timer_{chat_id}"


def get_chat_interval(context: ContextTypes.DEFAULT_TYPE) -> int:
    return int(
        context.chat_data.get(
            "interval_seconds",
            DEFAULT_INTERVAL_SECONDS,
        )
    )


def format_interval(seconds: int) -> str:
    if seconds % 60 == 0:
        return f"{seconds // 60} دقیقه"
    return f"{seconds} ثانیه"


def start_or_restart_timer(
    chat_id: int,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    job_queue = context.job_queue

    if job_queue is None:
        raise RuntimeError("JobQueue is not available")

    name = timer_name(chat_id)

    for old_job in job_queue.get_jobs_by_name(name):
        old_job.schedule_removal()

    interval = get_chat_interval(context)

    job_queue.run_repeating(
        send_heart_message,
        interval=interval,
        first=interval,
        chat_id=chat_id,
        name=name,
    )


def next_message_for_chat(
    context: ContextTypes.DEFAULT_TYPE,
    chat_id: int,
) -> str:
    bags = context.application.bot_data.setdefault(
        "message_bags",
        {},
    )

    bag = bags.get(chat_id)

    if not bag:
        bag = TIMER_MESSAGES.copy()
        random.shuffle(bag)

        last_sent = bags.get(f"last_sent_{chat_id}")

        if len(bag) > 1 and bag[-1] == last_sent:
            bag[0], bag[-1] = bag[-1], bag[0]

        bags[chat_id] = bag

    return bag[-1]


async def send_heart_message(
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    job = context.job
    chat_id = job.chat_id

    message_text = next_message_for_chat(
        context,
        chat_id,
    )

    try:
        await context.bot.send_message(
            chat_id=chat_id,
            text=message_text,
        )

        context.application.bot_data["message_bags"][
            chat_id
        ].pop()

        context.application.bot_data[
            f"last_sent_{chat_id}"
        ] = message_text

        logger.info(
            "Sent a random message to chat %s",
            chat_id,
        )

    except Forbidden:
        logger.warning(
            "No permission to write in chat %s. Removing its timer.",
            chat_id,
        )
        job.schedule_removal()

    except TelegramError as exc:
        logger.error(
            "Failed to send message to chat %s: %s",
            chat_id,
            exc,
        )


async def start_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    chat = update.effective_chat
    message = update.effective_message

    if chat is None or message is None:
        return

    job_queue = context.job_queue

    if job_queue is None:
        await message.reply_text(
            "⚠️ زمان‌بند در دسترس نیست."
        )
        return

    name = timer_name(chat.id)

    if job_queue.get_jobs_by_name(name):
        await message.reply_text(
            "⏱ تایمر از قبل فعاله.\n"
            "برای تغییر زمان از /interval یا /setinterval استفاده کن.\n"
            "برای توقف: /stop"
        )
        return

    try:
        start_or_restart_timer(chat.id, context)

    except Exception:
        logger.exception(
            "Could not start timer for chat %s",
            chat.id,
        )
        await message.reply_text(
            "⚠️ نتونستم تایمر رو راه‌اندازی کنم."
        )
        return

    interval = get_chat_interval(context)

    await message.reply_text(
        f"✅ تایمر روشن شد! هر {format_interval(interval)} یک پیام می‌فرستم.\n"
        "برای تغییر زمان: /interval\n"
        "برای توقف: /stop"
    )


async def interval_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    message = update.effective_message

    if message is None:
        return

    keyboard = [
        [
            InlineKeyboardButton(
                "۳۰ ثانیه",
                callback_data="interval:30",
            ),
            InlineKeyboardButton(
                "۱ دقیقه",
                callback_data="interval:60",
            ),
        ],
        [
            InlineKeyboardButton(
                "۲ دقیقه",
                callback_data="interval:120",
            ),
            InlineKeyboardButton(
                "۵ دقیقه",
                callback_data="interval:300",
            ),
        ],
        [
            InlineKeyboardButton(
                "۱۰ دقیقه",
                callback_data="interval:600",
            ),
            InlineKeyboardButton(
                "۱۵ دقیقه",
                callback_data="interval:900",
            ),
        ],
    ]

    current = get_chat_interval(context)

    await message.reply_text(
        f"⏱ زمان فعلی: {format_interval(current)}\n"
        "برای زمان دلخواه این دستور رو بفرست:\n"
        "🔹 عددِ تنها یعنی ثانیه؛ مثلاً /setinterval 45 یعنی ۴۵ ثانیه.\n"
        "🔹 عدد همراه m یعنی دقیقه؛ مثلاً /setinterval 7m یعنی ۷ دقیقه.\n"
        "مثال‌های دیگر: /setinterval 90 یعنی ۹۰ ثانیه؛ /setinterval 12m یعنی ۱۲ دقیقه.\n"
        "محدوده مجاز: ۳۰ ثانیه تا ۶۰ دقیقه.",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def interval_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    query = update.callback_query
    chat = update.effective_chat

    if query is None or chat is None:
        return

    await query.answer()

    try:
        seconds = int(query.data.split(":", 1)[1])

    except (ValueError, AttributeError, IndexError):
        await query.edit_message_text(
            "⚠️ زمان انتخاب‌شده معتبر نیست."
        )
        return

    if not MIN_INTERVAL_SECONDS <= seconds <= MAX_INTERVAL_SECONDS:
        await query.edit_message_text(
            "⚠️ زمان باید بین ۳۰ ثانیه تا ۶۰ دقیقه باشد."
        )
        return

    context.chat_data["interval_seconds"] = seconds

    running = bool(
        context.job_queue
        and context.job_queue.get_jobs_by_name(
            timer_name(chat.id)
        )
    )

    if running:
        try:
            start_or_restart_timer(chat.id, context)

        except Exception:
            logger.exception(
                "Could not update timer for chat %s",
                chat.id,
            )
            await query.edit_message_text(
                "⚠️ ذخیره زمان انجام شد، اما راه‌اندازی مجدد تایمر ناموفق بود."
            )
            return

    status = (
        "تایمر فعال با زمان جدید تنظیم شد"
        if running
        else "این زمان برای شروع بعدی ذخیره شد"
    )

    await query.edit_message_text(
        f"✅ {status}: هر {format_interval(seconds)} یک پیام.\n"
        "برای تغییر دوباره: /interval"
    )


async def setinterval_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    message = update.effective_message
    chat = update.effective_chat

    if message is None or chat is None:
        return

    if len(context.args) != 1:
        await message.reply_text(
            "راهنمای وارد کردن زمان دلخواه:\n"
            "🔹 عددِ تنها یعنی ثانیه؛ مثال: /setinterval 45 یعنی ۴۵ ثانیه.\n"
            "🔹 عدد همراه m یعنی دقیقه؛ مثال: /setinterval 7m یعنی ۷ دقیقه.\n"
            "مثال دیگر: /setinterval 12m یعنی ۱۲ دقیقه.\n"
            "محدوده مجاز: ۳۰ ثانیه تا ۶۰ دقیقه."
        )
        return

    raw = context.args[0].strip().lower()

    match = re.fullmatch(
        r"(\d+)(s|sec|m|min)?",
        raw,
    )

    if not match:
        await message.reply_text(
            "⚠️ فرمت زمان درست نیست.\n"
            "مثال: /setinterval 45 یا /setinterval 7m"
        )
        return

    amount = int(match.group(1))
    unit = match.group(2) or "s"

    seconds = (
        amount * 60
        if unit in ("m", "min")
        else amount
    )

    if not MIN_INTERVAL_SECONDS <= seconds <= MAX_INTERVAL_SECONDS:
        await message.reply_text(
            "⚠️ زمان باید بین ۳۰ ثانیه تا ۶۰ دقیقه باشد."
        )
        return

    context.chat_data["interval_seconds"] = seconds

    running = bool(
        context.job_queue
        and context.job_queue.get_jobs_by_name(
            timer_name(chat.id)
        )
    )

    if running:
        try:
            start_or_restart_timer(chat.id, context)

        except Exception:
            logger.exception(
                "Could not update timer for chat %s",
                chat.id,
            )
            await message.reply_text(
                "⚠️ زمان ذخیره شد، اما نتونستم تایمر رو به‌روزرسانی کنم."
            )
            return

    status = (
        "تایمر فعال به‌روزرسانی شد"
        if running
        else "زمان برای شروع بعدی ذخیره شد"
    )

    await message.reply_text(
        f"✅ {status}. فاصله ارسال پیام‌ها: هر {format_interval(seconds)}."
    )


async def stop_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    chat = update.effective_chat
    message = update.effective_message

    if chat is None or message is None:
        return

    job_queue = context.job_queue

    jobs = (
        job_queue.get_jobs_by_name(timer_name(chat.id))
        if job_queue
        else ()
    )

    if not jobs:
        await message.reply_text(
            "ℹ️ هیچ تایمری در این چت فعال نیست."
        )
        return

    for job in jobs:
        job.schedule_removal()

    logger.info(
        "Timer stopped for chat %s",
        chat.id,
    )

    await message.reply_text(
        "🛑 تایمر متوقف شد."
    )


async def error_handler(
    update: object,
    context: ContextTypes.DEFAULT_TYPE,
) -> None:
    logger.error(
        "Unhandled exception while processing an update:",
        exc_info=context.error,
    )


async def post_init(application: Application) -> None:
    me = await application.bot.get_me()

    logger.info(
        "Connected to Telegram as @%s (id %s)",
        me.username,
        me.id,
    )

    logger.info("Bot is running with polling.")


def main() -> None:
    if sys.version_info < (3, 11):
        sys.exit(
            "Python 3.11 or newer is required."
        )

    token = os.environ.get(
        TOKEN_ENV_VAR,
        "",
    ).strip()

    if not token:
        logger.critical(
            "Environment variable %s is not set.",
            TOKEN_ENV_VAR,
        )
        sys.exit(1)

    logger.info("Starting bot...")

    application = (
        Application.builder()
        .token(token)
        .post_init(post_init)
        .build()
    )

    if application.job_queue is None:
        logger.critical(
            "JobQueue is unavailable. Check requirements.txt."
        )
        sys.exit(1)

    application.add_handler(
        CommandHandler("start", start_command)
    )

    application.add_handler(
        CommandHandler("stop", stop_command)
    )

    application.add_handler(
        CommandHandler("interval", interval_command)
    )

    application.add_handler(
        CommandHandler("setinterval", setinterval_command)
    )

    application.add_handler(
        CallbackQueryHandler(
            interval_callback,
            pattern=r"^interval:\d+$",
        )
    )

    application.add_error_handler(error_handler)

    try:
        application.run_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True,
        )

    except TelegramError as exc:
        logger.critical(
            "Telegram error, bot stopped: %s",
            exc,
        )
        sys.exit(1)

    except Exception:
        logger.exception("Fatal error, bot stopped.")
        sys.exit(1)

    finally:
        logger.info("Bot has shut down.")


if __name__ == "__main__":
    main()
