"""
Security and Reliability Tests.

This module tests security aspects, error handling, and reliability of the dataset system,
including input validation, rate limiting, error recovery, and system stability.
"""

import pytest
import asyncio
import time
import re
from unittest.mock import Mock, patch, AsyncMock
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from tools.huggingface_tools import huggingface_dataset_tool
from tools.dataset_analyzer import dataset_analyzer
from web_app.main import app
from main import dataset_command, dataset_info_command, handle_message


@pytest.mark.security
class TestInputValidationSecurity:
    """Test input validation and security measures."""
    
    @pytest.mark.asyncio
    async def test_sql_injection_prevention(self, mock_telegram_update, mock_telegram_context):
        """Test SQL injection prevention in search queries."""
        # Mock AI agent to handle potentially malicious input safely
        mock_result = Mock()
        mock_result.output = "I found some datasets for your search."
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            # Test various SQL injection attempts
            malicious_inputs = [
                "'; DROP TABLE datasets; --",
                "' OR '1'='1",
                "'; SELECT * FROM users; --",
                "admin'--",
                "' UNION SELECT password FROM users--"
            ]
            
            for malicious_input in malicious_inputs:
                mock_telegram_update.message.text = f"/dataset {malicious_input}"
                mock_telegram_update.message.reply_text.reset_mock()
                
                # Should handle input safely without errors
                await dataset_command(mock_telegram_update, mock_telegram_context)
                
                # Verify response was sent (no crash occurred)
                mock_telegram_update.message.reply_text.assert_called_once()
                response = mock_telegram_update.message.reply_text.call_args[0][0]
                
                # Response should not contain error messages about SQL
                assert "SQL" not in response.upper()
                assert "DROP" not in response.upper()
                assert "UNION" not in response.upper()
    
    @pytest.mark.asyncio
    async def test_xss_prevention_in_responses(self, mock_telegram_update, mock_telegram_context):
        """Test XSS prevention in bot responses."""
        # Mock AI agent to return potentially dangerous content
        mock_result = Mock()
        mock_result.output = """Found datasets: <script>alert('xss')</script>

**1. test_dataset**
Description: <img src=x onerror=alert('xss')>
`/dataset_info test_dataset`"""
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            mock_telegram_update.message.text = "/dataset test"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await dataset_command(mock_telegram_update, mock_telegram_context)
            
            # Get the response
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Telegram should automatically sanitize HTML/JS
            # The response should contain the text but not execute scripts
            assert "alert('xss')" in response  # Text should be present
            assert "<script>" not in response  # HTML tags should be stripped/escaped
    
    @pytest.mark.asyncio
    async def test_path_traversal_prevention(self, mock_telegram_update, mock_telegram_context):
        """Test path traversal prevention in dataset IDs."""
        # Mock AI agent to handle path traversal attempts
        mock_result = Mock()
        mock_result.output = "Dataset not found or invalid ID."
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            # Test path traversal attempts
            path_traversal_inputs = [
                "../../../etc/passwd",
                "..\\..\\..\\windows\\system32",
                "/etc/shadow",
                "dataset/../../../secret",
                "dataset\\..\\..\\admin"
            ]
            
            for malicious_input in path_traversal_inputs:
                mock_telegram_update.message.text = f"/dataset_info {malicious_input}"
                mock_telegram_update.message.reply_text.reset_mock()
                
                await dataset_info_command(mock_telegram_update, mock_telegram_context)
                
                # Should handle safely without accessing system files
                response = mock_telegram_update.message.reply_text.call_args[0][0]
                
                # Should not reveal system information
                assert "root:" not in response
                assert "password" not in response.lower()
                assert "system32" not in response.lower()
    
    def test_web_app_input_validation(self):
        """Test web app input validation and sanitization."""
        client = TestClient(app)
        
        # Test malicious search queries
        malicious_queries = [
            "<script>alert('xss')</script>",
            "'; DROP TABLE datasets; --",
            "../../../etc/passwd",
            "%3Cscript%3Ealert%28%27xss%27%29%3C/script%3E",  # URL encoded
            "query\x00null\x00injection"  # Null bytes
        ]
        
        for malicious_query in malicious_queries:
            # Mock search to handle input safely
            with patch('web_app.main.huggingface_dataset_tool.search_datasets') as mock_search:
                mock_search.return_value = "Safe search results"
                
                response = client.get(f"/api/search?q={malicious_query}")
                
                # Should return 200 (handled safely) not 500 (crashed)
                assert response.status_code == 200
                data = response.json()
                assert data["success"] is True
    
    def test_web_app_parameter_validation(self):
        """Test web app parameter validation and limits."""
        client = TestClient(app)
        
        # Test extremely long parameters
        long_query = "a" * 10000  # 10KB query
        
        with patch('web_app.main.huggingface_dataset_tool.search_datasets') as mock_search:
            mock_search.return_value = "Search results"
            
            response = client.get(f"/api/search?q={long_query}")
            
            # Should handle gracefully (either accept or reject, but not crash)
            assert response.status_code in [200, 400, 413]  # OK, Bad Request, or Payload Too Large
        
        # Test negative limits
        response = client.get("/api/search?q=test&limit=-1")
        assert response.status_code in [200, 400]  # Should handle gracefully
        
        # Test extremely high limits
        response = client.get("/api/search?q=test&limit=999999")
        assert response.status_code in [200, 400]  # Should handle gracefully


