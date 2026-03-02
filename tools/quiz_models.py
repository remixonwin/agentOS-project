"""
Quiz Data Models for AI Agent Quiz Generation Tool.

This module provides Pydantic models for quiz-related data structures.
"""

from pydantic import BaseModel, Field # type: ignore
from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum
import uuid
import json


class QuestionDifficulty(str, Enum):
    """Question difficulty levels"""
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class Question(BaseModel):
    """Single quiz question with 4 options"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    text: str
    options: List[str] = Field(min_length=4, max_length=4)  # Exactly 4 options
    correct_index: int = Field(ge=0, le=3)  # 0-3
    explanation: str
    difficulty: QuestionDifficulty = QuestionDifficulty.MEDIUM
    topic: str = ""
    
    def is_correct(self, answer_index: int) -> bool:
        """Check if the given answer is correct"""
        return answer_index == self.correct_index
    
    def get_correct_answer(self) -> str:
        """Get the correct answer text"""
        return self.options[self.correct_index]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "id": self.id,
            "text": self.text,
            "options": self.options,
            "correct_index": self.correct_index,
            "explanation": self.explanation,
            "difficulty": self.difficulty.value,
            "topic": self.topic
        }


class Quiz(BaseModel):
    """Complete quiz containing multiple questions"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str
    description: str
    dataset_id: Optional[str] = None
    questions: List[Question] = Field(min_length=1)
    created_at: datetime = Field(default_factory=datetime.now)
    time_limit: Optional[int] = None  # seconds per question
    passing_score: float = Field(ge=0.0, le=1.0, default=0.6)  # 60%
    
    @property
    def total_questions(self) -> int:
        """Get total number of questions"""
        return len(self.questions)
    
    def get_question(self, index: int) -> Optional[Question]:
        """Get question by index"""
        if 0 <= index < len(self.questions):
            return self.questions[index]
        return None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for JSON serialization"""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "dataset_id": self.dataset_id,
            "questions": [q.to_dict() for q in self.questions],
            "created_at": self.created_at.isoformat(),
            "time_limit": self.time_limit,
            "passing_score": self.passing_score,
            "total_questions": self.total_questions
        }
    
    def to_dict_hide_answers(self) -> Dict[str, Any]:
        """Convert to dictionary without correct answers (for display)"""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "dataset_id": self.dataset_id,
            "questions": [
                {
                    "id": q.id,
                    "text": q.text,
                    "options": q.options,
                    "difficulty": q.difficulty.value,
                    "topic": q.topic
                }
                for q in self.questions
            ],
            "created_at": self.created_at.isoformat(),
            "time_limit": self.time_limit,
            "passing_score": self.passing_score,
            "total_questions": self.total_questions
        }


class QuizSession(BaseModel):
    """Active quiz session tracking user progress"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    quiz: Quiz
    mode: str = "web"  # telegram, web
    started_at: datetime = Field(default_factory=datetime.now)
    answers: List[Optional[int]] = Field(default_factory=list)
    score: float = 0.0
    completed: bool = False
    last_activity: datetime = Field(default_factory=datetime.now)
    current_question_index: int = 0
    
    def __init__(self, **data):
        """Initialize session with empty answers list matching quiz questions"""
        super().__init__(**data)
        if not self.answers:
            self.answers = [None for _ in range(self.quiz.total_questions)] # type: ignore
    
    def submit_answer(self, question_index: int, selected_option: int) -> bool:
        """Submit an answer for a specific question"""
        if question_index < 0 or question_index >= len(self.questions):
            return False
        
        self.answers[question_index] = selected_option
        self.last_activity = datetime.now()
        
        # Update score
        question = self.quiz.questions[question_index]
        if question.is_correct(selected_option):
            self.score += 1
        
        return True
    
    @property
    def questions(self) -> List[Question]:
        """Get questions from the quiz"""
        return self.quiz.questions
    
    def get_current_question(self) -> Optional[Question]:
        """Get the current question"""
        return self.quiz.get_question(self.current_question_index)
    
    def get_next_unanswered(self) -> int:
        """Get the next unanswered question index"""
        for i, answer in enumerate(self.answers):
            if answer is None:
                return i
        return len(self.answers)
    
    def is_complete(self) -> bool:
        """Check if all questions are answered"""
        return None not in self.answers
    
    def get_progress(self) -> Dict[str, Any]:
        """Get current progress"""
        answered = sum(1 for a in self.answers if a is not None)
        return {
            "total": self.quiz.total_questions,
            "answered": answered,
            "current": self.current_question_index,
            "percentage": (answered / self.quiz.total_questions) * 100 if self.quiz.total_questions > 0 else 0
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "user_id": self.user_id,
            "quiz_id": self.quiz.id,
            "mode": self.mode,
            "started_at": self.started_at.isoformat(),
            "answers": self.answers,
            "current_question_index": self.current_question_index,
            "score": self.score,
            "completed": self.completed,
            "progress": self.get_progress()
        }


