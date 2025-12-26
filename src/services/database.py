import aiosqlite
import logging
from typing import Optional
from pathlib import Path

DB_PATH = Path("birthdays.db")

class Database:
    def __init__(self, db_path: Path = DB_PATH):
        self.db_path = db_path

    async def create_tables(self):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    timezone TEXT DEFAULT 'Asia/Tashkent',
                    language TEXT DEFAULT 'en',
                    notifications_enabled INTEGER DEFAULT 1,
                    own_day INTEGER,
                    own_month INTEGER,
                    own_year INTEGER
                )
            """)
            await db.execute("""
                CREATE TABLE IF NOT EXISTS birthdays (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    name TEXT,
                    day INTEGER,
                    month INTEGER,
                    year INTEGER,
                    notification_preference TEXT DEFAULT 'daily',
                    FOREIGN KEY(user_id) REFERENCES users(user_id)
                )
            """)
            await db.commit()
            logging.info("Database tables created/verified.")

    async def add_user(self, user_id: int, username: Optional[str] = None, timezone: Optional[str] = None):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO users (user_id, username, timezone, notifications_enabled) 
                VALUES (?, ?, ?, 1)
                ON CONFLICT(user_id) DO UPDATE SET 
                    username=excluded.username,
                    timezone=COALESCE(excluded.timezone, users.timezone)
            """, (user_id, username, timezone))
            await db.commit()

    async def add_birthday(self, user_id: int, name: str, day: int, month: int, year: Optional[int] = None):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO birthdays (user_id, name, day, month, year)
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, name, day, month, year))
            await db.commit()

    async def delete_birthday(self, birthday_id: int, user_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "DELETE FROM birthdays WHERE id = ? AND user_id = ?",
                (birthday_id, user_id)
            )
            await db.commit()

    async def update_birthday(self, birthday_id: int, user_id: int, name: str, day: int, month: int, year: Optional[int] = None):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                """
                UPDATE birthdays 
                SET name = ?, day = ?, month = ?, year = ?
                WHERE id = ? AND user_id = ?
                """,
                (name, day, month, year, birthday_id, user_id)
            )
            await db.commit()

    async def get_user_birthdays(self, user_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM birthdays WHERE user_id = ?", (user_id,)) as cursor:
                return await cursor.fetchall()

    async def get_timezone(self, user_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT timezone FROM users WHERE user_id = ?", (user_id,)) as cursor:
                result = await cursor.fetchone()
                if result and result[0]:
                    return result[0]
                return "Asia/Tashkent"

    async def set_timezone(self, user_id: int, timezone: str):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE users SET timezone = ? WHERE user_id = ?", (timezone, user_id))
            await db.commit()

    async def get_language(self, user_id: int) -> Optional[str]:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT language FROM users WHERE user_id = ?", (user_id,)) as cursor:
                result = await cursor.fetchone()
                if result and result[0]:
                    return result[0]
                return None

    async def set_language(self, user_id: int, language: str):
        async with aiosqlite.connect(self.db_path) as db:
            # We must ensure user exists first? 
            # UPSERT is better.
            await db.execute("""
                INSERT INTO users (user_id, language) 
                VALUES (?, ?)
                ON CONFLICT(user_id) DO UPDATE SET language=excluded.language
            """, (user_id, language))
            await db.commit()

    async def set_notifications(self, user_id: int, enabled: bool):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("UPDATE users SET notifications_enabled = ? WHERE user_id = ?", (1 if enabled else 0, user_id))
            await db.commit()

    async def get_notification_status(self, user_id: int) -> bool:
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT notifications_enabled FROM users WHERE user_id = ?", (user_id,)) as cursor:
                res = await cursor.fetchone()
                return bool(res[0]) if res else True

    async def set_own_birthday(self, user_id: int, day: int, month: int, year: Optional[int]):
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                UPDATE users SET own_day = ?, own_month = ?, own_year = ? WHERE user_id = ?
            """, (day, month, year, user_id))
            await db.commit()

    async def get_own_birthday(self, user_id: int):
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT own_day, own_month, own_year FROM users WHERE user_id = ?", (user_id,)) as cursor:
                return await cursor.fetchone()

    async def get_all_birthdays(self):
        """Fetch ALL birthdays for scheduler checks"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            async with db.execute("SELECT * FROM birthdays") as cursor:
                rows = await cursor.fetchall()
                return [dict(row) for row in rows]
    
    # ==================== Admin Methods ====================
    
    async def get_all_user_ids(self):
        """Get all user IDs for broadcast"""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute("SELECT user_id FROM users") as cursor:
                rows = await cursor.fetchall()
                return [row[0] for row in rows]
    
    async def get_users_by_language(self, language: str):
        """Get user IDs filtered by language"""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT user_id FROM users WHERE language = ?",
                (language,)
            ) as cursor:
                rows = await cursor.fetchall()
                return [row[0] for row in rows]
    
    async def get_users_by_timezone(self, timezone: str):
        """Get user IDs filtered by timezone"""
        async with aiosqlite.connect(self.db_path) as db:
            async with db.execute(
                "SELECT user_id FROM users WHERE timezone = ?",
                (timezone,)
            ) as cursor:
                rows = await cursor.fetchall()
                return [row[0] for row in rows]
    
    async def get_user_stats(self):
        """Get bot statistics"""
        async with aiosqlite.connect(self.db_path) as db:
            # Total users
            async with db.execute("SELECT COUNT(*) FROM users") as cursor:
                total_users = (await cursor.fetchone())[0]
            
            # Total birthdays
            async with db.execute("SELECT COUNT(*) FROM birthdays") as cursor:
                total_birthdays = (await cursor.fetchone())[0]
            
            # Users by language
            async with db.execute(
                "SELECT language, COUNT(*) FROM users GROUP BY language"
            ) as cursor:
                lang_rows = await cursor.fetchall()
                by_language = {row[0] or 'en': row[1] for row in lang_rows}
            
            return {
                'total_users': total_users,
                'total_birthdays': total_birthdays,
                'by_language': by_language
            }

db = Database()
