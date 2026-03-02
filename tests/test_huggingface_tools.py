"""
Tests for Hugging Face Dataset Tools.

This module contains unit tests for the dataset search and analysis functionality.
"""

import pytest
import asyncio
from unittest.mock import Mock, patch, AsyncMock
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from tools.huggingface_tools import HuggingFaceDatasetTool
from tools.dataset_analyzer import DatasetAnalyzer


class TestHuggingFaceDatasetTool:
    """Test cases for HuggingFaceDatasetTool."""
    
    @pytest.fixture
    def dataset_tool(self):
        """Create a dataset tool instance for testing."""
        return HuggingFaceDatasetTool(cache_dir="./test_cache")
    
    @pytest.fixture
    def mock_hf_api(self):
        """Mock Hugging Face API."""
        mock_api = Mock()
        return mock_api
    
    def test_init(self, dataset_tool):
        """Test tool initialization."""
        assert dataset_tool.name == "huggingface_datasets"
        assert dataset_tool.description == "Search and retrieve Hugging Face dataset information"
        assert dataset_tool.cache_dir.exists()
    
    def test_cache_key_generation(self, dataset_tool):
        """Test cache key generation."""
        key1 = dataset_tool._get_cache_key("test query", {"task": "classification"})
        key2 = dataset_tool._get_cache_key("test query", {"task": "classification"})
        key3 = dataset_tool._get_cache_key("different query", {"task": "classification"})
        
        assert key1 == key2  # Same inputs should produce same key
        assert key1 != key3  # Different inputs should produce different keys
        assert len(key1) == 32  # MD5 hash length
    
    def test_cache_validation(self, dataset_tool):
        """Test cache file validation."""
        from datetime import datetime, timedelta
        
        # Test non-existent file
        non_existent = dataset_tool.cache_dir / "non_existent.pkl"
        assert not dataset_tool._is_cache_valid(non_existent)
        
        # Test old file (create a dummy file)
        old_file = dataset_tool.cache_dir / "old_file.pkl"
        old_file.touch()
        # Modify file time to make it old
        old_time = datetime.now() - timedelta(hours=2)
        import os
        os.utime(old_file, (old_time.timestamp(), old_time.timestamp()))
        
        assert not dataset_tool._is_cache_valid(old_file)
        
        # Clean up
        old_file.unlink()
    
    @pytest.mark.asyncio
    async def test_search_datasets_no_hf_library(self, dataset_tool):
        """Test search when HF library is not available."""
        with patch('tools.huggingface_tools.HF_AVAILABLE', False):
            result = await dataset_tool.search_datasets("test query")
            assert "❌ Hugging Face datasets library not installed" in result
    
    @pytest.mark.asyncio
    async def test_search_datasets_with_filters(self, dataset_tool):
        """Test search with filters applied."""
        filters = {
            "task": "text-classification",
            "language": "en",
            "size": "medium"
        }
        
        # Mock the list_datasets function
        mock_dataset = Mock()
        mock_dataset.id = "test_dataset"
        mock_dataset.author = "test_author"
        mock_dataset.downloads = 1000
        mock_dataset.likes = 50
        mock_dataset.task_categories = ["text-classification"]
        mock_dataset.languages = ["en"]
        mock_dataset.size_category = "medium"
        
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = [mock_dataset]
            
            result = await dataset_tool.search_datasets("test", limit=10, filters=filters)
            
            # Verify the function was called with correct parameters
            mock_list.assert_called_once_with(
                search="test",
                limit=10,
                token=None
            )
            
            # Check that result contains expected dataset
            assert "test_dataset" in result
            assert "test_author" in result
    
    def test_apply_filters(self, dataset_tool):
        """Test filter application logic."""
        # Create mock datasets
        dataset1 = Mock()
        dataset1.task_categories = ["text-classification"]
        dataset1.languages = ["en"]
        dataset1.size_category = "medium"
        
        dataset2 = Mock()
        dataset2.task_categories = ["image-classification"]
        dataset2.languages = ["fr"]
        dataset2.size_category = "large"
        
        datasets = [dataset1, dataset2]
        
        # Test task filter
        filters = {"task": "text-classification"}
        filtered = dataset_tool._apply_filters(datasets, filters)
        assert len(filtered) == 1
        assert filtered[0] == dataset1
        
        # Test language filter
        filters = {"language": "fr"}
        filtered = dataset_tool._apply_filters(datasets, filters)
        assert len(filtered) == 1
        assert filtered[0] == dataset2
        
        # Test size filter
        filters = {"size": "medium"}
        filtered = dataset_tool._apply_filters(datasets, filters)
        assert len(filtered) == 1
        assert filtered[0] == dataset1
    
    def test_format_search_results(self, dataset_tool):
        """Test search results formatting."""
        # Create mock dataset
        mock_dataset = Mock()
        mock_dataset.id = "test_dataset"
        mock_dataset.author = "test_author"
        mock_dataset.downloads = 1000
        mock_dataset.likes = 50
        mock_dataset.task_categories = ["text-classification", "sentiment-analysis"]
        mock_dataset.size_category = "medium"
        mock_dataset.last_modified = Mock()
        mock_dataset.last_modified.strftime.return_value = "2023-01-01"
        
        datasets = [mock_dataset]
        
        result = dataset_tool._format_search_results(datasets, "test query")
        
        assert "test_dataset" in result
        assert "test_author" in result
        assert "1,000" in result  # Formatted downloads
        assert "50" in result  # Likes
        assert "medium" in result
        assert "2023-01-01" in result
        assert "text-classification" in result
    
    @pytest.mark.asyncio
    async def test_get_dataset_info(self, dataset_tool):
        """Test getting dataset information."""
        # Mock dataset_info function
        mock_info = Mock()
        mock_info.id = "test_dataset"
        mock_info.description = "Test description"
        mock_info.author = "test_author"
        mock_info.license = "MIT"
        mock_info.downloads = 1000
        mock_info.likes = 50
        
        with patch('tools.huggingface_tools.dataset_info') as mock_dataset_info:
            mock_dataset_info.return_value = mock_info
            
            result = await dataset_tool.get_dataset_info("test_dataset")
            
            mock_dataset_info.assert_called_once_with("test_dataset", token=None)
            assert "test_dataset" in result
            assert "Test description" in result
    
    @pytest.mark.asyncio
    async def test_get_trending_datasets(self, dataset_tool):
        """Test getting trending datasets."""
        # Mock list_datasets for trending
        mock_dataset = Mock()
        mock_dataset.id = "trending_dataset"
        mock_dataset.author = "popular_author"
        mock_dataset.downloads = 100000
        mock_dataset.likes = 5000
        mock_dataset.task_categories = ["text-classification"]
        
        with patch('tools.huggingface_tools.list_datasets') as mock_list:
            mock_list.return_value = [mock_dataset]
            
            result = await dataset_tool.get_trending_datasets(limit=5)
            
            mock_list.assert_called_once_with(
                sort="downloads",
                direction="-1",
                limit=5,
                token=None
            )
            
            assert "trending_dataset" in result
            assert "popular_author" in result
            assert "100,000" in result


