from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot
import logging
import asyncio
import pytz
import aiosqlite

from src.services.database import db
from src.services.calculator import get_days_until_birthday

scheduler = AsyncIOScheduler()

from src.services.ai_wishes import ai_service
from src.services.milestones import milestone_service
from src.middlewares.i18n import i18n_service
from datetime import date, datetime

# ... (imports)

async def check_birthdays(bot: Bot):
    """
    Checks all users' birthdays and sends notifications if needed.
    """
    logging.info("⏳ Checking birthdays...")
    
    async with aiosqlite.connect(db.db_path) as conn:
        conn.row_factory = aiosqlite.Row
        # Get all birthdays joined with user info
        async with conn.execute("""
            SELECT b.user_id, b.name, b.day, b.month, b.year, u.timezone, u.language 
            FROM birthdays b
            JOIN users u ON b.user_id = u.user_id
        """) as cursor:
            rows = await cursor.fetchall()
            
            for row in rows:
                try:
                    user_id = row['user_id']
                    name = row['name']
                    day = row['day']
                    month = row['month']
                    year = row['year']
                    tz_str = row['timezone'] or "Asia/Tashkent"
                    lang = row['language'] or "en"
                    
                    # 0. CHECK TIME: Only notify if it is 00:xx (Midnight) in user's timezone
                    tz = pytz.timezone(tz_str)
                    now_local = datetime.now(tz)
                    
                    # Ensure we only send once per day (at 12:00)
                    if now_local.hour != 12:
                        continue

                    # 1. Check Birthday
                    days_left = get_days_until_birthday(day, month, tz_str)
                    print(f"DEBUG: Checking {name} ({day}/{month}), days_left={days_left}")
                    
                    # Logic: Notify if today (0), tomorrow (1), or in 3 days (3)
                    if days_left == 0:
                        print(f"DEBUG: Match found for {name}! Sending today notification.")
                        # Try AI Wish first
                        wish = await ai_service.generate_wish(name, lang)
                        if wish:
                            await bot.send_message(user_id, wish)
                        else:
                            msg = i18n_service.get_text("today", lang=lang) + f" {name}!"
                            await bot.send_message(user_id, f"🎉 {msg} 🎂")
                            
                    elif days_left == 1:
                        msg = i18n_service.get_text("tomorrow", lang=lang)
                        await bot.send_message(user_id, f"⏳ {name}: {msg}")
                        
                    elif days_left == 3:
                        msg = i18n_service.get_text("days_left", lang=lang, days=3)
                        await bot.send_message(user_id, f"📅 {name}: {msg}")

                    # 2. Check Milestones (Only if year exists)
                    if year:
                        birth_date = date(year, month, day)
                        ms = milestone_service.check_milestone_today(birth_date, tz_str)
                        if ms:
                            ms_type, ms_value = ms
                             # Format nice message
                            val_str = f"{ms_value:,}"
                            await bot.send_message(user_id, f"🌟 **WOW!**\n**{name}** hit a milestone today:\n\n🚀 **{val_str} {ms_type}**!")

                    # Sleep slightly to avoid flood limits if many messages
                    await asyncio.sleep(0.05)
                    
                except Exception as e:
                    logging.error(f"Error checking birthday for user {row['user_id']}: {e}")

# Need to import aiosqlite here since we used it inside function (or use db wrapper)
# aiosqlite is already imported at top level if we add it there.

def start_scheduler(bot: Bot):
    # Run check EVERY HOUR at minute 0, second 0.
    # We filter purely by "Is it midnight for this user?" inside the function.
    
    scheduler.add_job(check_birthdays, 'cron', hour='*', minute=0, second=0, args=[bot])
    
    from datetime import timedelta
    # Also add a startup job for testing (runs 5 seconds after start)
    scheduler.add_job(check_birthdays, 'date', run_date=datetime.now() + timedelta(seconds=5), args=[bot])
    
    scheduler.start()
    logging.info("✅ Scheduler started (Hourly Chime).")
