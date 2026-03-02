import asyncio
from typing import Any, List, Optional
from pydantic import BaseModel # type: ignore
from pydantic_ai import Agent, RunContext # type: ignore
from pydantic_ai.models.openai import OpenAIChatModel # type: ignore
from pydantic_ai.providers.openai import OpenAIProvider # type: ignore

# Local imports
from config import config # type: ignore
from memory import memory_tool # type: ignore
from tools.custom_tools import calculator_tool, datetime_tool, weather_tool, json_formatter_tool # type: ignore
from tools.huggingface_tools import huggingface_dataset_tool # type: ignore
from tools.dataset_analyzer import dataset_analyzer # type: ignore


# Pydantic input models for tool validation
class SearchDatasetsInput(BaseModel):
    keyword: str
    limit: int = 10


class GetDatasetInfoInput(BaseModel):
    dataset_id: str


class GetTrendingDatasetsInput(BaseModel):
    limit: int = 10


class AnalyzeDatasetQualityInput(BaseModel):
    dataset_id: str


class RecommendDatasetsInput(BaseModel):
    keyword: str
    limit: int = 5


class CompareDatasetsInput(BaseModel):
    dataset_ids: List[str]


class GetDatasetStatisticsInput(BaseModel):
    dataset_id: str

def create_agent() -> Agent:
    """Create and configure the Pydantic AI agent with all tools."""
    
    # Spoof the model name as gpt-4o so pydantic-ai doesn't strip out
    # function tools for unrecognized models (like llama-3.1-8b).
    # The provider will point it back to our local backend anyway.
    provider = OpenAIProvider(api_key=config.openai_api_key, base_url=config.openai_base_url)
    model = OpenAIChatModel("gpt-4o", provider=provider)
    
    agent = Agent(
        model,
        system_prompt=(
            "You are an intelligent, helpful AI assistant built into a Telegram bot. "
            "Your name is Grace. "
            "You have access to tools for memory, web search, calculation, and Hugging Face dataset discovery. "
            "Always be helpful, concise, and friendly. Answer the user's questions clearly, and do not repeat what the user says. "
            "You can help users find, analyze, and compare datasets from Hugging Face based on their needs. "
            "IMPORTANT: If the user tells you their name, remember it! When asked about the user's name, "
            "give the user's name, not your own name (Grace). Always refer to the user by their name when appropriate."
        )
    )
    
    # Register the memory tool
    if config.enable_memory_tool:
        @agent.tool_plain
        def memory(**command: Any) -> Any:
            """Memory tool for storing and retrieving information."""
            return memory_tool.call(command)
        
        # Simplified memory helper functions
        @agent.tool_plain
        def remember_info(key: str, value: str) -> str:
            """Store user information in memory."""
            return memory_tool.store_user_info(key, value)
        
        @agent.tool_plain
        def get_info(key: Optional[str] = None) -> str:
            """Retrieve user information from memory."""
            return memory_tool.get_user_info(key)
    
    # Register Hugging Face dataset tools - using proper async with Pydantic input models
    @agent.tool
    async def search_datasets(ctx: RunContext[None], input_data: SearchDatasetsInput) -> str:
        """Search Hugging Face datasets by keyword."""
        return await huggingface_dataset_tool.search_datasets(input_data.keyword, input_data.limit)
    
    @agent.tool
    async def get_dataset_info(ctx: RunContext[None], input_data: GetDatasetInfoInput) -> str:
        """Get detailed information about a Hugging Face dataset."""
        return await huggingface_dataset_tool.get_dataset_info(input_data.dataset_id)
    
    @agent.tool
    async def get_trending_datasets(ctx: RunContext[None], input_data: GetTrendingDatasetsInput) -> str:
        """Get trending Hugging Face datasets."""
        return await huggingface_dataset_tool.get_trending_datasets(input_data.limit)
    
    @agent.tool
    async def analyze_dataset_quality(ctx: RunContext[None], input_data: AnalyzeDatasetQualityInput) -> str:
        """Analyze the quality of a dataset."""
        return await dataset_analyzer.analyze_dataset_quality(input_data.dataset_id)
    
    @agent.tool
    async def recommend_datasets(ctx: RunContext[None], input_data: RecommendDatasetsInput) -> str:
        """Get dataset recommendations based on keyword."""
        return await dataset_analyzer.recommend_datasets(input_data.keyword, limit=input_data.limit)
    
    @agent.tool
    async def compare_datasets(ctx: RunContext[None], input_data: CompareDatasetsInput) -> str:
        """Compare multiple datasets."""
        return await dataset_analyzer.compare_datasets(input_data.dataset_ids)
    
    @agent.tool
    async def get_dataset_statistics(ctx: RunContext[None], input_data: GetDatasetStatisticsInput) -> str:
        """Get detailed statistics for a dataset."""
        return await dataset_analyzer.get_dataset_statistics(input_data.dataset_id)
    
    return agent


# Create the global agent instance
ai_agent = create_agent()
