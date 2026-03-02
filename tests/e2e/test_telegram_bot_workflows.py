"""
End-to-End Tests for Telegram Bot Workflows.

This module tests complete Telegram bot command workflows for dataset discovery,
including command handling, natural language processing, and error scenarios.
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock, MagicMock
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from main import (
    dataset_command, dataset_info_command, dataset_trending_command, 
    dataset_compare_command, handle_message
)
from tools.huggingface_tools import huggingface_dataset_tool
from tools.dataset_analyzer import dataset_analyzer


@pytest.mark.e2e
@pytest.mark.asyncio
class TestTelegramBotWorkflows:
    """Test complete Telegram bot command workflows."""
    
    async def test_dataset_search_command_workflow(self, mock_telegram_update, mock_telegram_context, mock_hf_api):
        """Test complete /dataset command workflow from input to response."""
        # Setup
        mock_telegram_context.args = ["sentiment", "analysis"]
        mock_telegram_update.message.reply_text.reset_mock()
        
        # Mock the AI agent response
        mock_result = Mock()
        mock_result.output = """🔍 **Found 2 datasets for:** `sentiment analysis`

**1. imdb**
👤 Author: maas | 📊 Size: Small | 💾 Downloads: 300,000 | ❤️ Likes: 1,800
📅 Updated: 2023-03-20 | Tasks: Text Classification
`/dataset_info imdb`

**2. sentiment140**
👤 Author: stanford | 📊 Size: Medium | 💾 Downloads: 150,000 | ❤️ Likes: 900
📅 Updated: 2023-01-15 | Tasks: Sentiment Analysis
`/dataset_info sentiment140`"""
        
        # Mock the list_datasets function
        with patch('tools.huggingface_tools.list_datasets') as mock_list, \
             patch('agent.ai_agent.run', return_value=mock_result) as mock_agent_run:
            
            mock_list.return_value = mock_hf_api['datasets']
            
            # Execute the command
            await dataset_command(mock_telegram_update, mock_telegram_context)
            
            # Verify bot interactions
            mock_telegram_context.bot.send_chat_action.assert_called_once_with(
                chat_id=12345,
                action="typing"
            )
            
            # Verify AI agent was called with correct query
            mock_agent_run.assert_called_once_with("Search for datasets related to: sentiment analysis")
            
            # Verify response was sent
            mock_telegram_update.message.reply_text.assert_called_once()
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Verify response content
            assert "Found 2 datasets" in response
            assert "sentiment analysis" in response
            assert "imdb" in response
            assert "maas" in response
            assert "300,000" in response
    
    async def test_dataset_info_command_workflow(self, mock_telegram_update, mock_telegram_context, mock_hf_api):
        """Test complete /dataset_info command workflow."""
        # Setup
        mock_telegram_context.args = ["squad"]
        mock_telegram_update.message.reply_text.reset_mock()
        
        # Mock the AI agent response
        mock_result = Mock()
        mock_result.output = """📊 **Dataset: squad**

📝 **Description:**
The Stanford Question Answering Dataset (SQuAD) is a set of reading comprehension datasets...

👤 **Author:** rajpurkar
📄 **License:** MIT
💾 **Downloads:** 500,000
❤️ **Likes:** 2,500
🎯 **Tasks:** Question Answering
🌐 **Languages:** English
📏 **Size Category:** Medium

💡 **Usage:** `from datasets import load_dataset; dataset = load_dataset('squad')`"""
        
        with patch('agent.ai_agent.run', return_value=mock_result) as mock_agent_run:
            
            # Execute the command
            await dataset_info_command(mock_telegram_update, mock_telegram_context)
            
            # Verify bot interactions
            mock_telegram_context.bot.send_chat_action.assert_called_once_with(
                chat_id=12345,
                action="typing"
            )
            
            # Verify AI agent was called with correct query
            mock_agent_run.assert_called_once_with("Get detailed information about dataset: squad")
            
            # Verify response was sent
            mock_telegram_update.message.reply_text.assert_called_once()
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Verify response content
            assert "Dataset: squad" in response
            assert "rajpurkar" in response
            assert "500,000" in response
            assert "Question Answering" in response
    
    async def test_dataset_trending_command_workflow(self, mock_telegram_update, mock_telegram_context):
        """Test complete /dataset_trending command workflow."""
        # Setup
        mock_telegram_update.message.reply_text.reset_mock()
        
        # Mock the AI agent response
        mock_result = Mock()
        mock_result.output = """🔥 **Trending Datasets (Past Month)**

**1. glue**
👤 nyu-mll | 💾 800,000 downloads | ❤️ 3,200 likes | Text Classification, Natural Language Inference
`/dataset_info glue`

