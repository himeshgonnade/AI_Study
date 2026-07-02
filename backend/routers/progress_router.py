"""Progress tracking router."""

from fastapi import APIRouter, HTTPException
from datetime import date
from bson import ObjectId
from database import plans_collection
from services.ai_service import calculate_motivation_score
from pydantic import BaseModel
from typing import Optional

router = APIRouter(prefix="/api/progress", tags=["Progress"])


class CompleteTaskRequest(BaseModel):
    plan_id: str
    date: str  # ISO date
    topic: str
    subtopic: Optional[str] = None


class SkipDayRequest(BaseModel):
    plan_id: str
    date: str  # ISO date
    reason: Optional[str] = None


@router.post("/complete")
async def complete_task(data: CompleteTaskRequest):
    """Mark a task as completed."""
    try:
        plan = await plans_collection().find_one({"_id": ObjectId(data.plan_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid plan ID")
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    # Find and update the task
    found = False
    for day in plan["days"]:
        if day["date"] == data.date:
            for task in day.get("tasks", []):
                if task["topic"] == data.topic and (data.subtopic is None or task.get("subtopic") == data.subtopic):
                    task["completed"] = True
                    found = True

            # Check if all tasks in the day are completed
            all_done = all(t.get("completed", False) for t in day.get("tasks", []))
            if all_done and day.get("tasks"):
                day["completed"] = True
            break

    if not found:
        raise HTTPException(status_code=404, detail="Task not found")

    # Recalculate motivation
    exam_date = date.fromisoformat(plan["exam_date"]) if isinstance(plan["exam_date"], str) else plan["exam_date"]
    motivation = await calculate_motivation_score(plan["days"], exam_date)

    await plans_collection().update_one(
        {"_id": ObjectId(data.plan_id)},
        {"$set": {
            "days": plan["days"],
            "motivation_score": motivation["score"],
            "motivation_message": motivation["message"],
        }},
    )

    return {
        "message": "Task completed! ✅",
        "motivation": motivation,
    }


@router.post("/skip")
async def skip_day(data: SkipDayRequest):
    """Mark a day as skipped."""
    try:
        plan = await plans_collection().find_one({"_id": ObjectId(data.plan_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid plan ID")
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    found = False
    for day in plan["days"]:
        if day["date"] == data.date:
            day["skipped"] = True
            found = True
            break

    if not found:
        raise HTTPException(status_code=404, detail="Day not found in plan")

    exam_date = date.fromisoformat(plan["exam_date"]) if isinstance(plan["exam_date"], str) else plan["exam_date"]
    motivation = await calculate_motivation_score(plan["days"], exam_date)

    await plans_collection().update_one(
        {"_id": ObjectId(data.plan_id)},
        {"$set": {
            "days": plan["days"],
            "motivation_score": motivation["score"],
            "motivation_message": motivation["message"],
        }},
    )

    return {
        "message": "Day marked as skipped. You can reschedule to redistribute the tasks.",
        "motivation": motivation,
        "needs_reschedule": True,
    }


@router.get("/{plan_id}")
async def get_progress(plan_id: str):
    """Get detailed progress for a plan."""
    try:
        plan = await plans_collection().find_one({"_id": ObjectId(plan_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid plan ID")
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    today = date.today()
    total_tasks = 0
    completed_tasks = 0
    skipped_days = 0
    total_hours = 0
    completed_hours = 0
    topic_progress = {}

    for day in plan["days"]:
        if day.get("is_rest_day"):
            continue
        if day.get("skipped"):
            skipped_days += 1

        for task in day.get("tasks", []):
            topic = task["topic"]
            hours = task.get("hours", 1)
            total_tasks += 1
            total_hours += hours

            if topic not in topic_progress:
                topic_progress[topic] = {"total": 0, "completed": 0, "hours_total": 0, "hours_done": 0}

            topic_progress[topic]["total"] += 1
            topic_progress[topic]["hours_total"] += hours

            if task.get("completed"):
                completed_tasks += 1
                completed_hours += hours
                topic_progress[topic]["completed"] += 1
                topic_progress[topic]["hours_done"] += hours

    # Calculate per-topic percentages
    topics_breakdown = []
    for topic, data in topic_progress.items():
        pct = round((data["completed"] / data["total"] * 100) if data["total"] > 0 else 0, 1)
        topics_breakdown.append({
            "topic": topic,
            "completed": data["completed"],
            "total": data["total"],
            "percentage": pct,
            "hours_done": round(data["hours_done"], 1),
            "hours_total": round(data["hours_total"], 1),
        })

    exam_date = date.fromisoformat(plan["exam_date"]) if isinstance(plan["exam_date"], str) else plan["exam_date"]

    return {
        "plan_id": plan_id,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "overall_percentage": round((completed_tasks / total_tasks * 100) if total_tasks > 0 else 0, 1),
        "total_hours": round(total_hours, 1),
        "completed_hours": round(completed_hours, 1),
        "skipped_days": skipped_days,
        "days_remaining": max((exam_date - today).days, 0),
        "topics": topics_breakdown,
    }
