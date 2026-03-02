"""
Performance and Load Testing.

This module tests performance characteristics and load handling of the dataset system,
including response times, concurrent user support, and resource usage.
"""

import pytest
import asyncio
import time
import threading
import psutil
import os
from unittest.mock import Mock, patch, AsyncMock
from concurrent.futures import ThreadPoolExecutor, as_completed
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from tools.huggingface_tools import huggingface_dataset_tool
from tools.dataset_analyzer import dataset_analyzer
from web_app.main import app
from main import dataset_command, handle_message


@pytest.mark.performance
class TestResponseTimePerformance:
    """Test response time performance for various operations."""
    
    @pytest.mark.asyncio
    async def test_dataset_search_response_time(self, performance_thresholds):
        """Test dataset search response time."""
        # Mock the search function
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = [Mock()]  # Return mock dataset
            
            start_time = time.time()
            result = await huggingface_dataset_tool.search_datasets("test query")
            end_time = time.time()
            
            response_time = end_time - start_time
            
            assert response_time < performance_thresholds['search_response_time'], \
                f"Search took {response_time:.3f}s, expected < {performance_thresholds['search_response_time']}s"
            assert result is not None
    
    @pytest.mark.asyncio
    async def test_dataset_info_response_time(self, performance_thresholds):
        """Test dataset info response time."""
        # Mock the dataset info function
        with patch('tools.huggingface_tools.dataset_info') as mock_info:
            mock_info.return_value = Mock()  # Return mock info
            
            start_time = time.time()
            result = await huggingface_dataset_tool.get_dataset_info("squad")
            end_time = time.time()
            
            response_time = end_time - start_time
            
            assert response_time < performance_thresholds['info_response_time'], \
                f"Info retrieval took {response_time:.3f}s, expected < {performance_thresholds['info_response_time']}s"
            assert result is not None
    
    @pytest.mark.asyncio
    async def test_quality_analysis_response_time(self, performance_thresholds):
        """Test quality analysis response time."""
        # Mock the analysis function
        with patch.object(dataset_analyzer, '_calculate_quality_score') as mock_score:
            mock_score.return_value = {
                'overall_score': 85.5,
                'factors': {'downloads': 90, 'likes': 85},
                'grade': 'A (Very Good)'
            }
            
            start_time = time.time()
            result = await dataset_analyzer.analyze_dataset_quality("squad")
            end_time = time.time()
            
            response_time = end_time - start_time
            
            assert response_time < performance_thresholds['analysis_response_time'], \
                f"Analysis took {response_time:.3f}s, expected < {performance_thresholds['analysis_response_time']}s"
            assert result is not None
    
    def test_web_app_search_response_time(self, performance_thresholds):
        """Test web app search API response time."""
        client = TestClient(app)
        
        with patch('web_app.main.huggingface_dataset_tool.search_datasets') as mock_search:
            mock_search.return_value = "Search results"
            
            start_time = time.time()
            response = client.get("/api/search?q=test")
            end_time = time.time()
            
            response_time = end_time - start_time
            
            assert response.status_code == 200
            assert response_time < performance_thresholds['search_response_time'], \
                f"Web API search took {response_time:.3f}s, expected < {performance_thresholds['search_response_time']}s"
    
    def test_web_app_page_load_time(self, performance_thresholds):
        """Test web app page load time."""
        client = TestClient(app)
        
        start_time = time.time()
        response = client.get("/")
        end_time = time.time()
        
        load_time = end_time - start_time
        
        assert response.status_code == 200
        assert load_time < performance_thresholds['web_page_load_time'], \
            f"Page load took {load_time:.3f}s, expected < {performance_thresholds['web_page_load_time']}s"


