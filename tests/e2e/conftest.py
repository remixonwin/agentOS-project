"""
Pytest configuration for E2E tests.

This module provides common fixtures and test configuration for end-to-end testing
of the Hugging Face dataset integration.
"""

import pytest
import asyncio
import tempfile
import shutil
from pathlib import Path
from unittest.mock import Mock, AsyncMock
import sys
import os

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from tools.huggingface_tools import HuggingFaceDatasetTool
from tools.dataset_analyzer import DatasetAnalyzer


@pytest.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def temp_cache_dir():
    """Create a temporary cache directory for testing."""
    temp_dir = tempfile.mkdtemp(prefix="dataset_test_cache_")
    yield Path(temp_dir)
    shutil.rmtree(temp_dir, ignore_errors=True)


@pytest.fixture
def mock_hf_api():
    """Mock Hugging Face API responses."""
    mock_api = Mock()
    
    # Mock dataset list response
    mock_dataset1 = Mock()
    mock_dataset1.id = "squad"
    mock_dataset1.author = "rajpurkar"
    mock_dataset1.downloads = 500000
    mock_dataset1.likes = 2500
    mock_dataset1.task_categories = ["question-answering"]
    mock_dataset1.languages = ["en"]
    mock_dataset1.size_category = "medium"
    mock_dataset1.last_modified = Mock()
    mock_dataset1.last_modified.strftime.return_value = "2023-05-15"
    
    mock_dataset2 = Mock()
    mock_dataset2.id = "imdb"
    mock_dataset2.author = "maas"
    mock_dataset2.downloads = 300000
    mock_dataset2.likes = 1800
    mock_dataset2.task_categories = ["text-classification"]
    mock_dataset2.languages = ["en"]
    mock_dataset2.size_category = "small"
    mock_dataset2.last_modified = Mock()
    mock_dataset2.last_modified.strftime.return_value = "2023-03-20"
    
    mock_dataset3 = Mock()
    mock_dataset3.id = "glue"
    mock_dataset3.author = "nyu-mll"
    mock_dataset3.downloads = 800000
    mock_dataset3.likes = 3200
    mock_dataset3.task_categories = ["text-classification", "natural-language-inference"]
    mock_dataset3.languages = ["en"]
    mock_dataset3.size_category = "large"
    mock_dataset3.last_modified = Mock()
    mock_dataset3.last_modified.strftime.return_value = "2023-06-01"
    
    # Mock dataset info response
    mock_info = Mock()
    mock_info.id = "squad"
    mock_info.description = "The Stanford Question Answering Dataset (SQuAD) is a set of reading comprehension datasets."
    mock_info.author = "rajpurkar"
    mock_info.license = "MIT"
    mock_info.downloads = 500000
    mock_info.likes = 2500
    mock_info.task_categories = ["question-answering"]
    mock_info.languages = ["en"]
    mock_info.size_category = "medium"
    mock_info.features = ["context", "question", "answers"]
    mock_info.card_data = {
        "splits": ["train", "validation"],
        "webpage": "https://rajpurkar.github.io/SQuAD-explorer/",
        "repository": "https://github.com/rajpurkar/SQuAD-explorer"
    }
    mock_info.tags = ["question-answering", "english", "benchmark", "reading-comprehension"]
    
    return {
        'datasets': [mock_dataset1, mock_dataset2, mock_dataset3],
        'info': mock_info,
        'api': mock_api
    }


@pytest.fixture
def dataset_tool(temp_cache_dir, mock_hf_api):
    """Create a dataset tool instance with mocked API."""
    tool = HuggingFaceDatasetTool(cache_dir=str(temp_cache_dir))
    return tool


@pytest.fixture
def dataset_analyzer(temp_cache_dir):
    """Create a dataset analyzer instance."""
    analyzer = DatasetAnalyzer(cache_dir=str(temp_cache_dir))
    return analyzer


@pytest.fixture
def mock_telegram_update():
    """Mock Telegram Update object."""
    mock_update = Mock()
    mock_update.effective_chat.id = 12345
    mock_update.message.text = "test message"
    mock_update.message.reply_text = AsyncMock()
    return mock_update


@pytest.fixture
def mock_telegram_context():
    """Mock Telegram Context object."""
    mock_context = Mock()
    mock_context.args = []
    mock_context.bot.send_chat_action = AsyncMock()
    return mock_context


