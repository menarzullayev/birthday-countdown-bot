"""Common navigation handlers"""
from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext
from typing import Callable

from src.keyboards.datepicker import DateCallback

router = Router()


@router.callback_query(DateCallback.filter(F.action == "cancel"))
async def cancel_operation(callback: types.CallbackQuery, state: FSMContext, i18n: Callable):
    """Handle Cancel button - clear FSM state"""
    await state.clear()
    await callback.message.edit_text(i18n("cancelled"))
    await callback.answer()


@router.message(F.text.in_(["/cancel", "Cancel", "Bekor qilish", "Отменить", "Бекор қилиш"]))
async def cmd_cancel(message: types.Message, state: FSMContext, i18n: Callable):
    """Handle /cancel command"""
    current_state = await state.get_state()
    
    if current_state:
        await state.clear()
        await message.answer(i18n("cancelled"))
    else:
        await message.answer(i18n("welcome_back"))


@router.message(F.text.in_(["/home", "🏠", "Home", "Bosh sahifa", "Главная", "Бош саҳифа"]))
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
