# Birthday Countdown Bot 🎂

A powerful Telegram bot for tracking birthdays with automated notifications, timezone support, and group features.

## 🚀 Features
- **Inline Calendar**: Easy date input without typing.
- **Smart Notifications**: Notifies at 00:00 (Midnight) on the user's local timezone.
- **Group Support**: Tracks birthdays shared within a group logic.
- **Auto-Restart**: Supervisor configuration included.

## 🛠 Installation & Deployment

### Option 1: Docker (Recommended) 🐳
```bash
# Clone and enter directory
cd birthdayCountdown

# Build and Start
docker-compose up -d --build
```

### Option 2: Systemd (Linux Service) ⚙️
1. **Setup Environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. **Configure Service**:
   - Edit `.env` with your token.
   - Copy `deployment/birthday-bot.service` to `/etc/systemd/system/`.
   - Update paths in the service file if needed.
   
   ```bash
   sudo cp deployment/birthday-bot.service /etc/systemd/system/
   sudo systemctl daemon-reload
   sudo systemctl enable --now birthday-bot
   ```

### Option 3: Manual Run
```bash
python main.py
```

## 🌐 Webhook & Reverse Proxy
If using Webhook mode, use `deployment/nginx.conf` as a template for your Nginx configuration.

## 📝 Commands
- `/start` - Start bot
- `/add` - Add birthday via Calendar
- `/list` - Show generic upcoming list
- `/timezone` - Sync local time for accurate notifications
