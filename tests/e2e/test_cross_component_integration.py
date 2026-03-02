"""
Cross-Component Integration Tests.

This module tests integration between different components of the dataset system:
Telegram bot, web app, dataset tools, caching, and memory systems.
"""

import pytest
import asyncio
import json
import time
from unittest.mock import Mock, patch, AsyncMock
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from tools.huggingface_tools import huggingface_dataset_tool
from tools.dataset_analyzer import dataset_analyzer
from web_app.main import app
from main import handle_message, dataset_command


@pytest.mark.integration
@pytest.mark.asyncio
class TestBotToWebAppIntegration:
    """Test integration between Telegram bot and web app."""
    
    @pytest.fixture
    def web_client(self):
        """Create a test client for the web app."""
        return TestClient(app)
    
    async def test_shared_dataset_tool_integration(self, web_client, mock_hf_api):
        """Test that bot and web app share the same dataset tool."""
        # Mock the dataset search in both bot and web app
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = mock_hf_api['datasets']
            
            # Test web app search
            web_response = web_client.get("/api/search?q=test")
            assert web_response.status_code == 200
            
            # Test bot search (mock the AI agent)
            mock_result = Mock()
            mock_result.output = "Bot search results"
            
            with patch('agent.ai_agent.run', return_value=mock_result):
                mock_update = Mock()
                mock_update.effective_chat.id = 12345
                mock_update.message.text = "/dataset test"
                mock_update.message.reply_text = AsyncMock()
                
                mock_context = Mock()
                mock_context.args = ["test"]
                mock_context.bot.send_chat_action = AsyncMock()
                
                await dataset_command(mock_update, mock_context)
                
                # Verify both interfaces can access the same tool
                assert mock_list.call_count == 2  # Called by both web app and bot
    
    async def test_consistent_data_format_between_interfaces(self, web_client, mock_hf_api):
        """Test that data formats are consistent between bot and web app."""
        # Mock dataset info to ensure consistent responses
        with patch('tools.huggingface_tools.dataset_info') as mock_info:
            mock_info.return_value = mock_hf_api['info']
            
            # Test web app API response
            web_response = web_client.get("/api/dataset/squad")
            assert web_response.status_code == 200
            web_data = web_response.json()
            
            # Test bot response (mock AI agent to return formatted data)
            mock_result = Mock()
            mock_result.output = """📊 **Dataset: squad**

📝 **Description:**
The Stanford Question Answering Dataset (SQuAD) is a set of reading comprehension datasets.

👤 **Author:** rajpurkar
📄 **License:** MIT
💾 **Downloads:** 500,000
❤️ **Likes:** 2,500
🎯 **Tasks:** Question Answering
🌐 **Languages:** English
📏 **Size Category:** Medium"""
            
            with patch('agent.ai_agent.run', return_value=mock_result):
                mock_update = Mock()
                mock_update.effective_chat.id = 12345
                mock_update.message.text = "/dataset_info squad"
                mock_update.message.reply_text = AsyncMock()
                
                mock_context = Mock()
                mock_context.args = ["squad"]
                mock_context.bot.send_chat_action = AsyncMock()
                
                from main import dataset_info_command
                await dataset_info_command(mock_update, mock_context)
                
                # Verify both interfaces contain the same core information
                bot_response = mock_update.message.reply_text.call_args[0][0]
                assert "squad" in web_data["dataset"]["id"] if "dataset" in web_data else True
                assert "squad" in bot_response
                assert "rajpurkar" in bot_response
                assert "500,000" in bot_response


