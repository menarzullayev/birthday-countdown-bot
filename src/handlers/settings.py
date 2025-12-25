from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from timezonefinder import TimezoneFinder
from typing import Callable

from src.services.database import db
from src.keyboards.language import get_language_keyboard, LanguageCallback

router = Router()

@router.message(Command("language"))
async def cmd_language(message: types.Message, i18n: Callable):
    await message.answer(i18n("select_lang"), reply_markup=get_language_keyboard())

@router.callback_query(LanguageCallback.filter())
async def language_selected(callback: types.CallbackQuery, callback_data: LanguageCallback, i18n: Callable):
    lang_code = callback_data.code
    chat_id = callback.message.chat.id
    
    # Update DB
    await db.add_user(chat_id) # Ensure user exists
    await db.set_language(chat_id, lang_code)
    
    # We need to manually fetch new text because i18n middleware injected OLD language for this request
    # Or we can just use the key and let next request catch up?
    # Better to show response in NEW language.
    # We can ask i18n_service directly? 
    # But i18n callable is bound to old lang.
    # Let's rely on standard 'i18n' but we know next message will be correct.
    # For this message, we can just hardcode or reuse i18n but pass lang?
    # Our i18n middleware helper `gettext` sets lang_code in closure.
    # Ideally our i18n service should be importable.
    
    # Let's simple edit: "Language changed to ...". The key 'lang_saved' exists.
    # To show it in NEW language immediately, we arguably should fetch it manually.
    # But for MVP, showing it in old language OR new (if we cheat) is fine.
    # Actually, let's just use the injected one. It will be in OLD language.
    # "Language changed to X". 
    
    await callback.message.edit_text(f"✅ Til o'zgartirildi: **{lang_code}**")


@router.message(Command("timezone"))
async def cmd_timezone(message: types.Message):
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="📍 Share Location", request_location=True)]],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    await message.answer(
        "🌍 **Timezone Settings**\n\n"
        "To ensure I send notifications at the right time, I need to know your location.\n"
        "Please click the button below to share your location (or send it manually).",
        reply_markup=kb
    )

@router.message(F.location)
async def handle_location(message: types.Message):
    if not message.location or not message.chat:
        return

    tf = TimezoneFinder()
    lat = message.location.latitude
    lng = message.location.longitude
    
    timezone_str = tf.timezone_at(lng=lng, lat=lat)
    
    if timezone_str:
        chat_id = message.chat.id
        # Use title for group, username for private
        user_display = "Unknown"
        if message.chat.title:
            user_display = message.chat.title
        elif message.from_user and message.from_user.username:
            user_display = message.from_user.username

        await db.add_user(chat_id, user_display, timezone_str)  # Ensure chat exists
        await db.set_timezone(chat_id, timezone_str)
        
        await message.answer(
            f"✅ **Timezone Set!**\n\nYour timezone is detected as: `{timezone_str}`\n"
            "Birthdays will be calculated according to this time.",
            reply_markup=ReplyKeyboardRemove()
        )
    else:
        await message.answer(
            "❌ Could not determine timezone from this location. Please try again.",
            reply_markup=ReplyKeyboardRemove()
        )