**2. coco**
👤 cocodataset | 💾 600,000 downloads | ❤️ 2,800 likes | Image Captioning, Object Detection
`/dataset_info coco`"""
        
        with patch('agent.ai_agent.run', return_value=mock_result) as mock_agent_run:
            
            # Execute the command
            await dataset_trending_command(mock_telegram_update, mock_telegram_context)
            
            # Verify bot interactions
            mock_telegram_context.bot.send_chat_action.assert_called_once_with(
                chat_id=12345,
                action="typing"
            )
            
            # Verify AI agent was called
            mock_agent_run.assert_called_once_with("Show trending datasets")
            
            # Verify response was sent
            mock_telegram_update.message.reply_text.assert_called_once()
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Verify response content
            assert "Trending Datasets" in response
            assert "glue" in response
            assert "800,000" in response
    
    async def test_dataset_compare_command_workflow(self, mock_telegram_update, mock_telegram_context):
        """Test complete /dataset_compare command workflow."""
        # Setup
        mock_telegram_context.args = ["squad", "squad_v2"]
        mock_telegram_update.message.reply_text.reset_mock()
        
        # Mock the AI agent response
        mock_result = Mock()
        mock_result.output = """📊 **Dataset Comparison**

| Dataset | Size | Quality | Popularity | Overall |
|---------|------|---------|------------|--------|
| squad | 75 | 90 | 95 | 86.7 |
| squad_v2 | 80 | 85 | 88 | 84.3 |

**🏆 Best For:**
• 📏 Largest Dataset: squad_v2
• ⭐ Highest Quality: squad
• 🔥 Most Popular: squad
• 👶 Best for Beginners: squad

💡 **Recommendation:** Based on the comparison, squad appears to be the better choice overall."""
        
        with patch('agent.ai_agent.run', return_value=mock_result) as mock_agent_run:
            
            # Execute the command
            await dataset_compare_command(mock_telegram_update, mock_telegram_context)
            
            # Verify bot interactions
            mock_telegram_context.bot.send_chat_action.assert_called_once_with(
                chat_id=12345,
                action="typing"
            )
            
            # Verify AI agent was called with correct query
            mock_agent_run.assert_called_once_with("Compare these datasets: squad, squad_v2")
            
            # Verify response was sent
            mock_telegram_update.message.reply_text.assert_called_once()
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Verify response content
            assert "Dataset Comparison" in response
            assert "squad" in response
            assert "squad_v2" in response
            assert "86.7" in response
            assert "84.3" in response
    
    async def test_natural_language_dataset_query(self, mock_telegram_update, mock_telegram_context):
        """Test natural language dataset discovery through message handling."""
        # Setup
        mock_telegram_update.message.text = "Find datasets for sentiment analysis"
        mock_telegram_update.message.reply_text.reset_mock()
        
        # Mock the AI agent response
        mock_result = Mock()
        mock_result.output = """I found some great datasets for sentiment analysis:

**1. imdb**
👤 Author: maas | 📊 Size: Small | 💾 Downloads: 300,000 | ❤️ Likes: 1,800
🎯 Tasks: Text Classification
`/dataset_info imdb`

**2. sentiment140**
👤 Author: stanford | 📊 Size: Medium | 💾 Downloads: 150,000 | ❤️ Likes: 900
🎯 Tasks: Sentiment Analysis
`/dataset_info sentiment140`

Would you like more details about any of these datasets?"""
        
        with patch('agent.ai_agent.run', return_value=mock_result) as mock_agent_run:
            
            # Execute the message handler
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            # Verify bot interactions
            mock_telegram_context.bot.send_chat_action.assert_called_once_with(
                chat_id=12345,
                action="typing"
            )
            
            # Verify AI agent was called with user message
            mock_agent_run.assert_called_once_with(
                "Find datasets for sentiment analysis", 
                message_history=[]
            )
            
            # Verify response was sent
            mock_telegram_update.message.reply_text.assert_called_once()
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Verify response content
            assert "sentiment analysis" in response
            assert "imdb" in response
            assert "sentiment140" in response
    
    async def test_context_aware_recommendations(self, mock_telegram_update, mock_telegram_context):
        """Test context-aware dataset recommendations with conversation history."""
        # Setup
        mock_telegram_update.message.text = "What about question answering datasets?"
        mock_telegram_update.message.reply_text.reset_mock()
        
        # Mock conversation history
        conversation_history = [
            {"role": "user", "content": "I'm working on a machine learning project"},
            {"role": "assistant", "content": "That sounds interesting! What type of project?"},
            {"role": "user", "content": "Natural language processing"}
        ]
        
        # Mock the AI agent response
        mock_result = Mock()
        mock_result.output = """Based on your interest in NLP, here are some excellent question answering datasets:

