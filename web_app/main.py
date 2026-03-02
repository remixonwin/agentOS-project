"""
FastAPI Web App for Telegram Mini-App - Dataset Browser Interface.

This module provides a web interface for browsing Hugging Face datasets
that can be integrated with Telegram's WebApp API.
"""

from fastapi import FastAPI, Request, HTTPException # type: ignore
from pydantic import BaseModel # type: ignore
from pydantic import BaseModel, Field # type: ignore
from pydantic_ai import Agent, RunContext # type: ignore
from pydantic_ai.models.openai import OpenAIModel # type: ignore
# Provider is handled differently in newer pydantic_ai versions
from fastapi.staticfiles import StaticFiles # type: ignore
from fastapi.templating import Jinja2Templates # type: ignore
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from urllib.parse import unquote
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import uuid
import json
import asyncio
import logging
import time
from pathlib import Path
import psutil # type: ignore
import os
import re

# Local imports
try:
    from config import config # type: ignore
except ImportError:
    config = None
try:
    from memory import memory_tool # type: ignore
except ImportError:
    memory_tool = None
try:
    from tools.custom_tools import calculator_tool, datetime_tool, weather_tool, json_formatter_tool # type: ignore
except ImportError:
    calculator_tool = datetime_tool = weather_tool = json_formatter_tool = None
# Import our dataset tools
import sys
sys.path.append(str(Path(__file__).parent.parent))
from tools.huggingface_tools import huggingface_dataset_tool # type: ignore
from tools.dataset_analyzer import dataset_analyzer # type: ignore
from tools.quiz_models import ( # type: ignore
    Quiz, Question, QuizGenerationRequest, 
    QuestionDifficulty
)
from tools.huggingface_tools import HuggingFaceDatasetTool # type: ignore

app = FastAPI(
    title="Dataset Browser Web App",
    description="Telegram Mini-App for browsing Hugging Face datasets",
    version="1.0.0"
)

# Setup static files and templates
static_dir = Path(__file__).parent / "static"
templates_dir = Path(__file__).parent / "templates"

app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Add favicon route
@app.get("/favicon.ico")
async def favicon():
    return FileResponse(str(static_dir / "favicon.ico"))

templates = Jinja2Templates(directory=str(templates_dir))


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


@app.get("/api/dataset/{dataset_id:path}")
async def get_dataset_info(dataset_id: str):
    """Get detailed dataset information."""
    # Decode URL-encoded dataset ID
    dataset_id = unquote(dataset_id)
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


@app.get("/api/analyze/{dataset_id:path}")
async def analyze_dataset(dataset_id: str):
    """Analyze dataset quality."""
    # Decode URL-encoded dataset ID
    dataset_id = unquote(dataset_id)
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


