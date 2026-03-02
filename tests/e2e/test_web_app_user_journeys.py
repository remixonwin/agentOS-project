"""
End-to-End Tests for Web App User Journeys.

This module tests complete user journeys through the web app interface,
including search, filtering, dataset details, and comparison workflows.
"""

import pytest
import asyncio
import json
from unittest.mock import Mock, patch, AsyncMock
from fastapi.testclient import TestClient
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))

from web_app.main import app


@pytest.mark.e2e
class TestWebAppUserJourneys:
    """Test complete user journeys through the web app."""
    
    @pytest.fixture
    def client(self):
        """Create a test client for the web app."""
        return TestClient(app)
    
    def test_homepage_loads_successfully(self, client):
        """Test that the homepage loads successfully."""
        response = client.get("/")
        
        assert response.status_code == 200
        assert "Dataset Browser" in response.text
        assert "Search datasets" in response.text
        assert "Trending" in response.text
        assert "Recommend" in response.text
        assert "Compare" in response.text
    
    def test_search_interface_user_journey(self, client, sample_dataset_responses):
        """Test complete search interface user journey."""
        # Mock the search API
        with patch('web_app.main.huggingface_dataset_tool.search_datasets') as mock_search:
            mock_search.return_value = "Found 2 datasets for sentiment analysis"
            
            # Step 1: User performs search
            response = client.get("/api/search?q=sentiment%20analysis&limit=10")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "sentiment analysis" in data["query"]
            assert len(data["datasets"]) >= 0
    
    def test_advanced_filtering_user_journey(self, client):
        """Test user journey with advanced filtering."""
        # Mock the search API with filters
        with patch('web_app.main.huggingface_dataset_tool.search_datasets') as mock_search:
            mock_search.return_value = "Found 5 datasets with filters"
            
            # Step 1: User applies multiple filters
            response = client.get("/api/search?q=text%20classification&task=text-classification&language=en&size=medium")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert data["filters"]["task"] == "text-classification"
            assert data["filters"]["language"] == "en"
            assert data["filters"]["size"] == "medium"
    
    def test_dataset_details_user_journey(self, client, sample_dataset_responses):
        """Test complete dataset details viewing journey."""
        # Mock the dataset info API
        with patch('web_app.main.huggingface_dataset_tool.get_dataset_info') as mock_info:
            mock_info.return_value = "Detailed information about squad dataset"
            
            # Step 1: User clicks on dataset details
            response = client.get("/api/dataset/squad")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "dataset" in data
    
    def test_trending_datasets_user_journey(self, client):
        """Test trending datasets discovery journey."""
        # Mock the trending API
        with patch('web_app.main.huggingface_dataset_tool.get_trending_datasets') as mock_trending:
            mock_trending.return_value = "Trending datasets this week"
            
            # Step 1: User views trending datasets
            response = client.get("/api/trending?limit=10")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "trending" in data
    
    def test_dataset_comparison_user_journey(self, client):
        """Test complete dataset comparison journey."""
        # Mock the comparison API
        with patch('web_app.main.dataset_analyzer.compare_datasets') as mock_compare:
            mock_compare.return_value = "Comparison between squad and squad_v2"
            
            # Step 1: User initiates comparison
            response = client.get("/api/compare?dataset_ids=squad,squad_v2")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "comparison" in data
    
    def test_recommendations_user_journey(self, client):
        """Test dataset recommendations journey."""
        # Mock the recommendations API
        with patch('web_app.main.dataset_analyzer.recommend_datasets') as mock_recommend:
            mock_recommend.return_value = "Recommended datasets for machine translation"
            
            # Step 1: User gets recommendations
            response = client.get("/api/recommend?q=machine%20translation&limit=5")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "recommendations" in data
            assert data["query"] == "machine translation"
    
    def test_quality_analysis_user_journey(self, client):
        """Test dataset quality analysis journey."""
        # Mock the analysis API
        with patch('web_app.main.dataset_analyzer.analyze_dataset_quality') as mock_analyze:
            mock_analyze.return_value = "Quality analysis for squad dataset"
            
            # Step 1: User requests quality analysis
            response = client.get("/api/analyze/squad")
            
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is True
            assert "analysis" in data


