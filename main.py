
import logging
import random
from telegram import Update, ReactionTypeEmoji
from telegram.ext import Application, MessageHandler, ContextTypes, filters
from telegram.error import TelegramError

# =====================================
# توکن ربات را اینجا قرار بده
# =====================================

BOT_TOKEN = "9231882140:AAHoPCj3JWVreG2367n5goweORGbh9zfaXg"

# =====================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def get_game_reaction(dice):
    emoji = dice.emoji
    value = dice.value

    # قوانین برد و باخت بازی‌ها
    rules = {
        "🎲": (6,),
        "🎯": (6,),
        "🏀": (4, 5),
        "⚽": (4, 5),
        "🎳": (5, 6),
        "🎰": (32, 64, 96, 128, 160, 192),
    }

    winning_values = rules.get(emoji)

    if winning_values is None:
        return random.choice(["❤️", "👍"])

    if value in winning_values:
        return random.choice(["❤️", "👍"])

    return random.choice(["💔", "👎"])


async def set_reaction(bot, chat_id, message_id, emoji):
    try:
        await bot.set_message_reaction(
            chat_id=chat_id,
            message_id=message_id,
            reaction=[ReactionTypeEmoji(emoji=emoji)]
        )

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

    if chat.type not in ["group", "supergroup"]:
        return

    # پیام بازی تلگرام
    if message.dice:
        reaction = get_game_reaction(message.dice)

        await set_reaction(
            context.bot,
            chat.id,
            message.message_id,
            reaction
        )
        return

    # پیام بازی غیرایموجی
    if message.game:
        return

    # سایر پیام‌ها
    await set_reaction(
        context.bot,
        chat.id,
        message.message_id,
        "🔥"
    )


async def main():
    if not BOT_TOKEN or BOT_TOKEN == "توکن_ربات_خودت_اینجا":
        raise RuntimeError("توکن ربات را در ابتدای main.py وارد کن!")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(
        MessageHandler(
            filters.ALL,
            handle_message
        )
    )

    logging.info("Bot is running!")

    await app.initialize()
    await app.start()
    await app.updater.start_polling(
        allowed_updates=Update.ALL_TYPES
    )

    await asyncio.Event().wait()


if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
