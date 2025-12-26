from aiogram import Router, types, F, Bot
from aiogram.filters import Command
from aiogram.types import BufferedInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from typing import Callable

from src.services.impexp import export_birthdays_to_excel, import_birthdays_from_file
from src.services.database import db
from src.states import AddBirthday
from src.keyboards.datepicker import get_years_keyboard, DateCallback

router = Router()

@router.message(Command("export"))
async def cmd_export(message: types.Message, i18n: Callable):
    await message.answer(i18n("generating_file"))
    
    chat_id = message.chat.id
    file_bytes = await export_birthdays_to_excel(chat_id)
    
    if not file_bytes:
        await message.answer(i18n("no_birthdays_export"))
        return
        
    document = BufferedInputFile(file_bytes, filename=f"birthdays_{chat_id}.xlsx")
    await message.answer_document(document, caption=i18n("export_caption"))

@router.message(F.document)
async def handle_document(message: types.Message, bot: Bot, i18n: Callable):
    doc = message.document
    if not (doc.file_name.lower().endswith('.xlsx') or doc.file_name.lower().endswith('.csv')):
        return

    await message.answer(i18n("reading_file"))
    
    try:
        file_io = await bot.download(doc.file_id)
        content = file_io.read()
        
        chat_id = message.chat.id
        stats = await import_birthdays_from_file(chat_id, content)
        
        await message.answer(
            i18n("import_completed", added=stats['added'], failed=stats['failed'])
        )
    except Exception as e:
        await message.answer(i18n("import_error", error=str(e)))

@router.message(F.contact)
async def handle_contact(message: types.Message, state: FSMContext, i18n: Callable):
    contact = message.contact
    name = contact.first_name
    if contact.last_name:
        name += f" {contact.last_name}"
    
    await state.update_data(name=name)
    await state.set_state(AddBirthday.date)
    
    await message.answer(
        i18n("received_contact", name=name),
        reply_markup=get_years_keyboard(i18n=i18n)
    )
