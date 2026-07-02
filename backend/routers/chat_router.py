"""AI Chat assistant router."""

from fastapi import APIRouter
from database import syllabi_collection, plans_collection
from models.chat import ChatRequest, ChatResponse
from services.ai_service import chat
from bson import ObjectId

router = APIRouter(prefix="/api/chat", tags=["Chat"])


@router.post("", response_model=ChatResponse)
async def chat_endpoint(data: ChatRequest):
    """Chat with the AI study assistant."""
    # Build context from syllabus and plan if provided
    context_parts = []

    if data.syllabus_id:
        try:
            syllabus = await syllabi_collection().find_one({"_id": ObjectId(data.syllabus_id)})
            if syllabus:
                topics = [t["name"] for t in syllabus.get("topics", [])]
                context_parts.append(
                    f"Student is studying '{syllabus['subject_name']}' with topics: {', '.join(topics)}. "
                    f"Exam date: {syllabus.get('exam_date', 'unknown')}."
                )
                if syllabus.get("document_id"):
                    from database import documents_collection
                    doc = await documents_collection().find_one({"_id": ObjectId(syllabus["document_id"])})
                    if doc and doc.get("extracted_text"):
                        context_parts.append(
                            f"\n--- SOURCE DOCUMENT CONTENT ---\n{doc['extracted_text'][:10000]}\n--- END SOURCE DOCUMENT ---\n"
                            "Use this source document to answer questions accurately."
                        )
        except Exception:
            pass

    if data.plan_id:
        try:
            plan = await plans_collection().find_one({"_id": ObjectId(data.plan_id)})
            if plan:
                completed = sum(
                    1 for d in plan.get("days", [])
                    for t in d.get("tasks", [])
                    if t.get("completed")
                )
                total = sum(
                    1 for d in plan.get("days", [])
                    for _ in d.get("tasks", [])
                )
                context_parts.append(
                    f"Progress: {completed}/{total} tasks completed. "
                    f"Motivation score: {plan.get('motivation_score', 'N/A')}%."
                )
        except Exception:
            pass

    context = " ".join(context_parts)

    result = await chat(
        message=data.message,
        history=[h.model_dump() for h in data.history] if data.history else [],
        context=context,
    )

    return ChatResponse(**result)
