from typing import Any, List, Optional
from pydantic_ai import Agent
from pydantic_ai.models.openai import OpenAIAgentModel
from config import config
from memory import memory_tool
from tools.custom_tools import calculator_tool, datetime_tool, weather_tool, json_formatter_tool
from tools.huggingface_tools import huggingface_dataset_tool
from tools.dataset_analyzer import dataset_analyzer


def create_agent() -> Agent:
    """Create and configure the Pydantic AI agent with all tools."""
    
    # Use string model name for pydantic_ai 1.63.0
    model_name = f"openai:{config.default_model}"
    agent = Agent(
        model_name,
        system_prompt=(
            "You are an intelligent, helpful AI assistant built into a Telegram bot. "
            "Your name is Intelligent Telegram Bot. "
            "You have access to tools for memory, web search, calculation, and Hugging Face dataset discovery. "
            "Always be helpful, concise, and friendly. Answer the user's questions clearly, and do not repeat what the user says. "
            "You can help users find, analyze, and compare datasets from Hugging Face based on their needs."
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
    
    # Register Hugging Face dataset tools
    @agent.tool_plain
    def search_datasets(keyword: str, limit: int = 10) -> str:
        """Search Hugging Face datasets by keyword."""
        return asyncio.run(huggingface_dataset_tool.search_datasets(keyword, limit))
    
    @agent.tool_plain
    def get_dataset_info(dataset_id: str) -> str:
        """Get detailed information about a Hugging Face dataset."""
        return asyncio.run(huggingface_dataset_tool.get_dataset_info(dataset_id))
    
    @agent.tool_plain
    def get_trending_datasets(limit: int = 10) -> str:
        """Get trending Hugging Face datasets."""
        return asyncio.run(huggingface_dataset_tool.get_trending_datasets(limit))
    
    @agent.tool_plain
    def analyze_dataset_quality(dataset_id: str) -> str:
        """Analyze the quality of a dataset."""
        return asyncio.run(dataset_analyzer.analyze_dataset_quality(dataset_id))
    
    @agent.tool_plain
    def recommend_datasets(keyword: str, limit: int = 5) -> str:
        """Get dataset recommendations based on keyword."""
        return asyncio.run(dataset_analyzer.recommend_datasets(keyword, limit=limit))
    
    @agent.tool_plain
    def compare_datasets(dataset_ids: List[str]) -> str:
        """Compare multiple datasets."""
        return asyncio.run(dataset_analyzer.compare_datasets(dataset_ids))
    
    @agent.tool_plain
    def get_dataset_statistics(dataset_id: str) -> str:
        """Get detailed statistics for a dataset."""
        return asyncio.run(dataset_analyzer.get_dataset_statistics(dataset_id))
    
    return agent


# Create the global agent instance
ai_agent = create_agent()
