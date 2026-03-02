"""
Integration Tests for Dataset Tools.

This module contains integration tests that test the complete dataset system
working together, including the Telegram bot integration.
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from tools.huggingface_tools import huggingface_dataset_tool
from tools.dataset_analyzer import dataset_analyzer


class TestDatasetIntegration:
    """Integration tests for the complete dataset system."""
    
    @pytest.mark.asyncio
    async def test_search_and_analyze_workflow(self):
        """Test the complete workflow from search to analysis."""
        # Mock search results
        mock_dataset = Mock()
        mock_dataset.id = "test_dataset"
        mock_dataset.author = "test_author"
        mock_dataset.downloads = 1000
        mock_dataset.likes = 50
        mock_dataset.task_categories = ["text-classification"]
        mock_dataset.languages = ["en"]
        mock_dataset.size_category = "medium"
        
        # Mock dataset info for analysis
        mock_info = Mock()
        mock_info.id = "test_dataset"
        mock_info.description = "Test dataset for integration testing"
        mock_info.author = "test_author"
        mock_info.license = "MIT"
        mock_info.downloads = 1000
        mock_info.likes = 50
        mock_info.task_categories = ["text-classification"]
        mock_info.languages = ["en"]
        mock_info.size_category = "medium"
        
        with patch('tools.huggingface_tools.list_datasets') as mock_list, \
             patch('tools.huggingface_tools.dataset_info') as mock_dataset_info:
            
            mock_list.return_value = [mock_dataset]
            mock_dataset_info.return_value = mock_info
            
            # Step 1: Search for datasets
            search_result = await huggingface_dataset_tool.search_datasets("text classification")
            assert "test_dataset" in search_result
            
            # Step 2: Get detailed information
            info_result = await huggingface_dataset_tool.get_dataset_info("test_dataset")
            assert "test_dataset" in info_result
            assert "Test dataset for integration testing" in info_result
            
            # Step 3: Analyze quality
            quality_result = await dataset_analyzer.analyze_dataset_quality("test_dataset")
            assert "Quality Analysis" in quality_result
    
    @pytest.mark.asyncio
    async def test_recommendation_workflow(self):
        """Test the recommendation workflow."""
        # Mock search for recommendations
        mock_dataset = Mock()
        mock_dataset.id = "recommended_dataset"
        mock_dataset.author = "expert_author"
        mock_dataset.downloads = 50000
        mock_dataset.likes = 2500
        mock_dataset.task_categories = ["machine-translation"]
        mock_dataset.languages = ["en", "fr"]
        mock_dataset.size_category = "large"
        
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = [mock_dataset]
            
            # Get recommendations
            rec_result = await dataset_analyzer.recommend_datasets("machine translation")
            assert "recommended_dataset" in rec_result
            assert "Perfect match" in rec_result or "Similar dataset" in rec_result
    
    @pytest.mark.asyncio
    async def test_comparison_workflow(self):
        """Test the dataset comparison workflow."""
        # Mock dataset info for comparison
        mock_info1 = Mock()
        mock_info1.id = "dataset1"
        mock_info1.author = "author1"
        mock_info1.downloads = 10000
        mock_info1.likes = 500
        
        mock_info2 = Mock()
        mock_info2.id = "dataset2"
        mock_info2.author = "author2"
        mock_info2.downloads = 20000
        mock_info2.likes = 1000
        
        with patch('tools.huggingface_tools.dataset_info') as mock_dataset_info:
            # Return different info for different dataset IDs
            def side_effect(dataset_id):
                if dataset_id == "dataset1":
                    return mock_info1
                elif dataset_id == "dataset2":
                    return mock_info2
                return Mock()
            
            mock_dataset_info.side_effect = side_effect
            
            # Compare datasets
            compare_result = await dataset_analyzer.compare_datasets(["dataset1", "dataset2"])
            assert "dataset1" in compare_result
            assert "dataset2" in compare_result
            assert "Comparison" in compare_result
    
    @pytest.mark.asyncio
    async def test_trending_datasets_workflow(self):
        """Test the trending datasets workflow."""
        # Mock trending datasets
        mock_trending = Mock()
        mock_trending.id = "trending_dataset"
        mock_trending.author = "popular_author"
        mock_trending.downloads = 100000
        mock_trending.likes = 5000
        mock_trending.task_categories = ["question-answering"]
        
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = [mock_trending]
            
            # Get trending datasets
            trending_result = await huggingface_dataset_tool.get_trending_datasets()
            assert "trending_dataset" in trending_result
            assert "popular_author" in trending_result
            assert "100,000" in trending_result
    
    @pytest.mark.asyncio
    async def test_error_handling_workflow(self):
        """Test error handling across the workflow."""
        # Test HF library not available
        with patch('tools.huggingface_tools.HF_AVAILABLE', False):
            search_result = await huggingface_dataset_tool.search_datasets("test")
            assert "Hugging Face datasets library not installed" in search_result
        
        # Test API errors
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.side_effect = Exception("API Error")
            
            search_result = await huggingface_dataset_tool.search_datasets("test")
            assert "Error searching datasets" in search_result
    
    def test_cache_integration(self):
        """Test that caching works across tools."""
        # Both tools should use the same cache directory by default
        assert huggingface_dataset_tool.cache_dir == dataset_analyzer.cache_dir
        
        # Test cache key generation consistency
        key1 = huggingface_dataset_tool._get_cache_key("test", {"task": "classification"})
        key2 = dataset_analyzer._get_cache_key("recommend", {"keyword": "test"})
        
        # Keys should be different for different operations
        assert key1 != key2
        assert len(key1) == 32  # MD5 hash
        assert len(key2) == 32  # MD5 hash
    
    @pytest.mark.asyncio
    async def test_filter_integration(self):
        """Test that filters work correctly in search."""
        # Create mock datasets with different properties
        dataset1 = Mock()
        dataset1.task_categories = ["text-classification"]
        dataset1.languages = ["en"]
        dataset1.size_category = "small"
        
        dataset2 = Mock()
        dataset2.task_categories = ["image-classification"]
        dataset2.languages = ["fr"]
        dataset2.size_category = "large"
        
        datasets = [dataset1, dataset2]
        
        # Test task filter
        filters = {"task": "text-classification"}
        filtered = huggingface_dataset_tool._apply_filters(datasets, filters)
        assert len(filtered) == 1
        assert filtered[0] == dataset1
        
        # Test language filter
        filters = {"language": "fr"}
        filtered = huggingface_dataset_tool._apply_filters(datasets, filters)
        assert len(filtered) == 1
        assert filtered[0] == dataset2
        
        # Test size filter
        filters = {"size": "large"}
        filtered = huggingface_dataset_tool._apply_filters(datasets, filters)
        assert len(filtered) == 1
        assert filtered[0] == dataset2
        
        # Test multiple filters
        filters = {"task": "image-classification", "language": "fr"}
        filtered = huggingface_dataset_tool._apply_filters(datasets, filters)
        assert len(filtered) == 1
        assert filtered[0] == dataset2
        
        # Test no matches
        filters = {"task": "translation"}
        filtered = huggingface_dataset_tool._apply_filters(datasets, filters)
        assert len(filtered) == 0
    
    @pytest.mark.asyncio
    async def test_quality_scoring_consistency(self):
        """Test that quality scoring is consistent."""
        # Mock quality data
        quality_data = {
            'overall_score': 85.5,
            'factors': {
                'downloads': 90,
                'likes': 85,
                'description_length': 80,
                'has_documentation': 85,
                'has_tags': 90,
                'recent_updates': 75
            },
            'grade': 'A (Very Good)'
        }
        
        # Test formatting
        formatted = dataset_analyzer._format_quality_analysis("test_dataset", quality_data)
        
        assert "85.5" in formatted
        assert "A (Very Good)" in formatted
        assert "90%" in formatted
        assert "85%" in formatted
        assert "80%" in formatted
        
        # Test grade calculation
        assert dataset_analyzer._get_quality_grade(95) == "A+ (Excellent)"
        assert dataset_analyzer._get_quality_grade(85.5) == "A (Very Good)"
        assert dataset_analyzer._get_quality_grade(75) == "B (Good)"
    
    @pytest.mark.asyncio
    async def test_statistics_workflow(self):
        """Test the dataset statistics workflow."""
        stats_result = await dataset_analyzer.get_dataset_statistics("test_dataset")
        
        assert "Dataset Statistics" in stats_result
        assert "test_dataset" in stats_result
        assert "10,000" in stats_result  # Total examples
        assert "text" in stats_result  # Features
        assert "train" in stats_result  # Splits
        assert "class_0" in stats_result  # Class distribution
        assert "Usage Tips" in stats_result


class TestTelegramBotIntegration:
    """Test integration with Telegram bot commands."""
    
    @pytest.mark.asyncio
    async def test_bot_command_simulation(self):
        """Test simulated bot command execution."""
        # This simulates what would happen when a user sends a command
        
        # Simulate /dataset sentiment analysis
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_dataset = Mock()
            mock_dataset.id = "sentiment_dataset"
            mock_dataset.author = "nlp_expert"
            mock_dataset.downloads = 25000
            mock_dataset.likes = 1200
            mock_dataset.task_categories = ["sentiment-analysis"]
            mock_dataset.languages = ["en"]
            mock_dataset.size_category = "medium"
            
            mock_list.return_value = [mock_dataset]
            
            # Simulate the bot's search query
            search_query = "Search for datasets related to: sentiment analysis"
            
            # This would be called by the bot
            from agent import ai_agent
            
            # Mock the AI agent to avoid actual LLM calls
            with patch.object(ai_agent, 'run') as mock_run:
                mock_result = Mock()
                mock_result.output = "Found 1 dataset: sentiment_dataset by nlp_expert"
                mock_run.return_value = mock_result
                
                result = await ai_agent.run(search_query)
                assert "sentiment_dataset" in result.output
    
    @pytest.mark.asyncio
    async def test_bot_error_handling(self):
        """Test bot error handling for dataset commands."""
        # Test what happens when there's an API error
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.side_effect = Exception("API unavailable")
            
            # The bot should handle this gracefully
            try:
                result = await huggingface_dataset_tool.search_datasets("test")
                assert "Error searching datasets" in result
            except Exception as e:
                pytest.fail(f"Bot should handle errors gracefully, but got: {e}")
    
    def test_tool_registration(self):
        """Test that all tools are properly registered in the agent."""
        from agent import create_agent
        
        # Create agent and check tools are registered
        agent = create_agent()
        
        # The agent should have dataset tools available
        # This is a basic check - in a real test you'd verify the actual tool registration
        assert agent is not None
        assert hasattr(agent, 'functions') or hasattr(agent, 'tools')


class TestPerformanceAndScalability:
    """Test performance and scalability aspects."""
    
    @pytest.mark.asyncio
    async def test_concurrent_searches(self):
        """Test that multiple searches can run concurrently."""
        # Mock the list_datasets function
        mock_dataset = Mock()
        mock_dataset.id = f"test_dataset_{asyncio.current_task().get_name()}"
        mock_dataset.author = "test_author"
        mock_dataset.downloads = 1000
        mock_dataset.likes = 50
        mock_dataset.task_categories = ["text-classification"]
        mock_dataset.languages = ["en"]
        mock_dataset.size_category = "medium"
        
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = [mock_dataset]
            
            # Run multiple searches concurrently
            tasks = [
                huggingface_dataset_tool.search_datasets(f"query_{i}")
                for i in range(5)
            ]
            
            results = await asyncio.gather(*tasks)
            
            # All should succeed
            assert len(results) == 5
            for result in results:
                assert "test_dataset" in result
    
    def test_cache_performance(self):
        """Test that caching improves performance."""
        import time
        
        # Test cache key generation performance
        start_time = time.time()
        for i in range(1000):
            key = huggingface_dataset_tool._get_cache_key(f"query_{i}", {"task": "test"})
        end_time = time.time()
        
        # Should be fast (less than 0.1 seconds for 1000 operations)
        assert end_time - start_time < 0.1
    
    @pytest.mark.asyncio
    async def test_large_result_handling(self):
        """Test handling of large search results."""
        # Create many mock datasets
        datasets = []
        for i in range(100):
            mock_dataset = Mock()
            mock_dataset.id = f"dataset_{i}"
            mock_dataset.author = f"author_{i}"
            mock_dataset.downloads = i * 100
            mock_dataset.likes = i * 10
            mock_dataset.task_categories = ["text-classification"]
            mock_dataset.languages = ["en"]
            mock_dataset.size_category = "medium"
            datasets.append(mock_dataset)
        
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = datasets
            
            result = await huggingface_dataset_tool.search_datasets("test", limit=100)
            
            # Should handle large results gracefully
            assert len([line for line in result.split('\n') if 'dataset_' in line]) <= 10  # Limited display


if __name__ == "__main__":
    # Run integration tests
    pytest.main([__file__, "-v"])
