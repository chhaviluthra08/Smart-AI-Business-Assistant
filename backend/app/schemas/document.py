from pydantic import BaseModel
from typing import Optional
from datetime import datetime

class DocumentBase(BaseModel):
    filename: str
    content_type: str

class DocumentCreate(DocumentBase):
    user_id: int
    file_path: str

class DocumentResponse(DocumentBase):
    id: int
    status: str
    created_at: datetime

    class Config:
        from_attributes = True