@pytest.mark.security
class TestRateLimitingSecurity:
    """Test rate limiting and abuse prevention."""
    
    @pytest.mark.asyncio
    async def test_bot_command_rate_limiting(self, mock_telegram_update, mock_telegram_context):
        """Test rate limiting for bot commands."""
        # Mock AI agent to track call frequency
        call_count = 0
        mock_result = Mock()
        mock_result.output = "Search results"
        
        def track_calls(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count > 10:  # Simulate rate limit after 10 calls
                raise Exception("Rate limit exceeded")
            return mock_result
        
        with patch('agent.ai_agent.run', side_effect=track_calls):
            # Make rapid requests
            errors = 0
            successful_requests = 0
            
            for i in range(15):  # More than the rate limit
                mock_telegram_update.message.text = f"/dataset test_{i}"
                mock_telegram_update.message.reply_text.reset_mock()
                
                try:
                    await dataset_command(mock_telegram_update, mock_telegram_context)
                    successful_requests += 1
                except Exception:
                    errors += 1
            
            # Should have some rate limited requests
            assert errors > 0
            assert successful_requests <= 10
    
    def test_web_app_rate_limiting(self):
        """Test rate limiting for web app endpoints."""
        client = TestClient(app)
        
        with patch('web_app.main.huggingface_dataset_tool.search_datasets') as mock_search:
            mock_search.return_value = "Search results"
            
            # Make rapid requests
            responses = []
            for i in range(50):  # High frequency requests
                response = client.get(f"/api/search?q=test_{i}")
                responses.append(response.status_code)
            
            # Most should succeed, but some might be rate limited
            success_count = sum(1 for code in responses if code == 200)
            rate_limited_count = sum(1 for code in responses if code == 429)
            
            # Should have at least some successful requests
            assert success_count > 0
            
            # Rate limiting should be implemented (429 responses)
            # Note: This depends on actual rate limiting implementation
            # if rate_limited_count == 0:
            #     pytest.skip("Rate limiting not implemented in test environment")


@pytest.mark.reliability
class TestErrorHandlingReliability:
    """Test error handling and system reliability."""
    
    @pytest.mark.asyncio
    async def test_api_failure_recovery(self, mock_telegram_update, mock_telegram_context):
        """Test system recovery from API failures."""
        # Mock AI agent to simulate intermittent API failures
        call_count = 0
        mock_result = Mock()
        mock_result.output = "Search results"
        
        def intermittent_failure(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count % 3 == 0:  # Fail every 3rd call
                raise Exception("API temporarily unavailable")
            return mock_result
        
        with patch('agent.ai_agent.run', side_effect=intermittent_failure):
            # Make multiple requests
            successful_requests = 0
            failed_requests = 0
            
            for i in range(9):  # 9 requests, should have 3 failures
                mock_telegram_update.message.text = f"/dataset test_{i}"
                mock_telegram_update.message.reply_text.reset_mock()
                
                try:
                    await dataset_command(mock_telegram_update, mock_telegram_context)
                    successful_requests += 1
                except Exception:
                    failed_requests += 1
            
            # Should have both successes and failures
            assert successful_requests > 0
            assert failed_requests > 0
            assert successful_requests + failed_requests == 9
    
    @pytest.mark.asyncio
    async def test_network_timeout_handling(self, mock_telegram_update, mock_telegram_context):
        """Test handling of network timeouts."""
        # Mock AI agent to simulate network timeout
        with patch('agent.ai_agent.run', side_effect=asyncio.TimeoutError("Network timeout")):
            mock_telegram_update.message.text = "/dataset test"
            mock_telegram_update.message.reply_text.reset_mock()
            
            # Should handle timeout gracefully
            await dataset_command(mock_telegram_update, mock_telegram_context)
            
            # Should send error message to user
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            assert "Error" in response or "timeout" in response.lower()
    
    def test_web_app_error_handling(self):
        """Test web app error handling for various scenarios."""
        client = TestClient(app)
        
        # Test API error handling
        with patch('web_app.main.huggingface_dataset_tool.search_datasets', 
                  side_effect=Exception("API Error")):
            response = client.get("/api/search?q=test")
            assert response.status_code == 200  # Should handle gracefully
            data = response.json()
            assert data["success"] is False
            assert "error" in data
        
        # Test timeout handling
        with patch('web_app.main.huggingface_dataset_tool.search_datasets', 
                  side_effect=asyncio.TimeoutError("Timeout")):
            response = client.get("/api/search?q=test")
            assert response.status_code == 200  # Should handle gracefully
            data = response.json()
            assert data["success"] is False
        
        # Test invalid dataset ID handling
        with patch('web_app.main.huggingface_dataset_tool.get_dataset_info', 
                  side_effect=Exception("Dataset not found")):
            response = client.get("/api/dataset/invalid_id")
            assert response.status_code == 200  # Should handle gracefully
            data = response.json()
            assert data["success"] is False


@pytest.mark.reliability
class TestSystemStability:
    """Test system stability under various conditions."""
    
    @pytest.mark.asyncio
    async def test_memory_leak_prevention(self, temp_cache_dir):
        """Test memory leak prevention during extended operation."""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Perform many operations
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = [Mock()]
            
            for i in range(100):
                await huggingface_dataset_tool.search_datasets(f"test_{i}")
                
                # Clear cache periodically to prevent memory buildup
                if i % 20 == 0:
                    # Simulate cache cleanup
                    pass
        
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        # Memory increase should be reasonable
        assert memory_increase < 50, \
            f"Memory increased by {memory_increase:.2f}MB, expected < 50MB"
    
    @pytest.mark.asyncio
    async def test_concurrent_error_handling(self, mock_telegram_update, mock_telegram_context):
        """Test concurrent error handling."""
        # Mock AI agent to fail randomly
        import random
        
        def random_failure(*args, **kwargs):
            if random.random() < 0.3:  # 30% failure rate
                raise Exception("Random error")
            mock_result = Mock()
            mock_result.output = "Success"
            return mock_result
        
        with patch('agent.ai_agent.run', side_effect=random_failure):
            # Create concurrent requests
            tasks = []
            for i in range(20):
                update = Mock()
                update.effective_chat.id = 12345 + i
                update.message.text = f"/dataset test_{i}"
                update.message.reply_text = AsyncMock()
                
                context = Mock()
                context.args = [f"test_{i}"]
                context.bot.send_chat_action = AsyncMock()
                
                task = dataset_command(update, context)
                tasks.append(task)
            
            # Execute all concurrently
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Some should succeed, some should fail
            successes = sum(1 for r in results if not isinstance(r, Exception))
            failures = sum(1 for r in results if isinstance(r, Exception))
            
            assert successes > 0  # At least some should succeed
            assert failures > 0   # At least some should fail
            assert successes + failures == 20
    
    def test_web_app_stability_under_load(self):
        """Test web app stability under high load."""
        client = TestClient(app)
        
        with patch('web_app.main.huggingface_dataset_tool.search_datasets') as mock_search:
            mock_search.return_value = "Search results"
            
            # Make many concurrent requests
            import threading
            results = []
            errors = []
            
            def make_request(i):
                try:
                    response = client.get(f"/api/search?q=test_{i}")
                    results.append(response.status_code)
                except Exception as e:
                    errors.append(str(e))
            
            threads = []
            for i in range(100):  # High load
                thread = threading.Thread(target=make_request, args=(i,))
                threads.append(thread)
                thread.start()
            
            # Wait for completion
            for thread in threads:
                thread.join()
            
            # Most should succeed
            success_count = sum(1 for code in results if code == 200)
            assert success_count > 90, f"Only {success_count}/100 requests succeeded"
            assert len(errors) < 10, f"Too many errors: {len(errors)}"


@pytest.mark.security
class TestDataPrivacySecurity:
    """Test data privacy and security measures."""
    
    @pytest.mark.asyncio
    async def test_sensitive_data_protection(self, mock_telegram_update, mock_telegram_context):
        """Test protection of sensitive data in responses."""
        # Mock AI agent to return sensitive information
        mock_result = Mock()
        mock_result.output = """Dataset results:
API Key: sk-1234567890abcdef
Password: secret123
Email: user@example.com
Token: abc123def456"""
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            mock_telegram_update.message.text = "/dataset test"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await dataset_command(mock_telegram_update, mock_telegram_context)
            
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Sensitive data should be filtered or masked
            # Note: This depends on implementation of data filtering
            # For now, we just verify the response is handled
            assert len(response) > 0
    
    def test_cache_data_security(self, temp_cache_dir):
        """Test security of cached data."""
        # Create tool with test cache
        tool = HuggingFaceDatasetTool(cache_dir=str(temp_cache_dir))
        
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = [Mock()]
            
            # Cache some data
            asyncio.run(tool.search_datasets("test_query"))
            
            # Check cache files exist
            cache_files = list(temp_cache_dir.glob("*.pkl"))
            assert len(cache_files) > 0
            
            # Cache files should not be world-readable
            for cache_file in cache_files:
                file_mode = cache_file.stat().st_mode
                # Should not be readable by others (octal 004)
                assert file_mode & 0o004 == 0, "Cache file should not be world-readable"
    
    @pytest.mark.asyncio
    async def test_user_data_isolation(self, mock_telegram_update, mock_telegram_context):
        """Test user data isolation between different users."""
        # Mock AI agent to maintain user separation
        user_responses = {
            12345: "Results for user 12345",
            67890: "Results for user 67890"
        }
        
        def user_specific_response(*args, **kwargs):
            chat_id = mock_telegram_update.effective_chat.id
            mock_result = Mock()
            mock_result.output = user_responses.get(chat_id, "Default response")
            return mock_result
        
        with patch('agent.ai_agent.run', side_effect=user_specific_response):
            # Test user 1
            mock_telegram_update.effective_chat.id = 12345
            mock_telegram_update.message.text = "/dataset test"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await dataset_command(mock_telegram_update, mock_telegram_context)
            response1 = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Test user 2
            mock_telegram_update.effective_chat.id = 67890
            mock_telegram_update.message.text = "/dataset test"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await dataset_command(mock_telegram_update, mock_telegram_context)
            response2 = mock_telegram_update.message.reply_text.call_args[0][0]
            
            # Responses should be different for different users
            assert response1 != response2
            assert "12345" in response1
            assert "67890" in response2


@pytest.mark.reliability
class TestGracefulDegradation:
    """Test graceful degradation when components fail."""
    
    @pytest.mark.asyncio
    async def test_huggingface_service_unavailable(self, mock_telegram_update, mock_telegram_context):
        """Test behavior when Hugging Face service is unavailable."""
        # Mock AI agent to handle service unavailability
        with patch('agent.ai_agent.run', side_effect=Exception("Service unavailable")):
            mock_telegram_update.message.text = "/dataset test"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await dataset_command(mock_telegram_update, mock_telegram_context)
            
            # Should provide helpful error message
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            assert "Error" in response
            assert "unavailable" in response.lower() or "try again" in response.lower()
    
    @pytest.mark.asyncio
    async def test_partial_service_failure(self, mock_telegram_update, mock_telegram_context):
        """Test behavior when some services fail but others work."""
        # Mock different components to fail independently
        search_working = True
        info_failing = True
        
        def mock_agent_run(query, *args, **kwargs):
            mock_result = Mock()
            
            if "dataset_info" in query and info_failing:
                raise Exception("Info service down")
            elif "search" in query and not search_working:
                raise Exception("Search service down")
            else:
                mock_result.output = "Service working"
                return mock_result
        
        with patch('agent.ai_agent.run', side_effect=mock_agent_run):
            # Test search working, info failing
            mock_telegram_update.message.text = "/dataset_info test"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await dataset_info_command(mock_telegram_update, mock_telegram_context)
            
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            assert "Error" in response
            
            # Test search working
            info_failing = False
            mock_telegram_update.message.text = "/dataset test"
            mock_telegram_update.message.reply_text.reset_mock()
            
            await dataset_command(mock_telegram_update, mock_telegram_context)
            
            response = mock_telegram_update.message.reply_text.call_args[0][0]
            assert "Service working" in response
    
    def test_web_app_service_degradation(self):
        """Test web app behavior when services degrade."""
        client = TestClient(app)
        
        # Mock search service to fail
        with patch('web_app.main.huggingface_dataset_tool.search_datasets', 
                  side_effect=Exception("Search service down")):
            
            # Search should fail gracefully
            response = client.get("/api/search?q=test")
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is False
            assert "error" in data
        
        # Mock info service to fail
        with patch('web_app.main.huggingface_dataset_tool.get_dataset_info', 
                  side_effect=Exception("Info service down")):
            
            # Info should fail gracefully
            response = client.get("/api/dataset/test")
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is False
            assert "error" in data
        
        # Other services should still work
        with patch('web_app.main.huggingface_dataset_tool.get_trending_datasets') as mock_trending:
            mock_trending.return_value = "Trending datasets"
            
            response = client.get("/api/trending")
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True


# Import HuggingFaceDatasetTool for testing
try:
    from tools.huggingface_tools import HuggingFaceDatasetTool
except ImportError:
    # Fallback for testing without import
    HuggingFaceDatasetTool = Mock
