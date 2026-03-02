# AI Agent Quiz Generation Tool - Architecture Document

## Table of Contents
1. [Executive Summary](#executive-summary)
2. [System Overview](#system-overview)
3. [Component Breakdown](#component-breakdown)
4. [Data Models](#data-models)
5. [API Endpoints](#api-endpoints)
6. [Integration Points](#integration-points)
7. [User Flows](#user-flows)
8. [Telegram Bot Integration](#telegram-bot-integration)
9. [Web App Interface](#web-app-interface)
10. [Implementation Roadmap](#implementation-roadmap)

---

## Executive Summary

The **AI Agent Quiz Generation Tool** is a comprehensive system designed to create interactive multiple-choice quizzes from HuggingFace dataset content. The system extracts relevant information from datasets (metadata, descriptions, or actual content) and generates well-structured MCQ quizzes with correct answers, explanations, and scoring capabilities.

### Key Objectives
- Generate MCQ quizzes from dataset content automatically
- Support both Telegram Bot and Web App interfaces
- Provide instant feedback with explanations
- Track quiz history and user scores
- Integrate seamlessly with existing HuggingFaceDatasetTool and DatasetAnalyzer

---

## System Overview

```mermaid
graph TB
    subgraph "Client Layer"
        TB[Telegram Bot]
        WA[Web App]
        TA[Telegram API]
    end
    
    subgraph "Application Layer"
        QG[Quiz Generator]
        QL[Quiz Logic Engine]
        SS[Score System]
        QM[Quiz Manager]
    end
    
    subgraph "Data Layer"
        QH[Quiz History Store]
        QT[Quiz Template Store]
        MC[Memory Cache]
    end
    
    subgraph "Integration Layer"
        HF[HuggingFace Tools]
        DA[Dataset Analyzer]
        LLM[LLM Service]
    end
    
    TB --> QG
    WA --> QG
    QG --> HF
    QG --> DA
    QG --> LLM
    QL --> SS
    QL --> QH
    QM --> QT
    QG --> QM
```

---

## Component Breakdown

### 1. QuizGenerator (`tools/quiz_generator.py`)

The core component responsible for extracting content from datasets and generating quiz questions.

**Responsibilities:**
- Extract content from HuggingFace datasets (metadata, descriptions, or actual samples)
- Generate MCQ questions using LLM or template-based approaches
- Create 4 options per question with one correct answer
- Generate explanations for each question
- Validate generated quizzes for quality and correctness

**Key Methods:**
```python
class QuizGenerator:
    async def generate_quiz_from_dataset(
        dataset_id: str,
        num_questions: int = 5,
        question_type: str = "metadata"  # metadata, content, mixed
    ) -> Quiz:
        """Generate a quiz from dataset content"""
    
    async def generate_from_description(
        description: str,
        num_questions: int = 5
    ) -> Quiz:
        """Generate quiz from dataset description"""
    
    async def generate_from_samples(
        dataset_id: str,
        num_questions: int = 5,
        sample_size: int = 100
    ) -> Quiz:
        """Generate quiz from actual dataset samples"""
```

### 2. QuizLogicEngine (`tools/quiz_logic.py`)

Handles quiz session management, answer validation, and scoring.

**Responsibilities:**
- Manage active quiz sessions
- Validate user answers
- Calculate scores in real-time
- Provide immediate feedback
- Handle quiz timeouts and interruptions

**Key Methods:**
```python
class QuizLogicEngine:
    async def start_quiz_session(
        user_id: str,
        quiz: Quiz,
        mode: str = "telegram"  # telegram, web
    ) -> QuizSession:
        """Start a new quiz session"""
    
    async def submit_answer(
        session_id: str,
        question_index: int,
        selected_option: int
    ) -> AnswerResult:
        """Submit an answer and get immediate feedback"""
    
    async def complete_quiz(session_id: str) -> QuizResult:
        """Complete quiz and generate final results"""
    
    async def get_quiz_progress(session_id: str) -> QuizProgress:
        """Get current quiz progress"""
```

### 3. QuizHistoryStore (`tools/quiz_storage.py`)

Persistent storage for quiz history and user performance data.

**Responsibilities:**
- Store completed quiz results
- Track user performance over time
- Provide analytics and statistics
- Manage data retention policies

**Data Storage:**
- File-based storage in `memory_storage/quiz_history.json`
- Structure: User-based organization with quiz history

### 4. QuizManager (`tools/quiz_manager.py`)

High-level coordinator for quiz operations.

**Responsibilities:**
- Coordinate between QuizGenerator and QuizLogicEngine
- Manage quiz templates
- Handle quiz customization options
- Provide unified API for quiz operations

---

## Data Models

### Quiz

```python
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class Question(BaseModel):
    """Single quiz question"""
    id: str
    text: str
    options: List[str]  # 4 options
    correct_index: int  # 0-3
    explanation: str
    difficulty: str = "medium"  # easy, medium, hard
    topic: str = ""

class Quiz(BaseModel):
    """Complete quiz"""
    id: str
    title: str
    description: str
    dataset_id: Optional[str] = None
    questions: List[Question]
    created_at: datetime
    time_limit: Optional[int] = None  # seconds per question
    passing_score: float = 0.6  # 60%
    
    @property
    def total_questions(self) -> int:
        return len(self.questions)
```

### QuizSession

```python
class QuizSession(BaseModel):
    """Active quiz session"""
    id: str
    user_id: str
    quiz: Quiz
    mode: str  # telegram, web
    started_at: datetime
    answers: List[Optional[int]] = []
    score: float = 0.0
    completed: bool = False
    
    def get_current_question_index(self) -> int:
        """Get current question index"""
        for i, answer in enumerate(self.answers):
            if answer is None:
                return i
        return len(self.answers)
```

### QuizResult

```python
class QuizResult(BaseModel):
    """Final quiz result"""
    session_id: str
    user_id: str
    quiz_id: str
    total_questions: int
    correct_answers: int
    score_percentage: float
    passed: bool
    time_taken: float  # seconds
    completed_at: datetime
    answer_details: List[AnswerDetail]

class AnswerDetail(BaseModel):
    """Individual answer detail"""
    question_id: str
    question_text: str
    selected_option: int
    correct_option: int
    is_correct: bool
    explanation: str
```

### QuizHistory

```python
class QuizHistoryEntry(BaseModel):
    """Single history entry"""
    quiz_id: str
    quiz_title: str
    dataset_id: Optional[str]
    score_percentage: float
    passed: bool
    completed_at: datetime
    time_taken: float

class UserQuizHistory(BaseModel):
    """User's quiz history"""
    user_id: str
    total_quizzes_taken: int
    total_correct: int
    total_questions: int
    average_score: float
    best_score: float
    history: List[QuizHistoryEntry]
```

---

## API Endpoints

### Quiz Generation Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/quiz/generate` | POST | Generate a new quiz from dataset |
| `/api/quiz/generate/from-description` | POST | Generate quiz from description text |
| `/api/quiz/templates` | GET | Get available quiz templates |
| `/api/quiz/{quiz_id}` | GET | Get quiz details |

### Quiz Session Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/quiz/session/start` | POST | Start a new quiz session |
| `/api/quiz/session/{session_id}/answer` | POST | Submit an answer |
| `/api/quiz/session/{session_id}/progress` | GET | Get quiz progress |
| `/api/quiz/session/{session_id}/complete` | POST | Complete the quiz |
| `/api/quiz/session/{session_id}` | GET | Get session details |

### Quiz History Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/quiz/history` | GET | Get user's quiz history |
| `/api/quiz/history/{quiz_id}` | GET | Get specific quiz attempt |
| `/api/quiz/stats` | GET | Get user's quiz statistics |
| `/api/quiz/history/clear` | DELETE | Clear quiz history |

### Web App Specific Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/quiz` | GET | Quiz browser page |
| `/quiz/take/{quiz_id}` | GET | Quiz taking interface |
| `/quiz/results/{session_id}` | GET | Quiz results page |

---

## Integration Points

### 1. HuggingFaceDatasetTool Integration

```python
# Integration in QuizGenerator
from tools.huggingface_tools import HuggingFaceDatasetTool

class QuizGenerator:
    def __init__(self):
        self.hf_tool = HuggingFaceDatasetTool()
    
    async def generate_from_dataset(self, dataset_id: str, ...):
        # Get dataset info and descriptions
        dataset_info = await self.hf_tool.get_dataset_info(dataset_id)
        
        # Optionally load actual dataset samples
        if load_samples:
            dataset = load_dataset(dataset_id)
            samples = dataset['train'][:sample_size]
        
        # Use content for quiz generation
        content = self._extract_relevant_content(dataset_info, samples)
        quiz = await self._generate_questions(content, num_questions)
        return quiz
```

### 2. DatasetAnalyzer Integration

```python
# Integration for quality assessment
from tools.dataset_analyzer import DatasetAnalyzer

class QuizGenerator:
    def __init__(self):
        self.analyzer = DatasetAnalyzer()
    
    async def generate_from_dataset(self, dataset_id: str, ...):
        # Analyze dataset to understand its topic/domain
        analysis = await self.analyzer.analyze_dataset_quality(dataset_id)
        
        # Use analysis to generate relevant questions
        # e.g., generate questions about the dataset's domain
```

### 3. LLM Integration

```python
# Using the existing agent/LLM for question generation
from agent import ai_agent

class QuizGenerator:
    async def _generate_questions_llm(self, content: str, num: int) -> List[Question]:
        prompt = f"""Generate {num} multiple choice questions about the following content.
        
Content:
{content}

For each question:
1. Provide a clear question
2. Provide 4 options (A, B, C, D)
3. Identify the correct answer
4. Provide an explanation

Format as JSON array."""
        
        result = await ai_agent.run(prompt)
        questions = self._parse_llm_response(result.output)
        return questions
```

### 4. Memory System Integration

```python
# Using existing memory system for quiz history
from memory import memory_tool

class QuizHistoryStore:
    def __init__(self):
        self.storage_path = Path("./memory_storage")
        self.history_file = self.storage_path / "quiz_history.json"
    
    def save_result(self, result: QuizResult):
        # Integrate with existing memory system
        memory_tool.store_user_info(f"quiz_{result.session_id}", result.json())
```

---

## User Flows

### Flow 1: Generate and Take Quiz via Telegram

```mermaid
sequenceDiagram
    participant User
    participant TB as Telegram Bot
    participant QG as Quiz Generator
    participant HF as HuggingFace Tools
    participant LLM as LLM Service
    participant QM as Quiz Manager

    User->>TB: /quiz generate sentiment
    TB->>QG: Generate quiz for "sentiment"
    QG->>HF: Get dataset info
    HF-->>QG: Dataset metadata
    QG->>LLM: Generate questions
    LLM-->>QG: Questions with answers
    QG->>QM: Save quiz
    QM-->>TB: Quiz created
    TB-->>User: Here's your quiz (5 questions)
    
    User->>TB: Answer Q1 (option B)
    TB->>QM: Submit answer
    QM-->>TB: Correct! Explanation...
    TB-->>User: ✓ Correct! Explanation...
    
    User->>TB: /quiz complete
    TB->>QM: Complete quiz
    QM-->>TB: Results
    TB-->>User: Quiz Complete! Score: 4/5 (80%)
```

### Flow 2: Generate and Take Quiz via Web App

```mermaid
sequenceDiagram
    participant User
    participant WA as Web App
    participant API as REST API
    participant QG as Quiz Generator
    participant QM as Quiz Manager
    participant SS as Score System

    User->>WA: Visit /quiz
    WA-->>User: Quiz browser page
    
    User->>WA: Select dataset "squad"
    WA->>API: POST /api/quiz/generate
    API->>QG: Generate quiz
    QG->>API: Quiz created
    API-->>WA: Quiz details
    WA-->>User: Quiz ready page
    
    User->>WA: Start Quiz
    WA->>API: POST /api/quiz/session/start
    API->>QM: Create session
    QM-->>WA: Session ID
    WA-->>User: Question 1 displayed
    
    User->>WA: Select Option B
    WA->>API: POST /api/quiz/session/{id}/answer
    API->>SS: Validate answer
    SS-->>API: Correct
    API-->>WA: Answer result
    WA-->>User: Show feedback, next question
    
    User->>WA: Complete quiz
    WA->>API: POST /api/quiz/session/{id}/complete
    API->>SS: Calculate final score
    SS-->>WA: Quiz result
    WA-->>User: Results page with explanation
```

### Flow 3: View Quiz History

```mermaid
sequenceDiagram
    participant User
    participant WA as Web App / TB
    participant API as REST API
    participant HS as History Store

    User->>WA: /quiz history
    WA->>API: GET /api/quiz/history
    API->>HS: Get user history
    HS-->>API: History data
    API-->>WA: History with stats
    WA-->>User: Display history and statistics
```

---

## Telegram Bot Integration

### Command Handlers

```python
# New commands to add to main.py

async def quiz_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /quiz command"""
    args = context.args
    if not args:
        await show_quiz_help(update)
        return
    
    subcommand = args[0]
    if subcommand == "generate":
        keyword = " ".join(args[1:])
        await generate_quiz(update, keyword)
    elif subcommand == "history":
        await show_quiz_history(update)
    elif subcommand == "stats":
        await show_quiz_stats(update)
    else:
        await show_quiz_help(update)

async def generate_quiz(update: Update, keyword: str):
    """Generate and send quiz"""
    # 1. Generate quiz
    quiz_gen = QuizGenerator()
    quiz = await quiz_gen.generate_from_keyword(keyword, num_questions=5)
    
    # 2. Store quiz for session
    quiz_manager = QuizManager()
    session = await quiz_manager.create_session(update.effective_user.id, quiz, "telegram")
    
    # 3. Send first question
    await send_question(update, session, 0)

async def handle_quiz_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle quiz answer submission"""
    # Parse answer (1-4 or A-D)
    answer = update.message.text
    # Process answer and send feedback
```

### Telegram Quiz Poll Integration

```python
# Using Telegram's native poll functionality

async def send_poll_question(update: Update, question: Question):
    """Send question as Telegram quiz poll"""
    await update.message.reply_poll(
        question=question.text,
        options=question.options,
        type="quiz",
        correct_option_id=question.correct_index,
        explanation=question.explanation,
        is_anonymous=False
    )
```

---

## Web App Interface

### Pages Structure

```
/quiz                 - Quiz browser (search, browse, create)
/quiz/take/{id}       - Quiz taking interface
/quiz/results/{id}   - Results and explanations
/quiz/history         - Quiz history and statistics
```

### Quiz Taking Interface Components

```javascript
// Frontend components (React-like structure)
const QuizTaker = () => {
  const [currentQuestion, setCurrentQuestion] = useState(0);
  const [selectedAnswer, setSelectedAnswer] = useState(null);
  const [showFeedback, setShowFeedback] = useState(false);
  const [answers, setAnswers] = useState([]);
  
  return (
    <div class="quiz-container">
      <ProgressBar progress={(currentQuestion / total) * 100} />
      <QuestionCard 
        question={questions[currentQuestion]}
        selected={selectedAnswer}
        onSelect={setSelectedAnswer}
      />
      <FeedbackPanel 
        visible={showFeedback}
        correct={isCorrect}
        explanation={explanation}
      />
      <NavigationButtons 
        onNext={handleNext}
        onPrevious={handlePrevious}
      />
    </div>
  );
};
```

### Results Display

```javascript
const QuizResults = ({ results }) => {
  return (
    <div class="results-container">
      <ScoreCircle score={results.scorePercentage} />
      <ResultMessage passed={results.passed} />
      <AnswerReview 
        answers={results.answerDetails}
        showExplanations={true}
      />
      <ActionButtons 
        onRetry={() => window.location.reload()}
        onReview={scrollToReview}
        onShare={shareResults}
      />
    </div>
  );
};
```

---

## Implementation Roadmap

### Phase 1: Core Infrastructure
- [ ] Create quiz data models (Quiz, Question, QuizSession)
- [ ] Implement QuizGenerator class with LLM integration
- [ ] Create QuizStorage for persistent history
- [ ] Set up basic API endpoints

### Phase 2: Quiz Logic Engine
- [ ] Implement QuizLogicEngine for session management
- [ ] Add answer validation and scoring
- [ ] Create feedback system
- [ ] Implement time limits and timeout handling

### Phase 3: Telegram Integration
- [ ] Add quiz commands to Telegram bot
- [ ] Implement inline quiz mode
- [ ] Add quiz poll support
- [ ] Handle quiz callbacks

### Phase 4: Web App Integration
- [ ] Create quiz pages in web app
- [ ] Implement quiz taking interface
- [ ] Add results and feedback display
- [ ] Implement quiz history page

### Phase 5: Enhancements
- [ ] Add quiz templates
- [ ] Implement difficulty levels
- [ ] Add quiz sharing features
- [ ] Create analytics dashboard

---

## Configuration

### Environment Variables

```bash
# Quiz Settings
QUIZ_DEFAULT_QUESTIONS=5
QUIZ_TIME_LIMIT=30
QUIZ_PASSING_SCORE=60
QUIZ_MAX_OPTIONS=4

# Storage
QUIZ_HISTORY_PATH="./memory_storage/quiz_history.json"
QUIZ_CACHE_DIR="./cache/quizzes"

# LLM Settings
QUIZ_LLM_MODEL="gpt-4o-mini"
QUIZ_QUESTION_DIFFICULTY="medium"
```

---

## Error Handling

### Quiz Generation Errors
- Dataset not found → Show error with suggestions
- LLM generation fails → Fall back to template-based generation
- Invalid content → Skip and generate alternative question

### Quiz Session Errors
- Session timeout → Auto-submit current answer
- Invalid answer format → Prompt for valid answer
- Network issues → Save progress and allow resume

---

## Security Considerations

1. **Input Validation**: Sanitize all user inputs
2. **Rate Limiting**: Prevent quiz spam
3. **Data Privacy**: Protect user quiz history
4. **Content Filtering**: Validate generated questions

---

## Appendix: File Structure

```
tools/
├── quiz_generator.py      # Quiz generation logic
├── quiz_logic.py          # Session and scoring logic
├── quiz_storage.py        # Persistent storage
├── quiz_manager.py        # High-level coordinator
└── __init__.py

web_app/
├── main.py                # API endpoints (additions)
├── templates/
│   ├── quiz.html          # Quiz browser
│   ├── quiz_take.html     # Quiz taking
│   └── quiz_results.html  # Results page
└── static/
    ├── css/
    │   └── quiz.css       # Quiz styles
    └── js/
        └── quiz.js        # Quiz interactions

memory_storage/
└── quiz_history.json      # Quiz history data

plans/
└── quiz_architecture.md   # This document
```

---

*Document Version: 1.0*
*Last Updated: 2026-03-02*
