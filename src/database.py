import sqlite3
from datetime import datetime
from typing import Optional, List, Dict, Any
from contextlib import contextmanager

try:
    from src.config import DB_PATH, TIMEZONE
except ImportError:
    from config import DB_PATH, TIMEZONE


class ReminderDatabase:
    def __init__(self):
        self.db_path = DB_PATH
        self.scheduler = None
        self.init_db()

    def init_scheduler(self):
        """Пустая функция для совместимости"""
        pass

    @contextmanager
    def get_connection(self):
        """Контекстный менеджер для соединения с БД"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def init_db(self):
        """Инициализация базы данных"""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    registered_at TIMESTAMP
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS reminders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    text TEXT NOT NULL,
                    remind_at TIMESTAMP NOT NULL,
                    created_at TIMESTAMP NOT NULL,
                    status TEXT DEFAULT 'active',
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            ''')

            # Проверяем наличие колонки recurring
            cursor.execute("PRAGMA table_info(reminders)")
            columns = [column[1] for column in cursor.fetchall()]

            if 'recurring' not in columns:
                try:
                    cursor.execute('ALTER TABLE reminders ADD COLUMN recurring TEXT')
                    print("✅ Добавлена колонка recurring в таблицу reminders")
                except Exception as e:
                    print(f"⚠️ Ошибка при добавлении колонки recurring: {e}")

            if 'notified' not in columns:
                try:
                    cursor.execute('ALTER TABLE reminders ADD COLUMN notified BOOLEAN DEFAULT 0')
                    print("✅ Добавлена колонка notified в таблицу reminders")
                except Exception as e:
                    print(f"⚠️ Ошибка при добавлении колонки notified: {e}")

    async def add_user(self, user_id: int, username: str = None,
                       first_name: str = None, last_name: str = None):
        """Добавление нового пользователя"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT OR IGNORE INTO users 
                (user_id, username, first_name, last_name, registered_at)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, username, first_name, last_name, datetime.now()))

    async def add_reminder(self, user_id: int, text: str, remind_at: datetime,
                           recurring: str = None) -> int:
        """Добавление нового напоминания"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO reminders 
                (user_id, text, remind_at, created_at, recurring)
                VALUES (?, ?, ?, ?, ?)
            ''', (user_id, text, remind_at, datetime.now(), recurring))
            return cursor.lastrowid

    async def get_user_reminders(self, user_id: int) -> List[Dict]:
        """Получение всех напоминаний пользователя"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                SELECT * FROM reminders 
                WHERE user_id = ? AND status = 'active'
                ORDER BY remind_at ASC
            ''', (user_id,))
            return [dict(row) for row in cursor.fetchall()]

    async def get_reminder(self, reminder_id: int) -> Optional[Dict]:
        """Получение конкретного напоминания"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('SELECT * FROM reminders WHERE id = ?', (reminder_id,))
            row = cursor.fetchone()
            return dict(row) if row else None

    async def delete_reminder(self, reminder_id: int) -> bool:
        """Удаление напоминания"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('DELETE FROM reminders WHERE id = ?', (reminder_id,))
            return cursor.rowcount > 0

    async def complete_reminder(self, reminder_id: int):
        """Отметить напоминание как выполненное"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE reminders 
                SET status = 'completed', notified = 1
                WHERE id = ?
            ''', (reminder_id,))


db = ReminderDatabase()