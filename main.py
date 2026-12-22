"""
Main app will start here
"""

from telegram.ext import (
    Application,
    CommandHandler,
)

from core.bot import start, invite, check
from core.config import BOT_TOKEN
from core.db import initialize_database


def main() -> None:

    if not BOT_TOKEN:
        raise ValueError("BOT_TOKEN is missing!")

    initialize_database()

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("invite", invite))
    app.add_handler(CommandHandler("check", check))

    print("Telegram invitation bot is running...")

    app.run_polling()


if __name__ == "__main__":
    main()
