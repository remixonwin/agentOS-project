import asyncio
from dotenv import load_dotenv
load_dotenv()

from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIChatModel
from pydantic_ai.providers.openai import OpenAIProvider
from pydantic_ai.settings import ModelSettings
from config import config

class CompatibleProvider(OpenAIProvider):
    # Depending on Pydantic AI version, provider config determines tool support
    def _model_info(self, model_name):
        base_info = super()._model_info(model_name)
        return type(base_info)(
            id=model_name,
            allows_tools=True,
            allows_image=False,
            allows_deferred_tools=False
        )

async def main():
    try:
        provider = CompatibleProvider(api_key=config.openai_api_key, base_url=config.openai_base_url)
        model = OpenAIChatModel(config.default_model, provider=provider)
        
        agent = Agent(model)
        
        @agent.tool_plain
        def search_datasets(keyword: str) -> str:
            """Search Hugging Face datasets by keyword."""
            return f"Found 10 datasets for {keyword}"
            
        print("Agent tools:", agent._function_toolset)
        
        system_msg = "[INST] <<SYS>>\nYou are Grace.\n<</SYS>>\n\nsearch hugging face datasets for llama [/INST]"
        result = await agent.run(system_msg)
        print("Response:", result.output)
    except Exception as e:
        import traceback
        traceback.print_exc()
    
asyncio.run(main())