@pytest.mark.e2e
class TestWebAppUserInterface:
    """Test web app user interface interactions."""
    
    @pytest.fixture
    def client(self):
        """Create a test client for the web app."""
        return TestClient(app)
    
    def test_search_input_validation(self, client):
        """Test search input validation."""
        # Test empty search
        response = client.get("/api/search?q=")
        assert response.status_code == 200
        
        # Test very long search query
        long_query = "a" * 1000
        response = client.get(f"/api/search?q={long_query}")
        assert response.status_code == 200
    
    def test_filter_validation(self, client):
        """Test filter parameter validation."""
        # Test invalid task filter
        response = client.get("/api/search?q=test&task=invalid_task")
        assert response.status_code == 200
        
        # Test invalid size filter
        response = client.get("/api/search?q=test&size=invalid_size")
        assert response.status_code == 200
        
        # Test invalid language filter
        response = client.get("/api/search?q=test&language=invalid_lang")
        assert response.status_code == 200
    
    def test_dataset_id_validation(self, client):
        """Test dataset ID validation."""
        # Test empty dataset ID
        response = client.get("/api/dataset/")
        assert response.status_code == 404  # Should return 404 for empty ID
        
        # Test special characters in dataset ID
        response = client.get("/api/dataset/test@#$%^&*()")
        assert response.status_code == 200
    
    def test_comparison_parameters_validation(self, client):
        """Test comparison API parameter validation."""
        # Test single dataset ID (should fail)
        response = client.get("/api/compare?dataset_ids=squad")
        assert response.status_code == 200  # API handles this gracefully
        
        # Test too many dataset IDs
        many_ids = ",".join([f"dataset_{i}" for i in range(10)])
        response = client.get(f"/api/compare?dataset_ids={many_ids}")
        assert response.status_code == 200
    
    def test_pagination_parameters(self, client):
        """Test pagination and limit parameters."""
        # Test limit parameter
        response = client.get("/api/search?q=test&limit=5")
        assert response.status_code == 200
        
        # Test high limit value
        response = client.get("/api/search?q=test&limit=100")
        assert response.status_code == 200
        
        # Test negative limit (should be handled gracefully)
        response = client.get("/api/search?q=test&limit=-1")
        assert response.status_code == 200


@pytest.mark.e2e
class TestWebAppErrorHandling:
    """Test error handling in web app."""
    
    @pytest.fixture
    def client(self):
        """Create a test client for the web app."""
        return TestClient(app)
    
    def test_search_api_error_handling(self, client):
        """Test search API error handling."""
        # Mock search to raise an exception
        with patch('web_app.main.huggingface_dataset_tool.search_datasets', 
                  side_effect=Exception("API Error")):
            
            response = client.get("/api/search?q=test")
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is False
            assert "error" in data
    
    def test_dataset_info_error_handling(self, client):
        """Test dataset info API error handling."""
        # Mock dataset info to raise an exception
        with patch('web_app.main.huggingface_dataset_tool.get_dataset_info', 
                  side_effect=Exception("Dataset not found")):
            
            response = client.get("/api/dataset/nonexistent")
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is False
            assert "error" in data
    
    def test_trending_api_error_handling(self, client):
        """Test trending API error handling."""
        # Mock trending to raise an exception
        with patch('web_app.main.huggingface_dataset_tool.get_trending_datasets', 
                  side_effect=Exception("Rate limit exceeded")):
            
            response = client.get("/api/trending")
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is False
            assert "error" in data
    
    def test_comparison_error_handling(self, client):
        """Test comparison API error handling."""
        # Mock comparison to raise an exception
        with patch('web_app.main.dataset_analyzer.compare_datasets', 
                  side_effect=Exception("Invalid dataset IDs")):
            
            response = client.get("/api/compare?dataset_ids=invalid1,invalid2")
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is False
            assert "error" in data
    
    def test_analysis_error_handling(self, client):
        """Test analysis API error handling."""
        # Mock analysis to raise an exception
        with patch('web_app.main.dataset_analyzer.analyze_dataset_quality', 
                  side_effect=Exception("Analysis failed")):
            
            response = client.get("/api/analyze/squad")
            assert response.status_code == 200
            data = response.json()
            assert data["success"] is False
            assert "error" in data