class TestDatasetAnalyzer:
    """Test cases for DatasetAnalyzer."""
    
    @pytest.fixture
    def analyzer(self):
        """Create a dataset analyzer instance for testing."""
        return DatasetAnalyzer(cache_dir="./test_cache")
    
    def test_init(self, analyzer):
        """Test analyzer initialization."""
        assert analyzer.name == "dataset_analyzer"
        assert analyzer.description == "Analyze datasets and provide recommendations"
        assert analyzer.cache_dir.exists()
        assert len(analyzer.quality_weights) == 6
    
    def test_quality_grade_calculation(self, analyzer):
        """Test quality grade calculation."""
        assert analyzer._get_quality_grade(95) == "A+ (Excellent)"
        assert analyzer._get_quality_grade(85) == "A (Very Good)"
        assert analyzer._get_quality_grade(75) == "B (Good)"
        assert analyzer._get_quality_grade(65) == "C (Fair)"
        assert analyzer._get_quality_grade(55) == "D (Poor)"
        assert analyzer._get_quality_grade(45) == "F (Very Poor)"
    
    @pytest.mark.asyncio
    async def test_analyze_dataset_quality(self, analyzer):
        """Test dataset quality analysis."""
        # Mock the quality score calculation
        mock_quality_data = {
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
        
        with patch.object(analyzer, '_calculate_quality_score', return_value=mock_quality_data):
            result = await analyzer.analyze_dataset_quality("test_dataset")
            
            assert "85.5" in result
            assert "A (Very Good)" in result
            assert "90%" in result  # Downloads factor
            assert "85%" in result  # Likes factor
    
    @pytest.mark.asyncio
    async def test_recommend_datasets(self, analyzer):
        """Test dataset recommendations."""
        # Mock recommendation ranking
        mock_recommendations = [
            {
                'dataset_id': 'recommended_dataset',
                'score': 95,
                'reason': 'Perfect match for your search',
                'features': ['High quality', 'Well documented']
            }
        ]
        
        with patch.object(analyzer, '_rank_datasets_for_recommendation', return_value=mock_recommendations):
            result = await analyzer.recommend_datasets("machine learning")
            
            assert "recommended_dataset" in result
            assert "95" in result
            assert "Perfect match" in result
            assert "High quality" in result
    
    @pytest.mark.asyncio
    async def test_compare_datasets(self, analyzer):
        """Test dataset comparison."""
        # Mock comparison analysis
        mock_comparison = {
            'datasets': [
                {
                    'id': 'dataset1',
                    'metrics': {
                        'size_score': 75,
                        'quality_score': 90,
                        'popularity_score': 95,
                        'overall_score': 86.7
                    }
                },
                {
                    'id': 'dataset2',
                    'metrics': {
                        'size_score': 80,
                        'quality_score': 85,
                        'popularity_score': 88,
                        'overall_score': 84.3
                    }
                }
            ],
            'best_for': {
                'size': 'dataset2',
                'quality': 'dataset1',
                'popularity': 'dataset1',
                'beginners': 'dataset2'
            }
        }
        
        with patch.object(analyzer, '_analyze_dataset_comparison', return_value=mock_comparison):
            result = await analyzer.compare_datasets(['dataset1', 'dataset2'])
            
            assert "dataset1" in result
            assert "dataset2" in result
            assert "86.7" in result  # Overall score for dataset1
            assert "84.3" in result  # Overall score for dataset2
            assert "Best for" in result
    
    def test_format_quality_analysis(self, analyzer):
        """Test quality analysis formatting."""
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
        
        result = analyzer._format_quality_analysis("test_dataset", quality_data)
        
        assert "85.5" in result
        assert "A (Very Good)" in result
        assert "test_dataset" in result
        assert "90%" in result
        assert "85%" in result
        assert "80%" in result
    
    def test_format_comparison(self, analyzer):
        """Test comparison formatting."""
        comparison = {
            'datasets': [
                {
                    'id': 'dataset1',
                    'metrics': {
                        'size_score': 75,
                        'quality_score': 90,
                        'popularity_score': 95,
                        'overall_score': 86.7
                    }
                },
                {
                    'id': 'dataset2',
                    'metrics': {
                        'size_score': 80,
                        'quality_score': 85,
                        'popularity_score': 88,
                        'overall_score': 84.3
                    }
                }
            ],
            'best_for': {
                'size': 'dataset2',
                'quality': 'dataset1',
                'popularity': 'dataset1',
                'beginners': 'dataset2'
            }
        }
        
        result = analyzer._format_comparison(comparison, ['dataset1', 'dataset2'])
        
        assert "dataset1" in result
        assert "dataset2" in result
        assert "86.7" in result
        assert "84.3" in result
        assert "Best For" in result
        assert "Largest Dataset" in result
    
    @pytest.mark.asyncio
    async def test_get_dataset_statistics(self, analyzer):
        """Test dataset statistics retrieval."""
        result = await analyzer.get_dataset_statistics("test_dataset")
        
        assert "Dataset Statistics" in result
        assert "test_dataset" in result
        assert "10,000" in result  # Total examples
        assert "text" in result  # Features
        assert "train" in result  # Splits
        assert "class_0" in result  # Class distribution


class TestIntegration:
    """Integration tests for the complete dataset system."""
    
    @pytest.mark.asyncio
    async def test_search_to_analysis_workflow(self):
        """Test workflow from search to analysis."""
        # This would test the complete workflow
        # For now, we'll just verify the components can be instantiated together
        
        dataset_tool = HuggingFaceDatasetTool(cache_dir="./test_cache")
        analyzer = DatasetAnalyzer(cache_dir="./test_cache")
        
        assert dataset_tool is not None
        assert analyzer is not None
        assert dataset_tool.cache_dir == analyzer.cache_dir
    
    def test_cache_directory_creation(self):
        """Test that cache directories are created properly."""
        import tempfile
        import shutil
        
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_dir = Path(temp_dir) / "test_cache"
            
            tool = HuggingFaceDatasetTool(cache_dir=str(cache_dir))
            analyzer = DatasetAnalyzer(cache_dir=str(cache_dir))
            
            assert cache_dir.exists()
            assert cache_dir.is_dir()


if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
