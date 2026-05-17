import os
import shutil
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, BackgroundTasks
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.all import User, Document
from app.schemas.document import DocumentResponse
from app.api.auth import get_current_user
from app.rag.document_processor import processor, UPLOAD_DIR

router = APIRouter()

def process_document_background(file_path: str, user_id: int, document_id: int, db: Session):
    success = processor.process_file(file_path, user_id)
    
    doc = db.query(Document).filter(Document.id == document_id).first()
    if doc:
        doc.status = "processed" if success else "failed"
        db.commit()

@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if not (file.filename.endswith('.pdf') or file.filename.endswith('.txt') or file.filename.endswith('.md')):
        raise HTTPException(status_code=400, detail="Only PDF, TXT, and MD files are supported.")
        
    file_path = os.path.join(UPLOAD_DIR, f"{current_user.id}_{file.filename}")
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    db_doc = Document(
        user_id=current_user.id,
        filename=file.filename,
        file_path=file_path,
        content_type=file.content_type,
        status="processing"
    )
    db.add(db_doc)
    db.commit()
    db.refresh(db_doc)
    
    background_tasks.add_task(process_document_background, file_path, current_user.id, db_doc.id, db)
    
    return db_doc

@router.get("/", response_model=list[DocumentResponse])
def get_user_documents(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    docs = db.query(Document).filter(Document.user_id == current_user.id).all()
    return docs
