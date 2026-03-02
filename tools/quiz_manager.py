"""
Quiz Manager for AI Agent Quiz Generation Tool.

This module provides a high-level coordinator for all quiz operations.
"""

import json
from typing import Dict, List, Optional, Any

from .quiz_generator import QuizGenerator, quiz_generator
from .quiz_logic import QuizLogicEngine, quiz_logic_engine
from .quiz_storage import QuizStorage, quiz_storage
from .quiz_models import (
    Quiz, QuizSession, QuizResult, UserQuizHistory,
    QuizGenerationRequest
)


class QuizManager:
    """High-level coordinator for quiz operations"""
    
    def __init__(self):
        self.generator = quiz_generator
        self.logic = quiz_logic_engine
        self.storage = quiz_storage
        
        # Connect logic engine to storage
        self.logic.set_history_store(self.storage)
    
    # ==================== Generation ====================
    
    async def generate_quiz(
        self,
        keyword: str = "",
        dataset_id: Optional[str] = None,
        num_questions: int = 5,
        question_type: str = "metadata",
        title: Optional[str] = None
    ) -> Quiz:
        """Generate a new quiz"""
        request = QuizGenerationRequest(
            keyword=keyword,
            dataset_id=dataset_id,
            num_questions=num_questions,
            question_type=question_type,
            title=title
        )
        
        quiz = await self.generator.generate_quiz(request)
        
        # Store the quiz
        self.storage.save_quiz(quiz)
        
        return quiz
    
    async def generate_from_description(
        self,
        description: str,
        num_questions: int = 5,
        title: str = "Custom Quiz"
    ) -> Quiz:
        """Generate quiz from a text description"""
        return await self.generator.generate_from_description(
            description=description,
            num_questions=num_questions,
            title=title
        )
    
    # ==================== Session Management ====================
    
    async def start_session(
        self,
        user_id: str,
        quiz_id: str,
        mode: str = "web"
    ) -> Optional[QuizSession]:
        """Start a new quiz session"""
        # Get the quiz
        quiz_data = self.storage.get_quiz(quiz_id)
        
        if not quiz_data:
            return None
        
        # Reconstruct quiz object
        from .quiz_models import Question
        questions = []
        for q_data in quiz_data.get("questions", []):
            question = Question(
                id=q_data.get("id", ""),
                text=q_data.get("text", ""),
                options=q_data.get("options", [""] * 4),
                correct_index=0,  # Don't expose correct answers
                explanation="",  # Don't expose explanations
                difficulty=q_data.get("difficulty", "medium"),
                topic=q_data.get("topic", "")
            )
            questions.append(question)
        
        quiz = Quiz(
            id=quiz_data.get("id", ""),
            title=quiz_data.get("title", ""),
            description=quiz_data.get("description", ""),
            dataset_id=quiz_data.get("dataset_id"),
            questions=questions,
            time_limit=quiz_data.get("time_limit", 30),
            passing_score=quiz_data.get("passing_score", 0.6)
        )
        
        # Create session
        session = await self.logic.create_session(user_id, quiz, mode)
        
        return session
    
    async def submit_answer(
        self,
        session_id: str,
        question_index: int,
        selected_option: int
    ) -> Optional[Dict[str, Any]]:
        """Submit an answer"""
        result = await self.logic.submit_answer(
            session_id, question_index, selected_option
        )
        
        return result.to_dict() if result else None
    
    async def get_progress(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get quiz progress"""
        return await self.logic.get_progress(session_id)
    
    async def complete_quiz(self, session_id: str) -> Optional[QuizResult]:
        """Complete a quiz"""
        return await self.logic.complete_quiz(session_id)
    
    async def get_result(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get quiz result"""
        result = await self.logic.get_result(session_id)
        
        if result:
            return result.to_dict()
        
        return None
    
    # ==================== History ====================
    
    def get_user_history(self, user_id: str) -> Dict[str, Any]:
        """Get user's quiz history"""
        return self.storage.get_user_stats(user_id)
    
    def get_recent_history(
        self, 
        user_id: str, 
        limit: int = 10
    ) -> List[Dict[str, Any]]:
        """Get recent quiz history"""
        return self.storage.get_recent_history(user_id, limit)
    
    def clear_history(self, user_id: str) -> bool:
        """Clear user's quiz history"""
        return self.storage.clear_user_history(user_id)
    
    # ==================== Quiz Management ====================
    
    def get_quiz(self, quiz_id: str) -> Optional[Dict[str, Any]]:
        """Get quiz details"""
        return self.storage.get_quiz(quiz_id)
    
    def get_all_quizzes(self) -> List[Dict[str, Any]]:
        """Get all available quizzes"""
        return self.storage.get_all_quizzes()
    
    def get_quizzes_by_dataset(
        self, 
        dataset_id: str
    ) -> List[Dict[str, Any]]:
        """Get quizzes for a specific dataset"""
        return self.storage.get_quizzes_by_dataset(dataset_id)


# Global instance
quiz_manager = QuizManager()
