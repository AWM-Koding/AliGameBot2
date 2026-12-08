import telebot

from config import BOT_TOKEN
from database import init_db
from admin_handlers import register_admin_handlers
from game_handlers import register_handlers


def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN environment variable is not set")

    init_db()
    bot = telebot.TeleBot(BOT_TOKEN)
    register_admin_handlers(bot)
    register_handlers(bot)
    print("RPG Bot + Admin Panel muvaffaqiyatli ishga tushdi!")
    bot.infinity_polling(skip_pending=True, timeout=30, long_polling_timeout=30)


if __name__ == "__main__":
    main()
