"""Document upload and processing router."""

from fastapi import APIRouter, UploadFile, File, HTTPException
from datetime import datetime
from bson import ObjectId
import io
import os

from database import documents_collection
from models.document import DocumentResponse
from services.ai_service import extract_syllabus_from_text

try:
    from pypdf import PdfReader
except ImportError:
    PdfReader = None

try:
    from pptx import Presentation
except ImportError:
    Presentation = None

router = APIRouter(prefix="/api/documents", tags=["Documents"])


def _serialize_doc(doc: dict) -> dict:
    return {
        "id": str(doc["_id"]),
        "filename": doc["filename"],
        "uploaded_at": doc.get("uploaded_at", ""),
        "extracted_text": doc.get("extracted_text"),
        "subject_name": doc.get("subject_name"),
        "topics": doc.get("topics", []),
    }


def extract_text_from_pdf(file_bytes: bytes) -> str:
    if not PdfReader:
        raise Exception("pypdf not installed")
    reader = PdfReader(io.BytesIO(file_bytes))
    text = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text.append(page_text)
    return "\n".join(text)


def extract_text_from_ppt(file_bytes: bytes) -> str:
    if not Presentation:
        raise Exception("python-pptx not installed")
    prs = Presentation(io.BytesIO(file_bytes))
    text = []
    for slide in prs.slides:
        for shape in slide.shapes:
            if hasattr(shape, "text"):
                text.append(shape.text)
    return "\n".join(text)


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(file: UploadFile = File(...)):
    """Upload a document (PDF/PPT) and extract syllabus topics."""
    contents = await file.read()
    filename = file.filename.lower()
    
    extracted_text = ""
    try:
        if filename.endswith(".pdf"):
            extracted_text = extract_text_from_pdf(contents)
        elif filename.endswith(".pptx") or filename.endswith(".ppt"):
            extracted_text = extract_text_from_ppt(contents)
        else:
            # Maybe text file
            extracted_text = contents.decode('utf-8')
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to read document: {e}")
        
    if not extracted_text.strip():
        raise HTTPException(status_code=400, detail="Document contains no text")

    # Limit text length to prevent LLM context overflow (rough estimate 20k chars = ~5k tokens)
    text_to_process = extracted_text[:20000]
    
    # Process with LLM
    try:
        structured_data = await extract_syllabus_from_text(text_to_process)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI Extraction failed: {e}")
        
    doc = {
        "filename": file.filename,
        "uploaded_at": datetime.utcnow().isoformat(),
        "extracted_text": extracted_text,
        "subject_name": structured_data.get("subject_name", "Extracted Subject"),
        "topics": structured_data.get("topics", [])
    }
    
    result = await documents_collection().insert_one(doc)
    doc["_id"] = result.inserted_id
    
    return _serialize_doc(doc)


@router.get("", response_model=list[DocumentResponse])
async def list_documents():
    """List recently uploaded documents."""
    # Do not return full text to save bandwidth
    cursor = documents_collection().find({}, {"extracted_text": 0}).sort("uploaded_at", -1).limit(10)
    docs = await cursor.to_list(10)
    return [_serialize_doc(d) for d in docs]
