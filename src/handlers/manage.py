from aiogram import Router, F, types
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardRemove
from typing import Callable
from datetime import date

from src.services.database import db
from src.states import AddBirthday
from src.keyboards.datepicker import get_years_keyboard, get_months_keyboard, get_days_keyboard, DateCallback

router = Router()

# ==================== Keyboard Button Handlers ====================
@router.message(F.text.in_(["➕ Qo'shish", "➕ Добавить", "➕ Add Birthday", "➕ Қўшиш"]), StateFilter("*"))
async def btn_add(message: types.Message, state: FSMContext, i18n: Callable):
    """Handle 'Add' button press"""
    await state.clear()
    await cmd_add_start(message, state, i18n)


@router.message(F.text.in_(["📅 Ro'yxat", "📅 Список", "📅 List", "📅 Рўйхаat"]), StateFilter("*"))
async def btn_list(message: types.Message, i18n: Callable, state: FSMContext):
    """Handle 'List' button press"""
    await state.clear()
    await cmd_list(message, i18n)


@router.message(F.text.in_(["🗑 O'chirish", "🗑 Удалить", "🗑 Delete", "🗑 Ўчириш"]), StateFilter("*"))
async def btn_delete(message: types.Message, i18n: Callable, state: FSMContext):
    """Handle 'Delete' button press"""
    await state.clear()
    await cmd_delete(message, i18n)


@router.message(F.text.in_(["⚙️ Sozlamalar", "⚙️ Settings", "⚙️ Настройки", "⚙️ Созламалар"]), StateFilter("*"))
async def btn_settings(message: types.Message, i18n: Callable, state: FSMContext):
    """Handle 'Settings' button press"""
    await state.clear()
    from src.keyboards.language import get_language_keyboard
    
    await message.answer(
        i18n("settings_menu"),
        reply_markup=get_language_keyboard()
    )


# ==================== /list ====================
@router.message(Command("list"))
async def cmd_list(message: types.Message, i18n: Callable):
    """Show all birthdays for this chat"""
    chat_id = message.chat.id
    birthdays = await db.get_user_birthdays(chat_id)
    
    if not birthdays:
        await message.answer(i18n("list_empty"))
        return
    
    # Sort by next occurrence
    today = date.today()
    
    def next_birthday_date(b):
        """Calculate next occurrence of birthday"""
        year = today.year
        try:
            bday = date(year, b['month'], b['day'])
        except ValueError:
            # Handle leap year edge case (Feb 29)
            bday = date(year, b['month'], 28)
        
        if bday < today:
            year += 1
            try:
                bday = date(year, b['month'], b['day'])
            except ValueError:
                bday = date(year, b['month'], 28)
        
        return bday
    
    birthdays_sorted = sorted(birthdays, key=next_birthday_date)
    
    text = i18n("list_header")
    
    for b in birthdays_sorted:
        next_bday = next_birthday_date(b)
        days_left = (next_bday - today).days
        
        if days_left == 0:
            days_str = i18n("today")
        elif days_left == 1:
            days_str = i18n("tomorrow")
        else:
            days_str = i18n("days_left", days=days_left)
        
        age_str = ""
        if b['year']:
            age = next_bday.year - b['year']
            age_str = f" ({i18n('age_years', age=age)})"
        
        text += f"🎂 **{b['name']}**{age_str}\n"
        text += f"   📅 {b['day']}/{b['month']}/{b['year'] if b['year'] else '?'} - {days_str}\n\n"
    
    await message.answer(text)


# ==================== /add with Datepicker ====================
@router.message(Command("add"))
async def cmd_add_start(message: types.Message, state: FSMContext, i18n: Callable):
    """Start add birthday conversation"""
    await state.set_state(AddBirthday.name)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=i18n("btn_cancel"), callback_data=DateCallback(action="cancel", year=0, month=0, day=0).pack())]
    ])
    await message.answer(i18n("ask_name"), reply_markup=kb)


