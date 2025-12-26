from apscheduler.schedulers.asyncio import AsyncIOScheduler
from aiogram import Bot
import logging
import asyncio
import pytz
import aiosqlite
from datetime import date, datetime

from src.services.database import db
from src.services.calculator import get_days_until_birthday
from src.services.ai_wishes import ai_service
from src.services.milestones import milestone_service
from src.middlewares.i18n import i18n_service

scheduler = AsyncIOScheduler()

async def check_birthdays(bot: Bot):
    """
    Checks all users' birthdays and sends notifications if needed.
    Runs every hour, but only processes if it's the target hour in user's timezone.
    """
    logging.info("⏳ Checking birthdays...")
    
    async with aiosqlite.connect(db.db_path) as conn:
        conn.row_factory = aiosqlite.Row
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
                    
                    # Ensure we only send once per day (00:00 is default)
                    if now_local.hour != 0:
                        continue

                    # 1. Check Birthday
                    days_left = get_days_until_birthday(day, month, tz_str)
                    
                    if days_left == 0:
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

                    # 2. Check Milestones
                    if year:
                        birth_date = date(year, month, day)
                        ms = milestone_service.check_milestone_today(birth_date, tz_str)
                        if ms:
                            ms_type, ms_value = ms
                            val_str = f"{ms_value:,}"
                            await bot.send_message(user_id, f"🌟 **WOW!**\n**{name}** hit a milestone today:\n\n🚀 **{val_str} {ms_type}**!")

                    await asyncio.sleep(0.05)
                    
                except Exception as e:
                    logging.error(f"Error checking birthday for user {row['user_id']}: {e}")

def start_scheduler(bot: Bot):
    # Check every hour
    scheduler.add_job(check_birthdays, 'cron', hour='*', minute=0, second=0, args=[bot])
    scheduler.start()
    logging.info("✅ Scheduler started (Midnight Chime).")
