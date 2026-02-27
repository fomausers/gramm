import aiosqlite

DB_PATH = 'game_bot.db'

import aiosqlite
import json

DB_PATH = 'game_bot.db'


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        # Основная таблица
        await db.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                name TEXT,
                username TEXT,
                balance INTEGER DEFAULT 0,
                last_bet TEXT DEFAULT '[]',
                daily_win INTEGER DEFAULT 0,
                last_bonus INTEGER DEFAULT 0
            )
        ''')

        # На случай, если таблица была создана раньше без этих колонок
        columns = [
            ("last_bet", "TEXT DEFAULT '[]'"),
            ("daily_win", "INTEGER DEFAULT 0"),
            ("last_bonus", "INTEGER DEFAULT 0")
        ]

        for col_name, col_type in columns:
            try:
                await db.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_type}")

            except:
                pass  # Если колонка уже есть, sqlite выдаст ошибку, мы её просто игнорируем

        await db.commit()


# В вашем файле database.py или там, где вы работаете с БД
async def set_games_status(chat_id: int, status: bool):
    # status: True (вкл), False (выкл)
    # Сохраняйте это значение в таблицу настроек чатов
    # Пример SQL: UPDATE chats SET games_enabled = ? WHERE chat_id = ?
    pass

async def is_games_enabled(chat_id: int) -> bool:
    # Пример SQL: SELECT games_enabled FROM chats WHERE chat_id = ?
    # Если чата нет в базе, по умолчанию можно возвращать True
    return True



async def get_last_bonus(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute('SELECT last_bonus FROM users WHERE user_id = ?', (user_id,)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0

async def update_bonus_time(user_id, timestamp):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('UPDATE users SET last_bonus = ? WHERE user_id = ?', (timestamp, user_id))
        await db.commit()

async def update_user(user_id, name, username):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute('''
            INSERT INTO users (user_id, name, username) 
            VALUES (?, ?, ?) 
            ON CONFLICT(user_id) DO UPDATE SET name=excluded.name, username=excluded.username
        ''', (user_id, name, username))
        await db.commit()

async def get_balance(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute('SELECT balance FROM users WHERE user_id = ?', (user_id,)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0

# --- НОВЫЕ ФУНКЦИИ ДЛЯ РУЛЕТКИ ---

async def add_balance(user_id, amount):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, user_id))
        await db.commit()

async def save_last_bet(user_id, items):
    async with aiosqlite.connect(DB_PATH) as db:
        # Сохраняем ставки в формате JSON
        await db.execute("UPDATE users SET last_bet = ? WHERE user_id = ?", (json.dumps(items), user_id))
        await db.commit()

async def get_last_bet(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT last_bet FROM users WHERE user_id = ?", (user_id,)) as cursor:
            row = await cursor.fetchone()
            if row and row[0]:
                return json.loads(row[0])
            return []

async def add_game_log(chat_id, win_num, win_color):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("INSERT INTO game_logs (chat_id, win_num, win_color) VALUES (?, ?, ?)", (chat_id, win_num, win_color))
        await db.commit()

async def get_game_logs(chat_id):
    async with aiosqlite.connect(DB_PATH) as db:
        # Берем 10 последних игр для команды "лог"
        async with db.execute("SELECT win_num, win_color FROM game_logs WHERE chat_id = ? ORDER BY id DESC LIMIT 10", (chat_id,)) as cursor:
            return await cursor.fetchall()

def get_currency_icon():
    return "GRAM" # Иконка или название твоей валюты

async def add_daily_win(user_id, amount):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET daily_win = daily_win + ? WHERE user_id = ?", (amount, user_id))
        await db.commit()

async def is_games_enabled(chat_id):
    # Пока что игры включены во всех чатах по умолчанию
    return True

async def update_user(user_id, name, username):
    async with aiosqlite.connect(DB_PATH) as db:
        # INSERT OR IGNORE создаст запись, если её нет.
        # UPDATE обновит имя/юзернейм, если они изменились.
        await db.execute('''
            INSERT INTO users (user_id, name, username) 
            VALUES (?, ?, ?) 
            ON CONFLICT(user_id) DO UPDATE SET name=excluded.name, username=excluded.username
        ''', (user_id, name, username))
        await db.commit()

async def get_balance(user_id):
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute('SELECT balance FROM users WHERE user_id = ?', (user_id,)) as cursor:
            row = await cursor.fetchone()
            return row[0] if row else 0