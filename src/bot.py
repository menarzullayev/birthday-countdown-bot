from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.client.default import DefaultBotProperties
from .config import config

if not config.BOT_TOKEN:
    raise ValueError("BOT_TOKEN is not set in environment variables")

default_properties = DefaultBotProperties(parse_mode=ParseMode.MARKDOWN)
bot = Bot(token=config.BOT_TOKEN, default=default_properties)
dp = Dispatcher()
