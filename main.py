
import os
import random
import logging

from telegram import Update, ReactionTypeEmoji
from telegram.ext import (
    Application,
    MessageHandler,
    ContextTypes,
    filters,
)
from telegram.error import TelegramError, RetryAfter

TOKEN = os.getenv("9231882140:AAHoPCj3JWVreG2367n5goweORGbh9zfaXg")

logging.basicConfig(
    format="%(asctime)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

# نتیجه بازی‌های ایموجی تلگرام
def is_win(emoji, value):

    rules = {
        "🎲": lambda v: v == 6,
        "🎯": lambda v: v == 6,
        "🏀": lambda v: v >= 4,
        "⚽": lambda v: v >= 4,
        "🎳": lambda v: v >= 5,
        "🎰": lambda v: v >= 32,
    }

    check = rules.get(emoji)

    if check:
        return check(value)

    return value >= 4


async def react(bot, chat_id, message_id, emoji):
    try:
        await bot.set_message_reaction(
            chat_id=chat_id,
            message_id=message_id,
            reaction=[
                ReactionTypeEmoji(emoji=emoji)
            ]
        )

    except RetryAfter as e:
        logging.warning("Rate limited: %s", e)

    except TelegramError as e:
        logging.warning("Reaction failed: %s", e)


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

        game = message.dice
        emoji = game.emoji
        value = game.value

        success = is_win(emoji, value)

        if success:
            reaction = random.choice(["❤️", "👍"])
        else:
            reaction = random.choice(["💔", "👎"])

        await react(
            context.bot,
            chat.id,
            message.message_id,
            reaction
        )

        return

    # پیام بازی معمولی (Inline Game)
    if message.game:
        return

    # تمام پیام‌های معمولی
    await react(
        context.bot,
        chat.id,
        message.message_id,
        "🔥"
    )


def main():

    if not TOKEN:
        raise RuntimeError(
            "متغیر BOT_TOKEN در Railway تنظیم نشده است."
        )

    app = (
        Application.builder()
        .token(TOKEN)
        .concurrent_updates(8)
        .build()
    )

    app.add_handler(
        MessageHandler(
            filters.ALL,
            handle_message
        )
    )

    logging.info("Bot started successfully!")

    app.run_polling(
        allowed_updates=Update.ALL_TYPES
    )


if __name__ == "__main__":
    main()