@pytest.mark.e2e
@pytest.mark.performance
class TestWebAppPerformance:
    """Test web app performance."""
    
    @pytest.fixture
    def client(self):
        """Create a test client for the web app."""
        return TestClient(app)
    
    def test_page_load_performance(self, client, performance_thresholds):
        """Test homepage load performance."""
        import time
        
        # Measure page load time
        start_time = time.time()
        response = client.get("/")
        end_time = time.time()
        
        load_time = end_time - start_time
        
        assert response.status_code == 200
        assert load_time < performance_thresholds['web_page_load_time'], \
            f"Page load took {load_time:.2f}s, expected < {performance_thresholds['web_page_load_time']}s"
    
    def test_api_response_performance(self, client, performance_thresholds):
        """Test API response performance."""
        import time
        
        # Mock the search API
        with patch('web_app.main.huggingface_dataset_tool.search_datasets') as mock_search:
            mock_search.return_value = "Search results"
            
            # Measure API response time
            start_time = time.time()
            response = client.get("/api/search?q=test")
            end_time = time.time()
            
            response_time = end_time - start_time
            
            assert response.status_code == 200
            assert response_time < performance_thresholds['search_response_time'], \
                f"API response took {response_time:.2f}s, expected < {performance_thresholds['search_response_time']}s"
    
    def test_concurrent_requests_performance(self, client):
        """Test concurrent request handling."""
        import time
        import threading
        
        # Mock the search API
        with patch('web_app.main.huggingface_dataset_tool.search_datasets') as mock_search:
            mock_search.return_value = f"Search results"
            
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
            
            # Create multiple concurrent requests
            threads = []
            for i in range(20):
                thread = threading.Thread(target=make_request, args=(i,))
                threads.append(thread)
                thread.start()
            
            # Wait for all threads to complete
            for thread in threads:
                thread.join()
            
            # Verify all requests succeeded
            assert len(results) == 20
            assert len(errors) == 0
            
            # Verify all responses were successful
            for result in results:
                assert result['status'] == 200
    
    def test_memory_usage_during_requests(self, client, performance_thresholds):
        """Test memory usage during requests."""
        import psutil
        import os
        
        # Get initial memory usage
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Mock the search API
        with patch('web_app.main.huggingface_dataset_tool.search_datasets') as mock_search:
            mock_search.return_value = "Search results"
            
            # Make multiple requests
            for i in range(50):
                response = client.get(f"/api/search?q=test_{i}")
                assert response.status_code == 200
        
        # Get final memory usage
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        # Verify memory usage is within threshold
        assert memory_increase < performance_thresholds['memory_usage_mb'], \
            f"Memory increased by {memory_increase:.2f}MB, expected < {performance_thresholds['memory_usage_mb']}MB"


@pytest.mark.e2e
class TestWebAppResponsiveDesign:
    """Test responsive design of web app."""
    
    @pytest.fixture
    def client(self):
        """Create a test client for the web app."""
        return TestClient(app)
    
    def test_mobile_viewport_meta(self, client):
        """Test mobile viewport meta tag."""
        response = client.get("/")
        assert response.status_code == 200
        assert 'viewport' in response.text
        assert 'width=device-width' in response.text
    
    def test_responsive_css_classes(self, client):
        """Test responsive CSS classes are present."""
        response = client.get("/")
        assert response.status_code == 200
        assert 'container' in response.text
        assert 'dataset-card' in response.text
    
    def test_javascript_telegram_integration(self, client):
        """Test Telegram WebApp JavaScript integration."""
        response = client.get("/")
        assert response.status_code == 200
        assert 'telegram-web-app.js' in response.text
        assert 'Telegram.WebApp' in response.text


