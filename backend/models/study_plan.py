"""Pydantic models for study plan data."""

from pydantic import BaseModel, Field
from typing import Optional
from datetime import date


class StudyTask(BaseModel):
    """A single study task for a day."""
    topic: str
    subtopic: Optional[str] = None
    hours: float
    completed: bool = False
    notes: Optional[str] = None


class DayPlan(BaseModel):
    """Study plan for a single day."""
    date: date
    tasks: list[StudyTask] = []
    is_rest_day: bool = False
    is_revision_day: bool = False
    total_hours: float = 0
    completed: bool = False
    skipped: bool = False


class PlanGenerateRequest(BaseModel):
    """Request to generate a study plan."""
    syllabus_id: str


class RescheduleRequest(BaseModel):
    """Request to reschedule after missed days."""
    plan_id: str
    reason: Optional[str] = None


class StudyPlanResponse(BaseModel):
    """Response model for a study plan."""
    id: str
    syllabus_id: str
    subject_name: str
    days: list[DayPlan]
    exam_date: date
    total_study_days: int
    total_hours: float
    motivation_score: float = Field(default=100.0, ge=0, le=100)
    motivation_message: str = "You're all set! Let's crush this exam! 🚀"
    created_at: str
    updated_at: str


class MotivationResponse(BaseModel):
    """AI Motivation Score response."""
    score: float = Field(ge=0, le=100)
    message: str
    tips: list[str] = []
    completed_topics: int
    total_topics: int
    days_remaining: int
    hours_remaining: float
    on_track: bool
