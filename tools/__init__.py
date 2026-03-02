"""
Custom tools for the Pydantic AI Telegram Bot.

This module contains additional tools that extend the bot's capabilities.
"""

from .custom_tools import *

# Quiz tools
from .quiz_models import (
    Quiz, Question, QuizSession, QuizResult,
    QuizGenerationRequest, AnswerDetail
)
from .quiz_generator import QuizGenerator, quiz_generator
from .quiz_logic import QuizLogicEngine, quiz_logic_engine
from .quiz_storage import QuizStorage, quiz_storage
from .quiz_manager import QuizManager, quiz_manager

__all__ = [
    # Custom tools
    'CalculatorTool',
    'WeatherTool',
    'DateTimeTool',
    # Quiz models
    'Quiz', 'Question', 'QuizSession', 'QuizResult',
    'QuizGenerationRequest', 'AnswerDetail',
    # Quiz components
    'QuizGenerator', 'quiz_generator',
    'QuizLogicEngine', 'quiz_logic_engine',
    'QuizStorage', 'quiz_storage',
    'QuizManager', 'quiz_manager',
]
