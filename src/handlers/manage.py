from aiogram import Router, F, types
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, ReplyKeyboardRemove
from typing import Callable, List
from datetime import date

from src.services.database import db
from src.states import AddBirthday
from src.keyboards.datepicker import get_years_keyboard, get_months_keyboard, get_days_keyboard, DateCallback
from src.locales import MESSAGES

router = Router()

def get_btn_texts(key: str) -> List[str]:
    """Helper to get all translations for a button key"""
    texts = []
    for lang in MESSAGES:
        val = MESSAGES[lang].get(key)
        if val:
            texts.append(val)
    return texts

# ==================== Keyboard Button Handlers (GLOBAL PRIORITY) ====================
# We use StateFilter("*") to ensure these catch buttons even if in a state.
# They must be BEFORE state-specific text handlers.

@router.message(F.text.in_(get_btn_texts("btn_add")), StateFilter("*"))
async def btn_add_handler(message: types.Message, state: FSMContext, i18n: Callable):
    await state.clear()
    await cmd_add_start(message, state, i18n)

@router.message(F.text.in_(get_btn_texts("btn_list")), StateFilter("*"))
async def btn_list_handler(message: types.Message, state: FSMContext, i18n: Callable):
    await state.clear()
    await cmd_list(message, i18n)

@router.message(F.text.in_(get_btn_texts("btn_delete")), StateFilter("*"))
async def btn_delete_handler(message: types.Message, state: FSMContext, i18n: Callable):
    await state.clear()
    await cmd_delete(message, i18n)

@router.message(F.text.in_(get_btn_texts("btn_settings")), StateFilter("*"))
async def btn_settings_handler(message: types.Message, state: FSMContext, i18n: Callable):
    await state.clear()
    from src.handlers.settings import get_settings_keyboard
    kb = await get_settings_keyboard(message.chat.id, i18n)
    await message.answer(i18n("settings_menu"), reply_markup=kb)

# ==================== /list ====================
@router.message(Command("list"), StateFilter("*"))
async def cmd_list(message: types.Message, i18n: Callable):
    chat_id = message.chat.id
    birthdays = await db.get_user_birthdays(chat_id)
    
    if not birthdays:
        await message.answer(i18n("list_empty"))
        return
    
    today = date.today()
    
    def next_birthday_date(b):
        year = today.year
        try:
            bday = date(year, b['month'], b['day'])
        except ValueError:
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
@router.message(Command("add"), StateFilter("*"))
async def cmd_add_start(message: types.Message, state: FSMContext, i18n: Callable):
    await state.set_state(AddBirthday.name)
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=i18n("btn_cancel"), callback_data=DateCallback(action="cancel", year=0, month=0, day=0).pack())]
    ])
    await message.answer(i18n("ask_name"), reply_markup=kb)

@router.message(AddBirthday.name, F.text)
async def process_name(message: types.Message, state: FSMContext, i18n: Callable):
    name = message.text.strip()
    
    # Check if this name is actually a button (should have been caught above, but just in case)
    all_btns = []
    for k in ["btn_add", "btn_list", "btn_delete", "btn_settings"]:
        all_btns.extend(get_btn_texts(k))
    
    if name in all_btns:
        # This shouldn't happen if handlers are ordered correctly, but if it does:
        # Re-route to correct handler? Or just ignore?
        # Let's just return. The correct handler SHOULD have fired if it was registered first.
        return

    if not name or len(name) > 100:
        await message.answer(i18n("error_name_length"))
        return
    
    await state.update_data(name=name)
    await state.set_state(AddBirthday.date)
    await message.answer(i18n("ask_date", name=name), reply_markup=get_years_keyboard(i18n=i18n))

# ==================== /delete ====================
@router.message(Command("delete"), StateFilter("*"))
async def cmd_delete(message: types.Message, i18n: Callable):
    chat_id = message.chat.id
    birthdays = await db.get_user_birthdays(chat_id)
    
    if not birthdays:
        await message.answer(i18n("list_empty"))
        return
    
    keyboard = []
    for b in birthdays:
        year_str = f" ({b['year']})" if b['year'] else ""
        btn_text = f"🗑 {b['name']}{year_str} - {b['day']}/{b['month']}"
        keyboard.append([InlineKeyboardButton(text=btn_text, callback_data=f"delete_{b['id']}")])
    
    await message.answer(i18n("delete_select"), reply_markup=InlineKeyboardMarkup(inline_keyboard=keyboard))

@router.callback_query(F.data.startswith("delete_"))
async def process_delete(callback: types.CallbackQuery, i18n: Callable):
    birthday_id = int(callback.data.split("_")[1])
    chat_id = callback.message.chat.id
    try:
        await db.delete_birthday(birthday_id, chat_id)
        await callback.answer(i18n("delete_confirmed"), show_alert=True)
        await callback.message.edit_text(i18n("deleted_success"))
    except Exception as e:
        await callback.answer(f"❌ Error: {e}", show_alert=True)

# ==================== Datepicker Callbacks ====================
@router.callback_query(DateCallback.filter(F.action == "month"))
async def select_month(callback: types.CallbackQuery, callback_data: DateCallback, state: FSMContext, i18n: Callable):
    year = callback_data.year
    await state.update_data(year=year)
    await callback.message.edit_text(i18n("select_month_prompt", year=year), reply_markup=get_months_keyboard(year, i18n=i18n))
    await callback.answer()

@router.callback_query(DateCallback.filter(F.action == "day"))
async def select_day(callback: types.CallbackQuery, callback_data: DateCallback, state: FSMContext, i18n: Callable):
    year = callback_data.year
    month = callback_data.month
    await state.update_data(month=month)
    month_name = i18n(f"month_full_{month}")
    await callback.message.edit_text(i18n("select_day_prompt", year=year, month=month_name), reply_markup=get_days_keyboard(year, month, i18n=i18n))
    await callback.answer()

@router.callback_query(DateCallback.filter(F.action == "finish"))
async def finish_add(callback: types.CallbackQuery, callback_data: DateCallback, state: FSMContext, i18n: Callable):
    data = await state.get_data()
    is_own = data.get('is_own_birthday', False)
    
    if is_own:
        # Save Own Birthday
        chat_id = callback.message.chat.id
        day, month, year = callback_data.day, callback_data.month, callback_data.year
        await db.set_own_birthday(chat_id, day, month, year if year != 0 else None)
        await state.clear()
        
        # Confirmation message
        date_str = f"{day}/{month}/{year if year != 0 else '????'}"
        await callback.message.edit_text(i18n("my_birthday_set", day=day, month=month, year=year if year != 0 else "?"))
    else:
        # Standard Add Birthday
        name = data.get('name')
        if not name:
            await callback.answer(i18n("err_session"), show_alert=True)
            return
        await db.add_birthday(callback.message.chat.id, name, callback_data.day, callback_data.month, callback_data.year if callback_data.year != 0 else None)
        await state.clear()
        await callback.message.edit_text(i18n("added_success", name=name, day=callback_data.day, month=callback_data.month, year=callback_data.year if callback_data.year != 0 else "?"))
    
    await callback.answer()

@router.callback_query(DateCallback.filter(F.action.in_(["next_years", "prev_years"])))
async def navigate_years(callback: types.CallbackQuery, callback_data: DateCallback, i18n: Callable):
    await callback.message.edit_reply_markup(reply_markup=get_years_keyboard(callback_data.year, i18n=i18n))
    await callback.answer()
