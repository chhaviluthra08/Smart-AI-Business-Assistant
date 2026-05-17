from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.db.database import get_db
from app.models.all import User, Conversation, Message
from app.schemas.chat import ChatRequest, ChatResponse
from app.api.auth import get_current_user
from app.agents.graph import graph
from langchain_core.messages import HumanMessage, AIMessage

router = APIRouter()

@router.post("/", response_model=ChatResponse)
def chat_with_agent(
    request: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Retrieve or create conversation
    if request.conversation_id:
        conversation = db.query(Conversation).filter(
            Conversation.id == request.conversation_id,
            Conversation.user_id == current_user.id
        ).first()
        if not conversation:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conversation = Conversation(user_id=current_user.id, title="New Conversation")
        db.add(conversation)
        db.commit()
        db.refresh(conversation)

    # Save user message
    user_msg = Message(conversation_id=conversation.id, role="user", content=request.message)
    db.add(user_msg)
    db.commit()

    # Load history
    db_messages = db.query(Message).filter(Message.conversation_id == conversation.id).order_by(Message.created_at).all()
    
    langchain_messages = []
    for m in db_messages:
        if m.role == "user":
            langchain_messages.append(HumanMessage(content=m.content))
        elif m.role == "assistant":
            langchain_messages.append(AIMessage(content=m.content))

    # Invoke graph
    state = {
        "messages": langchain_messages,
        "user_id": current_user.id,
        "conversation_id": conversation.id,
        "user_profile_summary": current_user.user_profile_summary or ""
    }
    
    result = graph.invoke(state)
    
    # Get final response
    final_response = result['messages'][-1].content
    
    # Save assistant message
    assistant_msg = Message(conversation_id=conversation.id, role="assistant", content=final_response)
    db.add(assistant_msg)
    db.commit()

    return ChatResponse(
        conversation_id=conversation.id,
        response=final_response
    )

@router.get("/conversations")
def get_conversations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Conversation).filter(Conversation.user_id == current_user.id).order_by(Conversation.updated_at.desc()).all()

@router.get("/conversations/{conversation_id}/messages")
def get_messages(conversation_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    conversation = db.query(Conversation).filter(Conversation.id == conversation_id, Conversation.user_id == current_user.id).first()
    if not conversation:
         raise HTTPException(status_code=404, detail="Conversation not found")
    return db.query(Message).filter(Message.conversation_id == conversation_id).order_by(Message.created_at).all()
