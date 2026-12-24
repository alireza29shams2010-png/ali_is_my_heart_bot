"""Telegram bot: sends "علی ایز مای هارت ❤️" to a chat every 5 minutes.

/start -> starts the 5-minute timer for the current chat
/stop  -> stops the timer for the current chat
"""

import logging
import os
import sys

from telegram import Update
from telegram.error import Forbidden, TelegramError
from telegram.ext import Application, CommandHandler, ContextTypes

TOKEN_ENV_VAR = "TELEGRAM_BOT_TOKEN"
INTERVAL_SECONDS = 300
# Add, remove, or edit messages in this list.
# Each chat gets its own shuffled queue: every message is sent once
# before the list is shuffled and used again.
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

def next_message_for_chat(context: ContextTypes.DEFAULT_TYPE, chat_id: int) -> str:
    """Return the next message without repeating until this chat uses the full list."""
    import random

    bags = context.application.bot_data.setdefault("message_bags", {})
    bag = bags.get(chat_id)

    if not bag:
        bag = TIMER_MESSAGES.copy()
        random.shuffle(bag)

        # Avoid repeating the last message at the boundary between two cycles.
        last_sent = bags.get(f"last_sent_{chat_id}")
        if len(bag) > 1 and bag[-1] == last_sent:
            bag[0], bag[-1] = bag[-1], bag[0]

        bags[chat_id] = bag

    return bag[-1]


async def send_heart_message(context: ContextTypes.DEFAULT_TYPE) -> None:
    job = context.job
    chat_id = job.chat_id
    message_text = next_message_for_chat(context, chat_id)

    try:
        await context.bot.send_message(chat_id=chat_id, text=message_text)

        # Remove the message only after Telegram confirms successful delivery.
        context.application.bot_data["message_bags"][chat_id].pop()
        context.application.bot_data[f"last_sent_{chat_id}"] = message_text
        logger.info("Sent a random message to chat %s", chat_id)
    except Forbidden:
        logger.warning("No permission to write in chat %s. Removing its timer.", chat_id)
        job.schedule_removal()
    except TelegramError as exc:
        logger.error("Failed to send message to chat %s: %s", chat_id, exc)


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    message = update.effective_message
    if chat is None or message is None:
        return

    job_queue = context.job_queue
    if job_queue is None:
        logger.error("JobQueue is not available.")
        await message.reply_text("⚠️ Internal error: the scheduler is unavailable.")
        return

    name = timer_name(chat.id)
    if job_queue.get_jobs_by_name(name):
        await message.reply_text(
            "⏱ The timer is already running in this chat.\nSend /stop to stop it."
        )
        return

    try:
        job_queue.run_repeating(
            send_heart_message,
            interval=INTERVAL_SECONDS,
            first=INTERVAL_SECONDS,
            chat_id=chat.id,
            name=name,
        )
    except Exception:
        logger.exception("Could not start timer for chat %s", chat.id)
        await message.reply_text("⚠️ Could not start the timer. Please try again.")
        return

    logger.info("Timer started for chat %s", chat.id)
    await message.reply_text(
        "✅ Timer started! I will send a message every 5 minutes.\n"
        "Send /stop to stop it."
    )

async def stop_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    message = update.effective_message
    if chat is None or message is None:
        return

    job_queue = context.job_queue
    jobs = job_queue.get_jobs_by_name(timer_name(chat.id)) if job_queue else ()
    if not jobs:
        await message.reply_text("ℹ️ No timer is running in this chat.")
        return

    for job in jobs:
        job.schedule_removal()

    logger.info("Timer stopped for chat %s", chat.id)
    await message.reply_text("🛑 Timer stopped.")


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logger.error("Unhandled exception while processing an update:", exc_info=context.error)


async def post_init(application: Application) -> None:
    me = await application.bot.get_me()
    logger.info("Connected to Telegram as @%s (id %s)", me.username, me.id)
    logger.info("Bot is running with polling.")

def main() -> None:
    if sys.version_info < (3, 11):
        sys.exit("Python 3.11 or newer is required.")

    token = os.environ.get(TOKEN_ENV_VAR, "").strip()
    if not token:
        logger.critical("Environment variable %s is not set.", TOKEN_ENV_VAR)
        sys.exit(1)

    logger.info("Starting bot...")
    application = Application.builder().token(token).post_init(post_init).build()

    if application.job_queue is None:
        logger.critical("JobQueue is unavailable. Check requirements.txt.")
        sys.exit(1)

    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("stop", stop_command))
    application.add_error_handler(error_handler)

    try:
        application.run_polling(
            allowed_updates=Update.ALL_TYPES,
            drop_pending_updates=True,
        )
    except TelegramError as exc:
        logger.critical("Telegram error, bot stopped: %s", exc)
        sys.exit(1)
    except Exception:
        logger.exception("Fatal error, bot stopped.")
        sys.exit(1)
    finally:
        logger.info("Bot has shut down.")

if __name__ == "__main__":
    main()
