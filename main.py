import asyncio
import logging
import re
from typing import Optional, Any, Dict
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

# Dictionary to keep track of user info per chat ID
user_info = {}


def get_user_display_name(update: Update) -> str:
    """Extract the user's display name from the update."""
    user = update.effective_user
    if not user:
        return "User"
    
    # Try to get first name, then username, then "User"
    if user.first_name:
        if user.last_name:
            return f"{user.first_name} {user.last_name}"
        return user.first_name
    
    if user.username:
        return user.username
    
    return "User"


def extract_name_from_message(message: str) -> Optional[str]:
    """Extract name from messages like 'my name is X' or 'I am X'."""
    # Pattern to match "my name is <name>"
    pattern1 = r"(?:my name is|I am|I'm|I'm called|people call me)\s+(\w+)"
    match = re.search(pattern1, message, re.IGNORECASE)
    if match:
        return match.group(1)
    
    # Pattern for "my name is <first> <last>"
    pattern2 = r"(?:my name is|I am|I'm)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)"
    match = re.search(pattern2, message, re.IGNORECASE)
    if match:
        return match.group(1)
    
    return None


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /start command."""
    user = update.effective_user
    chat_id = update.effective_chat.id
    
    # Store user info
    if user:
        user_info[chat_id] = {
            'first_name': user.first_name,
            'last_name': user.last_name,
            'username': user.username,
            'user_id': user.id
        }
    
    user_name = get_user_display_name(update)
    
    welcome_message = f"""🤖 Welcome to the Intelligent Telegram Bot!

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
        if chat_id in user_info:
            user_info.pop(chat_id, None)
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
        # Evaluate using tools directly because Llama-3 local endpoint cannot natively invoke them 
        from tools.huggingface_tools import huggingface_dataset_tool
        search_results = await huggingface_dataset_tool.search_datasets(keyword)
        
        # The result is already nicely formatted by the tool, no need to pass it through Llama-3 again to avoid data loss.
        await update.message.reply_text(search_results)
        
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
        # Evaluate using tools directly because Llama-3 local endpoint cannot natively invoke them 
        from tools.huggingface_tools import huggingface_dataset_tool
        info_results = await huggingface_dataset_tool.get_dataset_info(dataset_id)
        
        # The result is already nicely formatted by the tool, no need to pass it through Llama-3 again to avoid data loss.
        await update.message.reply_text(info_results)
        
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
        # Evaluate using tools directly because Llama-3 local endpoint cannot natively invoke them 
        from tools.huggingface_tools import huggingface_dataset_tool
        trending_results = await huggingface_dataset_tool.get_trending_datasets()
        
        # The result is already nicely formatted by the tool, no need to pass it through Llama-3 again to avoid data loss.
        await update.message.reply_text(trending_results)
        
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
        # Evaluate using tools directly because Llama-3 local endpoint cannot natively invoke them 
        from tools.dataset_analyzer import dataset_analyzer
        if len(dataset_ids) == 2:
            compare_results = await dataset_analyzer.compare_datasets(dataset_ids)
        else:
            compare_results = "Error: Please provide exactly two dataset IDs."
            
        # The result is already nicely formatted by the tool, no need to pass it through Llama-3 again to avoid data loss.
        await update.message.reply_text(compare_results)
        
    except Exception as e:
        logger.error(f"Error in dataset_compare command: {e}")
        await update.message.reply_text("❌ Error comparing datasets. Please check the dataset IDs.")


# ==================== Quiz Commands ====================

async def quiz_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /quiz command."""
    args = context.args
    
    if not args:
        await show_quiz_help(update)
        return
    
    subcommand = args[0].lower()
    
    if subcommand == "generate":
        keyword = " ".join(args[1:])
        if not keyword:
            await update.message.reply_text(
                "📝 **Quiz Generation**\n\n"
                "Usage: `/quiz generate <keyword>`\n\n"
                "Example: `/quiz generate sentiment analysis`"
            )
            return
        await generate_quiz(update, keyword)
    elif subcommand == "history":
        await show_quiz_history(update)
    elif subcommand == "stats":
        await show_quiz_stats(update)
    elif subcommand == "start":
        if len(args) < 2:
            await update.message.reply_text(
                "📝 **Quiz Session**\n\n"
                "Usage: `/quiz start <quiz_id>`\n\n"
                "Generate a quiz first with `/quiz generate`"
            )
            return
        quiz_id = args[1]
        await start_quiz_session(update, quiz_id)
    else:
        await show_quiz_help(update)


async def show_quiz_help(update: Update) -> None:
    """Show quiz help message."""
    help_message = """📝 **Quiz Commands**

**Commands:**
• `/quiz generate <keyword>` - Generate a quiz about a topic
• `/quiz start <quiz_id>` - Start a quiz session
• `/quiz history` - View your quiz history
• `/quiz stats` - View your quiz statistics

**Examples:**
• `/quiz generate machine learning`
• `/quiz generate python`