class AnswerDetail(BaseModel):
    """Detailed information about a single answer"""
    question_id: str
    question_text: str
    options: List[str]
    selected_option: int
    correct_option: int
    is_correct: bool
    explanation: str


class QuizResult(BaseModel):
    """Final quiz result after completion"""
    session_id: str
    user_id: str
    quiz_id: str
    quiz_title: str
    total_questions: int
    correct_answers: int
    score_percentage: float
    passed: bool
    time_taken: float  # seconds
    completed_at: datetime = Field(default_factory=datetime.now)
    answer_details: List[AnswerDetail]
    
    @property
    def incorrect_answers(self) -> int:
        """Get number of incorrect answers"""
        return self.total_questions - self.correct_answers
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return {
            "session_id": self.session_id,
            "user_id": self.user_id,
            "quiz_id": self.quiz_id,
            "quiz_title": self.quiz_title,
            "total_questions": self.total_questions,
            "correct_answers": self.correct_answers,
            "score_percentage": self.score_percentage,
            "passed": self.passed,
            "time_taken": self.time_taken,
            "completed_at": self.completed_at.isoformat(),
            "answer_details": [
                {
                    "question_id": ad.question_id,
                    "question_text": ad.question_text,
                    "options": ad.options,
                    "selected_option": ad.selected_option,
                    "correct_option": ad.correct_option,
                    "is_correct": ad.is_correct,
                    "explanation": ad.explanation
                }
                for ad in self.answer_details
            ]
        }


class QuizHistoryEntry(BaseModel):
    """Single entry in quiz history"""
    quiz_id: str
    quiz_title: str
    dataset_id: Optional[str]
    score_percentage: float
    passed: bool
    completed_at: datetime
    time_taken: float
    total_questions: int
    correct_answers: int
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "quiz_id": self.quiz_id,
            "quiz_title": self.quiz_title,
            "dataset_id": self.dataset_id,
            "score_percentage": self.score_percentage,
            "passed": self.passed,
            "completed_at": self.completed_at.isoformat(),
            "time_taken": self.time_taken,
            "total_questions": self.total_questions,
            "correct_answers": self.correct_answers
        }


class UserQuizHistory(BaseModel):
    """User's complete quiz history and statistics"""
    user_id: str
    total_quizzes_taken: int = 0
    total_correct: int = 0
    total_questions: int = 0
    average_score: float = 0.0
    best_score: float = 0.0
    history: List[QuizHistoryEntry] = Field(default_factory=list)
    
    def add_result(self, result: QuizResult):
        """Add a quiz result to history"""
        # Initialize the entry with explicit attribute assignment if necessary
        entry = QuizHistoryEntry( # type: ignore
            quiz_id=result.quiz_id, # type: ignore
            quiz_title=result.quiz_title, # type: ignore
            dataset_id=None, # type: ignore
            score_percentage=float(result.score_percentage), # type: ignore
            passed=bool(result.passed), # type: ignore
            completed_at=result.completed_at, # type: ignore
            time_taken=float(result.time_taken), # type: ignore
            total_questions=int(result.total_questions), # type: ignore
            correct_answers=int(result.correct_answers) # type: ignore
        ) # type: ignore
        self.history.append(entry)
        
        # Update statistics
        self.total_quizzes_taken += 1
        self.total_correct += result.correct_answers
        self.total_questions += result.total_questions
        
        # Calculate averages
        if self.total_questions > 0:
            self.average_score = (self.total_correct / self.total_questions) * 100
        
        # Update best score
        if result.score_percentage > self.best_score:
            self.best_score = result.score_percentage
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "user_id": self.user_id,
            "total_quizzes_taken": self.total_quizzes_taken,
            "total_correct": self.total_correct,
            "total_questions": self.total_questions,
            "average_score": float(round(float(self.average_score), 2)) if self.average_score else 0.0, # type: ignore
            "best_score": float(round(float(self.best_score), 2)) if self.best_score else 0.0, # type: ignore
            "history": [h.to_dict() for h in self.history]
        }


class QuizGenerationRequest(BaseModel):
    """Request model for quiz generation"""
    keyword: str = ""
    dataset_id: Optional[str] = None
    num_questions: int = Field(ge=1, le=20, default=5)
    question_type: str = "metadata"  # metadata, content, mixed
    difficulty: QuestionDifficulty = QuestionDifficulty.MEDIUM
    title: Optional[str] = None


class QuizSessionStartRequest(BaseModel):
    """Request model for starting a quiz session"""
    quiz_id: str
    user_id: str
    mode: str = "web"


class AnswerSubmission(BaseModel):
    """Request model for submitting an answer"""
    session_id: str
    question_index: int
    selected_option: int