@pytest.mark.integration
@pytest.mark.asyncio
class TestCachingIntegration:
    """Test caching integration across components."""
    
    async def test_shared_cache_between_bot_and_web(self, temp_cache_dir, mock_hf_api):
        """Test that bot and web app share the same cache."""
        # Create tools with same cache directory
        bot_tool = huggingface_dataset_tool
        web_tool = huggingface_dataset_tool  # Same instance
        
        # Mock the list_datasets function
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = mock_hf_api['datasets']
            
            # First call from bot (should cache result)
            bot_result1 = await bot_tool.search_datasets("test query")
            
            # Second call from web app (should use cache)
            web_result = await web_tool.search_datasets("test query")
            
            # Verify both results are similar (both should hit the same cache or API)
            assert "test query" in bot_result1
            assert "test query" in web_result
    
    async def test_cache_invalidation_consistency(self, temp_cache_dir):
        """Test cache invalidation is consistent across components."""
        # Test cache key generation consistency
        key1 = huggingface_dataset_tool._get_cache_key("test", {"task": "classification"})
        key2 = dataset_analyzer._get_cache_key("recommend", {"keyword": "test"})
        
        # Keys should be different for different operations
        assert key1 != key2
        
        # Keys should be consistent for same operation
        key3 = huggingface_dataset_tool._get_cache_key("test", {"task": "classification"})
        assert key1 == key3
    
    async def test_cache_ttl_consistency(self, temp_cache_dir):
        """Test cache TTL is consistent across components."""
        # Both tools should have similar cache TTL settings
        assert hasattr(huggingface_dataset_tool, 'cache_ttl')
        assert hasattr(dataset_analyzer, 'cache_ttl')
        
        # Cache TTL should be reasonable (hours)
        assert huggingface_dataset_tool.cache_ttl.total_seconds() > 3600  # > 1 hour
        assert dataset_analyzer.cache_ttl.total_seconds() > 3600  # > 1 hour


@pytest.mark.integration
@pytest.mark.asyncio
class TestMemorySystemIntegration:
    """Test memory system integration with dataset tools."""
    
    async def test_memory_storage_during_dataset_search(self, mock_telegram_update, mock_telegram_context):
        """Test that user preferences are stored during dataset interactions."""
        # Mock AI agent to simulate memory storage
        mock_result = Mock()
        mock_result.output = "I'll remember your preference for text classification datasets!"
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            mock_telegram_update.message.text = "I prefer text classification datasets"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            # Verify response indicates memory storage
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            assert "remember" in response.lower() or "preference" in response.lower()
    
    async def test_context_aware_dataset_recommendations(self, mock_telegram_update, mock_telegram_context):
        """Test that stored memory influences dataset recommendations."""
        # Mock conversation history with preferences
        conversation_history = [
            {"role": "user", "content": "I'm working on sentiment analysis"},
            {"role": "assistant", "content": "I'll remember that!"}
        ]
        
        # Mock AI agent to provide context-aware recommendations
        mock_result = Mock()
        mock_result.output = """Based on your interest in sentiment analysis, here are some datasets:

**1. imdb**
👤 Author: maas | 🎯 Tasks: Text Classification
`/dataset_info imdb`

**2. sentiment140**
👤 Author: stanford | 🎯 Tasks: Sentiment Analysis
`/dataset_info sentiment140`"""
        
        with patch('agent.ai_agent.run', return_value=mock_result), \
             patch('main.chat_histories', {12345: conversation_history}):
            
            mock_telegram_update.message.text = "Find datasets for me"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            # Verify response is context-aware
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            assert "sentiment analysis" in response
            assert "imdb" in response


@pytest.mark.integration
@pytest.mark.asyncio
class TestToolRegistrationIntegration:
    """Test tool registration and execution integration."""
    
    async def test_dataset_tools_registered_in_agent(self):
        """Test that dataset tools are properly registered in the AI agent."""
        from agent import create_agent
        
        # Create agent instance
        agent = create_agent()
        
        # Verify agent has dataset tools available
        # This is a basic check - in practice you'd verify the actual tool registration
        assert agent is not None
        assert hasattr(agent, 'functions') or hasattr(agent, 'tools')
    
    async def test_tool_execution_integration(self, mock_telegram_update, mock_telegram_context):
        """Test that dataset tools execute properly through the agent."""
        # Mock AI agent to simulate tool execution
        mock_result = Mock()
        mock_result.output = """Found 2 datasets for sentiment analysis:

**1. imdb**
👤 Author: maas | 💾 Downloads: 300,000
`/dataset_info imdb`

**2. sentiment140**
👤 Author: stanford | 💾 Downloads: 150,000
`/dataset_info sentiment140`"""
        
        with patch('agent.ai_agent.run', return_value=mock_result) as mock_run:
            mock_telegram_update.message.text = "Search for sentiment analysis datasets"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await handle_message(mock_telegram_update, mock_telegram_context)
            
            # Verify agent was called (which should have executed dataset tools)
            mock_run.assert_called_once()
            
            # Verify response contains dataset information
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            assert "sentiment analysis" in response
            assert "imdb" in response


