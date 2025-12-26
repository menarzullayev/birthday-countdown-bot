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
    await db.add_user(chat_id)
    await db.set_language(chat_id, lang_code)
    
    # Simple success message in the language that was just selected
    # We can fetch it manually from MESSAGES since we have the code
    from src.locales import MESSAGES
    success_msg = MESSAGES.get(lang_code, MESSAGES["en"]).get("lang_saved", "Language saved.")
    
    # Also get language name to display
    lang_names = {"en": "English", "uz": "O'zbekcha", "ru": "Русский", "uz_cyrl": "Ўзбекча (Кирилл)"}
    lang_name = lang_names.get(lang_code, lang_code)
    
    await callback.message.edit_text(success_msg.format(lang=lang_name))
    await callback.answer()

@router.message(Command("timezone"))
async def cmd_timezone(message: types.Message, i18n: Callable):
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=i18n("btn_share_location"), request_location=True)]],
        resize_keyboard=True,
        one_time_keyboard=True
    )
    await message.answer(
        i18n("timezone_manual_prompt"),
        reply_markup=kb
    )

@router.message(F.location)
async def handle_location(message: types.Message, i18n: Callable):
    if not message.location or not message.chat:
        return

    tf = TimezoneFinder()
    lat = message.location.latitude
    lng = message.location.longitude
    
    timezone_str = tf.timezone_at(lng=lng, lat=lat)
    
    if timezone_str:
        chat_id = message.chat.id
        await db.add_user(chat_id)
        await db.set_timezone(chat_id, timezone_str)
        
        await message.answer(
            i18n("timezone_set", timezone=timezone_str),
            reply_markup=ReplyKeyboardRemove()
        )
    else:
        await message.answer(
            i18n("timezone_error"),
            reply_markup=ReplyKeyboardRemove()
        )

async def get_settings_keyboard(user_id: int, i18n: Callable) -> ReplyKeyboardMarkup:
    notif_enabled = await db.get_notification_status(user_id)
    notif_btn_text = i18n("btn_notifications_off") if notif_enabled else i18n("btn_notifications_on")
    
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="/language"), KeyboardButton(text="/timezone")],
            [KeyboardButton(text=notif_btn_text)],
            [KeyboardButton(text=i18n("btn_home"))]
        ],
        resize_keyboard=True
    )

# Notification Toggle
@router.message(F.text.in_(["🔔 Turn On Notifications", "🔕 Turn Off Notifications", 
                            "🔔 Eslatmalarni yoqish", "🔕 Eslatmalarni o'chirish",
                            "🔔 Включить уведомления", "🔕 Выключить уведомления",
                            "🔔 Эслатмаларни ёқиш", "🔕 Эслатмаларни ўчириш"]))
async def toggle_notifications(message: types.Message, i18n: Callable):
    user_id = message.chat.id
    current_status = await db.get_notification_status(user_id)
    new_status = not current_status
    
    await db.set_notifications(user_id, new_status)
    
    msg_key = "notifications_enabled_msg" if new_status else "notifications_disabled_msg"
    
    # Update keyboard to show new state
    new_kb = await get_settings_keyboard(user_id, i18n)
    await message.answer(i18n(msg_key), reply_markup=new_kb)
