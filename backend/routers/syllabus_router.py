"""Syllabus CRUD router."""

from fastapi import APIRouter, HTTPException
from datetime import datetime, date
from bson import ObjectId
from database import syllabi_collection
from models.syllabus import SyllabusCreate, SyllabusUpdate, SyllabusResponse

router = APIRouter(prefix="/api/syllabus", tags=["Syllabus"])


def _serialize_syllabus(doc: dict) -> dict:
    """Convert MongoDB document to response dict."""
    total_hours = sum(t.get("estimated_hours", 2) for t in doc.get("topics", []))
    return {
        "id": str(doc["_id"]),
        "subject_name": doc["subject_name"],
        "topics": doc["topics"],
        "exam_date": doc["exam_date"],
        "daily_study_hours": doc["daily_study_hours"],
        "rest_days": doc.get("rest_days", []),
        "notes": doc.get("notes"),
        "document_id": doc.get("document_id"),
        "total_hours": total_hours,
        "total_topics": len(doc.get("topics", [])),
        "created_at": doc.get("created_at", ""),
    }


@router.post("", response_model=SyllabusResponse)
async def create_syllabus(data: SyllabusCreate):
    """Create a new syllabus."""
    doc = data.model_dump()
    doc["exam_date"] = data.exam_date.isoformat()
    doc["topics"] = [t.model_dump() for t in data.topics]
    doc["created_at"] = datetime.utcnow().isoformat()

    result = await syllabi_collection().insert_one(doc)
    doc["_id"] = result.inserted_id
    return _serialize_syllabus(doc)


@router.get("", response_model=list[SyllabusResponse])
async def list_syllabi():
    """List all syllabi."""
    cursor = syllabi_collection().find().sort("created_at", -1)
    docs = await cursor.to_list(100)
    return [_serialize_syllabus(d) for d in docs]


@router.get("/{syllabus_id}", response_model=SyllabusResponse)
async def get_syllabus(syllabus_id: str):
    """Get a syllabus by ID."""
    try:
        doc = await syllabi_collection().find_one({"_id": ObjectId(syllabus_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid syllabus ID")
    if not doc:
        raise HTTPException(status_code=404, detail="Syllabus not found")
    return _serialize_syllabus(doc)


@router.put("/{syllabus_id}", response_model=SyllabusResponse)
async def update_syllabus(syllabus_id: str, data: SyllabusUpdate):
    """Update a syllabus."""
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    if "exam_date" in update_data:
        update_data["exam_date"] = data.exam_date.isoformat()
    if "topics" in update_data:
        update_data["topics"] = [t.model_dump() if hasattr(t, "model_dump") else t for t in update_data["topics"]]

    if not update_data:
        raise HTTPException(status_code=400, detail="No fields to update")

    try:
        result = await syllabi_collection().update_one(
            {"_id": ObjectId(syllabus_id)},
            {"$set": update_data},
        )
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid syllabus ID")

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Syllabus not found")

    doc = await syllabi_collection().find_one({"_id": ObjectId(syllabus_id)})
    return _serialize_syllabus(doc)


@router.delete("/{syllabus_id}")
async def delete_syllabus(syllabus_id: str):
    """Delete a syllabus."""
    try:
        result = await syllabi_collection().delete_one({"_id": ObjectId(syllabus_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid syllabus ID")
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Syllabus not found")
    return {"message": "Syllabus deleted"}
