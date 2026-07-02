from pydantic import BaseModel, Field
from typing import Optional

class DocumentResponse(BaseModel):
    id: str
    filename: str
    uploaded_at: str
    extracted_text: Optional[str] = None
    subject_name: Optional[str] = None
    topics: list[dict] = []
