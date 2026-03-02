"""
Hugging Face Dataset Tools for Pydantic AI Telegram Bot.

This module provides tools for searching, retrieving, and analyzing Hugging Face datasets.
"""

import asyncio
import json
import re
from typing import Dict, List, Optional, Any, Union
from datetime import datetime, timedelta
import httpx
from pathlib import Path
import pickle
import hashlib

try:
    from datasets import load_dataset, DatasetInfo
    from huggingface_hub import HfApi, list_datasets, dataset_info
    HF_AVAILABLE = True
except ImportError:
    HF_AVAILABLE = False


class HuggingFaceDatasetTool:
    """Tool for searching and retrieving Hugging Face dataset information."""
    
    def __init__(self, cache_dir: str = "./cache/datasets", hf_token: Optional[str] = None):
        self.name = "huggingface_datasets"
        self.description = "Search and retrieve Hugging Face dataset information"
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.hf_token = hf_token
        self.cache_ttl = timedelta(hours=1)  # Cache for 1 hour
        
        if HF_AVAILABLE:
            self.hf_api = HfApi(token=hf_token)
        else:
            self.hf_api = None
    
    def _get_cache_key(self, query: str, filters: Dict = None) -> str:
        """Generate cache key for query."""
        cache_data = f"{query}:{json.dumps(filters or {}, sort_keys=True)}"
        return hashlib.md5(cache_data.encode()).hexdigest()
    
    def _is_cache_valid(self, cache_file: Path) -> bool:
        """Check if cache file is still valid."""
        if not cache_file.exists():
            return False
        
        file_time = datetime.fromtimestamp(cache_file.stat().st_mtime)
        return datetime.now() - file_time < self.cache_ttl
    
    def _get_cached_result(self, cache_key: str) -> Optional[Any]:
        """Get cached result if valid."""
        cache_file = self.cache_dir / f"{cache_key}.pkl"
        if self._is_cache_valid(cache_file):
            try:
                with open(cache_file, 'rb') as f:
                    return pickle.load(f)
            except Exception:
                pass
        return None
    
    def _cache_result(self, cache_key: str, result: Any) -> None:
        """Cache result."""
        cache_file = self.cache_dir / f"{cache_key}.pkl"
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(result, f)
        except Exception:
            pass
    
    async def search_datasets(self, keyword: str, limit: int = 10, filters: Dict = None) -> str:
        """
        Search for datasets by keyword.
        
        Args:
            keyword: Search keyword or phrase
            limit: Maximum number of results
            filters: Optional filters (task, language, size, etc.)
            
        Returns:
            Formatted search results
        """
        if not HF_AVAILABLE:
            return "❌ Hugging Face datasets library not installed. Please install with: pip install datasets huggingface_hub"
        
        try:
            # Check cache first
            cache_key = self._get_cache_key(keyword, filters)
            cached_result = self._get_cached_result(cache_key)
            if cached_result:
                return self._format_search_results(cached_result, keyword)
            
            # Search datasets
            datasets = list_datasets(
                search=keyword,
                limit=limit,
                token=self.hf_token
            )
            
            # Apply filters if provided
            if filters:
                datasets = self._apply_filters(datasets, filters)
            
            # Convert to list for caching
            dataset_list = list(datasets)
            
            # Cache results
            self._cache_result(cache_key, dataset_list)
            
            return self._format_search_results(dataset_list, keyword)
            
        except Exception as e:
            return f"❌ Error searching datasets: {str(e)}"
    
    def _apply_filters(self, datasets, filters: Dict) -> List:
        """Apply filters to dataset results."""
        filtered_datasets = []
        
        for dataset in datasets:
            include = True
            
            # Task filter
            if 'task' in filters:
                task_categories = getattr(dataset, 'task_categories', [])
                if not any(filters['task'].lower() in str(cat).lower() for cat in task_categories):
                    include = False
            
            # Language filter
            if 'language' in filters:
                languages = getattr(dataset, 'languages', [])
                if not any(filters['language'].lower() in str(lang).lower() for lang in languages):
                    include = False
            
            # Size filter
            if 'size' in filters:
                size_category = getattr(dataset, 'size_category', '')
                if filters['size'].lower() not in str(size_category).lower():
                    include = False
            
            if include:
                filtered_datasets.append(dataset)
        
        return filtered_datasets
    
    def _format_search_results(self, datasets: List, keyword: str) -> str:
        """Format search results for display."""
        if not datasets:
            return f"🔍 **No datasets found for:** `{keyword}`\n\nTry different keywords or check your spelling."
        
        result = f"🔍 **Found {len(datasets)} datasets for:** `{keyword}`\n\n"
        
        for i, dataset in enumerate(datasets[:10], 1):  # Limit to 10 for display
            # Get dataset info
            dataset_id = getattr(dataset, 'id', 'Unknown')
            author = getattr(dataset, 'author', 'Unknown')
            downloads = getattr(dataset, 'downloads', 0)
            likes = getattr(dataset, 'likes', 0)
            last_modified = getattr(dataset, 'last_modified', None)
            
            # Format date
            if last_modified:
                date_str = last_modified.strftime('%Y-%m-%d')
            else:
                date_str = 'Unknown'
            
            # Get task categories
            task_categories = getattr(dataset, 'task_categories', [])
            if task_categories:
                tasks_str = f" | Tasks: {', '.join(str(cat) for cat in task_categories[:3])}"
                if len(task_categories) > 3:
                    tasks_str += f" +{len(task_categories)-3} more"
            else:
                tasks_str = ""
            
            # Get size category
            size_category = getattr(dataset, 'size_category', 'Unknown')
            
            result += f"**{i}. {dataset_id}**\n"
            result += f"👤 Author: {author} | 📊 Size: {size_category} | 💾 Downloads: {downloads:,} | ❤️ Likes: {likes:,}\n"
            result += f"📅 Updated: {date_str}{tasks_str}\n"
            result += f"`/dataset_info {dataset_id}`\n\n"
        
        if len(datasets) > 10:
            result += f"... and {len(datasets) - 10} more datasets. Use specific search for better results."
        
        return result
    
    async def get_dataset_info(self, dataset_id: str) -> str:
        """
        Get detailed information about a specific dataset.
        
        Args:
            dataset_id: Hugging Face dataset ID
            
        Returns:
            Detailed dataset information
        """
        if not HF_AVAILABLE:
            return "❌ Hugging Face datasets library not installed."
        
        try:
            # Check cache first
            cache_key = f"info_{dataset_id}"
            cached_result = self._get_cached_result(cache_key)
            if cached_result:
                return self._format_dataset_info(cached_result)
            
            # Get dataset info
            info = dataset_info(dataset_id, token=self.hf_token)
            
            # Cache result
            self._cache_result(cache_key, info)
            
            return self._format_dataset_info(info)
            
        except Exception as e:
            return f"❌ Error getting dataset info: {str(e)}"
    
    def _format_dataset_info(self, info) -> str:
        """Format dataset information for display."""
        # Basic info
        dataset_id = getattr(info, 'id', 'Unknown')
        description = getattr(info, 'description', 'No description available.')
        author = getattr(info, 'author', 'Unknown')
        license = getattr(info, 'license', 'Unknown')
        downloads = getattr(info, 'downloads', 0)
        likes = getattr(info, 'likes', 0)
        
        # Format description (truncate if too long)
        if len(description) > 500:
            description = description[:500] + "..."
        
        result = f"📊 **Dataset: {dataset_id}**\n\n"
        result += f"📝 **Description:**\n{description}\n\n"
        result += f"👤 **Author:** {author}\n"
        result += f"📄 **License:** {license}\n"
        result += f"💾 **Downloads:** {downloads:,}\n"
        result += f"❤️ **Likes:** {likes:,}\n"
        
        # Task categories
        task_categories = getattr(info, 'task_categories', [])
        if task_categories:
            result += f"🎯 **Tasks:** {', '.join(str(cat) for cat in task_categories)}\n"
        
        # Languages
        languages = getattr(info, 'languages', [])
        if languages:
            result += f"🌐 **Languages:** {', '.join(str(lang) for lang in languages[:10])}"
            if len(languages) > 10:
                result += f" +{len(languages)-10} more"
            result += "\n"
        
        # Size info
        size_category = getattr(info, 'size_category', 'Unknown')
        result += f"📏 **Size Category:** {size_category}\n"
        
        # Features
        features = getattr(info, 'features', None)
        if features:
            result += f"🔧 **Features:** {len(features)} columns\n"
        
        # Splits
        card_data = getattr(info, 'card_data', {})
        splits = card_data.get('splits', []) if card_data else []
        if splits:
            result += f"📂 **Splits:** {', '.join(splits)}\n"
        
        # Tags
        tags = getattr(info, 'tags', [])
        if tags:
            result += f"🏷️ **Tags:** {', '.join(str(tag) for tag in tags[:15])}"
            if len(tags) > 15:
                result += f" +{len(tags)-15} more"
            result += "\n"
        
        # URLs
        webpage = getattr(info, 'card_data', {}).get('webpage', '') if hasattr(info, 'card_data') else ''
        if webpage:
            result += f"🔗 **Webpage:** {webpage}\n"
        
        repository = getattr(info, 'card_data', {}).get('repository', '') if hasattr(info, 'card_data') else ''
        if repository:
            result += f"🔗 **Repository:** {repository}\n"
        
        result += f"\n💡 **Usage:** `from datasets import load_dataset; dataset = load_dataset('{dataset_id}')`"
        
        return result
    
    async def get_trending_datasets(self, limit: int = 10, time_frame: str = "month") -> str:
        """
        Get trending datasets.
        
        Args:
            limit: Maximum number of results
            time_frame: Time frame for trending (day, week, month)
            
        Returns:
            Trending datasets list
        """
        if not HF_AVAILABLE:
            return "❌ Hugging Face datasets library not installed."
        
        try:
            # For now, we'll sort by downloads as a proxy for trending
            # In a real implementation, you'd use the trending API endpoint
            datasets = list_datasets(
                sort="downloads",
                direction="-1",
                limit=limit,
                token=self.hf_token
            )
            
            dataset_list = list(datasets)
            
            result = f"🔥 **Trending Datasets (Past {time_frame.title()})**\n\n"
            
            for i, dataset in enumerate(dataset_list, 1):
                dataset_id = getattr(dataset, 'id', 'Unknown')
                author = getattr(dataset, 'author', 'Unknown')
                downloads = getattr(dataset, 'downloads', 0)
                likes = getattr(dataset, 'likes', 0)
                
                # Get task categories
                task_categories = getattr(dataset, 'task_categories', [])
                if task_categories:
                    tasks_str = f" | {', '.join(str(cat) for cat in task_categories[:2])}"
                    if len(task_categories) > 2:
                        tasks_str += " +"
                else:
                    tasks_str = ""
                
                result += f"**{i}. {dataset_id}**\n"
                result += f"👤 {author} | 💾 {downloads:,} downloads | ❤️ {likes:,} likes{tasks_str}\n"
                result += f"`/dataset_info {dataset_id}`\n\n"
            
            return result
            
        except Exception as e:
            return f"❌ Error getting trending datasets: {str(e)}"


# Tool instance
huggingface_dataset_tool = HuggingFaceDatasetTool()