@pytest.fixture
def sample_dataset_responses():
    """Sample dataset responses for testing."""
    return {
        'search_results': {
            'success': True,
            'query': 'sentiment analysis',
            'datasets': [
                {
                    'id': 'imdb',
                    'author': 'maas',
                    'downloads': 300000,
                    'likes': 1800,
                    'size_category': 'small',
                    'tasks': ['text-classification'],
                    'languages': ['en'],
                    'last_modified': '2023-03-20'
                },
                {
                    'id': 'sentiment140',
                    'author': 'stanford',
                    'downloads': 150000,
                    'likes': 900,
                    'size_category': 'medium',
                    'tasks': ['sentiment-analysis'],
                    'languages': ['en'],
                    'last_modified': '2023-01-15'
                }
            ],
            'total': 2
        },
        'dataset_info': {
            'success': True,
            'dataset': {
                'id': 'squad',
                'description': 'The Stanford Question Answering Dataset (SQuAD) is a set of reading comprehension datasets.',
                'author': 'rajpurkar',
                'license': 'MIT',
                'downloads': 500000,
                'likes': 2500,
                'tasks': ['question-answering'],
                'languages': ['en'],
                'size_category': 'medium',
                'features': ['context', 'question', 'answers'],
                'splits': {'train': 80000, 'validation': 10000},
                'tags': ['question-answering', 'english', 'benchmark'],
                'webpage': 'https://rajpurkar.github.io/SQuAD-explorer/',
                'repository': 'https://github.com/rajpurkar/SQuAD-explorer'
            }
        },
        'trending': {
            'success': True,
            'trending': [
                {
                    'id': 'glue',
                    'author': 'nyu-mll',
                    'downloads': 800000,
                    'likes': 3200,
                    'tasks': ['text-classification', 'natural-language-inference'],
                    'trend_score': 95
                },
                {
                    'id': 'coco',
                    'author': 'cocodataset',
                    'downloads': 600000,
                    'likes': 2800,
                    'tasks': ['image-captioning', 'object-detection'],
                    'trend_score': 88
                }
            ]
        },
        'quality_analysis': {
            'success': True,
            'analysis': {
                'overall_score': 85.5,
                'grade': 'A (Very Good)',
                'factors': {
                    'downloads': 90,
                    'likes': 85,
                    'description_length': 80,
                    'has_documentation': 85,
                    'has_tags': 90,
                    'recent_updates': 75
                },
                'recommendations': 'This dataset appears to be high quality and well-maintained.'
            }
        },
        'comparison': {
            'success': True,
            'comparison': {
                'datasets': [
                    {
                        'id': 'squad',
                        'metrics': {
                            'size_score': 75,
                            'quality_score': 90,
                            'popularity_score': 95,
                            'overall_score': 86.7
                        }
                    },
                    {
                        'id': 'squad_v2',
                        'metrics': {
                            'size_score': 80,
                            'quality_score': 85,
                            'popularity_score': 88,
                            'overall_score': 84.3
                        }
                    }
                ],
                'best_for': {
                    'size': 'squad_v2',
                    'quality': 'squad',
                    'popularity': 'squad',
                    'beginners': 'squad'
                }
            }
        }
    }


@pytest.fixture
def error_scenarios():
    """Error scenarios for testing."""
    return {
        'api_error': Exception("Hugging Face API unavailable"),
        'rate_limit': Exception("Rate limit exceeded"),
        'not_found': Exception("Dataset not found"),
        'network_error': Exception("Network connection failed"),
        'invalid_token': Exception("Invalid API token"),
        'library_missing': ImportError("datasets library not installed")
    }


@pytest.fixture
def performance_thresholds():
    """Performance thresholds for testing."""
    return {
        'search_response_time': 2.0,  # seconds
        'info_response_time': 1.5,    # seconds
        'analysis_response_time': 3.0, # seconds
        'web_page_load_time': 3.0,    # seconds
        'concurrent_users': 50,
        'cache_hit_rate': 0.7,        # 70%
        'memory_usage_mb': 100        # MB
    }


# Test markers for different test categories
pytest.mark.unit = pytest.mark.unit
pytest.mark.integration = pytest.mark.integration
pytest.mark.e2e = pytest.mark.e2e
pytest.mark.performance = pytest.mark.performance
pytest.mark.security = pytest.mark.security
pytest.mark.reliability = pytest.mark.reliability


# Custom pytest markers configuration
def pytest_configure(config):
    """Configure custom pytest markers."""
    config.addinivalue_line(
        "markers", "unit: Unit tests for individual components"
    )
    config.addinivalue_line(
        "markers", "integration: Integration tests between components"
    )
    config.addinivalue_line(
        "markers", "e2e: End-to-end tests for complete workflows"
    )
    config.addinivalue_line(
        "markers", "performance: Performance and load testing"
    )
    config.addinivalue_line(
        "markers", "security: Security testing"
    )
    config.addinivalue_line(
        "markers", "reliability: Reliability and error recovery testing"
    )


# Environment setup for tests
@pytest.fixture(scope="session", autouse=True)
def setup_test_environment():
    """Set up test environment variables."""
    # Set test environment variables
    os.environ['TESTING'] = 'true'
    os.environ['DATASET_CACHE_DIR'] = './test_cache'
    os.environ['ENABLE_DATASET_CACHE'] = 'true'
    
    # Mock Telegram bot token for testing
    os.environ['TELEGRAM_BOT_TOKEN'] = 'test_token_12345'
    
    # Mock OpenAI API key for testing
    os.environ['OPENAI_API_KEY'] = 'test_openai_key'
    
    yield
    
    # Clean up environment variables
    for key in ['TESTING', 'DATASET_CACHE_DIR', 'ENABLE_DATASET_CACHE']:
        if key in os.environ:
            del os.environ[key]


# Async test helper
@pytest.fixture
def async_test():
    """Helper for async tests."""
    async def run_async_test(test_func, *args, **kwargs):
        """Run an async test function."""
        return await test_func(*args, **kwargs)
    return run_async_test
