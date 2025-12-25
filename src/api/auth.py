import hmac
import hashlib
import json
from urllib.parse import parse_qsl, unquote
from src.config import config
from typing import Dict, Any, Optional

def verify_telegram_init_data(init_data: str, bot_token: Optional[str] = None) -> Optional[Dict[str, Any]]:
    """
    Verifies the integrity of Telegram Mini App initData using HMAC-SHA256.
    Returns the parsed user data if valid, None otherwise.
    
    Ref: https://core.telegram.org/bots/webapps#validating-data-received-via-the-mini-app
    """
    import logging
    # logger = logging.getLogger(__name__)

    if not bot_token:
        bot_token = config.BOT_TOKEN
        
    # Bypass for Local Dev
    print(f"DEBUG AUTH: DEV_MODE={config.DEV_MODE}, init_data='{init_data}'", flush=True)
    
    if config.DEV_MODE:
        # Allow empty or 'undefined' init_data in dev mode
        if not init_data or init_data == "undefined":
            print("⚠️ DEV_MODE ACTIVE. Returning mock user.", flush=True)
            return {
                "id": config.DEV_USER_ID,
                "first_name": "Dev",
                "last_name": "User",
                "username": "devuser",
                "language_code": "en"
            }
    else:
        # Debug why it failed if we thought we were in dev mode
        if not init_data:
            print("❌ Auth Failed: init_data is empty and DEV_MODE is False.", flush=True)
            
    try:
        # Parse query string
        parsed_data = dict(parse_qsl(init_data))
        
        if 'hash' not in parsed_data:
            return None
            
        received_hash = parsed_data.pop('hash')
        
        # Sort keys alphabetically
        data_check_string = '\n'.join(
            f"{key}={value}" for key, value in sorted(parsed_data.items())
        )
        
        # Calculate HMAC-SHA256 signature
        secret_key = hmac.new(b"WebAppData", bot_token.encode(), hashlib.sha256).digest()
        calculated_hash = hmac.new(secret_key, data_check_string.encode(), hashlib.sha256).hexdigest()
        
        if calculated_hash == received_hash:
            # Valid! Return user object
            if 'user' in parsed_data:
                return json.loads(parsed_data['user'])
            return parsed_data # Fallback if user key missing but auth valid
            
        return None
        
    except Exception as e:
        print(f"Auth Error: {e}")
        return None
