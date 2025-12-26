import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

print(f"LOADING CONFIG: ENV DEV_MODE={os.getenv('DEV_MODE')}")

class Config:
    BOT_TOKEN = os.getenv("BOT_TOKEN")
    BOT_MODE = os.getenv("BOT_MODE", "polling").lower()
    
    # Webhook settings
    WEBHOOK_HOST = os.getenv("WEBHOOK_HOST")
    WEBHOOK_PATH = os.getenv("WEBHOOK_PATH", "/webhook/main")
    WEB_SERVER_HOST = os.getenv("WEB_SERVER_HOST", "127.0.0.1")
    WEB_SERVER_PORT = int(os.getenv("WEB_SERVER_PORT", 8000))

    # AI Settings
    ENABLE_AI_WISHES = os.getenv("ENABLE_AI_WISHES", "False").lower() == "true"
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    WEBAPP_URL = os.getenv("WEBAPP_URL")

    # Dev/Local Testing
    DEV_MODE = os.getenv("DEV_MODE", "False").lower() == "true"
    DEV_USER_ID = int(os.getenv("DEV_USER_ID", 123456789))
    
    # Admin Panel
    ADMIN_IDS = [7334856708, 1396503733]

    @property
    def webhook_url(self):
        if self.WEBHOOK_HOST:
            return f"{self.WEBHOOK_HOST}{self.WEBHOOK_PATH}"
        return None

    @property
    def webapp_url(self):
        # Prefer specific WEBAPP_URL, then fallback to WEBHOOK_HOST
        return self.WEBAPP_URL or self.WEBHOOK_HOST

config = Config()
