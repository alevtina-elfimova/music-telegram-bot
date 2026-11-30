import logging

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

from bot.config import TELEGRAM_BOT_TOKEN
from bot.database import initialize_database
from bot.handlers import register_handlers


# Настройка журнала
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

logger = logging.getLogger(__name__)


async def error_handler(
    update: object,
    context: ContextTypes.DEFAULT_TYPE,
):
    """Обработка ошибок Telegram-бота"""

    logger.error(
        "Произошла ошибка при обработке обновления:",
        exc_info=context.error,
    )


def main():
    """Запуск Telegram-бота"""

    # Инициализация БД
    initialize_database()

    # Создание приложения
    application = (
        Application.builder()
        .token(TELEGRAM_BOT_TOKEN)
        .build()
    )

    # Регистрация обработчиков
    register_handlers(application)

    # Регистрация обработчика ошибок
    application.add_error_handler(error_handler)

    logger.info("MusicBot запущен!")

    # Запуск получения сообщений
    application.run_polling()


if __name__ == "__main__":
    main()
