import asyncio
import logging
from typing import Optional, Any
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import our modules
from config import config
from agent import ai_agent
from memory import memory_tool

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Dictionary to keep track of conversation history per chat ID
chat_histories = {}


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /start command."""
    welcome_message = """🤖 Welcome to the Intelligent Telegram Bot!

I'm an AI assistant with memory, various tools, and Hugging Face dataset discovery capabilities.

📚 **Features:**
• Persistent memory to remember our conversations
• Web search for current information
• Code execution for calculations and analysis
• Web page fetching and analysis
• 🆕 Hugging Face dataset search and analysis

🔧 **Commands:**
/start - Show this welcome message
/help - Show help information
/memory - View current memory contents
/clear_memory - Clear all stored memory
/info - Show bot configuration
/dataset <keyword> - Search datasets
/dataset_info <id> - Get dataset details
/dataset_trending - Show trending datasets

Just send me any message and I'll respond using my AI capabilities!"""
    
    await update.message.reply_text(welcome_message)


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /help command."""
    help_message = """📖 **Help - Intelligent Telegram Bot**

**Basic Usage:**
Just send me any message and I'll respond using AI!

**Commands:**
• `/start` - Welcome message
• `/help` - This help message
• `/memory` - View stored memory
• `/clear_memory` - Clear all memory
• `/info` - Bot configuration info
• `/dataset <keyword>` - Search Hugging Face datasets
• `/dataset_info <dataset_id>` - Get detailed dataset information
• `/dataset_trending` - Show trending datasets
• `/dataset_compare <id1> <id2>` - Compare two datasets

**Memory Features:**
I can remember information about you and our conversations. Just ask me to remember things!
Example: "Remember that I prefer Python over JavaScript"

**Tool Capabilities:**
• 🌐 Web search - "Search for latest AI news"
• 💻 Code execution - "Calculate 2^20"
• 📄 Web fetching - "Summarize https://example.com"
• 🧠 Memory - "Remember my favorite color is blue"
• 🆕 **Dataset Discovery** - "Find datasets for text classification"
• 🆕 **Dataset Analysis** - "Analyze quality of dataset xyz"
• 🆕 **Dataset Comparison** - "Compare dataset A and B"

**Dataset Examples:**
• "Search for sentiment analysis datasets"
• "Find datasets with Python code"
• "Show trending datasets this week"
• "Compare squad and squad_v2 datasets"
• "Recommend datasets for machine translation"

**Tips:**
• I maintain context across messages
• Memory persists even if the bot restarts
• Ask me to store important information for later
• I can analyze web pages and execute code
• Use dataset commands to discover ML training data

**Privacy:**
Your memory is stored locally and only used by this bot instance."""
    
    await update.message.reply_text(help_message)


async def memory_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /memory command."""
    try:
        # Create a simple command object for the memory tool
        class MemoryCommand:
            def __init__(self):
                self.path = ""
        
        command = MemoryCommand()
        memory_contents = memory_tool.view(command)
        await update.message.reply_text(memory_contents)
    except Exception as e:
        logger.error(f"Error in memory command: {e}")
        await update.message.reply_text("❌ Error retrieving memory contents.")


async def clear_memory_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /clear_memory command."""
    try:
        result = memory_tool.clear_all_memory()
        chat_id = update.effective_chat.id
        if chat_id in chat_histories:
            chat_histories[chat_id] = []
        await update.message.reply_text(result)
    except Exception as e:
        logger.error(f"Error clearing memory: {e}")
        await update.message.reply_text("❌ Error clearing memory.")


async def info_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /info command."""
    info_message = f"""🤖 **Bot Configuration**

**Model:** {config.default_model}
**Provider:** {config.model_provider}
**Base URL:** {config.openai_base_url or 'OpenAI Default'}

**Enabled Features:**
• Memory Tool: {'✅' if config.enable_memory_tool else '❌'}
• Web Search: {'✅' if config.enable_web_search else '❌'}
• Code Execution: {'✅' if config.enable_code_execution else '❌'}
• Dataset Search: {'✅' if True else '❌'}

**Memory Storage:** {config.memory_storage_path}

**Max Message Length:** {config.max_message_length} characters"""
    
    await update.message.reply_text(info_message)


async def dataset_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /dataset command."""
    try:
        # Extract keyword from command arguments
        args = context.args
        if not args:
            await update.message.reply_text(
                "🔍 **Dataset Search**\n\n"
                "Usage: `/dataset <keyword>`\n\n"
                "Examples:\n"
                "• `/dataset sentiment analysis`\n"
                "• `/dataset image classification`\n"
                "• `/dataset python code`"
            )
            return
        
        keyword = " ".join(args)
        
        # Show typing indicator
        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action="typing"
        )
        
        # Use the AI agent to search datasets
        search_query = f"Search for datasets related to: {keyword}"
        result = await ai_agent.run(search_query)
        
        await update.message.reply_text(result.output)
        
    except Exception as e:
        logger.error(f"Error in dataset command: {e}")
        await update.message.reply_text("❌ Error searching datasets. Please try again.")


async def dataset_info_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /dataset_info command."""
    try:
        args = context.args
        if not args:
            await update.message.reply_text(
                "📊 **Dataset Information**\n\n"
                "Usage: `/dataset_info <dataset_id>`\n\n"
                "Example: `/dataset_info squad`"
            )
            return
        
        dataset_id = args[0]
        
        # Show typing indicator
        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action="typing"
        )
        
        # Use the AI agent to get dataset info
        info_query = f"Get detailed information about dataset: {dataset_id}"
        result = await ai_agent.run(info_query)
        
        await update.message.reply_text(result.output)
        
    except Exception as e:
        logger.error(f"Error in dataset_info command: {e}")
        await update.message.reply_text("❌ Error getting dataset information. Please check the dataset ID.")


