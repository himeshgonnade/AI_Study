"""Study plan generation, retrieval, and rescheduling router."""

from fastapi import APIRouter, HTTPException
from datetime import datetime, date
from bson import ObjectId
from database import syllabi_collection, plans_collection
from models.study_plan import PlanGenerateRequest, RescheduleRequest, StudyPlanResponse, MotivationResponse
from services.ai_service import generate_study_plan, reschedule_plan, calculate_motivation_score

router = APIRouter(prefix="/api/plan", tags=["Study Plan"])


def _serialize_plan(doc: dict) -> dict:
    """Convert MongoDB document to response dict."""
    days = doc.get("days", [])
    total_hours = sum(d.get("total_hours", 0) for d in days if not d.get("is_rest_day"))
    study_days = sum(1 for d in days if not d.get("is_rest_day"))
    return {
        "id": str(doc["_id"]),
        "syllabus_id": doc["syllabus_id"],
        "subject_name": doc.get("subject_name", ""),
        "days": days,
        "exam_date": doc["exam_date"],
        "total_study_days": study_days,
        "total_hours": round(total_hours, 1),
        "motivation_score": doc.get("motivation_score", 100),
        "motivation_message": doc.get("motivation_message", "Let's get started! 🚀"),
        "created_at": doc.get("created_at", ""),
        "updated_at": doc.get("updated_at", ""),
    }


@router.post("/generate", response_model=StudyPlanResponse)
async def generate_plan(data: PlanGenerateRequest):
    """Generate a study plan from a syllabus."""
    try:
        syllabus = await syllabi_collection().find_one({"_id": ObjectId(data.syllabus_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid syllabus ID")

    if not syllabus:
        raise HTTPException(status_code=404, detail="Syllabus not found")

    exam_date = date.fromisoformat(syllabus["exam_date"]) if isinstance(syllabus["exam_date"], str) else syllabus["exam_date"]

    if exam_date <= date.today():
        raise HTTPException(status_code=400, detail="Exam date must be in the future")

    # Generate plan via AI
    try:
        ai_days = await generate_study_plan(
            subject_name=syllabus["subject_name"],
            topics=syllabus["topics"],
            exam_date=exam_date,
            daily_study_hours=syllabus["daily_study_hours"],
            rest_days=syllabus.get("rest_days", []),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI plan generation failed: {str(e)}")

    # Ensure all tasks have required fields
    for day in ai_days:
        for task in day.get("tasks", []):
            task.setdefault("completed", False)
            task.setdefault("notes", "")
        day.setdefault("completed", False)
        day.setdefault("skipped", False)

    now = datetime.utcnow().isoformat()
    plan_doc = {
        "syllabus_id": data.syllabus_id,
        "subject_name": syllabus["subject_name"],
        "days": ai_days,
        "exam_date": syllabus["exam_date"],
        "motivation_score": 100,
        "motivation_message": "Fresh start! You've got this! 🚀",
        "created_at": now,
        "updated_at": now,
    }

    result = await plans_collection().insert_one(plan_doc)
    plan_doc["_id"] = result.inserted_id
    return _serialize_plan(plan_doc)


@router.get("/list", response_model=list[StudyPlanResponse])
async def list_plans():
    """List all study plans."""
    cursor = plans_collection().find().sort("created_at", -1)
    docs = await cursor.to_list(50)
    return [_serialize_plan(d) for d in docs]


@router.get("/{plan_id}", response_model=StudyPlanResponse)
async def get_plan(plan_id: str):
    """Get a study plan by ID."""
    try:
        doc = await plans_collection().find_one({"_id": ObjectId(plan_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid plan ID")
    if not doc:
        raise HTTPException(status_code=404, detail="Plan not found")
    return _serialize_plan(doc)


@router.post("/{plan_id}/reschedule", response_model=StudyPlanResponse)
async def reschedule(plan_id: str, data: RescheduleRequest):
    """Reschedule a plan when days are missed."""
    try:
        plan = await plans_collection().find_one({"_id": ObjectId(plan_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid plan ID")
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    syllabus = await syllabi_collection().find_one({"_id": ObjectId(plan["syllabus_id"])})
    exam_date = date.fromisoformat(plan["exam_date"]) if isinstance(plan["exam_date"], str) else plan["exam_date"]

    # Find skipped days
    missed_dates = [d["date"] for d in plan["days"] if d.get("skipped")]

    if not missed_dates:
        raise HTTPException(status_code=400, detail="No missed days to reschedule")

    try:
        new_days = await reschedule_plan(
            current_plan=plan["days"],
            missed_dates=missed_dates,
            exam_date=exam_date,
            daily_study_hours=syllabus["daily_study_hours"] if syllabus else 4,
            rest_days=syllabus.get("rest_days", []) if syllabus else [],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI rescheduling failed: {str(e)}")

    # Merge: keep completed past days, replace future with new plan
    today = date.today()
    kept_days = []
    for d in plan["days"]:
        d_date = date.fromisoformat(d["date"]) if isinstance(d["date"], str) else d["date"]
        if d_date <= today:
            kept_days.append(d)

    merged_days = kept_days + new_days

    # Recalculate motivation
    motivation = await calculate_motivation_score(merged_days, exam_date)

    now = datetime.utcnow().isoformat()
    await plans_collection().update_one(
        {"_id": ObjectId(plan_id)},
        {"$set": {
            "days": merged_days,
            "motivation_score": motivation["score"],
            "motivation_message": motivation["message"],
            "updated_at": now,
        }},
    )

    plan["days"] = merged_days
    plan["motivation_score"] = motivation["score"]
    plan["motivation_message"] = motivation["message"]
    plan["updated_at"] = now
    return _serialize_plan(plan)


@router.get("/{plan_id}/motivation", response_model=MotivationResponse)
async def get_motivation(plan_id: str):
    """Get AI Motivation Score for a plan."""
    try:
        plan = await plans_collection().find_one({"_id": ObjectId(plan_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid plan ID")
    if not plan:
        raise HTTPException(status_code=404, detail="Plan not found")

    exam_date = date.fromisoformat(plan["exam_date"]) if isinstance(plan["exam_date"], str) else plan["exam_date"]
    motivation = await calculate_motivation_score(plan["days"], exam_date)
    return motivation
