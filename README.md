# Intelligent Telegram Bot with Pydantic AI

A powerful Telegram bot built with Pydantic AI that features memory capabilities, built-in tools, and support for OpenAI-compatible LLM providers.

## Features

- 🧠 **Memory System**: Persistent memory using Pydantic AI's MemoryTool
- 🛠️ **Built-in Tools**: Web search, code execution, web fetching, and more
- 🔧 **OpenAI Compatible**: Works with OpenAI, DeepSeek, Ollama, and other OpenAI-compatible providers
- 💬 **Telegram Integration**: Full Telegram bot functionality with python-telegram-bot
- 🎯 **Type Safety**: Full Pydantic validation and type hints
- 📊 **Observability**: Built-in monitoring and debugging capabilities

## Installation

1. Clone the repository
2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Copy the environment configuration:
```bash
cp .env.example .env
```

4. Edit `.env` with your configuration:
   - Set your Telegram bot token
   - Configure your LLM provider API keys
   - Adjust model and tool settings

## Configuration

### LLM Provider Setup

The bot supports multiple LLM providers:

**OpenAI:**
```env
OPENAI_API_KEY=your_openai_key
DEFAULT_MODEL=gpt-4o-mini
```

**DeepSeek:**
```env
OPENAI_BASE_URL=https://api.deepseek.com/v1
OPENAI_API_KEY=your_deepseek_key
DEFAULT_MODEL=deepseek-chat
```

**Ollama (Local):**
```env
OPENAI_BASE_URL=http://localhost:11434/v1
OPENAI_API_KEY=ollama
DEFAULT_MODEL=llama3.2:latest
```

### Telegram Bot Setup

1. Create a bot via [@BotFather](https://t.me/botfather) on Telegram
2. Copy the bot token to your `.env` file
3. Start the bot with `python main.py`

## Usage

Start the bot:
```bash
python main.py
```

Available commands:
- `/start` - Start the bot and see available features
- `/help` - Show help information
- `/memory` - View current memory contents
- `/clear_memory` - Clear all stored memory
- Any other message will be processed by the AI agent

## Project Structure

```
├── main.py              # Main bot entry point
├── config.py            # Configuration management
├── agent.py             # Pydantic AI agent setup
├── memory.py            # Memory system implementation
├── tools/               # Custom tools directory
│   ├── __init__.py
│   └── custom_tools.py
├── requirements.txt     # Python dependencies
├── .env.example        # Environment configuration template
└── README.md           # This file
```

## Memory System

The bot uses Pydantic AI's MemoryTool to maintain persistent conversation memory. Memory is stored in the local filesystem and persists across bot restarts.

## Available Tools

- **Memory Tool**: Store and retrieve information
- **Web Search Tool**: Search the web for current information
- **Code Execution Tool**: Execute Python code in a sandboxed environment
- **Web Fetch Tool**: Fetch and analyze web pages
- **File Search Tool**: Search through local files

## Development

The bot is built with extensibility in mind. You can easily add new tools by:

1. Creating custom tools in the `tools/` directory
2. Registering them with the Pydantic AI agent
3. Adding appropriate error handling and validation

## License

MIT License
