import os
from dotenv import load_dotenv
from pathlib import Path

env_path = Path(__file__).parent.parent / '.env'
load_dotenv(env_path)

BOT_TOKEN = os.getenv('BOT_TOKEN')
if not BOT_TOKEN:
    load_dotenv()
    BOT_TOKEN = os.getenv('BOT_TOKEN')
    if not BOT_TOKEN:
        raise ValueError(
            "❌ Нет BOT_TOKEN в .env файле!\n"
            "Создайте файл .env в корне проекта и добавьте:\n"
            "BOT_TOKEN=ваш_токен_здесь"
        )

ADMIN_ID = int(os.getenv('ADMIN_ID', 0))

DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
TIMEZONE = os.getenv('TIMEZONE', 'Europe/Moscow')

BASE_DIR = Path(__file__).parent.parent
DB_PATH = BASE_DIR / 'data' / 'reminders.db'
LOG_PATH = BASE_DIR / 'data' / 'bot.log'

DB_PATH.parent.mkdir(exist_ok=True)
LOG_PATH.parent.mkdir(exist_ok=True)

BOT_NAME = "⏰ Напоминатель"
BOT_VERSION = "1.0.0"

COMMANDS = [
    ("start", "🚀 Запустить бота"),
    ("help", "❓ Помощь"),
    ("reminder", "⏰ Создать напоминание"),
    ("myreminders", "📋 Мои напоминания"),
    ("cancel", "❌ Отмена")
]

MESSAGES = {
    'start': "👋 Привет! Я бот-напоминатель.\n\n"
             "Я помогу тебе ничего не забыть!\n"
             "Просто отправь мне команду /reminder и укажи время.",

    'help': "❓ <b>Как пользоваться ботом</b>\n\n"
            "⏰ /reminder - создать новое напоминание\n"
            "📋 /myreminders - посмотреть все напоминания\n"
            "❌ /cancel - отменить текущее действие\n\n"
            "<b>Форматы времени:</b>\n"
            "• 15:30 - сегодня в 15:30\n"
            "• 19:45 25.12 - 25 декабря в 19:45\n"
            "• завтра 10:00 - завтра в 10:00\n"
            "• через 2 часа - через 2 часа\n",

    'no_reminders': "📭 У вас пока нет активных напоминаний.",

    'reminder_created': "✅ Напоминание создано!\n\n"
                        "📌 {text}\n"
                        "⏰ {time}\n\n"
                        "Я напомню тебе в это время!",

    'reminder_deleted': "🗑 Напоминание удалено!",

    'reminder_completed': "✅ Напоминание выполнено!",
}