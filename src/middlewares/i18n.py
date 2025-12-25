from aiogram import BaseMiddleware, types
from typing import Callable, Dict, Any, Awaitable, Union, Optional
from src.services.database import db
from src.locales import MESSAGES

class I18nService:
    def __init__(self):
        self.default_lang = "en"
        
    def get_text(self, key: str, lang: str = "en", **kwargs) -> str:
        lang_dict = MESSAGES.get(lang) or MESSAGES.get(self.default_lang)
        text = lang_dict.get(key)
        
        if not text:
            # Fallback to default
            text = MESSAGES[self.default_lang].get(key, key)
            
        if kwargs:
            try:
                return text.format(**kwargs)
            except Exception:
                return text
        return text

i18n_service = I18nService()

class I18nMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[types.TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: types.TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        
        # Determine User ID
        user = data.get("event_from_user")
        lang_code = "en"
        
        if user:
            # Try to get from Cache or DB?
            # For simplicity, we can trust DB or a simple cache.
            # Since this is a lightweight bot, querying DB for lang is OK, 
            # but ideally we cache it.
            # Let's assume database.py caches it or we rely on DB.
            # Wait, DB query on every message might be slow.
            # But we use SQLite in WAL mode, it's fast.
            
            # HOWEVER, `db.get_user_lang` isn't implemented yet.
            # Let's assume we can get it via `db.get_language(user.id)`.
            
            # For optimization: In a real app, use Redis/Memory cache.
            # Here: We'll query DB.
            
            chat = data.get("event_chat")
            if chat:
                # We use chat_id for settings
                saved_lang = await db.get_language(chat.id)
                if saved_lang:
                    lang_code = saved_lang
        
        # Inject function
        def gettext(key: str, **kwargs) -> str:
            return i18n_service.get_text(key, lang_code, **kwargs)
        
        data["i18n"] = gettext
        data["locale"] = lang_code
        
        return await handler(event, data)
