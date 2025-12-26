from aiogram import Router, types
from aiogram.filters import CommandStart, Command
from typing import Callable
from src.services.database import db
from src.keyboards.language import get_language_keyboard

from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo
from src.config import config

router = Router()

@router.message(CommandStart())
async def cmd_start(message: types.Message, i18n: Callable):
    chat_id = message.chat.id
    lang = await db.get_language(chat_id)
    
    if not lang:
        # First time user or no language set
        await db.add_user(chat_id, message.from_user.username if message.from_user else "Unknown")
        await message.answer(i18n("welcome"), reply_markup=get_language_keyboard())
    else:
        # Standard welcome with menu keyboard
        from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
        
        menu_kb = ReplyKeyboardMarkup(
            keyboard=[
                [KeyboardButton(text=i18n("btn_add")), KeyboardButton(text=i18n("btn_list"))],
                [KeyboardButton(text=i18n("btn_my_birthday"))],
                [KeyboardButton(text=i18n("btn_delete")), KeyboardButton(text=i18n("btn_settings"))]
            ],
            resize_keyboard=True
        )
        
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=i18n("btn_open_webapp"), web_app=WebAppInfo(url=config.webapp_url))]
        ])
        await message.answer(i18n("welcome"), reply_markup=kb)
        await message.answer(i18n("menu_main"), reply_markup=menu_kb)

@router.message(Command("help"))
async def cmd_help(message: types.Message, i18n: Callable):
    await message.answer(i18n("help_text"))
