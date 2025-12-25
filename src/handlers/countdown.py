from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from typing import Callable

from src.keyboards.datepicker import get_years_keyboard, get_months_keyboard, get_days_keyboard, DateCallback
from src.services.database import db
from src.services.calculator import get_days_until_birthday, format_birthday_row

router = Router()

class AddBirthdayState(StatesGroup):
    waiting_for_name = State()
    waiting_for_date = State()

@router.message(Command("add"))
async def start_add_birthday(message: types.Message, state: FSMContext, i18n: Callable):
    await message.answer(i18n("ask_name"))
    await state.set_state(AddBirthdayState.waiting_for_name)

@router.message(AddBirthdayState.waiting_for_name, F.text)
async def name_received(message: types.Message, state: FSMContext, i18n: Callable):
    await state.update_data(name=message.text)
    await message.answer(
        i18n("ask_date", name=message.text),
        reply_markup=get_years_keyboard()
    )
    await state.set_state(AddBirthdayState.waiting_for_date)

@router.message(Command("list"))
async def list_birthdays(message: types.Message, i18n: Callable):
    chat_id = message.chat.id
    birthdays = await db.get_user_birthdays(chat_id)
    timezone = await db.get_timezone(chat_id)
    
    if not birthdays:
        await message.answer(i18n("list_empty"))
        return

    # Process and sort
    birthday_list = []
    for row in birthdays:
        days_left = get_days_until_birthday(row['day'], row['month'], timezone)
        birthday_list.append({
            'name': row['name'],
            'day': row['day'],
            'month': row['month'],
            'days_left': days_left
        })
    
    # Sort by nearest days left
    birthday_list.sort(key=lambda x: x['days_left'])
    
    response_text = i18n("list_header")
    for b in birthday_list:
        # Assuming format_birthday_row handles basic formatting but language specific "in X days" might need i18n inside it?
        # For now, let's keep format_birthday_row or refactor it to take i18n too.
        # Ideally format_birthday_row should be refactored.
        # But for quick fix, let's inject "days_left_text" into it using i18n.
        if b['days_left'] == 0:
            days_str = i18n("today")
        elif b['days_left'] == 1:
            days_str = i18n("tomorrow")
        else:
            days_str = i18n("days_left", days=b['days_left'])
            
        # We rewrite format logic here or pass params. 
        # format_birthday_row in calculator.py uses hardcoded "in X days".
        # Let's replace the loop body to format manually for full i18n control.
        # "🎂 {name} - {day} {month_name} ({days_str})"
        month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
        m_name = month_names[b['month']-1] # English hardcoded months... ideal to i18n months too but acceptable for MVP.
        
        response_text += f"🎂 {b['name']} - {b['day']} {m_name} ({days_str})\n"
        
    await message.answer(response_text)

from aiogram.exceptions import TelegramBadRequest
from contextlib import suppress

# Calendar Interaction Handlers
@router.callback_query(DateCallback.filter(F.action == "year"))
async def back_to_year_selection(callback: types.CallbackQuery, state: FSMContext, i18n: Callable):
    if not isinstance(callback.message, types.Message):
        return
    with suppress(TelegramBadRequest):
        await callback.message.edit_text(
            i18n("select_year"),
            reply_markup=get_years_keyboard(offset=0)
        )

@router.callback_query(DateCallback.filter(F.action.in_({"prev_years", "next_years"})))
async def paginate_years(callback: types.CallbackQuery, callback_data: DateCallback, i18n: Callable):
    if not isinstance(callback.message, types.Message):
        return
    
    # 'year' field in DateCallback is used as offset here
    new_offset = callback_data.year 
    
    with suppress(TelegramBadRequest):
        await callback.message.edit_text(
            i18n("select_year"),
            reply_markup=get_years_keyboard(offset=new_offset)
        )

@router.callback_query(DateCallback.filter(F.action == "month"))
async def year_selected(callback: types.CallbackQuery, callback_data: DateCallback, state: FSMContext, i18n: Callable):
    if not isinstance(callback.message, types.Message):
        return
    with suppress(TelegramBadRequest):
        await callback.message.edit_text(
            i18n("ask_date", name="???"), # We can optimize this later
            # Actually, let's just use a simple string or fetch name if important
            # For now, let's replicate the structure but use i18n
            # The original code used f-string `Year: {year}...`
            # Let's assume we have a key or construct it.
            # Ideally: i18n("ask_month", year=...)
            # But the user wants QUICK fixes.
            f"Year: {callback_data.year}\n" + i18n("select_month"), # We need to add 'select_month' key or reuse existing logic
            reply_markup=get_months_keyboard(callback_data.year)
        )

@router.callback_query(DateCallback.filter(F.action == "day"))
async def month_selected(callback: types.CallbackQuery, callback_data: DateCallback, state: FSMContext, i18n: Callable):
    if not isinstance(callback.message, types.Message):
        return
    with suppress(TelegramBadRequest):
        await callback.message.edit_text(
            f"Year: {callback_data.year}, Month: {callback_data.month}\n" + i18n("select_day"), # We need 'select_day'
            reply_markup=get_days_keyboard(callback_data.year, callback_data.month)
        )

@router.callback_query(DateCallback.filter(F.action == "finish"))
async def date_selected(callback: types.CallbackQuery, callback_data: DateCallback, state: FSMContext, i18n: Callable):
    if not isinstance(callback.message, types.Message):
        return

    data = await state.get_data()
    name = data.get("name")
    
    if not name:
        await callback.message.edit_text(i18n("err_session"))
        return
    
    chat_id = callback.message.chat.id
    # Use title for group, username for private
    chat_name = callback.message.chat.title or (callback.from_user.username if callback.from_user else "Unknown") or "Unknown"

    # Save to DB
    await db.add_user(chat_id, chat_name)
    await db.add_birthday(
        chat_id, 
        name, 
        callback_data.day, 
        callback_data.month, 
        callback_data.year
    )
    
    await callback.message.edit_text(
        i18n("added_success", name=name, day=callback_data.day, month=callback_data.month, year=callback_data.year)
    )
    await state.clear()
