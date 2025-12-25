#!/bin/bash
# Production deployment script for Birthday Bot

echo "🚀 Birthday Bot - Production Deployment"
echo "========================================"
echo ""

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check Python version
echo "📦 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Creating virtual environment...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📦 Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Check if .env exists
if [ ! -f ".env" ]; then
    echo -e "${RED}❌ .env file not found!${NC}"
    echo "Please create .env file with required variables:"
    echo "  - BOT_TOKEN"
    echo "  - WEBHOOK_HOST (if using webhook mode)"
    echo "  - WEB_SERVER_PORT"
    exit 1
fi

# Source .env
export $(cat .env | grep -v '^#' | xargs)

# Check BOT_TOKEN
if [ -z "$BOT_TOKEN" ]; then
    echo -e "${RED}❌ BOT_TOKEN not set in .env${NC}"
    exit 1
fi

# Build frontend
echo "🎨 Building frontend..."
cd src/frontend
if [ ! -d "node_modules" ]; then
    echo "Installing Node.js dependencies..."
    npm install
fi
npm run build
cd ../..

# Initialize database
echo "💾 Initializing database..."
python3 << END
import asyncio
from src.services.database import db

async def init():
    await db.create_tables()
    print("✅ Database initialized")

asyncio.run(init())
END

echo ""
echo -e "${GREEN}✅ Deployment preparation complete!${NC}"
echo ""
echo "To start the bot:"
echo "  BOT_MODE=webhook python main.py"
echo ""
echo "Or for polling mode:"
echo "  BOT_MODE=polling python main.py"
echo ""
echo "For production (systemd), create service file:"
echo "  sudo nano /etc/systemd/system/birthday-bot.service"