@pytest.mark.performance
@pytest.mark.asyncio
class TestConcurrentUserSupport:
    """Test concurrent user support capabilities."""
    
    async def test_concurrent_dataset_searches(self, performance_thresholds):
        """Test concurrent dataset search requests."""
        # Mock the search function
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = [Mock()]
            
            # Create concurrent search tasks
            tasks = []
            for i in range(performance_thresholds['concurrent_users']):
                task = huggingface_dataset_tool.search_datasets(f"query_{i}")
                tasks.append(task)
            
            # Measure total time
            start_time = time.time()
            results = await asyncio.gather(*tasks)
            end_time = time.time()
            
            total_time = end_time - start_time
            
            # Verify all searches completed
            assert len(results) == performance_thresholds['concurrent_users']
            assert all(result is not None for result in results)
            
            # Verify performance (should be much faster than sequential)
            sequential_time = performance_thresholds['concurrent_users'] * performance_thresholds['search_response_time']
            assert total_time < sequential_time * 0.5, \
                f"Concurrent execution took {total_time:.3f}s, sequential would take ~{sequential_time:.3f}s"
    
    async def test_concurrent_bot_commands(self, performance_thresholds):
        """Test concurrent bot command handling."""
        # Mock AI agent response
        mock_result = Mock()
        mock_result.output = "Search results"
        
        with patch('agent.ai_agent.run', return_value=mock_result):
            # Create concurrent command tasks
            tasks = []
            for i in range(20):  # Test with 20 concurrent commands
                update = Mock()
                update.effective_chat.id = 12345 + i
                update.message.text = f"/dataset test_{i}"
                update.message.reply_text = AsyncMock()
                
                context = Mock()
                context.args = [f"test_{i}"]
                context.bot.send_chat_action = AsyncMock()
                
                task = dataset_command(update, context)
                tasks.append(task)
            
            # Execute all commands concurrently
            start_time = time.time()
            results = await asyncio.gather(*tasks)
            end_time = time.time()
            
            total_time = end_time - start_time
            
            # Verify all commands completed
            assert len(results) == 20
            
            # Verify reasonable performance
            assert total_time < 10.0, \
                f"20 concurrent commands took {total_time:.3f}s, expected < 10s"
    
    def test_concurrent_web_app_requests(self, performance_thresholds):
        """Test concurrent web app request handling."""
        client = TestClient(app)
        
        with patch('web_app.main.huggingface_dataset_tool.search_datasets') as mock_search:
            mock_search.return_value = "Search results"
            
            # Make concurrent requests using threading
            results = []
            errors = []
            
            def make_request(request_id):
                try:
                    start_time = time.time()
                    response = client.get(f"/api/search?q=test_{request_id}")
                    end_time = time.time()
                    
                    results.append({
                        'request_id': request_id,
                        'status': response.status_code,
                        'time': end_time - start_time
                    })
                except Exception as e:
                    errors.append({'request_id': request_id, 'error': str(e)})
            
            # Create and start threads
            threads = []
            for i in range(50):  # Test with 50 concurrent requests
                thread = threading.Thread(target=make_request, args=(i,))
                threads.append(thread)
                thread.start()
            
            # Wait for all threads to complete
            for thread in threads:
                thread.join()
            
            # Verify results
            assert len(results) == 50
            assert len(errors) == 0
            
            # Verify all requests succeeded
            for result in results:
                assert result['status'] == 200
            
            # Verify average response time is reasonable
            avg_time = sum(r['time'] for r in results) / len(results)
            assert avg_time < performance_thresholds['search_response_time'] * 2, \
                f"Average response time {avg_time:.3f}s is too high"


@pytest.mark.performance
class TestMemoryUsage:
    """Test memory usage and resource management."""
    
    def test_memory_usage_during_searches(self, performance_thresholds):
        """Test memory usage during multiple searches."""
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Perform multiple searches
        for i in range(100):
            with patch('tools.huggingface_tools.list_datasets') as mock_list:
                mock_list.return_value = [Mock()]
                # Simulate search (synchronous for memory testing)
                asyncio.run(huggingface_dataset_tool.search_datasets(f"test_{i}"))
        
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        # Verify memory usage is within threshold
        assert memory_increase < performance_thresholds['memory_usage_mb'], \
            f"Memory increased by {memory_increase:.2f}MB, expected < {performance_thresholds['memory_usage_mb']}MB"
    
    def test_memory_usage_during_caching(self, temp_cache_dir):
        """Test memory usage during caching operations."""
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Create tool with test cache
        tool = HuggingFaceDatasetTool(cache_dir=str(temp_cache_dir))
        
        # Perform multiple cached searches
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = [Mock()]
            
            for i in range(50):
                asyncio.run(tool.search_datasets(f"test_{i}"))
        
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        # Verify memory usage is reasonable
        assert memory_increase < 50, \
            f"Caching increased memory by {memory_increase:.2f}MB, expected < 50MB"
    
    def test_cache_memory_efficiency(self, temp_cache_dir):
        """Test that caching improves memory efficiency over time."""
        tool = HuggingFaceDatasetTool(cache_dir=str(temp_cache_dir))
        
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = [Mock()]
            
            # First search (should cache result)
            start_time = time.time()
            result1 = asyncio.run(tool.search_datasets("test_query"))
            first_time = time.time() - start_time
            
            # Second search (should use cache)
            start_time = time.time()
            result2 = asyncio.run(tool.search_datasets("test_query"))
            second_time = time.time() - start_time
            
            # Cached search should be faster
            assert second_time < first_time * 0.8, \
                f"Cached search took {second_time:.3f}s, first took {first_time:.3f}s"
            
            # Results should be consistent
            assert result1 == result2


