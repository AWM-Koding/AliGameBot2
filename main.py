import telebot
from config import BOT_TOKEN
from database import init_db
from handlers.admin_handlers import register_admin_handlers
from handlers.game_handlers import register_handlers


def main():
    init_db()
    bot = telebot.TeleBot(8510874992:AAGvUKIJEVqdUPsfg3Ym8DjnoUUuVlPNUc0)
    register_admin_handlers(bot)
    register_handlers(bot)
    print("RPG Bot + Admin Panel muvaffaqiyatli ishga tushdi!")
    bot.infinity_polling()


if __name__ == "__main__":
    main()
