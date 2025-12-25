from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.filters.callback_data import CallbackData

class LanguageCallback(CallbackData, prefix="lang"):
    code: str

def get_language_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="🇬🇧 English", callback_data=LanguageCallback(code="en"))
    builder.button(text="🇺🇿 O'zbekcha", callback_data=LanguageCallback(code="uz"))
    builder.button(text="🇷🇺 Русский", callback_data=LanguageCallback(code="ru"))
    builder.button(text="🇺🇿 Ўзбекча (Кирилл)", callback_data=LanguageCallback(code="uz_cyrl"))
    builder.adjust(2)
    return builder.as_markup()
