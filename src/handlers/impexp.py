from aiogram import Router, types, F, Bot
from aiogram.filters import Command
from aiogram.types import BufferedInputFile
from aiogram.fsm.context import FSMContext

from src.services.impexp import export_birthdays_to_excel, import_birthdays_from_file
from src.services.database import db
from src.handlers.countdown import AddBirthdayState
from src.keyboards.datepicker import get_years_keyboard

router = Router()

@router.message(Command("export"))
async def cmd_export(message: types.Message):
    await message.answer("⏳ Generating file...")
    
    chat_id = message.chat.id
    file_bytes = await export_birthdays_to_excel(chat_id)
    
    if not file_bytes:
        await message.answer("📭 No birthdays to export.")
        return
        
    document = BufferedInputFile(file_bytes, filename=f"birthdays_{chat_id}.xlsx")
    await message.answer_document(document, caption="📊 Here is your birthday list!")

@router.message(F.document)
async def handle_document(message: types.Message, bot: Bot):
    doc = message.document
    # Check extension
    if not (doc.file_name.endswith('.xlsx') or doc.file_name.endswith('.csv')):
        # Ignore non-excel files
        return

    await message.answer("⏳ Reading file...")
    
    try:
        # Download file
        file_io = await bot.download(doc.file_id)
        content = file_io.read()
        
        chat_id = message.chat.id
        stats = await import_birthdays_from_file(chat_id, content)
        
        await message.answer(
            f"✅ **Import Completed!**\n\n"
            f"📥 Added: {stats['added']}\n"
            f"⚠️ Skipped/Failed: {stats['failed']}\n\n"
            "Use /list to see them."
        )
    except Exception as e:
        await message.answer(f"❌ Error processing file: {e}")

@router.message(F.contact)
async def handle_contact(message: types.Message, state: FSMContext):
    contact = message.contact
    name = contact.first_name
    if contact.last_name:
        name += f" {contact.last_name}"
    
    # Update State directly
    await state.update_data(name=name)
    await state.set_state(AddBirthdayState.waiting_for_date)
    
    await message.answer(
        f"👤 Received: **{name}**\n"
        "Now, select the **Year** of birth:",
        reply_markup=get_years_keyboard()
    )
