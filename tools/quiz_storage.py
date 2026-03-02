"""
Quiz Storage for AI Agent Quiz Generation Tool.

This module provides persistent storage for quiz history and user performance data.
"""

import json
import uuid
from pathlib import Path
from typing import Dict, List, Optional, Any
from datetime import datetime

from .quiz_models import (
    Quiz, QuizResult, UserQuizHistory, QuizHistoryEntry
)


class QuizStorage:
    """Persistent storage for quiz history and results"""
    
    def __init__(self, storage_path: str = "./memory_storage"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.history_file = self.storage_path / "quiz_history.json"
        self.quizzes_file = self.storage_path / "quizzes.json"
        
        # Initialize storage files
        self._init_storage()
    
    def _init_storage(self) -> None:
        """Initialize storage files if they don't exist"""
        if not self.history_file.exists():
            self._save_history({})
        
        if not self.quizzes_file.exists():
            self._save_quizzes({})
    
    def _load_history(self) -> Dict[str, Any]:
        """Load quiz history from file"""
        try:
            with open(self.history_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}
    
    def _save_history(self, history: Dict[str, Any]) -> None:
        """Save quiz history to file"""
        try:
            with open(self.history_file, 'w') as f:
                json.dump(history, f, indent=2, default=str)
        except Exception:
            pass
    
    def _load_quizzes(self) -> Dict[str, Any]:
        """Load stored quizzes from file"""
        try:
            with open(self.quizzes_file, 'r') as f:
                return json.load(f)
        except (json.JSONDecodeError, FileNotFoundError):
            return {}
    
    def _save_quizzes(self, quizzes: Dict[str, Any]) -> None:
        """Save quizzes to file"""
        try:
            with open(self.quizzes_file, 'w') as f:
                json.dump(quizzes, f, indent=2, default=str)
        except Exception:
            pass
    
    # ==================== Quiz Storage ====================
    
    def save_quiz(self, quiz: Quiz) -> str:
        """Save a quiz for later use"""
        quizzes = self._load_quizzes()
        
        quiz_data = quiz.to_dict_hide_answers()
        quizzes[quiz.id] = quiz_data
        
        self._save_quizzes(quizzes)
        return quiz.id
    
    def get_quiz(self, quiz_id: str) -> Optional[Dict[str, Any]]:
        """Get a stored quiz by ID"""
        quizzes = self._load_quizzes()
        return quizzes.get(quiz_id)
    
    def get_all_quizzes(self) -> List[Dict[str, Any]]:
        """Get all stored quizzes"""
        quizzes = self._load_quizzes()
        return list(quizzes.values())
    
    def delete_quiz(self, quiz_id: str) -> bool:
        """Delete a stored quiz"""
        quizzes = self._load_quizzes()
        
        if quiz_id in quizzes:
            del quizzes[quiz_id]
            self._save_quizzes(quizzes)
            return True
        
        return False
    
    # ==================== Result Storage ====================
    
    async def save_result(self, result: QuizResult) -> str:
        """Save a quiz result to history"""
        history = self._load_history()
        
        # Get or create user history
        user_id = result.user_id
        if user_id not in history:
            history[user_id] = {
                "user_id": user_id,
                "total_quizzes_taken": 0,
                "total_correct": 0,
                "total_questions": 0,
                "average_score": 0.0,
                "best_score": 0.0,
                "history": []
            }
        
        user_history = history[user_id]
        
        # Add result to history
        entry = {
            "quiz_id": result.quiz_id,
            "quiz_title": result.quiz_title,
            "score_percentage": result.score_percentage,
            "passed": result.passed,
            "completed_at": result.completed_at.isoformat(),
            "time_taken": result.time_taken,
            "total_questions": result.total_questions,
            "correct_answers": result.correct_answers
        }
        
        user_history["history"].append(entry)
        
        # Update statistics
        user_history["total_quizzes_taken"] += 1
        user_history["total_correct"] += result.correct_answers
        user_history["total_questions"] += result.total_questions
        
        # Recalculate averages
        if user_history["total_questions"] > 0:
            user_history["average_score"] = round(
                (user_history["total_correct"] / user_history["total_questions"]) * 100,
                2
            )
        
        # Update best score
        if result.score_percentage > user_history.get("best_score", 0):
            user_history["best_score"] = result.score_percentage
        
        # Save updated history
        self._save_history(history)
        
        return result.session_id
    
    def get_user_history(self, user_id: str) -> UserQuizHistory:
        """Get quiz history for a user"""
        history = self._load_history()
        
        if user_id not in history:
            return UserQuizHistory(user_id=user_id)
        
        user_data = history[user_id]
        
        # Reconstruct history entries
        history_entries = []
        for entry in user_data.get("history", []):
            history_entry = QuizHistoryEntry(
                quiz_id=entry.get("quiz_id", ""),
                quiz_title=entry.get("quiz_title", ""),
                dataset_id=None,
                score_percentage=entry.get("score_percentage", 0),
                passed=entry.get("passed", False),
                completed_at=datetime.fromisoformat(entry.get("completed_at", datetime.now().isoformat())),
                time_taken=entry.get("time_taken", 0),
                total_questions=entry.get("total_questions", 0),
                correct_answers=entry.get("correct_answers", 0)
            )
            history_entries.append(history_entry)
        
        return UserQuizHistory(
            user_id=user_id,
            total_quizzes_taken=user_data.get("total_quizzes_taken", 0),
            total_correct=user_data.get("total_correct", 0),
            total_questions=user_data.get("total_questions", 0),
            average_score=user_data.get("average_score", 0.0),
            best_score=user_data.get("best_score", 0.0),
            history=history_entries
        )
    
    def get_user_stats(self, user_id: str) -> Dict[str, Any]:
        """Get quiz statistics for a user"""
        user_history = self.get_user_history(user_id)
        return user_history.to_dict()
    
    def get_recent_history(
        self, 
        user_id: str, 
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Get recent quiz history for a user"""
        history = self._load_history()
        
        if user_id not in history:
            return []
        
        user_data = history[user_id]
        entries = user_data.get("history", [])
        
        # Return most recent
        return entries[-limit:] if len(entries) > limit else entries
    
    def clear_user_history(self, user_id: str) -> bool:
        """Clear quiz history for a user"""
        history = self._load_history()
        
        if user_id in history:
            del history[user_id]
            self._save_history(history)
            return True
        
        return False
    
    def clear_all_history(self) -> None:
        """Clear all quiz history"""
        self._save_history({})
    
    # ==================== Search and Filter ====================
    
    def get_quizzes_by_dataset(
        self, 
        dataset_id: str
    ) -> List[Dict[str, Any]]:
        """Get quizzes generated from a specific dataset"""
        quizzes = self._load_quizzes()
        
        return [
            q for q in quizzes.values()
            if q.get("dataset_id") == dataset_id
        ]
    
    def get_passed_quizzes(
        self, 
        user_id: str
    ) -> List[Dict[str, Any]]:
        """Get all passed quizzes for a user"""
        history = self._load_history()
        
        if user_id not in history:
            return []
        
        user_data = history[user_id]
        return [
            entry for entry in user_data.get("history", [])
            if entry.get("passed", False)
        ]


# Global instance
quiz_storage = QuizStorage()