**1. squad**
👤 Author: rajpurkar | 📊 Size: Medium | 💾 Downloads: 500,000 | ❤️ Likes: 2,500
🎯 Tasks: Question Answering
`/dataset_info squad`

**2. squad_v2**
👤 Author: rajpurkar | 📊 Size: Medium | 💾 Downloads: 450,000 | ❤️ Likes: 2,200
🎯 Tasks: Question Answering
`/dataset_info squad_v2`

These are perfect for NLP projects!"""
        
        with patch('agent.ai_agent.run', return_value=mock_result) as mock_agent_run, \
             patch('main.chat_histories', {12345: conversation_history}):
            
            # Execute the message handler
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            # Verify AI agent was called with history
            mock_agent_run.assert_called_once_with(
                "What about question answering datasets?", 
                message_history=conversation_history
            )
            
            # Verify response content
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            assert "question answering" in response
            assert "squad" in response
            assert "NLP" in response


@pytest.mark.e2e
@pytest.mark.asyncio
class TestTelegramBotErrorHandling:
    """Test error handling in Telegram bot workflows."""
    
    async def test_empty_dataset_command(self, mock_telegram_update, mock_telegram_context):
        """Test /dataset command without arguments."""
        # Setup
        mock_telegram_context.args = []
        mock_telegram_update.message.reply_text.reset_mock()
        
        # Execute the command
        await dataset_command(mock_telegram_update, mock_telegram_context)
        
        # Verify error message was sent
        mock_telegram_update.message.reply_text.assert_called_once()
        response = mock_telegram_update.message.reply_text.call_args[0][0]
        
        assert "Usage:" in response
        assert "/dataset <keyword>" in response
        assert "sentiment analysis" in response
    
    async def test_empty_dataset_info_command(self, mock_telegram_update, mock_telegram_context):
        """Test /dataset_info command without arguments."""
        # Setup
        mock_telegram_context.args = []
        mock_telegram_update.message.reply_text.reset_mock()
        
        # Execute the command
        await dataset_info_command(mock_telegram_update, mock_telegram_context)
        
        # Verify error message was sent
        mock_telegram_update.message.reply_text.assert_called_once()
        response = mock_telegram_update.message.reply_text.call_args[0][0]
        
        assert "Usage:" in response
        assert "/dataset_info <dataset_id>" in response
        assert "squad" in response
    
    async def test_insufficient_compare_arguments(self, mock_telegram_update, mock_telegram_context):
        """Test /dataset_compare command with insufficient arguments."""
        # Setup
        mock_telegram_context.args = ["squad"]  # Only one dataset
        mock_telegram_update.message.reply_text.reset_mock()
        
        # Execute the command
        await dataset_compare_command(mock_telegram_update, mock_telegram_context)
        
        # Verify error message was sent
        mock_telegram_update.message.reply_text.assert_called_once()
        response = mock_telegram_update.message.reply_text.call_args[0][0]
        
        assert "Usage:" in response
        assert "/dataset_compare <dataset1> <dataset2>" in response
        assert "squad squad_v2" in response
    
    async def test_api_error_handling(self, mock_telegram_update, mock_telegram_context):
        """Test handling of API errors during dataset search."""
        # Setup
        mock_telegram_context.args = ["nonexistent"]
        mock_telegram_update.message.reply_text.reset_mock()
        
        # Mock AI agent to raise an exception
        with patch('agent.ai_agent.run', side_effect=Exception("API Error")):
            
            # Execute the command
            await dataset_command(mock_telegram_update, mock_telegram_context)
            
            # Verify error message was sent
            mock_telegram_update.message.reply_text.assert_called_once()
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            assert "❌ Error searching datasets" in response
    
    async def test_rate_limit_handling(self, mock_telegram_update, mock_telegram_context):
        """Test handling of rate limit errors."""
        # Setup
        mock_telegram_context.args = ["popular"]
        mock_telegram_update.message.reply_text.reset_mock()
        
        # Mock AI agent to raise rate limit error
        with patch('agent.ai_agent.run', side_effect=Exception("Rate limit exceeded")):
            
            # Execute the command
            await dataset_command(mock_telegram_update, mock_telegram_context)
            
            # Verify error message was sent
            mock_telegram_update.message.reply_text.assert_called_once()
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            assert "❌ Error searching datasets" in response
    
    async def test_invalid_dataset_id_handling(self, mock_telegram_update, mock_telegram_context):
        """Test handling of invalid dataset IDs."""
        # Setup
        mock_telegram_context.args = ["invalid_dataset_12345"]
        mock_telegram_update.message.reply_text.reset_mock()
        
        # Mock AI agent to return error message
        mock_result = Mock()
        mock_result.output = "❌ Error getting dataset information. Please check the dataset ID."
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            
            # Execute the command
            await dataset_info_command(mock_telegram_update, mock_telegram_context)
            
            # Verify error message was sent
            mock_telegram_update.message.reply_text.assert_called_once()
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            assert "Error getting dataset information" in response


@pytest.mark.e2e
@pytest.mark.asyncio
class TestTelegramBotPerformance:
    """Test performance of Telegram bot workflows."""
    
    async def test_search_response_time(self, mock_telegram_update, mock_telegram_context, performance_thresholds):
        """Test dataset search response time."""
        import time
        
        # Setup
        mock_telegram_context.args = ["sentiment", "analysis"]
        mock_telegram_update.message.reply_text.reset_mock()
        
        # Mock the AI agent response
        mock_result = Mock()
        mock_result.output = "Search results for sentiment analysis..."
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            
            # Measure response time
            start_time = time.time()
            await dataset_command(mock_telegram_update, mock_telegram_context)
            end_time = time.time()
            
            response_time = end_time - start_time
            
            # Verify response time is within threshold
            assert response_time < performance_thresholds['search_response_time'], \
                f"Search took {response_time:.2f}s, expected < {performance_thresholds['search_response_time']}s"
    
    async def test_concurrent_search_requests(self, mock_telegram_update, mock_telegram_context):
        """Test handling of concurrent search requests."""
        # Setup multiple concurrent requests
        requests = []
        for i in range(10):
            update = Mock()
            update.effective_chat.id = 12345 + i
            update.message.text = f"/dataset search_{i}"
            update.message.reply_text = AsyncMock()
            
            context = Mock()
            context.args = [f"search_{i}"]
            context.bot.send_chat_action = AsyncMock()
            
            requests.append((update, context))
        
        # Mock the AI agent response
        mock_result = Mock()
        mock_result.output = f"Search results..."
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            
            # Execute all requests concurrently
            tasks = []
            for update, context in requests:
                task = dataset_command(update, context)
                tasks.append(task)
            
            # Wait for all to complete
            await asyncio.gather(*tasks)
            
            # Verify all requests were handled
            for update, context in requests:
                update.message.reply_text.assert_called_once()
                context.bot.send_chat_action.assert_called_once()


@pytest.mark.e2e
@pytest.mark.asyncio
class TestTelegramBotMemoryIntegration:
    """Test memory integration in Telegram bot workflows."""
    
    async def test_memory_storage_during_search(self, mock_telegram_update, mock_telegram_context):
        """Test that user preferences are stored during dataset search."""
        # Setup
        mock_telegram_update.message.text = "Remember I like text classification datasets"
        mock_telegram_update.message.reply_text.reset_mock()
        
        # Mock the AI agent response
        mock_result = Mock()
        mock_result.output = "I'll remember that you prefer text classification datasets!"
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            
            # Execute the message handler
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            # Verify response was sent
            mock_telegram_update.message.reply_text.assert_called_once()
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            assert "remember" in response.lower()
    
    async def test_context_aware_search_based_on_memory(self, mock_telegram_update, mock_telegram_context):
        """Test that search results are influenced by stored preferences."""
        # Setup
        mock_telegram_update.message.text = "Find some datasets for me"
        mock_telegram_update.message.reply_text.reset_mock()
        
        # Mock conversation history with user preferences
        conversation_history = [
            {"role": "user", "content": "I prefer text classification datasets"},
            {"role": "assistant", "content": "I'll remember that preference!"}
        ]
        
        # Mock the AI agent response with context-aware results
        mock_result = Mock()
        mock_result.output = """Based on your preference for text classification, here are some datasets:

**1. imdb**
👤 Author: maas | 🎯 Tasks: Text Classification
`/dataset_info imdb`

**2. ag_news**
👤 Author: kashif | 🎯 Tasks: Text Classification
`/dataset_info ag_news`"""
        
        with patch('agent.ai_agent.run', return_value=mock_result) as mock_agent_run, \
             patch('main.chat_histories', {12345: conversation_history}):
            
            # Execute the message handler
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            # Verify AI agent was called with history
            mock_agent_run.assert_called_once_with(
                "Find some datasets for me", 
                message_history=conversation_history
            )
            
            # Verify response is context-aware
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            assert "preference for text classification" in response
            assert "imdb" in response
            assert "ag_news" in response
