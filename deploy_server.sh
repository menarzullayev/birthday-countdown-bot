#!/bin/bash
# Quick deployment script for your-server.example.com

echo "🚀 Birthday Bot - Server Deployment Helper"
echo "=========================================="
echo ""

BOT_DIR="$HOME/telegram-bot"
VENV_DIR="$BOT_DIR/venv"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# Create project directory
echo "📁 Creating project directory..."
mkdir -p $BOT_DIR/logs
mkdir -p $BOT_DIR/backups
cd $BOT_DIR

# Create virtual environment
if [ ! -d "$VENV_DIR" ]; then
    echo "🔧 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "⚡ Activating virtual environment..."
source venv/bin/activate

# Install dependencies
if [ -f "requirements.txt" ]; then
    echo "📦 Installing dependencies..."
    pip install -r requirements.txt
else
    echo -e "${YELLOW}⚠️  requirements.txt not found!${NC}"
    echo "Please upload bot files first."
    exit 1
fi

# Build frontend
if [ -d "src/frontend" ]; then
    echo "🎨 Building frontend..."
    cd src/frontend
    npm install
    npm run build
    cd $BOT_DIR
fi

# Check .env
if [ ! -f ".env" ]; then
    echo -e "${YELLOW}⚠️  .env file not found!${NC}"
    echo "Creating template..."
    cat > .env << 'EOF'
# Bot Configuration
BOT_TOKEN=<your_bot_token>
BOT_MODE=webhook

# Webhook Configuration  
WEBHOOK_HOST=https://your-domain.com
WEB_SERVER_PORT=8000

# Production Settings
DEV_MODE=false
DATABASE_PATH=birthdays.db
EOF
    echo "✅ .env template created. Please edit it with your BOT_TOKEN!"
    echo "nano .env"
    exit 1
fi

# Initialize database
echo "💾 Initializing database..."
python3 << 'PYEND'
import asyncio
from src.services.database import db

async def init():
    await db.create_tables()
    print("✅ Database initialized")

try:
    asyncio.run(init())
except Exception as e:
    print(f"⚠️  Database init: {e}")
PYEND

echo ""
echo -e "${GREEN}✅ Setup complete!${NC}"
echo ""
echo "Next steps:"
echo "1. Configure nginx reverse proxy (see server_deployment.md)"
echo "2. Set up supervisord (see server_deployment.md)"
echo "3. Start bot: supervisorctl start telegram-bot"
echo ""
echo "To start manually:"
echo "  cd $BOT_DIR"
echo "  source venv/bin/activate"  
echo "  python main.py"
