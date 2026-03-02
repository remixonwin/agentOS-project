"""
Quiz Logic Engine for AI Agent Quiz Generation Tool.

This module provides session management, answer validation, and scoring functionality.
"""

import asyncio
import uuid
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta

from .quiz_models import (
    Quiz, QuizSession, QuizResult, AnswerDetail, 
    UserQuizHistory, Question
)


class AnswerResult:
    """Result of submitting an answer"""
    def __init__(
        self,
        is_correct: bool,
        correct_option: int,
        explanation: str,
        score: float,
        quiz_complete: bool,
        total_questions: int,
        questions_answered: int
    ):
        self.is_correct = is_correct
        self.correct_option = correct_option
        self.explanation = explanation
        self.score = score
        self.quiz_complete = quiz_complete
        self.total_questions = total_questions
        self.questions_answered = questions_answered
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "is_correct": self.is_correct,
            "correct_option": self.correct_option,
            "explanation": self.explanation,
            "score": self.score,
            "quiz_complete": self.quiz_complete,
            "total_questions": self.total_questions,
            "questions_answered": self.questions_answered
        }


class QuizLogicEngine:
    """Manages quiz sessions and scoring"""
    
    def __init__(self):
        # In-memory storage for active sessions
        self._sessions: Dict[str, QuizSession] = {}
        # Session timeout (30 minutes)
        self._session_timeout = timedelta(minutes=30)
        # Callback for storing results
        self._history_store = None
    
    def set_history_store(self, history_store):
        """Set the history store callback"""
        self._history_store = history_store
    
    async def create_session(
        self,
        user_id: str,
        quiz: Quiz,
        mode: str = "web"
    ) -> QuizSession:
        """Create a new quiz session"""
        session = QuizSession(
            id=str(uuid.uuid4()),
            user_id=user_id,
            quiz=quiz,
            mode=mode,
            answers=[None] * quiz.total_questions,
            started_at=datetime.now()
        )
        
        self._sessions[session.id] = session
        return session
    
    async def get_session(self, session_id: str) -> Optional[QuizSession]:
        """Get a quiz session by ID"""
        # Handle potentially non-async get_session result to satisfy type checker
        session_res = self._sessions.get(session_id)
        if asyncio.iscoroutine(session_res): # This check is technically always false for dict.get()
            session = await session_res
        else:
            session = session_res
        
        if session:
            # Check for timeout
            if datetime.now() - session.last_activity > self._session_timeout:
                # Auto-complete the quiz
                await self._complete_session(session)
                return None
            
            return session
        
        return None
    
    async def submit_answer(
        self,
        session_id: str,
        question_index: int,
        selected_option: int
    ) -> AnswerResult:
        """
        Submit an answer for a question.
        
        Returns AnswerResult with feedback and progress.
        """
        # Handle potentially non-async get_session result to satisfy type checker
        session_res = self.get_session(session_id)
        if asyncio.iscoroutine(session_res):
            session = await session_res
        else:
            session = session_res
        
        if not session:
            return AnswerResult(
                is_correct=False,
                correct_option=-1,
                explanation="Session not found or expired",
                score=0.0,
                quiz_complete=False,
                total_questions=0,
                questions_answered=0
            )
        
        # Validate question index
        if question_index < 0 or question_index >= len(session.quiz.questions):
            return AnswerResult(
                is_correct=False,
                correct_option=-1,
                explanation="Invalid question index",
                score=session.score,
                quiz_complete=session.completed,
                total_questions=session.quiz.total_questions,
                questions_answered=sum(1 for a in session.answers if a is not None)
            )
        
        # Validate option
        if selected_option < 0 or selected_option > 3:
            return AnswerResult(
                is_correct=False,
                correct_option=-1,
                explanation="Invalid option selected",
                score=session.score,
                quiz_complete=session.completed,
                total_questions=session.quiz.total_questions,
                questions_answered=sum(1 for a in session.answers if a is not None)
            )
        
        # Get the question
        question = session.quiz.questions[question_index]
        
        # Check if already answered
        if session.answers[question_index] is not None:
            return AnswerResult(
                is_correct=False,
                correct_option=question.correct_index,
                explanation="Question already answered",
                score=session.score,
                quiz_complete=session.is_complete(),
                total_questions=session.quiz.total_questions,
                questions_answered=sum(1 for a in session.answers if a is not None)
            )
        
        # Submit the answer
        is_correct = question.is_correct(selected_option)
        
        if is_correct:
            session.score += 1
        
        # Cast to list for safe item assignment
        answers_list = list(session.answers)
        answers_list[question_index] = selected_option
        session.answers = answers_list
        session.last_activity = datetime.now()
        
        # Determine next question
        session.current_question_index = session.get_next_unanswered()
        
        # Check if quiz is complete
        quiz_complete = session.is_complete()
        
        if quiz_complete:
            await self._complete_session(session)
        
        return AnswerResult(
            is_correct=is_correct,
            correct_option=question.correct_index,
            explanation=question.explanation,
            score=session.score,
            quiz_complete=quiz_complete,
            total_questions=session.quiz.total_questions,
            questions_answered=sum(1 for a in session.answers if a is not None)
        )
    
    async def get_progress(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get current progress of a quiz session"""
        session_res = self.get_session(session_id)
        if asyncio.iscoroutine(session_res):
            session = await session_res
        else:
            session = session_res
        
        if not session:
            return None
        
        progress = session.get_progress()
        current_question = session.get_current_question()
        
        return {
            "session_id": session.id,
            "quiz_id": session.quiz.id,
            "progress": progress,
            "current_question": {
                "index": session.current_question_index,
                "text": current_question.text if current_question else None,
                "options": current_question.options if current_question else None
            } if current_question else None,
            "completed": session.completed
        }
    
    async def complete_quiz(self, session_id: str) -> Optional[QuizResult]:
        """Manually complete a quiz and get final results"""
        # Handle potentially non-async get_session result to satisfy type checker
        session_res = self.get_session(session_id)
        if asyncio.iscoroutine(session_res):
            session = await session_res
        else:
            session = session_res
        
        if not session:
            return None
        
        # Internal call, we know it's async in this class
        await self._complete_session(session)
        
        return await self.get_result(session_id)
    
    async def get_result(self, session_id: str) -> Optional[QuizResult]:
        """Get the final result of a completed quiz"""
        get_session_res = self.get_session(session_id)
        if asyncio.iscoroutine(get_session_res):
            session = await get_session_res
        else:
            session = get_session_res
        
        if not session or not session.completed:
            return None
        
        return self._build_result(session)
    
    async def _complete_session(self, session: QuizSession) -> None:
        """Complete a quiz session"""
        if session.completed:
            return
        
        session.completed = True
        
        # Store result in history if available
        if self._history_store:
            result = self._build_result(session)
            await self._history_store.save_result(result)
    
    def _build_result(self, session: QuizSession) -> QuizResult:
        """Build a QuizResult from a completed session"""
        # Calculate time taken
        time_taken = (datetime.now() - session.started_at).total_seconds()
        
        # Build answer details
        answer_details = []
        for i, question in enumerate(session.quiz.questions):
            selected = session.answers[i]
            
            answer_detail = AnswerDetail(
                question_id=question.id,
                question_text=question.text,
                options=question.options,
                selected_option=selected if selected is not None else -1,
                correct_option=question.correct_index,
                is_correct=question.is_correct(selected) if selected is not None else False,
                explanation=question.explanation
            )
            answer_details.append(answer_detail)
        
        # Calculate percentage
        total = session.quiz.total_questions
        correct = int(session.score)
        percentage = (correct / total * 100) if total > 0 else 0
        
        # Determine pass/fail
        passed = percentage >= (session.quiz.passing_score * 100)
        
        result = QuizResult(
            session_id=session.id,
            user_id=session.user_id,
            quiz_id=session.quiz.id,
            quiz_title=session.quiz.title,
            total_questions=total,
            correct_answers=correct,
            score_percentage=float(round(percentage, 1)),
            passed=passed,
            time_taken=float(round(time_taken, 1)),
            completed_at=datetime.now(),
            answer_details=answer_details
        )
        
        return result
    
    async def skip_question(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Skip the current question"""
        # Handle potentially non-async get_session result to satisfy type checker
        session_res = self.get_session(session_id)
        if asyncio.iscoroutine(session_res):
            session = await session_res
        else:
            session = session_res
        
        if not session:
            return None
        
        # Move to next question without answering
        session.current_question_index = session.get_next_unanswered()
        session.last_activity = datetime.now()
        
        return {
            "current_index": session.current_question_index,
            "questions_answered": sum(1 for a in session.answers if a is not None)
        }
    
    def cleanup_expired_sessions(self) -> int:
        """Clean up expired sessions"""
        now = datetime.now()
        expired_ids = []
        
        for session_id, session in self._sessions.items():
            if now - session.last_activity > self._session_timeout:
                expired_ids.append(session_id)
        
        for session_id in expired_ids:
            if session_id in self._sessions:
                self._sessions.pop(session_id, None)
        
        return len(expired_ids)


# Global instance
quiz_logic_engine = QuizLogicEngine()
