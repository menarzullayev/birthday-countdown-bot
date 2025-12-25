"""Broadcast message delivery service"""
import asyncio
import logging
from typing import List, Callable, Optional
from aiogram import Bot
from aiogram.exceptions import TelegramForbiddenError, TelegramBadRequest

logger = logging.getLogger(__name__)


async def broadcast_message(
    user_ids: List[int],
    message_text: str,
    bot: Optional[Bot] = None,
    progress_callback: Optional[Callable] = None,
    delay: float = 0.05  # 50ms delay to avoid flood limits
) -> dict:
    """
    Broadcast message to multiple users
    
    Args:
        user_ids: List of user IDs to send to
        message_text: Message to broadcast
        bot: Bot instance (if None, import from src.bot)
        progress_callback: Optional callback(sent_count, total_count)
        delay: Delay between messages in seconds
    
    Returns:
        dict with sent, failed, blocked counts
    """
    if bot is None:
        from src.bot import bot as default_bot
        bot = default_bot
    
    sent = 0
    failed = 0
    blocked = 0
    total = len(user_ids)
    
    for i, user_id in enumerate(user_ids):
        try:
            await bot.send_message(user_id, message_text)
            sent += 1
            
            # Progress callback every 10 messages
            if progress_callback and (i + 1) % 10 == 0:
                try:
                    await progress_callback(sent, total)
                except Exception as e:
                    logger.warning(f"Progress callback error: {e}")
            
            # Rate limiting delay
            await asyncio.sleep(delay)
            
        except TelegramForbiddenError:
           # User blocked the bot
            blocked += 1
            logger.info(f"User {user_id} blocked bot")
            
        except TelegramBadRequest as e:
            # Invalid user or chat
            failed += 1
            logger.warning(f"Failed to send to {user_id}: {e}")
            
        except Exception as e:
            # Other errors
            failed += 1
            logger.error(f"Unexpected error sending to {user_id}: {e}")
    
    # Final progress update
    if progress_callback:
        try:
            await progress_callback(sent, total)
        except Exception:
            pass
    
    logger.info(f"Broadcast complete: {sent} sent, {failed} failed, {blocked} blocked")
    
    return {
        'sent': sent,
        'failed': failed,
        'blocked': blocked,
        'total': total
    }


class BroadcastFilter:
    """Helper class for building broadcast filters"""
    
    @staticmethod
    def by_language(lang: str):
        return {'type': 'language', 'value': lang}
    
    @staticmethod
    def by_timezone(tz: str):
        return {'type': 'timezone', 'value': tz}