**Tips:**
• Quizzes have 5 questions by default
• Each question has 4 options
• You'll get instant feedback on each answer"""
    
    await update.message.reply_text(help_message)


async def generate_quiz(update: Update, keyword: str) -> None:
    """Generate a quiz."""
    try:
        await context.bot.send_chat_action(
            chat_id=update.effective_chat.id,
            action="typing"
        )
        
        from tools.quiz_manager import quiz_manager
        
        # Generate quiz
        quiz = await quiz_manager.generate_quiz(
            keyword=keyword,
            num_questions=5
        )
        
        # Store session
        from tools.quiz_logic import quiz_logic_engine
        session = await quiz_logic_engine.create_session(
            user_id=str(update.effective_user.id),
            quiz=quiz,
            mode="telegram"
        )
        
        # Format quiz info
        message = f"🎯 **Quiz Generated!**\n\n"
        message += f"**Title:** {quiz.title}\n"
        message += f"**Questions:** {quiz.total_questions}\n"
        message += f"**Session ID:** `{session.id}`\n\n"
        message += f"To start the quiz, use:\n`/quiz start {session.id}`\n\n"
        message += f"Or I'll send you the first question now!"
        
        await update.message.reply_text(message, parse_mode="Markdown")
        
        # Start the quiz
        await send_quiz_question(update, session, 0)
        
    except Exception as e:
        logger.error(f"Error generating quiz: {e}")
        await update.message.reply_text(f"❌ Error generating quiz: {str(e)}")