@pytest.mark.performance
class TestCachePerformance:
    """Test caching performance and hit rates."""
    
    def test_cache_hit_rate_performance(self, temp_cache_dir):
        """Test cache hit rate for repeated queries."""
        tool = HuggingFaceDatasetTool(cache_dir=str(temp_cache_dir))
        
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = [Mock()]
            
            # Perform searches with some repeated queries
            queries = ["test1", "test2", "test1", "test3", "test2", "test1", "test4", "test2"]
            
            for query in queries:
                asyncio.run(tool.search_datasets(query))
            
            # Count cache hits by checking how many times list_datasets was called
            # Should be called only for unique queries (4 unique queries out of 8 total)
            assert mock_list.call_count == 4, \
                f"Expected 4 API calls for 8 queries with caching, got {mock_list.call_count}"
            
            # Cache hit rate should be 50% (4 hits out of 8 total)
            hit_rate = (8 - mock_list.call_count) / 8
            assert hit_rate >= performance_thresholds['cache_hit_rate'], \
                f"Cache hit rate {hit_rate:.2%} is below threshold {performance_thresholds['cache_hit_rate']:.0%}"
    
    def test_cache_key_generation_performance(self):
        """Test cache key generation performance."""
        # Test cache key generation speed
        start_time = time.time()
        
        for i in range(1000):
            key = huggingface_dataset_tool._get_cache_key(f"query_{i}", {"task": "test"})
        
        end_time = time.time()
        generation_time = end_time - start_time
        
        # Should be very fast (less than 0.1 seconds for 1000 operations)
        assert generation_time < 0.1, \
            f"Cache key generation took {generation_time:.3f}s for 1000 operations"
    
    def test_cache_storage_performance(self, temp_cache_dir):
        """Test cache storage and retrieval performance."""
        tool = HuggingFaceDatasetTool(cache_dir=str(temp_cache_dir))
        
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = [Mock()]
            
            # Test storage performance
            start_time = time.time()
            result1 = asyncio.run(tool.search_datasets("performance_test"))
            storage_time = time.time() - start_time
            
            # Test retrieval performance
            start_time = time.time()
            result2 = asyncio.run(tool.search_datasets("performance_test"))
            retrieval_time = time.time() - start_time
            
            # Retrieval should be faster than storage
            assert retrieval_time < storage_time, \
                f"Cache retrieval {retrieval_time:.3f}s should be faster than storage {storage_time:.3f}s"
            
            # Both should be reasonably fast
            assert storage_time < 1.0, \
                f"Cache storage took {storage_time:.3f}s, expected < 1s"
            assert retrieval_time < 0.5, \
                f"Cache retrieval took {retrieval_time:.3f}s, expected < 0.5s"


