from langchain.tools import tool
from app.rag.document_processor import processor
from app.services.google_suite import gsuite
from app.core.config import settings
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

@tool
def retrieve_documents(query: str, user_id: int) -> str:
    """Useful for answering questions about the user's uploaded documents."""
    try:
        docs = processor.retrieve(query, user_id=user_id)
        return "\n\n".join([doc.page_content for doc in docs])
    except Exception as e:
        logger.error(f"RAG Retrieval failed: {e}")
        return "Failed to retrieve documents due to a system error."

@tool
def sync_crm(name: str, email: str, classification: str, notes: str) -> str:
    """Syncs a captured lead to the CRM (Google Sheets)."""
    try:
        if not settings.GOOGLE_SHEET_ID:
            logger.warning("GOOGLE_SHEET_ID not set. Falling back to mock sync.")
            return f"Mock sync: Successfully synced lead {name} to CRM."
            
        gsuite.append_to_sheet(
            spreadsheet_id=settings.GOOGLE_SHEET_ID,
            range_name="Sheet1!A:E",
            values=[datetime.utcnow().isoformat(), name, email, classification, notes]
        )
        return f"Successfully synced lead {name} to CRM Sheet."
    except Exception as e:
        logger.error(f"CRM Sync failed: {e}")
        return f"Failed to sync lead to CRM due to error: {str(e)}"

@tool
def book_calendar(email: str, date: str, time: str) -> str:
    """Books a meeting on the calendar. Provide date (YYYY-MM-DD) and time (HH:MM)."""
    try:
        start_datetime_str = f"{date}T{time}:00Z"
        start_dt = datetime.strptime(start_datetime_str, "%Y-%m-%dT%H:%M:%SZ")
        end_dt = start_dt + timedelta(hours=1)
        
        link = gsuite.create_calendar_event(
            summary=f"Intro Call with {email}",
            description="Discussing AI Assistant capabilities.",
            start_time=start_dt.isoformat() + 'Z',
            end_time=end_dt.isoformat() + 'Z',
            attendees=[email]
        )
        return f"Meeting booked successfully! Link: {link}"
    except Exception as e:
        logger.error(f"Calendar Booking failed: {e}")
        return "Failed to book meeting. Ensure credentials are valid and date/time format is correct."

@tool
def send_email_summary(email: str, summary: str) -> str:
    """Sends an email summary of the conversation."""
    try:
        gsuite.send_email(
            to_email=email,
            subject="Your AI Assistant Conversation Summary",
            body=f"Hello,\n\nHere is a summary of our discussion:\n{summary}\n\nBest,\nAI Assistant"
        )
        return f"Email summary successfully sent to {email}."
    except Exception as e:
        logger.error(f"Email sending failed: {e}")
        return f"Failed to send email due to an error: {str(e)}"

# Lead Extraction specific logic
from pydantic import BaseModel, Field
class LeadExtraction(BaseModel):
    is_lead: bool = Field(description="Whether the user exhibits traits of a potential business lead.")
    name: str | None = Field(description="Extracted name.")
    email: str | None = Field(description="Extracted email.")
    classification: str | None = Field(description="One of: 'hot', 'warm', 'cold'.")
    notes: str | None = Field(description="Additional context or needs.")