@router.message(AddBirthday.name)
async def process_name(message: types.Message, state: FSMContext, i18n: Callable):
    """Process name input and show year picker"""
    name = message.text.strip()
    
    if not name or len(name) > 100:
        await message.answer(i18n("error_name_length"))
        return
    
    await state.update_data(name=name)
    await state.set_state(AddBirthday.date)
    
    await message.answer(
        i18n("ask_date", name=name),
        reply_markup=get_years_keyboard(i18n=i18n)
    )


# Datepicker callback handlers
@router.callback_query(DateCallback.filter(F.action == "month"))
async def select_month(callback: types.CallbackQuery, callback_data: DateCallback, state: FSMContext, i18n: Callable):
    """Year selected, show month picker"""
    year = callback_data.year
    await state.update_data(year=year)
    
    await callback.message.edit_text(
        i18n("select_month_prompt", year=year),
        reply_markup=get_months_keyboard(year, i18n=i18n)
    )
    await callback.answer()


@router.callback_query(DateCallback.filter(F.action == "day"))
async def select_day(callback: types.CallbackQuery, callback_data: DateCallback, state: FSMContext, i18n: Callable):
    """Month selected, show day picker"""
    year = callback_data.year
    month = callback_data.month
    await state.update_data(month=month)
    
    month_name = i18n(f"month_full_{month}")
    
    await callback.message.edit_text(
        i18n("select_day_prompt", year=year, month=month_name),
        reply_markup=get_days_keyboard(year, month, i18n=i18n)
    )
    await callback.answer()


@router.callback_query(DateCallback.filter(F.action == "finish"))
async def finish_add(callback: types.CallbackQuery, callback_data: DateCallback, state: FSMContext, i18n: Callable):
    """Day selected, save birthday"""
    data = await state.get_data()
    name = data.get('name')
    year = callback_data.year
    month = callback_data.month
    day = callback_data.day
    
    chat_id = callback.message.chat.id
    
    await db.add_birthday(chat_id, name, day, month, year if year != 0 else None)
    await state.clear()
    
    year_str = str(year) if year != 0 else "?"
    await callback.message.edit_text(
        i18n("added_success", name=name, day=day, month=month, year=year_str)
    )
    await callback.answer("✅ Qo'shildi!")


@router.callback_query(DateCallback.filter(F.action.in_(["next_years", "prev_years"])))
async def navigate_years(callback: types.CallbackQuery, callback_data: DateCallback, i18n: Callable):
    """Navigate between year pages"""
    offset = callback_data.year
    await callback.message.edit_reply_markup(reply_markup=get_years_keyboard(offset, i18n=i18n))
    await callback.answer()


# ==================== /delete ====================
@router.message(Command("delete"))
async def cmd_delete(message: types.Message, i18n: Callable):
    """Show birthdays with delete buttons"""
    chat_id = message.chat.id
    birthdays = await db.get_user_birthdays(chat_id)
    
    if not birthdays:
        await message.answer(i18n("list_empty"))
        return
    
    # Create inline keyboard with delete buttons
    keyboard = []
    for b in birthdays:
        year_str = f" ({b['year']})" if b['year'] else ""
        btn_text = f"🗑 {b['name']}{year_str} - {b['day']}/{b['month']}"
        keyboard.append([
            InlineKeyboardButton(
                text=btn_text,
                callback_data=f"delete_{b['id']}"
            )
        ])
    
    kb = InlineKeyboardMarkup(inline_keyboard=keyboard)
    await message.answer(i18n("delete_select"), reply_markup=kb)


@router.callback_query(F.data.startswith("delete_"))
async def process_delete(callback: types.CallbackQuery, i18n: Callable):
    """Handle delete button press"""
    birthday_id = int(callback.data.split("_")[1])
    chat_id = callback.message.chat.id
    
    try:
        await db.delete_birthday(birthday_id, chat_id)
        await callback.answer(i18n("delete_confirmed"), show_alert=True)
        await callback.message.edit_text(i18n("deleted_success"))
    except Exception as e:
        await callback.answer(f"❌ Xatolik: {e}", show_alert=True)


    await message.answer(
        i18n("settings_menu"),
        reply_markup=get_language_keyboard()
    )
