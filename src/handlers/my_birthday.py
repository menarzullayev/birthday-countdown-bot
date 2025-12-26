from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from typing import Callable

from src.services.database import db
from src.services.calculator import get_days_until_birthday
from src.keyboards.datepicker import get_years_keyboard
from src.handlers.manage import DatePickerState, process_year, process_month, process_day
from src.handlers.manage import get_btn_texts
from datetime import date

router = Router()

# reuse DatePickerState but we need to know we are editing "own" birthday
# We can use a flag in state data: 'is_own_birthday' = True

@router.message(F.text.in_(get_btn_texts("btn_my_birthday")))
async def btn_my_birthday_handler(message: types.Message, state: FSMContext, i18n: Callable):
    user_id = message.chat.id
    row = await db.get_own_birthday(user_id)
    
    if row and row['own_day'] and row['own_month']:
        # Show stats
        day, month, year = row['own_day'], row['own_month'], row['own_year']
        # Calculate stats
        today = date.today()
        days_until = get_days_until_birthday(day, month)
        
        # Calculate days since (approx, or strictly based on last bday)
        # Logic: if days_until is X, then days_since is 365 - X (roughly)
        # Or better: find last occurrence
        this_year_bday = date(today.year, month, day)
        if this_year_bday > today:
            last_bday = date(today.year - 1, month, day)
        else:
            last_bday = this_year_bday
            
        days_since = (today - last_bday).days
        
        date_str = f"{day}/{month}/{year if year else '????'}"
        msg = i18n("my_birthday_stat", date=date_str, days=days_until, ago=days_since)
        
        # Add a button to "Edit My Birthday"? For now just show info.
        # Simple re-entry to edit:
        # await message.answer(msg)
        # return
        
        # Let's just always offer to set it if they click the button, 
        # but maybe show current info first?
        # User request implies Q&A format.
        # "How many days until my birthday?" -> Answer
        # But here we are binding to a button.
        await message.answer(msg)
    else:
        # Not set, start setting flow
        await start_set_own_birthday(message, state, i18n)

async def start_set_own_birthday(message: types.Message, state: FSMContext, i18n: Callable):
    await state.clear()
    await state.update_data(is_own_birthday=True, name="Me") # name dummy
    await message.answer(i18n("my_birthday_prompt"), reply_markup=get_years_keyboard(i18n, 2024))
    await state.set_state(DatePickerState.waiting_for_year)

# We need to hook into the existing state machine in manage.py
# The existing handlers for year/month/day need to check `is_own_birthday` flag.
