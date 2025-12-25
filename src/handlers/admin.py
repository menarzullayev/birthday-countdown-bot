"""Admin panel handlers"""
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from typing import Callable
import asyncio

from src.admin.auth import admin_only, admin_callback
from src.services.database import db
from src.services.broadcast import broadcast_message, BroadcastFilter

router = Router()


@router.message(Command("adminhelp"))
@admin_only
async def cmd_admin_help(message: types.Message):
    """Show admin commands"""
    help_text = (
        "👑 **Admin Commands**\n\n"
        "/adminstats - Bot statistics\n"
        "/broadcast - Send message to all users\n"
        "/filtercast - Filtered broadcast\n"
        "/adminhelp - This help message\n\n"
        "**Filter Examples:**\n"
        "`/filtercast lang=uz <message>`\n"
        "`/filtercast timezone=Asia/Tashkent <message>`"
    )
    await message.answer(help_text)


@router.message(Command("adminstats"))
@admin_only
async def cmd_admin_stats(message: types.Message):
    """Show bot statistics"""
    stats = await db.get_user_stats()
    
    total_users = stats.get('total_users', 0)
    total_birthdays = stats.get('total_birthdays', 0)
    lang_stats = stats.get('by_language', {})
    
    text = (
        "📊 **Bot Statistics**\n\n"
        f"👥 Total users: **{total_users}**\n"
        f"🎂 Total birthdays: **{total_birthdays}**\n\n"
        "**Users by language:**\n"
    )
    
    for lang, count in lang_stats.items():
        lang_name = {'en': 'English', 'uz': "O'zbek", 'ru': 'Русский', 'uz_cyrl': "Ўзбек"}.get(lang, lang)
        text += f"  • {lang_name}: {count}\n"
    
    await message.answer(text)


@router.message(Command("broadcast"))
@admin_only
async def cmd_broadcast(message: types.Message):
    """Start broadcast process"""
    # Extract message text
    cmd_parts = message.text.split(maxsplit=1)
    
    if len(cmd_parts) < 2:
        await message.answer(
            "❌ Usage: `/broadcast <message>`\n\n"
            "Example: `/broadcast Hello everyone!`"
        )
        return
    
    broadcast_text = cmd_parts[1]
    
    # Get user count
    users = await db.get_all_user_ids()
    user_count = len(users)
    
    if user_count == 0:
        await message.answer("❌ No users found.")
        return
    
    # Confirmation
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Confirm", callback_data=f"broadcast_confirm"),
            InlineKeyboardButton(text="❌ Cancel", callback_data="broadcast_cancel")
        ]
    ])
    
    # Store broadcast data temporarily (in practice, use FSM or cache)
    global _pending_broadcast
    _pending_broadcast = {
        'text': broadcast_text,
        'users': users
    }
    
    await message.answer(
        f"📢 **Broadcast Confirmation**\n\n"
        f"Message: `{broadcast_text[:100]}...`\n"
        f"Recipients: **{user_count}** users\n\n"
        f"Proceed?",
        reply_markup=kb
    )


@router.callback_query(F.data == "broadcast_confirm")
@admin_callback
async def confirm_broadcast(callback: types.CallbackQuery):
    """Execute broadcast after confirmation"""
    global _pending_broadcast
    
    if not _pending_broadcast:
        await callback.answer("❌ Broadcast expired", show_alert=True)
        return
    
    broadcast_text = _pending_broadcast['text']
    users = _pending_broadcast['users']
    
    await callback.message.edit_text("📤 Broadcasting... 0%")
    
    # Execute broadcast
    result = await broadcast_message(users, broadcast_text, progress_callback=lambda sent, total: 
        callback.message.edit_text(f"📤 Broadcasting... {sent}/{total} ({sent*100//total}%)")
    )
    
    # Clear temp data
    _pending_broadcast = None
    
    # Report
    await callback.message.edit_text(
        f"✅ **Broadcast Complete**\n\n"
        f"✅ Sent: {result['sent']}\n"
        f"❌ Failed: {result['failed']}\n"
        f"🚫 Blocked: {result['blocked']}"
    )
    await callback.answer()


@router.callback_query(F.data == "broadcast_cancel")
@admin_callback
async def cancel_broadcast(callback: types.CallbackQuery):
    """Cancel broadcast"""
    global _pending_broadcast
    _pending_broadcast = None
    
    await callback.message.edit_text("❌ Broadcast cancelled.")
    await callback.answer()


@router.message(Command("filtercast"))
@admin_only
async def cmd_filter_broadcast(message: types.Message):
    """Filtered broadcast"""
    # Parse: /filtercast lang=uz Message text
    cmd_parts = message.text.split(maxsplit=2)
    
    if len(cmd_parts) < 3:
        await message.answer(
            "❌ Usage: `/filtercast <filter> <message>`\n\n"
            "Filters:\n"
            "• `lang=uz` - By language\n"
            "• `timezone=Asia/Tashkent` - By timezone\n\n"
            "Example: `/filtercast lang=uz Salom!`"
        )
        return
    
    filter_str = cmd_parts[1]
    broadcast_text = cmd_parts[2]
    
    # Parse filter
    try:
        filter_key, filter_value = filter_str.split('=')
    except ValueError:
        await message.answer("❌ Invalid filter format. Use `key=value`")
        return
    
    # Get filtered users
    if filter_key == 'lang':
        users = await db.get_users_by_language(filter_value)
    elif filter_key == 'timezone':
        users = await db.get_users_by_timezone(filter_value)
    else:
        await message.answer(f"❌ Unknown filter: `{filter_key}`")
        return
    
    user_count = len(users)
    
    if user_count == 0:
        await message.answer(f"❌ No users match filter `{filter_str}`")
        return
    
    # Confirmation (similar to regular broadcast)
    global _pending_broadcast
    _pending_broadcast = {
        'text': broadcast_text,
        'users': users
    }
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Confirm", callback_data="broadcast_confirm"),
            InlineKeyboardButton(text="❌ Cancel", callback_data="broadcast_cancel")
        ]
    ])
    
    await message.answer(
        f"📢 **Filtered Broadcast**\n\n"
        f"Filter: `{filter_str}`\n"
        f"Message: `{broadcast_text[:100]}...`\n"
        f"Recipients: **{user_count}** users\n\n"
        f"Proceed?",
        reply_markup=kb
    )


# Global temp storage (use FSM in production)
_pending_broadcast = None
