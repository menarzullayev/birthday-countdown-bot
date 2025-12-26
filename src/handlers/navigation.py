"""Common navigation handlers"""
from aiogram import Router, types, F
from aiogram.filters import StateFilter
from aiogram.fsm.context import FSMContext
from typing import Callable

from src.keyboards.datepicker import DateCallback

router = Router()


@router.callback_query(DateCallback.filter(F.action == "cancel"), StateFilter("*"))
async def cancel_operation(callback: types.CallbackQuery, state: FSMContext, i18n: Callable):
    """Handle Cancel button - clear FSM state"""
    await state.clear()
    await callback.message.edit_text(i18n("cancelled"))
    await callback.answer()


@router.message(F.text.in_(["/cancel", "Cancel", "Bekor qilish", "Отменить", "Бекор қилиш"]), StateFilter("*"))
async def cmd_cancel(message: types.Message, state: FSMContext, i18n: Callable):
    """Handle /cancel command"""
    await state.clear()
    await message.answer(i18n("cancelled"))


@router.message(F.text.in_(["/home", "🏠", "Home", "Bosh sahifa", "Главная", "Бош саҳифа"]), StateFilter("*"))
async def cmd_home(message: types.Message, state: FSMContext, i18n: Callable):
    """Handle /home command - return to main menu"""
    await state.clear()
    
    from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
    
    menu_kb = ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=i18n("btn_add")), KeyboardButton(text=i18n("btn_list"))],
            [KeyboardButton(text=i18n("btn_delete")), KeyboardButton(text=i18n("btn_settings"))]
        ],
        resize_keyboard=True
    )
    
    await message.answer(i18n("welcome_back"), reply_markup=menu_kb)
