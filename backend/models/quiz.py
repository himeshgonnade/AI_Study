"""Pydantic models for quiz data."""

from pydantic import BaseModel, Field
from typing import Optional


class QuizOption(BaseModel):
    """A single quiz option for MCQ."""
    label: str  # A, B, C, D
    text: str


class QuizQuestion(BaseModel):
    """A single quiz question."""
    id: int
    question: str
    type: str = "mcq"  # mcq or short_answer
    options: list[QuizOption] = []
    correct_answer: str
    explanation: str = ""


class QuizGenerateRequest(BaseModel):
    """Request to generate a quiz."""
    topic: str
    subtopic: Optional[str] = None
    difficulty: int = Field(default=3, ge=1, le=5)
    num_questions: int = Field(default=5, ge=1, le=20)
    syllabus_id: Optional[str] = None


class QuizAnswer(BaseModel):
    """A user's answer to a quiz question."""
    question_id: int
    user_answer: str


class QuizEvaluateRequest(BaseModel):
    """Request to evaluate quiz answers."""
    quiz_id: str
    answers: list[QuizAnswer]


class QuizResult(BaseModel):
    """Result for a single quiz question."""
    question_id: int
    question: str
    user_answer: str
    correct_answer: str
    is_correct: bool
    explanation: str


class QuizResponse(BaseModel):
    """Response model for a generated quiz."""
    id: str
    topic: str
    subtopic: Optional[str] = None
    difficulty: int
    questions: list[QuizQuestion]
    created_at: str


class QuizEvaluationResponse(BaseModel):
    """Response model for quiz evaluation."""
    quiz_id: str
    score: int
    total: int
    percentage: float
    results: list[QuizResult]
    feedback: str
