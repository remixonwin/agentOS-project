"""
Dataset Analysis Tool for Pydantic AI Telegram Bot.

This module provides dataset quality assessment, recommendations, and comparison functionality.
"""

import asyncio
import json
import re
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
from pathlib import Path
import pickle
import hashlib
from collections import Counter

from .huggingface_tools import HuggingFaceDatasetTool


class DatasetAnalyzer:
    """Tool for analyzing datasets and providing recommendations."""
    
    def __init__(self, cache_dir: str = "./cache/datasets"):
        self.name = "dataset_analyzer"
        self.description = "Analyze datasets and provide recommendations"
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.cache_ttl = timedelta(hours=6)  # Cache for 6 hours
        self.hf_tool = HuggingFaceDatasetTool(cache_dir)
        
        # Quality scoring weights
        self.quality_weights = {
            'downloads': 0.3,
            'likes': 0.2,
            'description_length': 0.15,
            'has_documentation': 0.15,
            'has_tags': 0.1,
            'recent_updates': 0.1
        }
    
    def _get_cache_key(self, operation: str, params: Dict = None) -> str:
        """Generate cache key for operation."""
        cache_data = f"{operation}:{json.dumps(params or {}, sort_keys=True)}"
        return hashlib.md5(cache_data.encode()).hexdigest()
    
    def _is_cache_valid(self, cache_file: Path) -> bool:
        """Check if cache file is still valid."""
        if not cache_file.exists():
            return False
        
        file_time = datetime.fromtimestamp(cache_file.stat().st_mtime)
        return datetime.now() - file_time < self.cache_ttl
    
    def _get_cached_result(self, cache_key: str) -> Optional[Any]:
        """Get cached result if valid."""
        cache_file = self.cache_dir / f"analysis_{cache_key}.pkl"
        if self._is_cache_valid(cache_file):
            try:
                with open(cache_file, 'rb') as f:
                    return pickle.load(f)
            except Exception:
                pass
        return None
    
    def _cache_result(self, cache_key: str, result: Any) -> None:
        """Cache result."""
        cache_file = self.cache_dir / f"analysis_{cache_key}.pkl"
        try:
            with open(cache_file, 'wb') as f:
                pickle.dump(result, f)
        except Exception:
            pass
    
    async def analyze_dataset_quality(self, dataset_id: str) -> str:
        """
        Analyze the quality of a dataset.
        
        Args:
            dataset_id: Hugging Face dataset ID
            
        Returns:
            Quality analysis report
        """
        try:
            # Check cache first
            cache_key = self._get_cache_key("quality", {"dataset_id": dataset_id})
            cached_result = self._get_cached_result(cache_key)
            if cached_result:
                return self._format_quality_analysis(dataset_id, cached_result)
            
            # Get dataset info
            info_response = await self.hf_tool.get_dataset_info(dataset_id)
            
            # Parse dataset info (this is a simplified approach)
            # In a real implementation, you'd parse the actual dataset info object
            quality_score = await self._calculate_quality_score(dataset_id)
            
            # Cache result
            self._cache_result(cache_key, quality_score)
            
            return self._format_quality_analysis(dataset_id, quality_score)
            
        except Exception as e:
            return f"❌ Error analyzing dataset quality: {str(e)}"
    
    async def _calculate_quality_score(self, dataset_id: str) -> Dict[str, Any]:
        """Calculate quality score for a dataset."""
        # This is a simplified scoring system
        # In practice, you'd analyze the actual dataset metadata
        
        score = 0
        factors = {}
        
        # For demo purposes, we'll use a mock scoring
        # In reality, you'd fetch and analyze actual dataset info
        
        # Downloads score (0-100)
        downloads_score = min(100, 50)  # Placeholder
        factors['downloads'] = downloads_score
        score += downloads_score * self.quality_weights['downloads']
        
        # Likes score (0-100)
        likes_score = min(100, 60)  # Placeholder
        factors['likes'] = likes_score
        score += likes_score * self.quality_weights['likes']
        
        # Description quality (0-100)
        desc_score = 80  # Placeholder
        factors['description_length'] = desc_score
        score += desc_score * self.quality_weights['description_length']
        
        # Documentation presence (0-100)
        doc_score = 70  # Placeholder
        factors['has_documentation'] = doc_score
        score += doc_score * self.quality_weights['has_documentation']
        
        # Tags presence (0-100)
        tags_score = 90  # Placeholder
        factors['has_tags'] = tags_score
        score += tags_score * self.quality_weights['has_tags']
        
        # Recent updates (0-100)
        updates_score = 75  # Placeholder
        factors['recent_updates'] = updates_score
        score += updates_score * self.quality_weights['recent_updates']
        
        return {
            'overall_score': round(score, 1),
            'factors': factors,
            'grade': self._get_quality_grade(score)
        }
    
    def _get_quality_grade(self, score: float) -> str:
        """Get quality grade based on score."""
        if score >= 90:
            return "A+ (Excellent)"
        elif score >= 80:
            return "A (Very Good)"
        elif score >= 70:
            return "B (Good)"
        elif score >= 60:
            return "C (Fair)"
        elif score >= 50:
            return "D (Poor)"
        else:
            return "F (Very Poor)"
    
    def _format_quality_analysis(self, dataset_id: str, quality_data: Dict) -> str:
        """Format quality analysis for display."""
        overall_score = quality_data['overall_score']
        factors = quality_data['factors']
        grade = quality_data['grade']
        
        result = f"📊 **Quality Analysis: {dataset_id}**\n\n"
        result += f"🏆 **Overall Score:** {overall_score}/100 ({grade})\n\n"
        
        result += "**Quality Factors:**\n"
        
        factor_names = {
            'downloads': '💾 Downloads',
            'likes': '❤️ Likes',
            'description_length': '📝 Description Quality',
            'has_documentation': '📚 Documentation',
            'has_tags': '🏷️ Tags & Metadata',
            'recent_updates': '🔄 Recent Updates'
        }
        
        for factor, score in factors.items():
            name = factor_names.get(factor, factor.replace('_', ' ').title())
            # Create progress bar
            bar_length = 20
            filled_length = int(bar_length * score / 100)
            bar = "█" * filled_length + "░" * (bar_length - filled_length)
            result += f"{name}: {bar} {score}%\n"
        
        result += f"\n**Recommendations:**\n"
        if overall_score >= 80:
            result += "✅ This dataset appears to be high quality and well-maintained."
        elif overall_score >= 60:
            result += "⚠️ This dataset is decent but could benefit from improvements."
        else:
            result += "❌ This dataset may have quality issues. Review carefully before use."
        
        return result
    
    async def recommend_datasets(self, keyword: str, user_context: Dict = None, limit: int = 5) -> str:
        """
        Recommend datasets based on keyword and user context.
        
        Args:
            keyword: Search keyword
            user_context: User preferences and history
            limit: Maximum number of recommendations
            
        Returns:
            Dataset recommendations
        """
        try:
            # Check cache first
            cache_key = self._get_cache_key("recommend", {"keyword": keyword, "limit": limit})
            cached_result = self._get_cached_result(cache_key)
            if cached_result:
                return self._format_recommendations(cached_result, keyword)
            
            # Search for datasets
            search_results = await self.hf_tool.search_datasets(keyword, limit=20)
            
            # Analyze and rank datasets
            recommendations = await self._rank_datasets_for_recommendation(keyword, user_context)
            
            # Cache result
            self._cache_result(cache_key, recommendations)
            
            return self._format_recommendations(recommendations, keyword)
            
        except Exception as e:
            return f"❌ Error getting recommendations: {str(e)}"
    
    async def _rank_datasets_for_recommendation(self, keyword: str, user_context: Dict = None) -> List[Dict]:
        """Rank datasets for recommendations."""
        # This is a simplified ranking algorithm
        # In practice, you'd use more sophisticated ML-based ranking
        
        # Mock recommendations for demonstration
        mock_recommendations = [
            {
                'dataset_id': f'{keyword.replace(" ", "_")}_benchmark',
                'score': 95,
                'reason': 'Perfect match for your search',
                'features': ['High quality', 'Well documented', 'Popular']
            },
            {
                'dataset_id': f'{keyword.replace(" ", "_")}_v2',
                'score': 87,
                'reason': 'Similar dataset with updated data',
                'features': ['Recent updates', 'Large scale', 'Multiple languages']
            },
            {
                'dataset_id': f'generic_{keyword}_dataset',
                'score': 78,
                'reason': 'Good alternative option',
                'features': ['Easy to use', 'Good documentation', 'Active community']
            }
        ]
        
        return mock_recommendations[:5]
    
    def _format_recommendations(self, recommendations: List[Dict], keyword: str) -> str:
        """Format recommendations for display."""
        if not recommendations:
            return f"🤔 **No recommendations found for:** `{keyword}`\n\nTry different keywords or browse trending datasets."
        
        result = f"🎯 **Recommended Datasets for:** `{keyword}`\n\n"
        
        for i, rec in enumerate(recommendations, 1):
            dataset_id = rec['dataset_id']
            score = rec['score']
            reason = rec['reason']
            features = rec.get('features', [])
            
            result += f"**{i}. {dataset_id}**\n"
            result += f"⭐ **Match Score:** {score}/100\n"
            result += f"💡 **Why recommended:** {reason}\n"
            
            if features:
                result += f"🔧 **Key Features:** {', '.join(features)}\n"
            
            result += f"`/dataset_info {dataset_id}`\n\n"
        
        result += f"💡 **Tip:** Use `/dataset_compare id1 id2` to compare datasets"
        
        return result
    
    async def compare_datasets(self, dataset_ids: List[str]) -> str:
        """
        Compare multiple datasets.
        
        Args:
            dataset_ids: List of dataset IDs to compare
            
        Returns:
            Comparison report
        """
        if len(dataset_ids) < 2:
            return "❌ Please provide at least 2 datasets to compare."
        
        if len(dataset_ids) > 5:
            return "❌ Please limit comparison to 5 datasets or fewer."
        
        try:
            # Check cache first
            cache_key = self._get_cache_key("compare", {"datasets": dataset_ids})
            cached_result = self._get_cached_result(cache_key)
            if cached_result:
                return self._format_comparison(cached_result, dataset_ids)
            
            # Get info for all datasets
            dataset_infos = []
            for dataset_id in dataset_ids:
                info = await self.hf_tool.get_dataset_info(dataset_id)
                dataset_infos.append({
                    'id': dataset_id,
                    'info': info
                })
            
            # Perform comparison analysis
            comparison = await self._analyze_dataset_comparison(dataset_infos)
            
            # Cache result
            self._cache_result(cache_key, comparison)
            
            return self._format_comparison(comparison, dataset_ids)
            
        except Exception as e:
            return f"❌ Error comparing datasets: {str(e)}"
    
    async def _analyze_dataset_comparison(self, dataset_infos: List[Dict]) -> Dict:
        """Analyze dataset comparison."""
        # Mock comparison analysis
        comparison = {
            'datasets': [],
            'best_for': {},
            'summary': {}
        }
        
        for dataset_info in dataset_infos:
            dataset_id = dataset_info['id']
            
            # Mock metrics
            metrics = {
                'size_score': 75,
                'quality_score': 80,
                'popularity_score': 85,
                'documentation_score': 70,
                'overall_score': 77.5
            }
            
            comparison['datasets'].append({
                'id': dataset_id,
                'metrics': metrics
            })
        
        # Determine best for categories
        comparison['best_for'] = {
            'size': dataset_infos[0]['id'],
            'quality': dataset_infos[0]['id'],
            'popularity': dataset_infos[0]['id'],
            'beginners': dataset_infos[-1]['id'] if len(dataset_infos) > 1 else dataset_infos[0]['id']
        }
        
        return comparison
    
    def _format_comparison(self, comparison: Dict, dataset_ids: List[str]) -> str:
        """Format comparison for display."""
        result = f"📊 **Dataset Comparison**\n\n"
        result += f"Comparing {len(dataset_ids)} datasets:\n"
        
        # Create comparison table
        result += "| Dataset | Size | Quality | Popularity | Overall |\n"
        result += "|---------|------|---------|------------|--------|\n"
        
        for dataset in comparison['datasets']:
            dataset_id = dataset['id']
            metrics = dataset['metrics']
            
            # Shorten dataset ID for table
            short_id = dataset_id.split('/')[-1][:15]
            if len(short_id) < len(dataset_id.split('/')[-1]):
                short_id += "..."
            
            result += f"| {short_id} | {metrics['size_score']} | {metrics['quality_score']} | {metrics['popularity_score']} | {metrics['overall_score']} |\n"
        
        result += "\n**🏆 Best For:**\n"
        best_for = comparison['best_for']
        
        categories = {
            'size': '📏 Largest Dataset',
            'quality': '⭐ Highest Quality',
            'popularity': '🔥 Most Popular',
            'beginners': '👶 Best for Beginners'
        }
        
        for category, best_id in best_for.items():
            category_name = categories.get(category, category.title())
            short_id = best_id.split('/')[-1]
            result += f"• {category_name}: {short_id}\n"
        
        result += f"\n💡 **Recommendation:** "
        if len(dataset_ids) == 2:
            result += f"Based on the comparison, {comparison['best_for']['quality']} appears to be the better choice overall."
        else:
            result += f"Consider {comparison['best_for']['quality']} for best quality, or {comparison['best_for']['beginners']} if you're just starting out."
        
        return result
    
    async def get_dataset_statistics(self, dataset_id: str) -> str:
        """
        Get detailed statistics for a dataset.
        
        Args:
            dataset_id: Hugging Face dataset ID
            
        Returns:
            Dataset statistics
        """
        try:
            # This would typically load a sample of the dataset
            # For now, we'll provide mock statistics
            
            stats = {
                'total_examples': 10000,
                'features': ['text', 'label', 'metadata'],
                'splits': {'train': 8000, 'validation': 1000, 'test': 1000},
                'avg_text_length': 156.7,
                'num_classes': 5,
                'class_distribution': {'class_0': 2000, 'class_1': 2000, 'class_2': 2000, 'class_3': 2000, 'class_4': 2000},
                'missing_values': 0.1,
                'duplicate_rows': 25
            }
            
            return self._format_dataset_statistics(dataset_id, stats)
            
        except Exception as e:
            return f"❌ Error getting dataset statistics: {str(e)}"
    
    def _format_dataset_statistics(self, dataset_id: str, stats: Dict) -> str:
        """Format dataset statistics for display."""
        result = f"📈 **Dataset Statistics: {dataset_id}**\n\n"
        
        result += f"📊 **Overview:**\n"
        result += f"• Total Examples: {stats['total_examples']:,}\n"
        result += f"• Features: {len(stats['features'])} ({', '.join(stats['features'])})\n"
        result += f"• Splits: {', '.join(f'{k}: {v:,}' for k, v in stats['splits'].items())}\n\n"
        
        result += f"📏 **Data Quality:**\n"
        result += f"• Missing Values: {stats['missing_values']}%\n"
        result += f"• Duplicate Rows: {stats['duplicate_rows']}\n"
        
        if 'avg_text_length' in stats:
            result += f"• Avg Text Length: {stats['avg_text_length']:.1f} characters\n"
        
        result += f"\n🏷️ **Class Distribution:**\n"
        if 'num_classes' in stats:
            result += f"• Number of Classes: {stats['num_classes']}\n"
        
        if 'class_distribution' in stats:
            for class_name, count in stats['class_distribution'].items():
                percentage = (count / stats['total_examples']) * 100
                result += f"• {class_name}: {count:,} ({percentage:.1f}%)\n"
        
        result += f"\n💡 **Usage Tips:**\n"
        if stats['missing_values'] < 1:
            result += "✅ Low missing values - good for training\n"
        if stats['duplicate_rows'] < stats['total_examples'] * 0.01:
            result += "✅ Low duplicate rate - clean dataset\n"
        if stats['total_examples'] > 5000:
            result += "✅ Large dataset size - suitable for deep learning\n"
        
        return result


# Tool instance
dataset_analyzer = DatasetAnalyzer()