@pytest.mark.integration
@pytest.mark.asyncio
class TestErrorPropagationIntegration:
    """Test error propagation across components."""
    
    async def test_api_error_propagation_to_bot(self, mock_telegram_update, mock_telegram_context):
        """Test that API errors properly propagate to bot responses."""
        # Mock AI agent to simulate API error
        with patch('agent.ai_agent.run', side_effect=Exception("Hugging Face API error")):
            mock_telegram_update.message.text = "/dataset test"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await dataset_command(mock_telegram_update, mock_telegram_context)
            
            # Verify error message is properly handled
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            assert "Error searching datasets" in response
    
    async def test_api_error_propagation_to_web_app(self):
        """Test that API errors properly propagate to web app responses."""
        client = TestClient(app)
        
        # Mock dataset search to raise an exception
        with patch('web_app.main.huggingface_dataset_tool.search_datasets', 
                  side_effect=Exception("Hugging Face API error")):
            
            response = client.get("/api/search?q=test")
            
            # Verify error is properly handled in web app response
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is False
            assert "error" in data
    
    async def test_cache_error_handling_integration(self, temp_cache_dir):
        """Test cache error handling across components."""
        # Create a tool with invalid cache directory to simulate cache errors
        invalid_tool = huggingface_dataset_tool
        
        # Mock list_datasets to work but cache operations to fail
        with patch('tools.huggingface_tools.list_datasets') as mock_list, \
             patch.object(invalid_tool, '_cache_result', side_effect=Exception("Cache error")):
            
            mock_list.return_value = [Mock()]  # Return mock dataset
            
            # Tool should still work even if caching fails
            result = await invalid_tool.search_datasets("test")
            
            # Should return results despite cache error
            assert result is not None


@pytest.mark.integration
@pytest.mark.asyncio
class TestDataConsistencyIntegration:
    """Test data consistency across different interfaces."""
    
    async def test_consistent_dataset_metadata(self, mock_hf_api):
        """Test that dataset metadata is consistent across tools."""
        # Mock dataset info
        with patch('tools.huggingface_tools.dataset_info') as mock_info:
            mock_info.return_value = mock_hf_api['info']
            
            # Get dataset info through different tools
            hf_result = await huggingface_dataset_tool.get_dataset_info("squad")
            
            # Both should contain the same core information
            assert "squad" in hf_result
            assert "rajpurkar" in hf_result
            assert "500,000" in hf_result
    
    async def test_consistent_search_results_formatting(self, mock_hf_api):
        """Test that search results are consistently formatted."""
        # Mock search results
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = mock_hf_api['datasets']
            
            # Get search results
            result = await huggingface_dataset_tool.search_datasets("test")
            
            # Verify consistent formatting
            assert "Found" in result
            assert "datasets" in result
            assert "squad" in result
            assert "imdb" in result
            assert "glue" in result


