"""Pydantic models for syllabus data."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import date


class SubTopic(BaseModel):
    """A subtopic within a topic."""
    name: str
    estimated_hours: float = Field(default=1.0, ge=0.25, description="Estimated hours to study")
    difficulty: int = Field(default=3, ge=1, le=5, description="Difficulty 1-5")
    notes: Optional[str] = None


class Topic(BaseModel):
    """A topic in the syllabus."""
    name: str
    subtopics: list[SubTopic] = []
    estimated_hours: float = Field(default=2.0, ge=0.5, description="Total estimated hours")
    difficulty: int = Field(default=3, ge=1, le=5, description="Difficulty 1-5")
    priority: int = Field(default=3, ge=1, le=5, description="Priority 1-5 (5 = highest)")
    notes: Optional[str] = None


class SyllabusCreate(BaseModel):
    """Request model for creating a syllabus."""
    subject_name: str
    topics: list[Topic]
    exam_date: date
    daily_study_hours: float = Field(default=4.0, ge=0.5, le=16)
    rest_days: list[int] = Field(default=[], description="Day of week (0=Mon, 6=Sun)")
    notes: Optional[str] = None
    document_id: Optional[str] = None


class SyllabusUpdate(BaseModel):
    """Request model for updating a syllabus."""
    subject_name: Optional[str] = None
    topics: Optional[list[Topic]] = None
    exam_date: Optional[date] = None
    daily_study_hours: Optional[float] = None
    rest_days: Optional[list[int]] = None
    notes: Optional[str] = None
    document_id: Optional[str] = None


class SyllabusResponse(BaseModel):
    """Response model for a syllabus."""
    id: str
    subject_name: str
    topics: list[Topic]
    exam_date: date
    daily_study_hours: float
    rest_days: list[int]
    notes: Optional[str] = None
    document_id: Optional[str] = None
    total_hours: float
    total_topics: int
    created_at: str
