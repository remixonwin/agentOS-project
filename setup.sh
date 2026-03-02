#!/bin/bash

# Installation script for Pydantic AI Telegram Bot

echo "🚀 Setting up Pydantic AI Telegram Bot..."

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is required but not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 is required but not installed. Please install pip3."
    exit 1
fi

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️ Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "📝 Creating .env file from template..."
    cp .env.example .env
    echo "✅ Please edit .env file with your configuration:"
    echo "   - TELEGRAM_BOT_TOKEN: Get from @BotFather on Telegram"
    echo "   - OPENAI_API_KEY: Your OpenAI API key"
    echo "   - Other optional settings as needed"
else
    echo "✅ .env file already exists"
fi

# Create memory directory
echo "🧠 Creating memory storage directory..."
mkdir -p memory_storage

echo "✅ Installation completed!"
echo ""
echo "🎯 Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Run the bot: python main.py"
echo "3. Or test components: python example_usage.py"
echo ""
echo "📖 For more information, see README.md"
