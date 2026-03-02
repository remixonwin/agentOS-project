import asyncio
from dotenv import load_dotenv
load_dotenv()

from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from config import config

async def main():
    # Use OpenAIProvider but map the internal model name to 'gpt-4o-mini'
    # Since Pydantic AI hard-codes fallback logic, passing an unknown string like 'llama-3.1-8b' 
    # disables tool calling on initialization
    provider = OpenAIProvider(api_key=config.openai_api_key, base_url=config.openai_base_url)
    model = OpenAIChatModel("gpt-4o", provider=provider)
    
    agent = Agent(model)
    @agent.tool_plain
    def search_datasets(keyword: str) -> str:
        """Search Hugging Face datasets by keyword."""
        print(f"TOOL CALLED: search_datasets({keyword})")
        return f"Found 10 datasets for {keyword}"
        
    print("Agent model:", agent.model.model_name)
    print("Agent tools:", agent._function_toolset)
    
    msg = "[INST] <<SYS>>\nYou are Grace.\n<</SYS>>\n\nsearch hugging face datasets for llama [/INST]"
    try:
        result = await agent.run(msg)
        print("Response:", result.output)
    except Exception as e:
        print("Error during run:", e)

asyncio.run(main())
