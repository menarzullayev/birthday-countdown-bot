from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.filters.callback_data import CallbackData
from typing import Callable, Optional
from datetime import date
from src.services.database import db
from src.services.milestones import milestone_service

router = Router()

class MilestoneSelectCallback(CallbackData, prefix="mlst"):
    user_id: int
    b_id: int # birthday ID

@router.message(Command("milestones"))
async def cmd_milestones(message: types.Message, i18n: Callable):
    # 1. Fetch all birthdays for this user
    birthdays = await db.get_user_birthdays(message.chat.id)
    
    if not birthdays:
        await message.answer(i18n("list_empty"))
        return

    # 2. Show keyboard to select person
    builder = InlineKeyboardBuilder()
    
    for b in birthdays:
        # Only show people with valid YEAR (required for age calc)
        if b['year']:
            builder.button(
                text=f"{b['name']} ({b['year']})", 
                callback_data=MilestoneSelectCallback(user_id=message.chat.id, b_id=b['id'])
            )
            
    if not builder.buttons:  # Might happen if all birthdays rely on null year? (If we allowed that)
        # But for now let's assume valid year is required for milestones.
        await message.answer("⚠ Milestones require birth year to be set. Please check your list.")
        return

    builder.adjust(1)
    await message.answer(i18n("milestone_select"), reply_markup=builder.as_markup())

@router.callback_query(MilestoneSelectCallback.filter())
async def milestone_selected(callback: types.CallbackQuery, callback_data: MilestoneSelectCallback, i18n: Callable):
    # 1. Get Details
    # We need to fetch birthday details (name, day, month, year) from DB by ID?
    # db.get_user_birthdays returns list. We can iterate or add get_birthday_by_id.
    # For MVP, let's just fetch all and filter.
    
    birthdays = await db.get_user_birthdays(callback.message.chat.id)
    target = next((b for b in birthdays if b['id'] == callback_data.b_id), None)
    
    if not target:
        await callback.answer("Not found", show_alert=True)
        return

    # 2. Calculate
    birth_date = date(target['year'], target['month'], target['day'])
    timezone = await db.get_timezone(callback.message.chat.id)
    
    milestones = milestone_service.get_next_milestones(birth_date, timezone, limit=5)
    
    # 3. Format Output
    text = i18n("milestone_header", name=target['name'])
    
    if not milestones:
        text += i18n("milestone_empty")
    else:
        for m in milestones:
            # Format types decently
            fancy_type = {
                "days": "Days",
                "weeks": "Weeks",
                "seconds": "Seconds"
            }.get(m['type'], m['type'])
            
            # Format large numbers
            val_str = f"{m['value']:,}"
            
            text += i18n("milestone_row", 
                         type=fancy_type, 
                         value=val_str, 
                         date=m['date'].strftime("%Y-%m-%d"), 
                         diff=m['diff_days'])
            
    await callback.message.edit_text(text)
