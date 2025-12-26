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
    Checks all users' birthdays and sends a consolidated notification if needed.
    """
    logging.info("⏳ Starting daily birthday check...")
    
    async with aiosqlite.connect(db.db_path) as conn:
        conn.row_factory = aiosqlite.Row
        
        # 1. Fetch all birthdays joined with user info
        async with conn.execute("""
            SELECT b.user_id, b.name, b.day, b.month, b.year, u.timezone, u.language, u.notifications_enabled 
            FROM birthdays b
            JOIN users u ON b.user_id = u.user_id
        """) as cursor:
            rows = await cursor.fetchall()

        # 2. Group by user_id
        users_data = {}
        for row in rows:
            uid = row['user_id']
            # Default to 1 (True) if NULL not handled by schema default yet
            notif = row['notifications_enabled']
            if notif is None: notif = 1
            
            if not notif:
                continue

            if uid not in users_data:
                users_data[uid] = {
                    'tz': row['timezone'] or "Asia/Tashkent",
                    'lang': row['language'] or "en",
                    'birthdays': []
                }
            users_data[uid]['birthdays'].append(row)

        today_global = date.today()

        # 3. Process each user
        for user_id, data in users_data.items():
            try:
                tz = pytz.timezone(data['tz'])
                now_local = datetime.now(tz)
                
                # Only send at 00:xx (Midnight)
                if now_local.hour != 0:
                    continue
                
                lang = data['lang']
                birthdays = data['birthdays']
                
                report_parts = [i18n_service.get_text("daily_report_header", lang=lang)]
                upcoming_reminders = []
                today_celebrations = []
                
                # Helper for next birthday date
                def get_next_date(b):
                    year = today_global.year
                    try:
                        bday = date(year, b['month'], b['day'])
                    except ValueError: bday = date(year, b['month'], 28)
                    if bday < today_global:
                        year += 1
                        try: bday = date(year, b['month'], b['day'])
                        except ValueError: bday = date(year, b['month'], 28)
                    return bday

                # Sort birthdays for the full list
                sorted_birthdays = sorted(birthdays, key=get_next_date)
                
                for b in sorted_birthdays:
                    next_bday = get_next_date(b)
                    days_left = (next_bday - today_global).days
                    
                    # 1. Reminders (0, 1, 3, 7 days)
                    if days_left == 0:
                        wish = await ai_service.generate_wish(b['name'], lang)
                        today_celebrations.append(wish if wish else f"🎉 {b['name']}!")
                    elif days_left in [1, 3, 7]:
                        time_str = ""
                        if days_left == 1: time_str = i18n_service.get_text("tomorrow", lang=lang)
                        else: time_str = i18n_service.get_text("days_left", lang=lang, days=days_left)
                        upcoming_reminders.append(f"🔔 {b['name']}: {time_str}")

                    # 2. Check Milestones
                    if days_left == 0 and b['year']:
                        birth_date = date(b['year'], b['month'], b['day'])
                        ms = milestone_service.check_milestone_today(birth_date, data['tz'])
                        if ms:
                            ms_type, ms_value = ms
                            today_celebrations.append(f"🌟 **{b['name']}** hit {ms_value:,} {ms_type}!")

                # Build the message
                if today_celebrations:
                    report_parts.append("\n" + "\n".join(today_celebrations))
                
                if upcoming_reminders:
                    report_parts.append("\n" + i18n_service.get_text("upcoming_section", lang=lang))
                    report_parts.append("\n".join(upcoming_reminders))
                
                # Full List Section
                report_parts.append("\n" + i18n_service.get_text("list_header", lang=lang))
                for b in sorted_birthdays:
                    next_bday = get_next_date(b)
                    days_left = (next_bday - today_global).days
                    age_str = ""
                    if b['year']:
                        age = next_bday.year - b['year']
                        age_str = f" ({i18n_service.get_text('age_years', lang=lang, age=age)})"
                    
                    d_left_str = i18n_service.get_text("today", lang=lang) if days_left == 0 else \
                                 i18n_service.get_text("tomorrow", lang=lang) if days_left == 1 else \
                                 i18n_service.get_text("days_left", lang=lang, days=days_left)
                    
                    report_parts.append(f"🎂 **{b['name']}**{age_str}\n   📅 {b['day']}/{b['month']}/{b['year'] or '?'} - {d_left_str}")

                # 4. Send the consolidated message
                await bot.send_message(user_id, "\n".join(report_parts))
                await asyncio.sleep(0.05)

            except Exception as e:
                logging.error(f"Error processing user {user_id}: {e}")

def start_scheduler(bot: Bot):
    # Check every hour
    scheduler.add_job(check_birthdays, 'cron', hour='*', minute=0, second=0, args=[bot])
    scheduler.start()
    logging.info("✅ Consolidated Scheduler started.")
