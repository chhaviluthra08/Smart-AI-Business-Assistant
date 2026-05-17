from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.all import User, Lead, WorkflowLog, Conversation, Document
from app.api.auth import get_current_user

router = APIRouter()

def get_admin_user(current_user: User = Depends(get_current_user)):
    if current_user.role != 'admin':
        raise HTTPException(status_code=403, detail="Not enough privileges. Admin access required.")
    return current_user

@router.get("/leads")
def get_leads(admin: User = Depends(get_admin_user), db: Session = Depends(get_db)):
    # In a real app we would paginate
    return db.query(Lead).order_by(Lead.created_at.desc()).all()

@router.get("/workflows")
def get_workflow_logs(admin: User = Depends(get_admin_user), db: Session = Depends(get_db)):
    return db.query(WorkflowLog).order_by(WorkflowLog.created_at.desc()).all()

@router.get("/metrics")
def get_metrics(admin: User = Depends(get_admin_user), db: Session = Depends(get_db)):
    total_users = db.query(User).count()
    total_leads = db.query(Lead).count()
    hot_leads = db.query(Lead).filter(Lead.classification == "hot").count()
    
    return {
        "total_users": total_users,
        "total_leads": total_leads,
        "hot_leads": hot_leads
    }

@router.get("/conversations")
def get_all_conversations(admin: User = Depends(get_admin_user), db: Session = Depends(get_db)):
    # Returns all conversations with the associated user email
    conversations = db.query(Conversation).order_by(Conversation.updated_at.desc()).all()
    return [{"id": c.id, "title": c.title, "user": c.user.email, "updated_at": c.updated_at} for c in conversations]

@router.get("/documents")
def get_all_documents(admin: User = Depends(get_admin_user), db: Session = Depends(get_db)):
    # Returns all documents
    docs = db.query(Document).order_by(Document.created_at.desc()).all()
    return [{"id": d.id, "filename": d.filename, "status": d.status, "user": d.user.email, "created_at": d.created_at} for d in docs]