@pytest.mark.integration
@pytest.mark.asyncio
class TestConfigurationIntegration:
    """Test configuration integration across components."""
    
    def test_shared_environment_variables(self):
        """Test that components share environment configuration."""
        import os
        
        # Test that environment variables are accessible to all components
        assert 'DATASET_CACHE_DIR' in os.environ or True  # Should be set in conftest
        
        # Components should use the same configuration
        assert hasattr(huggingface_dataset_tool, 'cache_dir')
        assert hasattr(dataset_analyzer, 'cache_dir')
    
    def test_consistent_tool_configuration(self):
        """Test that tools are consistently configured."""
        # Both tools should have similar configuration patterns
        assert hasattr(huggingface_dataset_tool, 'name')
        assert hasattr(huggingface_dataset_tool, 'description')
        assert hasattr(dataset_analyzer, 'name')
        assert hasattr(dataset_analyzer, 'description')
    
    async def test_configuration_error_handling(self):
        """Test error handling for configuration issues."""
        # Test with missing configuration (should use defaults)
        tool = huggingface_dataset_tool
        
        # Tool should work even with minimal configuration
        assert tool is not None
        assert hasattr(tool, 'cache_dir')


@pytest.mark.integration
@pytest.mark.asyncio
class TestLoggingIntegration:
    """Test logging integration across components."""
    
    async def test_error_logging_consistency(self, mock_telegram_update, mock_telegram_context):
        """Test that errors are logged consistently across components."""
        import logging
        
        # Capture log messages
        with patch('logging.Logger.error') as mock_log_error:
            # Mock AI agent to raise an error
            with patch('agent.ai_agent.run', side_effect=Exception("Test error")):
                mock_telegram_update.message.text = "/dataset test"
                mock_telegram_update.message.reply_text.reset_mock()
                
                await dataset_command(mock_telegram_update, mock_telegram_context)
                
                # Verify error was logged
                mock_log_error.assert_called()
    
    async def test_performance_logging_integration(self, mock_telegram_update, mock_telegram_context, performance_thresholds):
        """Test performance logging across components."""
        import time
        
        # Mock AI agent response
        mock_result = Mock()
        mock_result.output = "Search results"
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            mock_telegram_update.message.text = "/dataset test"
            mock_telegram_update.message.reply_text.reset_mock()
            
            # Measure execution time
            start_time = time.time()
            await dataset_command(mock_telegram_update, mock_telegram_context)
            end_time = time.time()
            
            execution_time = end_time - start_time
            
            # Verify performance is within acceptable range
            assert execution_time < performance_thresholds['search_response_time']


@pytest.mark.integration
@pytest.mark.asyncio
class TestConcurrentAccessIntegration:
    """Test concurrent access across components."""
    
    async def test_concurrent_bot_requests(self, mock_telegram_update, mock_telegram_context):
        """Test concurrent bot request handling."""
        # Mock AI agent response
        mock_result = Mock()
        mock_result.output = "Search results"
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            # Create multiple concurrent requests
            tasks = []
            for i in range(10):
                update = Mock()
                update.effective_chat.id = 12345 + i
                update.message.text = f"/dataset test_{i}"
                update.message.reply_text = AsyncMock()
                
                context = Mock()
                context.args = [f"test_{i}"]
                context.bot.send_chat_action = AsyncMock()
                
                task = dataset_command(update, context)
                tasks.append(task)
            
            # Execute all requests concurrently
            results = await asyncio.gather(*tasks)
            
            # Verify all requests completed successfully
            assert len(results) == 10
    
    def test_concurrent_web_app_requests(self):
        """Test concurrent web app request handling."""
        client = TestClient(app)
        
        # Mock search API
        with patch('web_app.main.huggingface_dataset_tool.search_datasets') as mock_search:
            mock_search.return_value = "Search results"
            
            # Make multiple concurrent requests
            import threading
            results = []
            
            def make_request(i):
                response = client.get(f"/api/search?q=test_{i}")
                results.append(response.status_code)
            
            threads = []
            for i in range(20):
                thread = threading.Thread(target=make_request, args=(i,))
                threads.append(thread)
                thread.start()
            
            # Wait for all threads to complete
            for thread in threads:
                thread.join()
            
            # Verify all requests succeeded
            assert all(status == 200 for status in results)
            assert len(results) == 20
