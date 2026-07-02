"""Quiz generation and evaluation router."""

from fastapi import APIRouter, HTTPException
from datetime import datetime
from bson import ObjectId
from database import quizzes_collection
from models.quiz import QuizGenerateRequest, QuizEvaluateRequest, QuizResponse, QuizEvaluationResponse
from services.ai_service import generate_quiz, evaluate_quiz

router = APIRouter(prefix="/api/quiz", tags=["Quiz"])


@router.post("/generate", response_model=QuizResponse)
async def create_quiz(data: QuizGenerateRequest):
    """Generate a quiz using AI."""
    try:
        questions = await generate_quiz(
            topic=data.topic,
            subtopic=data.subtopic,
            difficulty=data.difficulty,
            num_questions=data.num_questions,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Quiz generation failed: {str(e)}")

    quiz_doc = {
        "topic": data.topic,
        "subtopic": data.subtopic,
        "difficulty": data.difficulty,
        "questions": questions,
        "syllabus_id": data.syllabus_id,
        "created_at": datetime.utcnow().isoformat(),
    }

    result = await quizzes_collection().insert_one(quiz_doc)

    return QuizResponse(
        id=str(result.inserted_id),
        topic=data.topic,
        subtopic=data.subtopic,
        difficulty=data.difficulty,
        questions=questions,
        created_at=quiz_doc["created_at"],
    )


@router.post("/evaluate", response_model=QuizEvaluationResponse)
async def evaluate(data: QuizEvaluateRequest):
    """Evaluate quiz answers."""
    try:
        quiz = await quizzes_collection().find_one({"_id": ObjectId(data.quiz_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid quiz ID")
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    try:
        result = await evaluate_quiz(
            questions=quiz["questions"],
            answers=[a.model_dump() for a in data.answers],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Evaluation failed: {str(e)}")

    return QuizEvaluationResponse(
        quiz_id=data.quiz_id,
        **result,
    )


@router.get("/{quiz_id}", response_model=QuizResponse)
async def get_quiz(quiz_id: str):
    """Get a quiz by ID."""
    try:
        quiz = await quizzes_collection().find_one({"_id": ObjectId(quiz_id)})
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid quiz ID")
    if not quiz:
        raise HTTPException(status_code=404, detail="Quiz not found")

    return QuizResponse(
        id=str(quiz["_id"]),
        topic=quiz["topic"],
        subtopic=quiz.get("subtopic"),
        difficulty=quiz["difficulty"],
        questions=quiz["questions"],
        created_at=quiz.get("created_at", ""),
    )
