import telebot
from config import BOT_TOKEN
from database import init_db
from admin_handlers import register_admin_handlers
from game_handlers import register_handlers


def main():
    init_db()
    bot = telebot.TeleBot(BOT_TOKEN)
    register_admin_handlers(bot)
    register_handlers(bot)
    bot.infinity_polling(none_stop=True)


if __name__ == "__main__":
    main()
    
    register_admin_handlers(bot)
    register_handlers(bot)
    print("RPG Bot + Admin Panel muvaffaqiyatli ishga tushdi!")
    bot.infinity_polling()


if __name__ == "__main__":
    main()