@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring."""
    try:
        # Get system metrics
        process = psutil.Process(os.getpid())
        memory_info = process.memory_info()
        memory_mb = memory_info.rss / 1024 / 1024
        
        # Check if dataset tools are available
        hf_available = True
        try:
            from tools.huggingface_tools import huggingface_dataset_tool # type: ignore
        except ImportError:
            hf_available = False
        
        # Check cache directory
        cache_dir = Path("./cache/datasets")
        cache_accessible = cache_dir.exists() and os.access(cache_dir, os.W_OK)
        
        health_status = {
            "status": "healthy",
            "timestamp": time.time(),
            "version": "1.0.0",
            "services": {
                "web_app": "healthy",
                "huggingface_tools": "available" if hf_available else "unavailable",
                "cache": "accessible" if cache_accessible else "inaccessible"
            },
            "metrics": {
                "memory_usage_mb": round(memory_mb, 2),
                "cpu_percent": process.cpu_percent(),
                "uptime_seconds": process.create_time()
            }
        }
        
        return JSONResponse(health_status)
        
    except Exception as e:
        return JSONResponse(
            {
                "status": "unhealthy",
                "error": str(e),
                "timestamp": time.time()
            },
            status_code=503
        )


def _parse_search_results(result: str) -> List[Dict]:
    """Parse search results into structured data."""
    datasets = []
    
    # Parse the actual result from HuggingFaceDatasetTool
    lines = result.split('\n')
    
    for i, line in enumerate(lines):
        if line.startswith('**') and '.' in line and not line.startswith('**Found'):
            # Extract dataset ID from lines like "**1. allenai/squad_mc**"
            try:
                # Extract dataset ID from the formatted line
                # Format: **1. allenai/squad_mc**
                # Find the first space after the number, then extract until the trailing **
                first_space = line.find(' ')
                if first_space != -1:
                    # Extract from after space to before the trailing **
                    dataset_part = line[first_space:].rstrip('*').strip()
                    # Remove any remaining asterisks
                    dataset_id = dataset_part.replace('*', '').strip()
                    
                    if dataset_id:  # Only proceed if we got a valid ID
                        # Try to get more info from the result
                        dataset_info = {
                            'id': dataset_id,
                            'title': dataset_id,
                            'description': 'Dataset found in search results',
                            'author': 'Unknown',
                            'downloads': 0,
                            'likes': 0
                        }
                        
                        # Extract additional info from following lines
                        # Cast to list for safe indexing/slicing in type checker
                        next_lines = list(lines[i+1:i+6]) # type: ignore
                        for next_line in next_lines:  # Look at next few lines
                            if 'Author:' in next_line:
                                # Format: 👤 Author: allenai | 📊 Size: Unknown | 💾 Downloads: 1 | ❤️ Likes: 1
                                author_match = re.search(r'Author:\s*([^|]+)', next_line)
                                if author_match:
                                    dataset_info['author'] = author_match.group(1).strip()
                            elif 'Downloads:' in next_line:
                                # Format: 👤 Author: allenai | 📊 Size: Unknown | 💾 Downloads: 1 | ❤️ Likes: 1
                                downloads_match = re.search(r'Downloads:\s*([\d,]+)', next_line)
                                if downloads_match:
                                    dataset_info['downloads'] = int(downloads_match.group(1).replace(',', ''))
                            elif 'Likes:' in next_line:
                                # Format: 👤 Author: allenai | 📊 Size: Unknown | 💾 Downloads: 1 | ❤️ Likes: 1
                                likes_match = re.search(r'Likes:\s*([\d,]+)', next_line)
                                if likes_match:
                                    dataset_info['likes'] = int(likes_match.group(1).replace(',', ''))
                        
                        datasets.append(dataset_info)
            except Exception as e:
                continue
    
    return datasets


def _parse_dataset_info(result: str) -> Dict:
    """Parse dataset information into structured data."""
    import re
    
    dataset_info = {
        'id': 'unknown',
        'title': 'Unknown',
        'description': 'No description available',
        'author': 'Unknown',
        'license': 'Unknown',
        'downloads': 0,
        'likes': 0,
        'tasks': [],
        'languages': [],
        'size_category': 'Unknown',
        'features': [],
        'splits': {},
        'tags': [],
        'webpage': '',
        'repository': ''
    }
    
    lines = result.split('\n')
    
    for line in lines:
        line = line.strip()
        
        # Extract dataset ID
        if line.startswith('📊 **Dataset:'):
            dataset_match = re.search(r'Dataset:\s*\*\*(.*?)\*\*', line)
            if dataset_match:
                dataset_info['id'] = dataset_match.group(1).strip()
                dataset_info['title'] = dataset_match.group(1).strip()
        
        # Extract description
        elif line.startswith('📝 **Description:**'):
            desc_text = str(line)
            desc_start = desc_text.find('**Description:**') + 15
            description = desc_text[desc_start:].strip() # type: ignore
            if description and len(description) > 0:
                dataset_info['description'] = description
        
        # Extract author
        elif line.startswith('👤 **Author:**'):
            author_match = re.search(r'Author:\s*(.*?)(\s*\||)', line)
            if author_match:
                dataset_info['author'] = author_match.group(1).strip()
        
        # Extract license
        elif line.startswith('📄 **License:**'):
            license_match = re.search(r'License:\s*(.*?)(\s*\||)', line)
            if license_match:
                dataset_info['license'] = license_match.group(1).strip()
        
        # Extract downloads
        elif line.startswith('💾 **Downloads:**'):
            downloads_match = re.search(r'Downloads:\s*([\d,]+)', line)
            if downloads_match:
                dataset_info['downloads'] = int(downloads_match.group(1).replace(',', ''))
        
        # Extract likes
        elif line.startswith('❤️ **Likes:**'):
            likes_match = re.search(r'Likes:\s*([\d,]+)', line)
            if likes_match:
                dataset_info['likes'] = int(likes_match.group(1).replace(',', ''))
        
        # Extract tasks
        elif line.startswith('🎯 **Tasks:**'):
            tasks_match = re.search(r'Tasks:\s*(.*?)(\s*\||)', line)
            if tasks_match:
                tasks_str = tasks_match.group(1).strip()
                dataset_info['tasks'] = [task.strip() for task in tasks_str.split(',')]
    
    return dataset_info


def _parse_trending_results(result: str) -> List[Dict]:
    """Parse trending datasets results."""
    trending = []
    import re
    
    lines = result.split('\n')
    
    for i, line in enumerate(lines):
        if line.startswith('**') and '.' in line and not line.startswith('**Trending'):
            # Extract dataset ID from lines like "**1. huggingface/documentation-images**"
            try:
                # Extract dataset ID from the formatted line
                # Format: **1. huggingface/documentation-images**
                # Find the first space after the number, then extract until the trailing **
                first_space = line.find(' ')
                if first_space != -1:
                    # Extract from after space to before the trailing **
                    dataset_part = line[first_space:].rstrip('*').strip()
                    # Remove any remaining asterisks
                    dataset_id = dataset_part.replace('*', '').strip()
                    
                    if dataset_id:  # Only proceed if we got a valid ID
                        # Try to get more info from the result
                        dataset_info = {
                            'id': dataset_id,
                            'title': dataset_id,
                            'author': 'Unknown',
                            'downloads': 0,
                            'likes': 0,
                            'trend_score': 50  # Default score
                        }
                        
                        # Extract additional info from following lines
                        # Cast to list for safe indexing/slicing in type checker
                        next_lines_trending = list(lines[i+1:i+6]) # type: ignore
                        for next_line in next_lines_trending:  # Look at next few lines
                            if 'downloads' in next_line.lower():
                                # Format: 👤 huggingface | 💾 1,984,798 downloads | ❤️ 110 likes
                                downloads_match = re.search(r'(\d[\d,]*)\s+downloads', next_line)
                                if downloads_match:
                                    dataset_info['downloads'] = int(downloads_match.group(1).replace(',', ''))
                            elif 'likes' in next_line.lower():
                                # Format: 👤 huggingface | 💾 1,984,798 downloads | ❤️ 110 likes
                                likes_match = re.search(r'❤️\s+(\d+)\s+likes', next_line)
                                if likes_match:
                                    dataset_info['likes'] = int(likes_match.group(1).replace(',', ''))
                        
                        trending.append(dataset_info)
            except Exception as e:
                continue
    
    return trending


def _parse_quality_analysis(result: str) -> Dict:
    """Parse quality analysis results."""
    analysis = {
        "overall_score": 0.0,
        "grade": "Unknown",
        "factors": {
            "downloads": 0,
            "likes": 0,
            "description_length": 0,
            "has_documentation": 0,
            "has_license": 0,
            "task_clarity": 0
        },
        "recommendations": [],
        "strengths": [],
        "weaknesses": []
    }
    
    lines = result.split('\n')
    
    for line in lines:
        line = line.strip()
        
        # Extract overall score
        if 'Overall Quality Score:' in line:
            score_match = re.search(r'Overall Quality Score:\s*(\d+\.?\d*)', line)
            if score_match:
                analysis['overall_score'] = float(score_match.group(1))
        
        # Extract grade
        elif 'Grade:' in line:
            grade_match = re.search(r'Grade:\s*([A-F][^s]*)', line)
            if grade_match:
                analysis['grade'] = grade_match.group(1).strip()
        
        factors = analysis.get('factors', {})
        if 'Downloads Score:' in line:
            score_match = re.search(r'Downloads Score:\s*(\d+)', line)
            if score_match:
                factors['downloads'] = int(score_match.group(1)) # type: ignore
        
        elif 'Likes Score:' in line:
            score_match = re.search(r'Likes Score:\s*(\d+)', line)
            if score_match:
                factors['likes'] = int(score_match.group(1)) # type: ignore
        
        elif 'Documentation Score:' in line:
            score_match = re.search(r'Documentation Score:\s*(\d+)', line)
            if score_match:
                factors['has_documentation'] = int(score_match.group(1)) # type: ignore
        
        elif 'License Score:' in line:
            score_match = re.search(r'License Score:\s*(\d+)', line)
            if score_match:
                factors['has_license'] = int(score_match.group(1)) # type: ignore
    
    return analysis


def _parse_recommendations(result: str) -> List[Dict]:
    """Parse recommendations results."""
    recommendations = []
    
    lines = result.split('\n')
    
    for line in lines:
        if line.startswith('**') and '.' in line:
            try:
                # Extract dataset ID from lines like "**1. squad**"
                match = re.search(r'\*\*\d+\.\s+\*\*(.*?)\*\*', line)
                if match:
                    dataset_id = match.group(1).strip()
                    
                    # Try to get more info from the result
                    recommendation = {
                        'id': dataset_id,
                        'title': dataset_id,
                        'description': 'Recommended dataset',
                        'author': 'Unknown',
                        'downloads': 0,
                        'likes': 0,
                        'recommendation_score': 50  # Default score
                    }
                    
                    # Extract additional info from following lines
                    idx = lines.index(line)
                    # Cast to list for safe indexing
                    reco_lines = list(lines[idx+1:idx+5]) # type: ignore
                    for next_line in reco_lines:  # Look at next few lines
                        if 'Author:' in next_line:
                            author_match = re.search(r'Author:\s*(.*?)(\s*\||)', next_line)
                            if author_match:
                                recommendation['author'] = author_match.group(1).strip()
                        elif 'Downloads:' in next_line:
                            downloads_match = re.search(r'Downloads:\s*([\d,]+)', next_line)
                            if downloads_match:
                                recommendation['downloads'] = int(downloads_match.group(1).replace(',', ''))
                        elif 'Likes:' in next_line:
                            likes_match = re.search(r'Likes:\s*([\d,]+)', next_line)
                            if likes_match:
                                recommendation['likes'] = int(likes_match.group(1).replace(',', ''))
                    
                    recommendations.append(recommendation)
            except Exception:
                continue
    
    return recommendations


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


# ==================== Quiz API Endpoints ====================

@app.post("/api/quiz/generate")
async def generate_quiz(request: Request):
    """
    Generate a new quiz.
    
    Request body:
    {
        "keyword": "search keyword",
        "dataset_id": "optional dataset ID",
        "num_questions": 5,
        "question_type": "metadata|content|mixed"
    }
    """
    try:
        body = await request.json()
        
        keyword = body.get('keyword', '')
        dataset_id = body.get('dataset_id')
        num_questions = body.get('num_questions', 5)
        question_type = body.get('question_type', 'metadata')
        
        # Import quiz manager
        from tools.quiz_manager import quiz_manager # type: ignore
        
        quiz = await quiz_manager.generate_quiz(
            keyword=keyword,
            dataset_id=dataset_id,
            num_questions=num_questions,
            question_type=question_type
        )
        
        return {
            "success": True,
            "quiz": quiz.to_dict_hide_answers()
        }
        
    except Exception as e:
        print(f"DEBUG: Quiz generation error: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


@app.post("/api/quiz/session/start")
async def start_quiz_session(request: Request):
    """
    Start a new quiz session.
    
    Request body:
    {
        "quiz_id": "quiz ID",
        "user_id": "user ID",
        "mode": "web"
    }
    """
    try:
        body = await request.json()
        
        quiz_id = body.get('quiz_id')
        user_id = body.get('user_id', 'anonymous')
        mode = body.get('mode', 'web')
        
        from tools.quiz_manager import quiz_manager # type: ignore
        
        session = await quiz_manager.start_session(
            user_id=user_id,
            quiz_id=quiz_id,
            mode=mode
        )
        
        if session:
            return {
                "success": True,
                "session": session.to_dict()
            }
        else:
            return {
                "success": False,
                "error": "Quiz not found"
            }
            
    except Exception as e:
        print(f"DEBUG: Start session error: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


@app.post("/api/quiz/session/answer")
async def submit_quiz_answer(request: Request):
    """
    Submit an answer to a quiz question.
    
    Request body:
    {
        "session_id": "session ID",
        "question_index": 0,
        "selected_option": 1
    }
    """
    try:
        body = await request.json()
        
        session_id = body.get('session_id')
        question_index = body.get('question_index')
        selected_option = body.get('selected_option')
        
        from tools.quiz_manager import quiz_manager # type: ignore
        
        result = await quiz_manager.submit_answer(
            session_id=session_id,
            question_index=question_index,
            selected_option=selected_option
        )
        
        if result:
            return {
                "success": True,
                "result": result
            }
        else:
            return {
                "success": False,
                "error": "Session not found"
            }
            
    except Exception as e:
        print(f"DEBUG: Submit answer error: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


@app.get("/api/quiz/session/{session_id}")
async def get_quiz_session(session_id: str):
    """Get quiz session details and progress."""
    try:
        from tools.quiz_manager import quiz_manager # type: ignore
        
        progress = await quiz_manager.get_progress(session_id)
        
        if progress:
            return {
                "success": True,
                "progress": progress
            }
        else:
            return {
                "success": False,
                "error": "Session not found"
            }
            
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@app.post("/api/quiz/session/{session_id}/complete")
async def complete_quiz_session(session_id: str):
    """Complete a quiz session and get final results."""
    try:
        from tools.quiz_manager import quiz_manager # type: ignore
        
        result = await quiz_manager.complete_quiz(session_id)
        
        if result:
            return {
                "success": True,
                "result": result
            }
        else:
            return {
                "success": False,
                "error": "Session not found"
            }
            
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@app.get("/api/quiz/result/{session_id}")
async def get_quiz_result(session_id: str):
    """Get quiz result after completion."""
    try:
        from tools.quiz_manager import quiz_manager # type: ignore
        
        result = await quiz_manager.get_result(session_id)
        
        if result:
            return {
                "success": True,
                "result": result
            }
        else:
            return {
                "success": False,
                "error": "Result not found"
            }
            
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@app.get("/api/quiz/history")
async def get_quiz_history(user_id: str = "anonymous", limit: int = 10):
    """Get user's quiz history."""
    try:
        from tools.quiz_manager import quiz_manager # type: ignore
        
        history = quiz_manager.get_recent_history(user_id, limit)
        stats = quiz_manager.get_user_history(user_id)
        
        return {
            "success": True,
            "history": history,
            "stats": stats
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@app.get("/api/quiz/stats")
async def get_quiz_stats(user_id: str = "anonymous"):
    """Get user's quiz statistics."""
    try:
        from tools.quiz_manager import quiz_manager # type: ignore
        
        stats = quiz_manager.get_user_history(user_id)
        
        return {
            "success": True,
            "stats": stats
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@app.delete("/api/quiz/history")
async def clear_quiz_history(user_id: str = "anonymous"):
    """Clear user's quiz history."""
    try:
        from tools.quiz_manager import quiz_manager # type: ignore
        
        success = quiz_manager.clear_history(user_id)
        
        return {
            "success": success,
            "message": "History cleared" if success else "No history to clear"
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


@app.get("/api/quiz")
async def get_all_quizzes():
    """Get all available quizzes."""
    try:
        from tools.quiz_manager import quiz_manager # type: ignore
        
        quizzes = quiz_manager.get_all_quizzes()
        
        return {
            "success": True,
            "quizzes": quizzes
        }
        
    except Exception as e:
        return {
            "success": False,
            "error": str(e)
        }


if __name__ == "__main__":
    import uvicorn # type: ignore
    import sys
    port = 8001 if "--port" in sys.argv and "8001" in sys.argv else 8000
    uvicorn.run(app, host="0.0.0.0", port=port)
