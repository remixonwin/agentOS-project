import os
from typing import Optional
from pydantic import Field
from pydantic_settings import BaseSettings
from pathlib import Path


class BotConfig(BaseSettings):
    """Configuration for the Telegram bot and AI agent."""
    
    # Telegram Configuration
    telegram_bot_token: str = Field(..., env="TELEGRAM_BOT_TOKEN")
    telegram_chat_id: Optional[str] = Field(None, env="TELEGRAM_CHAT_ID")
    
    # LLM Provider Configuration
    openai_api_key: str = Field(..., env="OPENAI_API_KEY")
    openai_base_url: Optional[str] = Field(None, env="OPENAI_BASE_URL")
    default_model: str = Field("gpt-4o-mini", env="DEFAULT_MODEL")
    
    # Memory Configuration
    memory_storage_path: str = Field("./memory_storage", env="MEMORY_STORAGE_PATH")
    
    # Tool Configuration
    enable_web_search: bool = Field(True, env="ENABLE_WEB_SEARCH")
    enable_code_execution: bool = Field(True, env="ENABLE_CODE_EXECUTION")
    enable_memory_tool: bool = Field(True, env="ENABLE_MEMORY_TOOL")
    
    # Bot Behavior
    max_message_length: int = Field(4096, env="MAX_MESSAGE_LENGTH")
    typing_delay: float = Field(1.0, env="TYPING_DELAY")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Ensure memory directory exists
        Path(self.memory_storage_path).mkdir(parents=True, exist_ok=True)
    
    @property
    def model_provider(self) -> str:
        """Determine the model provider string for Pydantic AI."""
        if self.openai_base_url:
            # For custom OpenAI-compatible endpoints
            return "openai"
        return "openai"
    
    @property
    def model_name(self) -> str:
        """Get the model name."""
        return self.default_model


# Global configuration instance
config = BotConfig()