@pytest.mark.performance
class TestScalabilityLimits:
    """Test scalability limits and performance degradation."""
    
    @pytest.mark.asyncio
    async def test_performance_under_load(self):
        """Test performance characteristics under increasing load."""
        # Mock the search function
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = [Mock()]
            
            # Test with different load levels
            load_levels = [1, 5, 10, 25, 50]
            performance_data = []
            
            for load in load_levels:
                start_time = time.time()
                
                # Create concurrent tasks
                tasks = [
                    huggingface_dataset_tool.search_datasets(f"test_{i}")
                    for i in range(load)
                ]
                
                results = await asyncio.gather(*tasks)
                end_time = time.time()
                
                total_time = end_time - start_time
                avg_time = total_time / load
                
                performance_data.append({
                    'load': load,
                    'total_time': total_time,
                    'avg_time': avg_time
                })
                
                # Verify all requests completed
                assert len(results) == load
                assert all(result is not None for result in results)
            
            # Analyze performance degradation
            # Average time should not increase dramatically with load
            baseline_avg = performance_data[0]['avg_time']
            max_avg = max(data['avg_time'] for data in performance_data)
            
            assert max_avg < baseline_avg * 5, \
                f"Performance degraded too much: baseline {baseline_avg:.3f}s, max {max_avg:.3f}s"
    
    def test_web_app_load_handling(self):
        """Test web app load handling capabilities."""
        client = TestClient(app)
        
        with patch('web_app.main.huggingface_dataset_tool.search_datasets') as mock_search:
            mock_search.return_value = "Search results"
            
            # Test increasing load levels
            load_levels = [10, 25, 50, 100]
            
            for load in load_levels:
                results = []
                start_time = time.time()
                
                # Make concurrent requests
                def make_request(i):
                    response = client.get(f"/api/search?q=test_{i}")
                    return response.status_code
                
                with ThreadPoolExecutor(max_workers=load) as executor:
                    futures = [executor.submit(make_request, i) for i in range(load)]
                    results = [future.result() for future in as_completed(futures)]
                
                end_time = time.time()
                total_time = end_time - start_time
                
                # Verify all requests succeeded
                assert all(status == 200 for status in results)
                assert len(results) == load
                
                # Verify reasonable performance
                avg_time = total_time / load
                assert avg_time < 2.0, \
                    f"Average response time {avg_time:.3f}s too high for load {load}"
    
    @pytest.mark.asyncio
    async def test_resource_exhaustion_handling(self):
        """Test system behavior under resource exhaustion."""
        # Mock to simulate resource exhaustion
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            # First few calls succeed, then fail
            call_count = 0
            def side_effect(*args, **kwargs):
                nonlocal call_count
                call_count += 1
                if call_count > 5:
                    raise Exception("Resource exhausted")
                return [Mock()]
            
            mock_list.side_effect = side_effect
            
            # Test that system handles failures gracefully
            successful_results = 0
            failed_results = 0
            
            for i in range(10):
                try:
                    result = await huggingface_dataset_tool.search_datasets(f"test_{i}")
                    if result:
                        successful_results += 1
                except Exception:
                    failed_results += 1
            
            # Should have some successful and some failed results
            assert successful_results == 5
            assert failed_results == 5


@pytest.mark.performance
class TestOptimizationValidation:
    """Test that performance optimizations are working correctly."""
    
    def test_async_operation_performance(self):
        """Test that async operations provide performance benefits."""
        # Mock sync vs async performance comparison
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = [Mock()]
            
            # Test async operations
            start_time = time.time()
            async_tasks = [
                huggingface_dataset_tool.search_datasets(f"async_test_{i}")
                for i in range(10)
            ]
            async_results = asyncio.run(asyncio.gather(*async_tasks))
            async_time = time.time() - start_time
            
            # Test sequential operations (simulated)
            start_time = time.time()
            sequential_results = []
            for i in range(10):
                result = asyncio.run(huggingface_dataset_tool.search_datasets(f"sequential_test_{i}"))
                sequential_results.append(result)
            sequential_time = time.time() - start_time
            
            # Async should be faster
            assert async_time < sequential_time * 0.8, \
                f"Async operations {async_time:.3f}s should be faster than sequential {sequential_time:.3f}s"
            
            # Results should be equivalent in count
            assert len(async_results) == len(sequential_results)
    
    def test_caching_optimization_validation(self, temp_cache_dir):
        """Test that caching provides measurable performance improvements."""
        tool = HuggingFaceDatasetTool(cache_dir=str(temp_cache_dir))
        
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = [Mock()]
            
            # Measure performance without cache (first call)
            start_time = time.time()
            result1 = asyncio.run(tool.search_datasets("optimization_test"))
            first_call_time = time.time() - start_time
            
            # Measure performance with cache (second call)
            start_time = time.time()
            result2 = asyncio.run(tool.search_datasets("optimization_test"))
            cached_call_time = time.time() - start_time
            
            # Cache should provide significant improvement
            improvement_ratio = first_call_time / cached_call_time if cached_call_time > 0 else float('inf')
            
            assert improvement_ratio > 2.0, \
                f"Cache should provide at least 2x improvement, got {improvement_ratio:.2f}x"
            
            # Results should be identical
            assert result1 == result2


# Performance threshold fixture
@pytest.fixture
def performance_thresholds():
    """Performance thresholds for testing."""
    return {
        'search_response_time': 2.0,      # seconds
        'info_response_time': 1.5,        # seconds
        'analysis_response_time': 3.0,    # seconds
        'web_page_load_time': 3.0,        # seconds
        'concurrent_users': 50,           # number of users
        'cache_hit_rate': 0.7,            # 70%
        'memory_usage_mb': 100            # MB
    }


# Import HuggingFaceDatasetTool for testing
try:
    from tools.huggingface_tools import HuggingFaceDatasetTool
except ImportError:
    # Fallback for testing without import
    HuggingFaceDatasetTool = Mock
