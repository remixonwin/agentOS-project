"""
Quiz Generator for AI Agent Quiz Generation Tool.

This module provides the core quiz generation functionality by extracting 
content from HuggingFace datasets and generating MCQ questions using LLM.
"""

import asyncio
import json
import re
import uuid
from typing import List, Optional, Dict, Any
from datetime import datetime
from pathlib import Path
import hashlib

from .quiz_models import ( # type: ignore
    Quiz, Question, QuizGenerationRequest, 
    QuestionDifficulty
)
from .huggingface_tools import HuggingFaceDatasetTool # type: ignore


class QuizGenerator:
    """Generate MCQ quizzes from dataset content"""
    
    def __init__(self, cache_dir: str = "./cache/quizzes"):
        self.name = "quiz_generator"
        self.description = "Generate MCQ quizzes from dataset content"
        self.cache_dir = Path(cache_dir)
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.hf_tool = HuggingFaceDatasetTool(cache_dir="./cache/datasets")
        
        # Quiz generation settings
        self.default_num_questions = 5
        self.default_difficulty = QuestionDifficulty.MEDIUM
        
        # System prompt for LLM question generation
        self.llm_system_prompt = """You are an expert quiz generator. Your task is to create high-quality 
multiple choice questions based on the provided content. 

Requirements:
1. Each question must have exactly 4 options (A, B, C, D)
2. One option must be clearly correct
3. Other options should be plausible distractors
4. Provide a clear explanation for the correct answer
5. Questions should test understanding, not just recall
6. Format your response as valid JSON array of question objects

Output format:
```json
[
  {
    "question": "Question text here?",
    "options": ["Option A", "Option B", "Option C", "Option D"],
    "correct_index": 0,
    "explanation": "Explanation of why this is correct",
    "difficulty": "medium",
    "topic": "topic name"
  }
]
```"""
    
    def _get_cache_key(self, content: str, num_questions: int) -> str:
        """Generate cache key for quiz generation"""
        # Ensure content is treated as a string for slicing
        content_str = str(content)
        cache_data = f"{content_str[:500]}:{num_questions}" # type: ignore
        return hashlib.md5(cache_data.encode()).hexdigest()
    
    def _get_cached_quiz(self, cache_key: str) -> Optional[Quiz]:
        """Get cached quiz if available"""
        cache_file = self.cache_dir / f"quiz_{cache_key}.json"
        if cache_file.exists():
            try:
                with open(cache_file, 'r') as f:
                    data = json.load(f)
                    return Quiz(**data)
            except Exception:
                pass
        return None
    
    def _cache_quiz(self, cache_key: str, quiz: Quiz) -> None:
        """Cache the generated quiz"""
        cache_file = self.cache_dir / f"quiz_{cache_key}.json"
        try:
            with open(cache_file, 'w') as f:
                json.dump(quiz.to_dict(), f, indent=2)
        except Exception:
            pass
    
    async def generate_quiz(
        self,
        request: QuizGenerationRequest
    ) -> Quiz:
        """
        Generate a quiz based on the request.
        
        Args:
            request: QuizGenerationRequest with generation parameters
            
        Returns:
            Generated Quiz object
        """
        # Check cache first
        cache_key = self._get_cache_key(
            request.keyword or request.dataset_id or "",
            request.num_questions
        )
        cached_quiz = self._get_cached_quiz(cache_key)
        if cached_quiz:
            return cached_quiz
        
        # Generate content from source
        content = await self._extract_content(request)
        
        # Generate questions using LLM
        questions = await self._generate_questions(
            content, 
            request.num_questions,
            request.difficulty
        )
        
        # Create quiz object
        title = request.title or f"Quiz: {request.keyword or request.dataset_id or 'General Knowledge'}"
        quiz = Quiz(
            title=title,
            description=f"A {request.num_questions}-question quiz about {request.keyword or request.dataset_id or 'the given topic'}",
            dataset_id=request.dataset_id,
            questions=questions,
            time_limit=30,  # 30 seconds per question
            passing_score=0.6
        )
        
        # Cache the quiz
        self._cache_quiz(cache_key, quiz)
        
        return quiz
    
    async def _extract_content(self, request: QuizGenerationRequest) -> str:
        """Extract content from the specified source"""
        content_parts = []
        
        # Get content from dataset if specified
        if request.dataset_id:
            dataset_content = await self._get_dataset_content(
                request.dataset_id, 
                request.question_type
            )
            content_parts.append(dataset_content)
        
        # Add keyword-based context if provided
        if request.keyword:
            content_parts.append(f"Topic: {request.keyword}")
        
        return "\n\n".join(content_parts)
    
    async def _get_dataset_content(
        self, 
        dataset_id: str, 
        question_type: str
    ) -> str:
        """Get content from a HuggingFace dataset"""
        try:
            # Get dataset info/metadata
            dataset_info = await self.hf_tool.get_dataset_info(dataset_id)
            
            if question_type == "metadata" or question_type == "mixed":
                # Use metadata/description for questions
                return self._extract_metadata_content(dataset_info)
            
            # For content type, we'd load actual dataset samples
            # This is more complex and would require the datasets library
            return self._extract_metadata_content(dataset_info)
            
        except Exception as e:
            return f"Error loading dataset: {str(e)}"
    
    def _extract_metadata_content(self, dataset_info: str) -> str:
        """Extract useful content from dataset info"""
        # The dataset_info is a formatted string, extract key parts
        content_lines = []
        
        # Extract description
        desc_match = re.search(r'\*\*Description:\*\*\s*(.+?)(?=\n\n|\n\*\*|$)', dataset_info, re.DOTALL)
        if desc_match:
            content_lines.append(desc_match.group(1).strip())
        
        # Extract author
        author_match = re.search(r'\*\*Author:\*\*\s*(.+)', dataset_info)
        if author_match:
            content_lines.append(f"Author: {author_match.group(1).strip()}")
        
        # Extract tasks
        tasks_match = re.search(r'\*\*Tasks:\*\*\s*(.+)', dataset_info)
        if tasks_match:
            content_lines.append(f"Tasks: {tasks_match.group(1).strip()}")
        
        # Extract languages
        lang_match = re.search(r'\*\*Languages:\*\*\s*(.+)', dataset_info)
        if lang_match:
            content_lines.append(f"Languages: {lang_match.group(1).strip()}")
        
        # Extract license
        license_match = re.search(r'\*\*License:\*\*\s*(.+)', dataset_info)
        if license_match:
            content_lines.append(f"License: {license_match.group(1).strip()}")
        
        return "\n".join(content_lines)
    
    async def _generate_questions(
        self,
        content: str,
        num_questions: int,
        difficulty: QuestionDifficulty
    ) -> List[Question]:
        """
        Generate questions using LLM or fallback to template-based generation.
        """
        # Try LLM-based generation first
        try:
            questions = await self._generate_with_llm(
                content, 
                num_questions,
                difficulty
            )
            if questions:
                return questions
        except Exception:
            pass
        
        # Fallback to template-based generation
        return self._generate_template_questions(
            content,
            num_questions,
            difficulty
        )
    
    async def _generate_with_llm(
        self,
        content: str,
        num_questions: int,
        difficulty: QuestionDifficulty
    ) -> List[Question]:
        """Generate questions using the LLM agent"""
        # Import here to avoid circular imports
        try:
            from agent import ai_agent # type: ignore
        except ImportError:
            import sys
            import os
            sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
            from agent import ai_agent # type: ignore
        
        # Ensure content is treated as string for slicing
        content_str = str(content)
        prompt = f"""{self.llm_system_prompt}

Content to generate questions from:
{content_str[:2000]} # type: ignore

Generate exactly {num_questions} questions at {difficulty.value} difficulty level.
Respond only with the JSON array, no other text."""
        
        # Run LLM
        result = await ai_agent.run(prompt)
        
        # Parse response
        questions = self._parse_llm_response(result.output, content)
        
        return questions
    
    def _parse_llm_response(
        self, 
        response: str, 
        context: str
    ) -> List[Question]:
        """Parse LLM response into Question objects"""
        questions = []
        
        # Try to extract JSON from response
        json_match = re.search(r'\[.*\]', response, re.DOTALL)
        if json_match:
            try:
                data = json.loads(json_match.group(0))
                for item in data:
                    question = Question(
                        id=str(uuid.uuid4()),
                        text=item.get("question", ""),
                        options=item.get("options", [""] * 4)[:4],
                        correct_index=item.get("correct_index", 0),
                        explanation=item.get("explanation", "No explanation provided"),
                        difficulty=QuestionDifficulty(item.get("difficulty", "medium")),
                        topic=item.get("topic", "")
                    )
                    # Validate question
                    if len(question.options) == 4 and question.text:
                        questions.append(question)
            except json.JSONDecodeError:
                pass
        
        return questions
    
    def _generate_template_questions(
        self,
        content: str,
        num_questions: int,
        difficulty: QuestionDifficulty
    ) -> List[Question]:
        """Generate questions using templates when LLM is unavailable"""
        questions = []
        
        # Extract key information from content for template-based generation
        topic = self._extract_topic(content)
        
        # Template questions based on common dataset patterns
        templates = self._get_question_templates(topic, content)
        
        # Ensure templates is a list we can slice safely
        template_list = list(templates)
        for i, template in enumerate(template_list[:num_questions]): # type: ignore
            question = Question(
                id=str(uuid.uuid4()),
                text=template["question"],
                options=template["options"],
                correct_index=template["correct_index"],
                explanation=template["explanation"],
                difficulty=difficulty,
                topic=topic
            )
            questions.append(question)
        
        return questions
    
    def _extract_topic(self, content: str) -> str:
        """Extract main topic from content"""
        # Try to find topic from content
        lines = str(content).split('\n')
        # Slice lines carefully
        header_lines = list(lines[:5]) # type: ignore
        for line in header_lines:
            if 'Topic:' in line:
                return line.replace('Topic:', '').strip()
        
        # Default topic
        return "General Knowledge"
    
    def _get_question_templates(
        self, 
        topic: str, 
        content: str
    ) -> List[Dict]:
        """Get template questions based on content"""
        # Generate contextual templates based on available content
        templates = []
        
        # Basic understanding questions
        templates.extend([
            {
                "question": f"What is the primary purpose of this {topic} dataset?",
                "options": [
                    "To provide training data for machine learning models",
                    "To serve as a testing framework",
                    "To store user preferences",
                    "To manage database operations"
                ],
                "correct_index": 0,
                "explanation": "HuggingFace datasets are primarily used to provide training data for machine learning and NLP models."
            },
            {
                "question": f"Which of the following best describes the {topic}?",
                "options": [
                    "A collection of structured data for model training",
                    "A programming language",
                    "A web browser",
                    "A cloud computing platform"
                ],
                "correct_index": 0,
                "explanation": "The dataset contains structured data specifically curated for machine learning purposes."
            },
            {
                "question": "What is a common use case for this type of dataset?",
                "options": [
                    "Training and evaluating machine learning models",
                    "Running web servers",
                    "Storing images",
                    "Playing video games"
                ],
                "correct_index": 0,
                "explanation": "Datasets from HuggingFace are primarily used for training and evaluating machine learning models."
            },
            {
                "question": "What format are datasets typically stored in?",
                "options": [
                    "Arrow, JSON, CSV, or Parquet formats",
                    "Only text files",
                    "Only image files",
                    "Only audio files"
                ],
                "correct_index": 0,
                "explanation": "HuggingFace datasets support multiple formats including Arrow, JSON, CSV, and Parquet."
            },
            {
                "question": "What is 'fine-tuning' in the context of datasets?",
                "options": [
                    "Training a pre-trained model on a specific dataset",
                    "Making the dataset smaller",
                    "Deleting unnecessary data",
                    "Compressing the dataset"
                ],
                "correct_index": 0,
                "explanation": "Fine-tuning involves taking a pre-trained model and training it further on a specific dataset for a particular task."
            }
        ])
        
        return templates
    
    async def generate_from_description(
        self,
        description: str,
        num_questions: int = 5,
        title: str = "Custom Quiz"
    ) -> Quiz:
        """Generate quiz from a plain text description"""
        request = QuizGenerationRequest(
            keyword=title,
            num_questions=num_questions,
            question_type="metadata"
        )
        
        # Override content with description
        questions = await self._generate_questions(
            description,
            num_questions,
            self.default_difficulty
        )
        
        return Quiz(
            title=title,
            description=f"A {num_questions}-question quiz",
            questions=questions,
            time_limit=30,
            passing_score=0.6
        )


# Global instance
quiz_generator = QuizGenerator()
