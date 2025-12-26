import asyncio
import aiosqlite
from pathlib import Path

DB_PATH = Path("birthdays.db")

async def migrate():
    print("⏳ Starting migration...")
    async with aiosqlite.connect(DB_PATH) as db:
        # Add notifications_enabled
        try:
            await db.execute("ALTER TABLE users ADD COLUMN notifications_enabled INTEGER DEFAULT 1")
            print("✅ Added notifications_enabled column")
        except Exception as e:
            print(f"ℹ️ notifications_enabled column likely exists: {e}")
            
        # Add own_day
        try:
            await db.execute("ALTER TABLE users ADD COLUMN own_day INTEGER")
            print("✅ Added own_day column")
        except Exception as e:
            print(f"ℹ️ own_day column likely exists: {e}")

        # Add own_month
        try:
            await db.execute("ALTER TABLE users ADD COLUMN own_month INTEGER")
            print("✅ Added own_month column")
        except Exception as e:
            print(f"ℹ️ own_month column likely exists: {e}")
            
        # Add own_year
        try:
            await db.execute("ALTER TABLE users ADD COLUMN own_year INTEGER")
            print("✅ Added own_year column")
        except Exception as e:
            print(f"ℹ️ own_year column likely exists: {e}")
            
        await db.commit()
    print("🚀 Migration completed.")

if __name__ == "__main__":
    asyncio.run(migrate())
