import os

from dotenv import load_dotenv

# Загрузка переменных из файла .env
load_dotenv()

# Получение токена Telegram-бота
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

# Проверка того, что токен указан
if not TELEGRAM_BOT_TOKEN:
    raise ValueError(
        "Не найден токен Telegram-бота. Проверьте файл .env"
    )
