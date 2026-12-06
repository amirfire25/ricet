
import asyncio
import logging
import random

from telegram import Update, ReactionTypeEmoji
from telegram.ext import (
    Application,
    MessageHandler,
    ContextTypes,
    filters,
)
from telegram.error import TelegramError, RetryAfter

# ==========================================
#             توکن ربات
# ==========================================

BOT_TOKEN = "9231882140:AAHoPCj3JWVreG2367n5goweORGbh9zfaXg"

# ==========================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

# قوانین بازی‌های ایموجی
def check_game(dice):

    emoji = dice.emoji
    value = dice.value

    # تاس
    if emoji == "🎲":
        return value == 6

    # دارت
    if emoji == "🎯":
        return value == 6

    # بسکتبال
    if emoji == "🏀":
        return value >= 4

    # فوتبال
    if emoji == "⚽":
        return value >= 4

    # بولینگ
    if emoji == "🎳":
        return value >= 5

    # اسلات
    if emoji == "🎰":
        return value == 64

    return None


async def add_reaction(bot, chat_id, message_id, emoji):

    try:
        await bot.set_message_reaction(
            chat_id=chat_id,
            message_id=message_id,
            reaction=[
                ReactionTypeEmoji(emoji=emoji)
            ]
        )

    except RetryAfter as error:
        logging.warning("Telegram rate limit: %s", error)

    except TelegramError as error:
        logging.warning("Reaction error: %s", error)


async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    message = update.effective_message
    chat = update.effective_chat

    if not message or not chat:
        return

    if chat.type not in ("group", "supergroup"):
        return

    # پیام بازی تلگرام
    if message.dice:

        result = check_game(message.dice)

        if result is None:
            return

        if result:
            reaction = random.choice(["❤️", "👍"])
            reply = "آفرین! تو بردی 🏆❤️"

        else:
            reaction = random.choice(["💔", "👎"])
            reply = "اوه! این دفعه رو باختی 😂💔"

        await add_reaction(
            context.bot,
            chat.id,
            message.message_id,
            reaction
        )

        try:
            await message.reply_text(
                reply,
                allow_sending_without_reply=True
            )
        except TelegramError as error:
            logging.warning("Reply error: %s", error)

        return

    # بازی‌های غیرایموجی
    if message.game:
        return

    # تمام پیام‌های معمولی
    await add_reaction(
        context.bot,
        chat.id,
        message.message_id,
        "🔥"
    )


async def main():

    if not BOT_TOKEN or BOT_TOKEN == "توکن_ربات_اینجا":
        raise RuntimeError(
            "توکن ربات را در ابتدای main.py وارد کن!"
        )

    app = (
        Application.builder()
        .token(BOT_TOKEN)
        .concurrent_updates(8)
        .build()
    )

    app.add_handler(
        MessageHandler(
            filters.ALL,
            handle_message
        )
    )

    logging.info("BOT STARTED")

    await app.initialize()
    await app.start()
    await app.updater.start_polling(
        allowed_updates=Update.ALL_TYPES
    )

    try:
        await asyncio.Event().wait()
    finally:
        await app.updater.stop()
        await app.stop()
        await app.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
