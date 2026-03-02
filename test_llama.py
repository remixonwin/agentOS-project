import asyncio
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from openai import AsyncOpenAI
import httpx
from config import config

async def main():
    client = AsyncOpenAI(api_key=config.openai_api_key, base_url=config.openai_base_url)
    model = OpenAIChatModel(config.default_model, openai_client=client)
    print(f"Testing model: {config.default_model}")
    
    agent = Agent(
        model,
        system_prompt=(
            "You are an intelligent, helpful AI assistant built into a Telegram bot. "
            "Your name is Intelligent Telegram Bot. "
            "Always be helpful, concise, and friendly. Answer the user's questions clearly, and do not repeat what the user says."
        )
    )
    result = await agent.run('what is your name')
    print("Response:", result.data)
    
asyncio.run(main())
