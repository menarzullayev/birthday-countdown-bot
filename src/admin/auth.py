"""Admin authentication and authorization"""
from functools import wraps
from aiogram import types
from src.config import config


def is_admin(user_id: int) -> bool:
    """Check if user is admin"""
    return user_id in config.ADMIN_IDS


def admin_only(handler):
    """Decorator to restrict handler to admins only"""
    @wraps(handler)
    async def wrapper(message: types.Message, *args, **kwargs):
        user_id = message.from_user.id if message.from_user else None
        
        if not user_id or not is_admin(user_id):
            await message.answer("❌ This command is only available to administrators.")
            return
        
        return await handler(message, *args, **kwargs)
    
    return wrapper


def admin_callback(handler):
    """Decorator for callback queries from admins"""
    @wraps(handler)
    async def wrapper(callback: types.CallbackQuery, *args, **kwargs):
        user_id = callback.from_user.id if callback.from_user else None
        
        if not user_id or not is_admin(user_id):
            await callback.answer("❌ Admin only", show_alert=True)
            return
        
        return await handler(callback, *args, **kwargs)
    
    return wrapper