async def dataset_trending_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /dataset_trending command."""
    try:
        # Show typing indicator
        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action="typing"
        )
        
        # Use the AI agent to get trending datasets
        trending_query = "Show trending datasets"
        result = await ai_agent.run(trending_query)
        
        await update.message.reply_text(result.output)
        
    except Exception as e:
        logger.error(f"Error in dataset_trending command: {e}")
        await update.message.reply_text("❌ Error getting trending datasets. Please try again.")


async def dataset_compare_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /dataset_compare command."""
    try:
        args = context.args
        if len(args) < 2:
            await update.message.reply_text(
                "📊 **Dataset Comparison**\n\n"
                "Usage: `/dataset_compare <dataset1> <dataset2>`\n\n"
                "Example: `/dataset_compare squad squad_v2`"
            )
            return
        
        dataset_ids = args[:2]  # Take first two datasets
        
        # Show typing indicator
        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action="typing"
        )
        
        # Use the AI agent to compare datasets
        compare_query = f"Compare these datasets: {', '.join(dataset_ids)}"
        result = await ai_agent.run(compare_query)
        
        await update.message.reply_text(result.output)
        
    except Exception as e:
        logger.error(f"Error in dataset_compare command: {e}")
        await update.message.reply_text("❌ Error comparing datasets. Please check the dataset IDs.")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle regular text messages."""
    try:
        chat_id = update.effective_chat.id
        
        # Show typing indicator
        await context.bot.send_chat_action(
            chat_id=chat_id,
            action="typing"
        )
        
        # Get the user's message
        user_message = update.message.text
        
        # Get history for this chat
        history = chat_histories.get(chat_id, [])
        
        # Run the AI agent with simple error handling
        try:
            result = await ai_agent.run(user_message, message_history=history)
            
            # Update history
            chat_histories[chat_id] = result.all_messages()
        except Exception as e:
            logger.error(f"AI agent error: {e}")
            response = f"❌ I encountered an error: {str(e)}. Please try again."
            await update.message.reply_text(response)
            return
        
        # Get the response
        response = result.output
        
        # Handle long messages
        if len(response) > config.max_message_length:
            # Split long messages
            chunks = [response[i:i+config.max_message_length] 
                     for i in range(0, len(response), config.max_message_length)]
            
            for i, chunk in enumerate(chunks):
                if i > 0:
                    # Add delay between chunks to avoid rate limiting
                    await asyncio.sleep(1)
                
                await update.message.reply_text(chunk)
        else:
            await update.message.reply_text(response)
            
    except Exception as e:
        logger.error(f"Error handling message: {e}")
        await update.message.reply_text(
            "❌ Sorry, I encountered an error processing your message. Please try again."
        )


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle errors in the telegram bot."""
    logger.error(f"Exception while handling an update: {context.error}")
    
    # Check if update is an Update object with a message
    if isinstance(update, Update) and hasattr(update, 'message') and update.message:
        try:
            message = getattr(update, 'message', None)
            if message:
                await message.reply_text(
                    "❌ An unexpected error occurred. Please try again later."
                )
        except Exception:
            # If we can't send a message, just log the error
            pass


def main() -> None:
    """Start the bot."""
    # Create the Application
    application = Application.builder().token(config.telegram_bot_token).build()
    
    # Add command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("memory", memory_command))
    application.add_handler(CommandHandler("clear_memory", clear_memory_command))
    application.add_handler(CommandHandler("info", info_command))
    application.add_handler(CommandHandler("dataset", dataset_command))
    application.add_handler(CommandHandler("dataset_info", dataset_info_command))
    application.add_handler(CommandHandler("dataset_trending", dataset_trending_command))
    application.add_handler(CommandHandler("dataset_compare", dataset_compare_command))
    
    # Add message handler
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message)
    )
    
    # Add error handler
    application.add_error_handler(error_handler)
    
    # Start the bot
    logger.info("Starting Telegram bot...")
    print("🤖 Intelligent Telegram Bot is starting...")
    print(f"📊 Model: {config.default_model}")
    print(f"🧠 Memory: {config.memory_storage_path}")
    print(f"🛠️ Tools: Memory{' + Web Search' if config.enable_web_search else ''}{' + Code Execution' if config.enable_code_execution else ''}{' + Dataset Search' if True else ''}")
    print("🆕 Hugging Face dataset integration enabled")
    
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == '__main__':
    main()
