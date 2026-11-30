from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
    KeyboardButton,
)

from telegram.ext import (
    ContextTypes,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
)

from bot.api import search_tracks
from bot.database import (
    add_user,
    get_user_settings,
    update_user_settings,
    add_favorite,
    get_favorites,
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка команды /start"""

    user_id = update.effective_user.id
    add_user(user_id)

    keyboard = [
        [
            KeyboardButton("🔎 Поиск"),
            KeyboardButton("⭐ Избранное"),
        ],
        [
            KeyboardButton("⚙️ Настройки"),
            KeyboardButton("❓ Помощь"),
        ],
    ]

    reply_markup = ReplyKeyboardMarkup(
        keyboard,
        resize_keyboard=True,
        is_persistent=True,
    )

    await update.message.reply_text(
        "Здравствуйте! Я MusicBot 🎵\n\n"
        "Я помогу Вам находить музыкальные композиции.\n\n"
        "Доступные команды:\n"
        "/search — поиск музыки\n"
        "/favorites — избранное\n"
        "/settings — настройки\n"
        "/help — помощь\n\n"
        "Также можете просто отправить мне название песни "
        "или исполнителя.",
        reply_markup = reply_markup
    )


async def help_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    """Показ справочной информации"""

    await update.message.reply_text(
        "Как пользоваться MusicBot:\n\n"
        "1. Отправьте название песни или исполнителя.\n"
        "2. Получите список найденных композиций.\n"
        "3. Добавьте понравившуюся песню в избранное.\n"
        "4. Используйте /settings для изменения настроек.\n\n"
        "Команды: /start, /search, /favorites, /settings."
    )


async def search_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    """Обработка команды /search"""

    if context.args:
        query = " ".join(context.args)
        await perform_search(update, context, query)
    else:
        await update.message.reply_text(
            "Напишите название песни или исполнителя."
        )

async def perform_search(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    query: str,
):
    """Выполнение поиска и отправка результатов пользователю"""

    user_id = update.effective_user.id
    settings = get_user_settings(user_id)

    if settings is None:
        add_user(user_id)
        settings = get_user_settings(user_id)

    country, results_limit = settings

    tracks = search_tracks(
        query,
        country=country,
        limit=results_limit,
    )

    if not tracks:
        await update.message.reply_text(
            "Ничего не найдено. Попробуйте другой запрос."
        )
        return

    for track in tracks:
        track_name = track.get("trackName", "Без названия")
        artist_name = track.get("artistName", "Неизвестный исполнитель")
        album_name = track.get("collectionName", "Неизвестный альбом")
        track_url = track.get("trackViewUrl", "")

        keyboard = [[
            InlineKeyboardButton(
                "⭐ В избранное",
                callback_data=(
                    f"favorite_{user_id}_{track.get('trackId')}"
                ),
            )
        ]]

        reply_markup = InlineKeyboardMarkup(keyboard)

        context.user_data.setdefault("tracks", {})
        context.user_data["tracks"][str(track.get("trackId"))] = {
            "track_name": track_name,
            "artist_name": artist_name,
            "track_url": track_url,
        }

        await update.message.reply_text(
            f"🎵 {track_name}\n"
            f"👤 Исполнитель: {artist_name}\n"
            f"💿 Альбом: {album_name}\n"
            f"🔗 {track_url}",
            reply_markup=reply_markup,
        )

async def handle_text(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    """Обработка обычного текстового ввода и кнопок меню"""

    query = update.message.text.strip()

    if query == "🔎 Поиск":
        await update.message.reply_text(
            "Напиши название песни или исполнителя 🎵"
        )

    elif query == "⭐ Избранное":
        await favorites_command(update, context)

    elif query == "⚙️ Настройки":
        await settings_command(update, context)

    elif query == "❓ Помощь":
        await help_command(update, context)

    elif query:
        await perform_search(update, context, query)

async def add_to_favorites(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    """Добавление выбранной композиции в избранное"""

    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    data = query.data.split("_")

    button_user_id = int(data[1])
    track_id = data[2]

    if user_id != button_user_id:
        await query.message.reply_text(
            "Эта кнопка предназначена для другого пользователя."
        )
        return

    track = context.user_data.get("tracks", {}).get(track_id)

    if not track:
        await query.message.reply_text(
            "Не удалось получить данные композиции. "
            "Повторите поиск."
        )
        return

    add_user(user_id)

    add_favorite(
        user_id,
        track["track_name"],
        track["artist_name"],
        track["track_url"],
    )

    await query.edit_message_reply_markup(reply_markup=None)

    await query.message.reply_text(
        f"⭐ «{track['track_name']}» добавлена в избранное!"
    )

async def favorites_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    """Показ избранных композиций пользователя"""

    user_id = update.effective_user.id
    favorites = get_favorites(user_id)

    if not favorites:
        await update.message.reply_text(
            "Ваше избранное пока пусто ⭐"
        )
        return

    message = "⭐ Ваши избранные композиции:\n\n"

    for track_name, artist_name, track_url in favorites:
        message += (
            f"🎵 {track_name}\n"
            f"👤 {artist_name}\n"
            f"🔗 {track_url}\n\n"
        )

    await update.message.reply_text(message)


async def settings_command(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    """Показ настроек пользователя"""

    user_id = update.effective_user.id
    add_user(user_id)

    keyboard = [
        [
            InlineKeyboardButton(
                "Россия 🇷🇺",
                callback_data="country_RU",
            ),
            InlineKeyboardButton(
                "США 🇺🇸",
                callback_data="country_US",
            ),
            InlineKeyboardButton(
                "Великобритания 🇬🇧",
                callback_data="country_GB",
            ),
        ],
        [
            InlineKeyboardButton(
                "5 результатов",
                callback_data="limit_5",
            ),
            InlineKeyboardButton(
                "10 результатов",
                callback_data="limit_10",
            ),
        ],
    ]

    await update.message.reply_text(
        "Выберите страну каталога и количество результатов:",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def settings_callback(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
):
    """Сохранение выбранных настроек пользователя"""

    query = update.callback_query
    await query.answer()

    user_id = query.from_user.id
    add_user(user_id)

    settings = get_user_settings(user_id)
    country, results_limit = settings

    if query.data.startswith("country_"):
        country = query.data.split("_")[1]

    elif query.data.startswith("limit_"):
        results_limit = int(query.data.split("_")[1])

    update_user_settings(user_id, country, results_limit)

    await query.edit_message_text(
        f"Настройки сохранены!\n"
        f"Страна каталога: {country}\n"
        f"Количество результатов: {results_limit}"
    )


def register_handlers(application):
    """Регистрация обработчиков команд и сообщений"""

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("search", search_command))
    application.add_handler(CommandHandler("favorites", favorites_command))
    application.add_handler(CommandHandler("settings", settings_command))

    application.add_handler(
        CallbackQueryHandler(
            add_to_favorites,
            pattern=r"^favorite_",
        )
    )

    application.add_handler(
        CallbackQueryHandler(
            settings_callback,
            pattern=r"^(country_|limit_)",
        )
    )

    application.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_text,
        )
    )
