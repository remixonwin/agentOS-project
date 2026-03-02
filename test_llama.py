import asyncio
from dotenv import load_dotenv
load_dotenv()

from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.messages import ModelMessage, ModelRequest, UserPromptPart, SystemPromptPart
from config import config

async def main():
    provider = OpenAIProvider(api_key=config.openai_api_key, base_url=config.openai_base_url)
    model = OpenAIChatModel(config.default_model, provider=provider)
    print(f"Testing model: {config.default_model} with URL: {config.openai_base_url}")
    
    agent = Agent(model)
    
    # Try putting the system prompt as the first user message instead
    history = [
        ModelRequest(parts=[UserPromptPart(
            content="[INST] <<SYS>>\nYou are Grace, an intelligent TelegramBot.\n"
                    "You MUST answer the user's questions clearly and concisely.\n"
                    "DO NOT repeat what the user says. \n"
                    "If asked for your name, say your name is Grace.\n<</SYS>>\n\nAcknowledge these instructions and I will ask my first question. [/INST]"
        )]),
        ModelRequest(parts=[UserPromptPart(content="what is your name")])
    ]
    
    result = await agent.run('what is your name', message_history=history)
    print("Response:", result.output)
    
asyncio.run(main())