async def start_quiz_session(update: Update, session_id: str) -> None:
    """Start a quiz session."""
    try:
        from tools.quiz_logic import quiz_logic_engine
        
        session = await quiz_logic_engine.get_session(session_id)
        
        if not session:
            await update.message.reply_text(
                "❌ Quiz session not found. Please generate a new quiz."
            )
            return
        
        await send_quiz_question(update, session, 0)
        
    except Exception as e:
        logger.error(f"Error starting quiz session: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def send_quiz_question(update: Update, session, question_index: int) -> None:
    """Send a quiz question."""
    if question_index >= session.quiz.total_questions:
        # Quiz complete
        await complete_quiz_session(update, session)
        return
    
    question = session.quiz.questions[question_index]
    
    # Format question
    options_text = ""
    option_labels = ["A", "B", "C", "D"]
    for i, option in enumerate(question.options):
        options_text += f"{option_labels[i]}. {option}\n"
    
    message = f"❓ **Question {question_index + 1}/{session.quiz.total_questions}**\n\n"
    message += f"{question.text}\n\n"
    message += options_text
    message += f"\n_Reply with A, B, C, or D to answer_"
    
    await update.message.reply_text(message, parse_mode="Markdown")


async def handle_quiz_answer(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle quiz answer messages."""
    # This would need to be connected to the message handler
    # For now, just acknowledge the message
    answer = update.message.text.upper()
    
    valid_answers = ["A", "B", "C", "D"]
    if answer not in valid_answers:
        return  # Not a quiz answer
    
    # This is a simplified version - in production you'd track the current session
    await update.message.reply_text(
        f"You selected {answer}. Use `/quiz start <session_id>` to start a quiz first!"
    )


async def complete_quiz_session(update: Update, session) -> None:
    """Complete a quiz session and show results."""
    try:
        from tools.quiz_logic import quiz_logic_engine
        
        result = await quiz_logic_engine.get_result(session.id)
        
        if not result:
            await update.message.reply_text(
                "❌ Could not get quiz results."
            )
            return
        
        # Format results
        message = f"🏆 **Quiz Complete!**\n\n"
        message += f"**Title:** {result['quiz_title']}\n"
        message += f"**Score:** {result['correct_answers']}/{result['total_questions']} ({result['score_percentage']}%)\n"
        
        if result['passed']:
            message += "✅ **PASSED!**\n"
        else:
            message += "❌ **Not passed** - Try again!\n"
        
        message += f"\n⏱️ **Time:** {result['time_taken']} seconds"
        
        await update.message.reply_text(message, parse_mode="Markdown")
        
        # Show detailed review
        message = "📋 **Answer Review:**\n\n"
        
        for i, detail in enumerate(result['answer_details'], 1):
            status = "✅" if detail['is_correct'] else "❌"
            message += f"{i}. {status} {detail['question_text'][:50]}...\n"
        
        await update.message.reply_text(message, parse_mode="Markdown")
        
    except Exception as e:
        logger.error(f"Error completing quiz: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def show_quiz_history(update: Update) -> None:
    """Show user's quiz history."""
    try:
        from tools.quiz_manager import quiz_manager
        
        user_id = str(update.effective_user.id)
        history = quiz_manager.get_user_history(user_id)
        
        message = "📊 **Your Quiz History**\n\n"
        message += f"**Total Quizzes:** {history.get('total_quizzes_taken', 0)}\n"
        message += f"**Average Score:** {history.get('average_score', 0)}%\n"
        message += f"**Best Score:** {history.get('best_score', 0)}%\n"
        
        recent = history.get('history', [])
        if recent:
            message += "\n**Recent Quizzes:**\n"
            for entry in recent[-5:]:
                status = "✅" if entry.get('passed') else "❌"
                message += f"{status} {entry.get('quiz_title', 'Quiz')}: {entry.get('score_percentage', 0)}%\n"
        else:
            message += "\n_No quizzes taken yet. Generate one with `/quiz generate <topic>`!_"
        
        await update.message.reply_text(message, parse_mode="Markdown")
        
    except Exception as e:
        logger.error(f"Error showing quiz history: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")


async def show_quiz_stats(update: Update) -> None:
    """Show user's quiz statistics."""
    try:
        from tools.quiz_manager import quiz_manager
        
        user_id = str(update.effective_user.id)
        stats = quiz_manager.get_user_history(user_id)
        
        message = "📈 **Your Quiz Statistics**\n\n"
        message += f"🎯 **Total Questions:** {stats.get('total_questions', 0)}\n"
        message += f"✅ **Correct Answers:** {stats.get('total_correct', 0)}\n"
        message += f"📊 **Average Score:** {stats.get('average_score', 0)}%\n"
        message += f"🏆 **Best Score:** {stats.get('best_score', 0)}%\n"
        
        await update.message.reply_text(message, parse_mode="Markdown")
        
    except Exception as e:
        logger.error(f"Error showing quiz stats: {e}")
        await update.message.reply_text(f"❌ Error: {str(e)}")


def get_user_context_for_system_prompt(chat_id: int) -> str:
    """Get user context to include in system prompt."""
    if chat_id in user_info:
        u = user_info[chat_id]
        context_parts = []
        if u.get('first_name'):
            context_parts.append(f"The user's name is {u['first_name']}")
        if u.get('username'):
            context_parts.append(f"username: @{u['username']}")
        if context_parts:
            return " " + ", ".join(context_parts) + "."
    return ""


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle regular text messages."""
    try:
        chat_id = update.effective_chat.id
        user = update.effective_user
        
        # Capture and store user identity
        if user:
            # Check if we already have user info, if not store it
            if chat_id not in user_info:
                user_info[chat_id] = {
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'username': user.username,
                    'user_id': user.id
                }
            else:
                # Update with any new info
                user_info[chat_id].update({
                    'first_name': user.first_name or user_info[chat_id].get('first_name'),
                    'last_name': user.last_name or user_info[chat_id].get('last_name'),
                    'username': user.username or user_info[chat_id].get('username'),
                })
        
        # Check if user is telling us their name
        user_message_text = update.message.text
        extracted_name = extract_name_from_message(user_message_text)
        
        # If user tells us their name, store it
        if extracted_name and chat_id in user_info:
            user_info[chat_id]['custom_name'] = extracted_name
            # Also store in memory
            memory_tool.store_user_info('user_name', extracted_name)
        
        # Show typing indicator
        await context.bot.send_chat_action(
            chat_id=chat_id,
            action="typing"
        )
        
        # Get the user's message
        original_message = update.message.text
        
        # Get user context for system prompt
        user_context = get_user_context_for_system_prompt(chat_id)
        custom_name = user_info.get(chat_id, {}).get('custom_name')
        
        # Prepend system instructions for models that ignore system prompts (like local llama-3.1)
        system_instruction = (
            "[INST] <<SYS>>\nYou are Grace, an intelligent TelegramBot.\n"
            "You MUST answer the user's questions clearly, concisely, and conversationally.\n"
            "DO NOT repeat what the user says. DO NOT output 'User:', 'Assistant:', or any similar prefixes.\n"
            "If asked who you are or what your name is, say your name is Grace.\n"
        )
        
        # Add user context if available
        if user_context or custom_name:
            if custom_name:
                system_instruction += f"IMPORTANT: The user's name is {custom_name}. When asked about the user's name, respond with '{custom_name}', NOT 'Grace'.\n"
            elif user_context:
                system_instruction += f"IMPORTANT:{user_context} When asked about the user's name, give the user's name, not your own name (Grace).\n"
        
        system_instruction += "<</SYS>>\n\nQuestion: "
        
        # Sanitize user input to prevent prompt injection
        # Remove or escape special tokens that could override system instructions
        sanitized_message = original_message.replace("[/INST]", "").replace("[INST]", "").replace("<<SYS>>", "").replace("<</SYS>>", "")
        user_message = f"{system_instruction}{sanitized_message} [/INST]"
        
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


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle errors in the telegram bot."""
    logger.error(f"Exception while handling an update: {context.error}")
    
    # Check if update is an Update object with a message
    if isinstance(update, Update) and hasattr(update, 'message') and update.message:
        try:
            # Direct access to message attribute instead of getattr
            if update.message:
                await update.message.reply_text(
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
    application.add_handler(CommandHandler("quiz", quiz_command))
    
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