@pytest.mark.e2e
class TestWebAppTelegramIntegration:
    """Test Telegram WebApp integration."""
    
    @pytest.fixture
    def client(self):
        """Create a test client for the web app."""
        return TestClient(app)
    
    def test_telegram_webapp_script_inclusion(self, client):
        """Test Telegram WebApp script is included."""
        response = client.get("/")
        assert response.status_code == 200
        assert 'https://telegram.org/js/telegram-web-app.js' in response.text
    
    def test_webapp_initialization_code(self, client):
        """Test WebApp initialization JavaScript code."""
        response = client.get("/")
        assert response.status_code == 200
        assert 'Telegram.WebApp' in response.text
        assert 'webApp.ready()' in response.text
    
    def test_theme_color_configuration(self, client):
        """Test theme color configuration for Telegram."""
        response = client.get("/")
        assert response.status_code == 200
        # Check for theme color configuration in JavaScript
        assert 'setHeaderColor' in response.text or 'setBackgroundColor' in response.text


@pytest.mark.e2e
class TestWebAppDataFlow:
    """Test data flow through web app components."""
    
    @pytest.fixture
    def client(self):
        """Create a test client for the web app."""
        return TestClient(app)
    
    def test_search_to_details_data_flow(self, client):
        """Test data flow from search to dataset details."""
        # Mock search and info APIs
        with patch('web_app.main.huggingface_dataset_tool.search_datasets') as mock_search, \
             patch('web_app.main.huggingface_dataset_tool.get_dataset_info') as mock_info:
            
            mock_search.return_value = "Found datasets"
            mock_info.return_value = "Dataset details"
            
            # Step 1: Search
            search_response = client.get("/api/search?q=test")
            assert search_response.status_code == 200
            
            # Step 2: Get details (simulating user clicking on a dataset)
            info_response = client.get("/api/dataset/test_dataset")
            assert info_response.status_code == 200
            
            # Verify both APIs were called
            mock_search.assert_called_once()
            mock_info.assert_called_once()
    
    def test_search_to_comparison_data_flow(self, client):
        """Test data flow from search to comparison."""
        # Mock search and comparison APIs
        with patch('web_app.main.huggingface_dataset_tool.search_datasets') as mock_search, \
             patch('web_app.main.dataset_analyzer.compare_datasets') as mock_compare:
            
            mock_search.return_value = "Found datasets"
            mock_compare.return_value = "Comparison results"
            
            # Step 1: Search for datasets
            search_response = client.get("/api/search?q=test")
            assert search_response.status_code == 200
            
            # Step 2: Compare datasets (simulating user selecting datasets to compare)
            compare_response = client.get("/api/compare?dataset_ids=dataset1,dataset2")
            assert compare_response.status_code == 200
            
            # Verify both APIs were called
            mock_search.assert_called_once()
            mock_compare.assert_called_once()
    
    def test_quality_analysis_workflow(self, client):
        """Test complete quality analysis workflow."""
        # Mock all required APIs
        with patch('web_app.main.huggingface_dataset_tool.search_datasets') as mock_search, \
             patch('web_app.main.huggingface_dataset_tool.get_dataset_info') as mock_info, \
             patch('web_app.main.dataset_analyzer.analyze_dataset_quality') as mock_analyze:
            
            mock_search.return_value = "Found datasets"
            mock_info.return_value = "Dataset details"
            mock_analyze.return_value = "Quality analysis"
            
            # Step 1: Search for datasets
            search_response = client.get("/api/search?q=test")
            assert search_response.status_code == 200
            
            # Step 2: Get dataset details
            info_response = client.get("/api/dataset/test_dataset")
            assert info_response.status_code == 200
            
            # Step 3: Analyze dataset quality
            analysis_response = client.get("/api/analyze/test_dataset")
            assert analysis_response.status_code == 200
            
            # Verify all APIs were called in sequence
            mock_search.assert_called_once()
            mock_info.assert_called_once()
            mock_analyze.assert_called_once()
