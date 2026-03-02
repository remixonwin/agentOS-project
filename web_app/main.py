"""
FastAPI Web App for Telegram Mini-App - Dataset Browser Interface.

This module provides a web interface for browsing Hugging Face datasets
that can be integrated with Telegram's WebApp API.
"""

from fastapi import FastAPI, Request, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from typing import Dict, List, Optional, Any
import json
import asyncio
from pathlib import Path

# Import our dataset tools
import sys
sys.path.append(str(Path(__file__).parent.parent))
from tools.huggingface_tools import huggingface_dataset_tool
from tools.dataset_analyzer import dataset_analyzer

app = FastAPI(
    title="Dataset Browser Web App",
    description="Telegram Mini-App for browsing Hugging Face datasets",
    version="1.0.0"
)

# Setup static files and templates
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Main dataset browser interface."""
    return templates.TemplateResponse(
        "index.html", 
        {
            "request": request,
            "title": "Dataset Browser"
        }
    )


@app.get("/api/search")
async def search_datasets(
    q: str, 
    limit: int = 20,
    task: Optional[str] = None,
    language: Optional[str] = None,
    size: Optional[str] = None
):
    """
    Search datasets API endpoint.
    
    Args:
        q: Search query
        limit: Maximum number of results
        task: Filter by task category
        language: Filter by language
        size: Filter by size category
        
    Returns:
        JSON response with search results
    """
    try:
        # Build filters
        filters = {}
        if task:
            filters['task'] = task
        if language:
            filters['language'] = language
        if size:
            filters['size'] = size
        
        # Search datasets
        result = await huggingface_dataset_tool.search_datasets(q, limit, filters)
        
        # Parse the result to extract dataset information
        # This is a simplified approach - in practice you'd parse the actual response
        datasets = _parse_search_results(result)
        
        return {
            "success": True,
            "query": q,
            "filters": filters,
            "datasets": datasets,
            "total": len(datasets)
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@app.get("/api/dataset/{dataset_id}")
async def get_dataset_info(dataset_id: str):
    """Get detailed dataset information."""
    try:
        result = await huggingface_dataset_tool.get_dataset_info(dataset_id)
        
        # Parse the result to extract structured information
        dataset_info = _parse_dataset_info(result)
        
        return {
            "success": True,
            "dataset": dataset_info
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@app.get("/api/trending")
async def get_trending(limit: int = 10):
    """Get trending datasets."""
    try:
        result = await huggingface_dataset_tool.get_trending_datasets(limit)
        
        # Parse the result
        trending = _parse_trending_results(result)
        
        return {
            "success": True,
            "trending": trending
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@app.get("/api/analyze/{dataset_id}")
async def analyze_dataset(dataset_id: str):
    """Analyze dataset quality."""
    try:
        result = await dataset_analyzer.analyze_dataset_quality(dataset_id)
        
        # Parse the analysis result
        analysis = _parse_quality_analysis(result)
        
        return {
            "success": True,
            "analysis": analysis
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@app.get("/api/compare")
async def compare_datasets(dataset_ids: str):
    """Compare multiple datasets."""
    try:
        ids = dataset_ids.split(',')
        if len(ids) < 2:
            raise ValueError("At least 2 dataset IDs required")
        
        result = await dataset_analyzer.compare_datasets(ids)
        
        # Parse comparison result
        comparison = _parse_comparison_result(result)
        
        return {
            "success": True,
            "comparison": comparison
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@app.get("/api/recommend")
async def recommend_datasets(q: str, limit: int = 5):
    """Get dataset recommendations."""
    try:
        result = await dataset_analyzer.recommend_datasets(q, limit=limit)
        
        # Parse recommendations
        recommendations = _parse_recommendations(result)
        
        return {
            "success": True,
            "recommendations": recommendations
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


def _parse_search_results(result: str) -> List[Dict]:
    """Parse search results into structured data."""
    # This is a simplified parser - in practice you'd use regex or more sophisticated parsing
    datasets = []
    
    # Mock data for demonstration
    datasets = [
        {
            "id": "squad",
            "author": "rajpurkar",
            "downloads": 500000,
            "likes": 2500,
            "size_category": "Medium",
            "tasks": ["question-answering"],
            "languages": ["en"],
            "last_modified": "2023-05-15"
        },
        {
            "id": "imdb",
            "author": "maas",
            "downloads": 300000,
            "likes": 1800,
            "size_category": "Small",
            "tasks": ["text-classification"],
            "languages": ["en"],
            "last_modified": "2023-03-20"
        }
    ]
    
    return datasets


def _parse_dataset_info(result: str) -> Dict:
    """Parse dataset information into structured data."""
    # Mock data for demonstration
    return {
        "id": "squad",
        "description": "The Stanford Question Answering Dataset (SQuAD) is a set of reading comprehension datasets.",
        "author": "rajpurkar",
        "license": "MIT",
        "downloads": 500000,
        "likes": 2500,
        "tasks": ["question-answering"],
        "languages": ["en"],
        "size_category": "Medium",
        "features": ["context", "question", "answers"],
        "splits": {"train": 80000, "validation": 10000},
        "tags": ["question-answering", "english", "benchmark"],
        "webpage": "https://rajpurkar.github.io/SQuAD-explorer/",
        "repository": "https://github.com/rajpurkar/SQuAD-explorer"
    }


def _parse_trending_results(result: str) -> List[Dict]:
    """Parse trending datasets results."""
    # Mock data for demonstration
    return [
        {
            "id": "glue",
            "author": "nyu-mll",
            "downloads": 800000,
            "likes": 3200,
            "tasks": ["text-classification", "natural-language-inference"],
            "trend_score": 95
        },
        {
            "id": "coco",
            "author": "cocodataset",
            "downloads": 600000,
            "likes": 2800,
            "tasks": ["image-captioning", "object-detection"],
            "trend_score": 88
        }
    ]


def _parse_quality_analysis(result: str) -> Dict:
    """Parse quality analysis results."""
    # Mock data for demonstration
    return {
        "overall_score": 85.5,
        "grade": "A (Very Good)",
        "factors": {
            "downloads": 90,
            "likes": 85,
            "description_length": 80,
            "has_documentation": 85,
            "has_tags": 90,
            "recent_updates": 75
        },
        "recommendations": "This dataset appears to be high quality and well-maintained."
    }


def _parse_comparison_result(result: str) -> Dict:
    """Parse comparison results."""
    # Mock data for demonstration
    return {
        "datasets": [
            {
                "id": "squad",
                "metrics": {
                    "size_score": 75,
                    "quality_score": 90,
                    "popularity_score": 95,
                    "overall_score": 86.7
                }
            },
            {
                "id": "squad_v2",
                "metrics": {
                    "size_score": 80,
                    "quality_score": 85,
                    "popularity_score": 88,
                    "overall_score": 84.3
                }
            }
        ],
        "best_for": {
            "size": "squad_v2",
            "quality": "squad",
            "popularity": "squad",
            "beginners": "squad"
        }
    }


def _parse_recommendations(result: str) -> List[Dict]:
    """Parse recommendation results."""
    # Mock data for demonstration
    return [
        {
            "id": "squad",
            "score": 95,
            "reason": "Perfect match for your search",
            "features": ["High quality", "Well documented", "Popular"]
        },
        {
            "id": "squad_v2",
            "score": 87,
            "reason": "Similar dataset with updated data",
            "features": ["Recent updates", "Large scale", "Multiple languages"]
        }
    ]


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
