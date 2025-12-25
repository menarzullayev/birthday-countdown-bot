import asyncio
import logging
import sys
from aiohttp import web
from aiogram.webhook.aiohttp_server import SimpleRequestHandler, setup_application

from src.bot import bot, dp
from src.config import config
from src.handlers import basic, countdown, settings, impexp, milestones, manage, admin, navigation
from src.services.database import db
from src.services.database import db
from src.services.scheduler import start_scheduler

@web.middleware
async def request_logger(request, handler):
    print(f"DEBUG: Request {request.method} {request.path}", flush=True)
    resp = await handler(request)
    print(f"DEBUG: Response status {resp.status}", flush=True)
    return resp

from src.api.routes import setup_routes

# ...

# Change this to module-level logger
# Change this to module-level logger
logging.basicConfig(
    level=logging.INFO, 
    stream=sys.stdout, 
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
# File handler removed to avoid conflict with shell redirection

logger = logging.getLogger(__name__)

from aiogram.types import MenuButtonWebApp, WebAppInfo

async def on_startup(bot):
    logger.info(f"Setting webhook to {config.webhook_url}")
    logger.info(f"DEBUG: DEV_MODE={config.DEV_MODE}, DEV_USER_ID={config.DEV_USER_ID}")
    await bot.set_webhook(config.webhook_url, drop_pending_updates=True)
    
    if config.webhook_url:
        logger.info(f"Setting Menu Button to {config.webapp_url}")
        await bot.set_chat_menu_button(
            menu_button=MenuButtonWebApp(text="📱 Mini App", web_app=WebAppInfo(url=config.webapp_url))
        )

from src.middlewares.i18n import I18nMiddleware

async def main():
    # Initialize DB
    await db.create_tables()
    
    # Start Scheduler
    start_scheduler(bot)

    # Middleware
    i18n = I18nMiddleware()
    dp.message.middleware(i18n)
    dp.callback_query.middleware(i18n)

    # Register routers
    dp.include_router(basic.router)
    dp.include_router(navigation.router)  # Cancel, Home handlers
    dp.include_router(manage.router)  # /list, /add, /delete
    dp.include_router(admin.router)  # Admin commands
    dp.include_router(settings.router)
    dp.include_router(impexp.router)
    dp.include_router(milestones.router)
    dp.include_router(countdown.router) # Generic state handlers last
    
    if config.BOT_MODE == "webhook":
        logger.info("Starting in WEBHOOK mode")
        
        # Webhook startup logic
        dp.startup.register(on_startup)
        
        # Create web app
        app = web.Application(middlewares=[request_logger])
        
        # Setup API Routes
        setup_routes(app)
        
        # --- Serve Frontend (Mini App) ---
        async def index_handler(request):
            # Serve index.html for any unknown route (SPA fallback)
            return web.FileResponse('src/frontend/dist/index.html')

        try:
            # Serve assets folder
            app.router.add_static('/assets', 'src/frontend/dist/assets')
            # Serve icons if any (favicon, etc) - optional, for now just assets
            
            # Catch-all for frontend routes (must be last)
            # We must be careful not to capture /api or /webhook if they are not matched yet.
            # aiohttp matches in order. 
            app.router.add_get('/', index_handler)
            app.router.add_get('/{tail:(?!api|webhook).*}', index_handler)
            
            logger.info("✅ Frontend serving enabled")
        except Exception as e:
            logger.error(f"⚠️ Could not setup frontend serving: {e}")
            logger.warning("Did you run 'npm run build' in src/frontend?")
        
        # ---------------------------------
        
        webhook_requests_handler = SimpleRequestHandler(
            dispatcher=dp,
            bot=bot,
        )
        # Register webhook handler at the specified path
        webhook_requests_handler.register(app, path=config.WEBHOOK_PATH)
        
        # Mount the app and start it
        setup_application(app, dp, bot=bot)
        
        runner = web.AppRunner(app)
        await runner.setup()
        site = web.TCPSite(runner, config.WEB_SERVER_HOST, config.WEB_SERVER_PORT)
        
        logger.info(f"Webhook server running on {config.WEB_SERVER_HOST}:{config.WEB_SERVER_PORT}")
        await site.start()
        
        # Keep the app running indefinitely
        await asyncio.Event().wait()
        
    else:
        logger.info("Starting in POLLING mode")
        # Polling startup logic
        await bot.delete_webhook(drop_pending_updates=True)
        
        # In Polling Mode, we typically don't have the web server running for the API.
        # But for Mini App dev locally, we might want it.
        # Ideally, we should run `web.Application` separately in polling mode if we want API access.
        # For now, let's keep it simple: API only works in Webhook Mode deployment.
        
        await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped!")
