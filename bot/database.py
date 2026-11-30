import sqlite3

DB_NAME = "musicbot.db"


def get_connection():
    """Создание подключения к БД"""
    return sqlite3.connect(DB_NAME)


def initialize_database():
    """Создание таблицы БД, если их ещё нет"""

    with get_connection() as connection:
        cursor = connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                country TEXT DEFAULT 'RU',
                results_limit INTEGER DEFAULT 10
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS favorites (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                track_name TEXT NOT NULL,
                artist_name TEXT NOT NULL,
                track_url TEXT,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)

        connection.commit()


def add_user(user_id):
    """Добавление пользователя, если его ещё нет"""

    with get_connection() as connection:
        connection.execute(
            "INSERT OR IGNORE INTO users (user_id) VALUES (?)",
            (user_id,),
        )


def get_user_settings(user_id):
    """Возврат настройки пользователя"""

    with get_connection() as connection:
        cursor = connection.execute(
            "SELECT country, results_limit FROM users WHERE user_id = ?",
            (user_id,),
        )
        return cursor.fetchone()


def update_user_settings(user_id, country, results_limit):
    """Обновление настройки пользователя"""

    with get_connection() as connection:
        connection.execute(
            """
            UPDATE users
            SET country = ?, results_limit = ?
            WHERE user_id = ?
            """,
            (country, results_limit, user_id),
        )


def add_favorite(user_id, track_name, artist_name, track_url):
    """Добавление композиции в избранное"""

    with get_connection() as connection:
        connection.execute(
            """
            INSERT INTO favorites
            (user_id, track_name, artist_name, track_url)
            VALUES (?, ?, ?, ?)
            """,
            (user_id, track_name, artist_name, track_url),
        )


def get_favorites(user_id):
    """Возврат избранных композиций пользователя"""

    with get_connection() as connection:
        cursor = connection.execute(
            """
            SELECT track_name, artist_name, track_url
            FROM favorites
            WHERE user_id = ?
            """,
            (user_id,),
        )
        return cursor.fetchall()
