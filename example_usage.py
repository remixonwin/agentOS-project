#!/usr/bin/env python3
"""
Example usage of the Pydantic AI Telegram Bot components.

This script demonstrates how to use the bot's components without running the full Telegram bot.
"""

import asyncio
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from agent import ai_agent
from memory import memory_tool
from tools.custom_tools import calculator_tool, datetime_tool, json_formatter_tool


async def test_calculator():
    """Test the calculator tool."""
    print("🧮 Testing Calculator Tool:")
    result = await calculator_tool.calculate("2^10 + 5 * 3")
    print(result)
    print()


async def test_datetime():
    """Test the datetime tool."""
    print("🕐 Testing DateTime Tool:")
    current_time = await datetime_tool.get_current_time()
    print(current_time)
    
    date_diff = await datetime_tool.calculate_date_difference("2024-01-01", "2024-12-31")
    print(date_diff)
    
    add_days = await datetime_tool.add_days_to_date("2024-01-01", 365)
    print(add_days)
    print()


async def test_json_formatter():
    """Test the JSON formatter tool."""
    print("📄 Testing JSON Formatter Tool:")
    messy_json = '{"name":"John","age":30,"city":"New York"}'
    formatted = await json_formatter_tool.format_json(messy_json)
    print(formatted)
    
    validation = await json_formatter_tool.validate_json(messy_json)
    print(validation)
    print()


async def test_memory():
    """Test the memory system."""
    print("🧠 Testing Memory System:")
    
    # Store some user info
    memory_tool.store_user_info("favorite_language", "Python")
    memory_tool.store_user_info("location", "San Francisco")
    
    # Retrieve user info
    user_info = memory_tool.get_user_info()
    print(user_info)
    
    # Create a memory file
    from anthropic.types.beta import BetaMemoryTool20250818CreateCommand
    create_cmd = type('Command', (), {'path': 'notes.txt'})()
    result = memory_tool.create(create_cmd)
    print(result)
    
    # View memory
    view_cmd = type('Command', (), {'path': ''})()
    memory_contents = memory_tool.view(view_cmd)
    print(memory_contents)
    print()


async def test_ai_agent():
    """Test the AI agent with various queries."""
    print("🤖 Testing AI Agent:")
    
    test_queries = [
        "Calculate 15 * 8 + 12",
        "What time is it now?",
        "Remember that I prefer working in the morning",
        "Format this JSON: {\"status\": \"success\", \"data\": [1,2,3]}",
        "What's 2^20?"
    ]
    
    for query in test_queries:
        print(f"Query: {query}")
        try:
            result = ai_agent.run_sync(query)
            print(f"Response: {result.output}")
        except Exception as e:
            print(f"Error: {e}")
        print("-" * 50)


async def main():
    """Run all tests."""
    print("🚀 Testing Pydantic AI Telegram Bot Components\n")
    print("=" * 60)
    
    await test_calculator()
    await test_datetime()
    await test_json_formatter()
    await test_memory()
    await test_ai_agent()
    
    print("✅ All tests completed!")


if __name__ == "__main__":
    asyncio.run(main())
